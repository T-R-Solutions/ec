"""Volume CodeQL efêmero no checkout; diagnóstico leve permanece no run em /tmp."""

import contextlib
import json
import os
import re
import secrets
import shutil
import stat
from pathlib import Path


@contextlib.contextmanager
def directory_fd(path):
    """Abrir ancestrais sem links; descritores ancoram exportação e limpeza."""
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in Path(path).absolute().parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def directory_identity(fd, *, private=False):
    info = os.fstat(fd)
    if info.st_uid != os.getuid() or (private and stat.S_IMODE(info.st_mode) != 0o700):
        raise ValueError("diretório CodeQL deve pertencer ao usuário e ser privado")
    return info.st_dev, info.st_ino


class CodeQLWorkspace:
    """Cada alvo cria e remove apenas seu volume, vinculado ao root/task observados.

    O lock cooperativo do runner permanece obrigatório no chamador. Não há
    promessa de isolamento contra processos hostis do mesmo UID ou SIGKILL.
    """

    def __init__(self, root, task, target):
        if not re.fullmatch(r"[a-z0-9_-]+", target):
            raise ValueError("alvo CodeQL inválido")
        self.root, self.task, self.target = Path(root).absolute(), Path(task).absolute(), target
        self.handles = contextlib.ExitStack()
        self.bound = []
        self.path = None

    def bind(self, path, *, private=False):
        with directory_fd(path) as fd:
            observed = directory_identity(fd, private=private)
            retained = os.dup(fd)
            self.handles.callback(os.close, retained)
            self.bound.append((path, retained, observed, private))
            return retained

    def child(self, parent, path, *, private=True):
        try:
            os.mkdir(path.name, 0o700, dir_fd=parent)
        except FileExistsError:
            # mkdir pode encontrar um diretório preexistente ou criado por outro
            # escritor cooperante; bind abaixo valida ancestrais, UID e modo.
            pass
        return self.bind(path, private=private)

    def verify(self):
        for path, _fd, observed, private in self.bound:
            with directory_fd(path) as current:
                if directory_identity(current, private=private) != observed:
                    raise ValueError("caminho/inode CodeQL mudou durante execução")

    def __enter__(self):
        try:
            root_fd, task_fd = self.bind(self.root), self.bind(self.task)
            cache = self.root / ".cache"
            cache_fd = self.child(root_fd, cache, private=False)
            ec = cache / "ec"
            ec_fd = self.child(cache_fd, ec, private=False)
            parent = ec / "codeql-runtime"
            self.parent_fd = self.child(ec_fd, parent)
            self.output_fd = self.child(task_fd, self.task / "codeql")
            self.task_fd = task_fd
            self.name = self.task.parent.name + "-" + self.task.name + "-" + secrets.token_hex(12)
            self.path = parent / self.name
            os.mkdir(self.name, 0o700, dir_fd=self.parent_fd)
            self.workspace_fd = self.bind(self.path, private=True)
            self.marker = json.dumps({
                "root": str(self.root), "task": str(self.task), "target": self.target,
                "root_identity": directory_identity(root_fd),
                "task_identity": directory_identity(task_fd), "token": self.name,
            }, sort_keys=True).encode()
            self.write(self.workspace_fd, ".owner.json", self.marker)
            self.verify()
            return self
        except (OSError, ValueError):
            # Uma inicialização incompleta preserva o volume para inspeção, nunca
            # remove um caminho sem todos os vínculos e o marcador conferidos.
            self.handles.close()
            raise

    @staticmethod
    def write(parent, name, data):
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)

    def export(self):
        for tool in ("cargo", "rustc"):
            for suffix in (".stderr.log", ".stderr.status.jsonl"):
                name = self.target + "-" + tool + suffix
                try:
                    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.workspace_fd)
                except FileNotFoundError:
                    continue
                with os.fdopen(fd, "rb") as source:
                    info = os.fstat(source.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
                        raise ValueError("diagnóstico CodeQL não regular ou de outro usuário")
                    dest = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                   0o600, dir_fd=self.output_fd)
                    with os.fdopen(dest, "wb") as output:
                        shutil.copyfileobj(source, output)

    def __exit__(self, _kind, error, _traceback):
        status = {"target": self.target, "workspace": str(self.path),
                  "cleanup": "failed", "export": "failed"}
        failure = None
        try:
            self.verify()
            fd = os.open(".owner.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                         dir_fd=self.workspace_fd)
            with os.fdopen(fd, "rb") as marker:
                info = os.fstat(marker.fileno())
                if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                        or marker.read(len(self.marker) + 1) != self.marker):
                    raise ValueError("vínculo CodeQL com a execução mudou")
            try:
                self.export()
                status["export"] = "complete"
            except (OSError, ValueError) as export_error:
                failure = export_error
                status["export_error"] = type(export_error).__name__
            # Falta de espaço no destino de logs não impede limpar o volume
            # próprio, desde que os vínculos continuem válidos.
            self.verify()
            if not shutil.rmtree.avoids_symlink_attacks:
                raise ValueError("limpeza CodeQL requer rmtree ancorado em descritores")
            shutil.rmtree(self.name, dir_fd=self.parent_fd)
            status["cleanup"] = "removed"
        except (OSError, ValueError) as cleanup_error:
            status["cleanup_error"] = type(cleanup_error).__name__
            if failure is None:
                failure = cleanup_error
        finally:
            try:
                self.write(self.task_fd, "codeql-" + self.target + "-storage.log",
                           (json.dumps(status, ensure_ascii=False) + "\n").encode())
            finally:
                self.handles.close()
        if failure is not None:
            raise failure from error
