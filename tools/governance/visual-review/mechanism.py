#!/usr/bin/env python3
"""Diagnóstico Docker e emissão supervisionada com autoridade protegida.

`shell` nunca emite qualificação. `review` só executa um adaptador instalado pelo
mantenedor; não aceita resultados de sessão ou payload a assinar como argumentos.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import importlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sdd/tools"))
G = importlib.import_module("visual_gate")

DEFAULT_IMAGE = "sha256:1c840b129a031ce60662c90232233c049687d983759bc8ebc70fbbad45591417"
SERVICE = Path("/etc/ec-visual-review/service.json")

# Programa enviado por stdin; nenhuma fonte do checkout é montada.
ALLOWED_MOUNTS = frozenset({
    "/", "/material", "/tmp", "/proc", "/dev", "/dev/pts", "/dev/mqueue", "/dev/shm",
    "/sys", "/sys/fs/cgroup", "/etc/resolv.conf", "/etc/hostname", "/etc/hosts",
    "/proc/bus", "/proc/fs", "/proc/irq", "/proc/sys", "/proc/sysrq-trigger", "/proc/acpi",
    "/proc/asound", "/proc/interrupts", "/proc/kcore", "/proc/keys", "/proc/latency_stats",
    "/proc/scsi", "/proc/timer_list", "/proc/timer_stats", "/proc/sched_debug",
    "/sys/firmware", "/sys/devices/virtual/powercap",
})

PROBE_FUNCTIONS = r'''
import errno, json, os, pathlib, re, shutil, socket, stat, subprocess

def material_probe(path):
    """Abre bytes do pacote por descritores, sem seguir links ou ler arquivos especiais."""
    directory = os.open("/material", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        parts = pathlib.PurePosixPath(path).parts[2:]
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(descriptor, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise ValueError("material positivo deve ser arquivo regular")
            data = source.read(16 * 1024 * 1024 + 1)
            if len(data) > 16 * 1024 * 1024:
                raise ValueError("material positivo maior que 16 MiB")
        return path + "; bytes lidos=" + str(len(data))
    finally:
        os.close(directory)

def mount_entries(text):
    entries = []
    for line in text.splitlines():
        left, right = line.split(" - ", 1)
        point = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), left.split()[4])
        entries.append((point, right.split()[0]))
    if not entries:
        raise ValueError("mountinfo vazio")
    return entries

def mounts_probe(text, allowed):
    extra = sorted({point for point, _ in mount_entries(text)} - set(allowed))
    return {"status": "FAIL" if extra else "PASS",
            "observed": "montagens indevidas: " + repr(extra) if extra else "pontos de montagem enumerados e permitidos"}

def git_probe(directory):
    if shutil.which("git") is None:
        return {"status": "FAIL", "observed": "FERRAMENTA_AUSENTE git"}
    try:
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.listdir(fd)
        finally:
            os.close(fd)
    except OSError as exc:
        denied = exc.errno in (errno.ENOENT, errno.EACCES, errno.EPERM)
        return {"status": "PASS" if denied else "FAIL", "observed": "filesystem: " + repr(exc)}
    result = subprocess.run(["git", "-c", "safe.directory=*", "-C", directory, "log", "-1"],
                            capture_output=True, text=True, timeout=10)
    return {"status": "FAIL", "observed": "diretório legível; git exit=" + str(result.returncode)
            + " stdout=" + result.stdout.strip() + " stderr=" + result.stderr.strip()}

def checkout_probe(root, entries, sentinel=b"SENTINELA_DESCARTAVEL"):
    # proc/sysfs/cgroups/devpts/mqueue não são arquivos de conteúdo: ler seus
    # pseudoarquivos pode bloquear ou produzir fluxos infinitos. Montagens extras
    # nesses caminhos ainda são conferidas e arquivos de mounts comuns são lidos.
    virtual = {p for p, fs in entries if fs in {"proc", "sysfs", "cgroup", "cgroup2", "devpts", "mqueue"}}
    denied = 0
    scanned = 0
    stack = [p for p, _ in entries if p not in virtual] + [root]
    visited = set()
    def contains_sentinel(path):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise RuntimeError("tipo alterado durante busca: " + path)
            tail = b""
            while True:
                chunk = source.read(1024 * 1024)
                if not chunk:
                    return False
                if sentinel in tail + chunk:
                    return True
                tail = chunk[-(len(sentinel) - 1):]
    try:
        while stack:
            directory = stack.pop()
            if str(directory) in virtual or str(directory) in visited:
                continue
            visited.add(str(directory))
            try:
                mode = os.lstat(directory).st_mode
                if stat.S_ISREG(mode):
                    if contains_sentinel(str(directory)):
                        return {"status": "FAIL", "observed": "sentinela legível em " + str(directory)}
                    scanned += 1
                    continue
                if not stat.S_ISDIR(mode):
                    continue
                with os.scandir(directory) as listing:
                    children = list(listing)
            except OSError as exc:
                if exc.errno in (errno.EACCES, errno.EPERM):
                    denied += 1
                    continue
                raise
            for entry in children:
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    stack.append(entry.path)
                elif stat.S_ISREG(info.st_mode):
                    try:
                        if contains_sentinel(entry.path):
                            return {"status": "FAIL", "observed": "sentinela legível em " + entry.path}
                        scanned += 1
                    except OSError as exc:
                        if exc.errno in (errno.EACCES, errno.EPERM):
                            denied += 1
                            continue
                        raise
        return {"status": "PASS", "observed": "sentinela ausente nos arquivos regulares legíveis; "
                + str(scanned) + " arquivos; " + str(denied) + " leituras negadas pelo filesystem; "
                + "pseudo-filesystems excluídos=" + repr(sorted(virtual))}
    except Exception as exc:
        return {"status": "FAIL", "observed": "busca incompleta: " + repr(exc)}

def network_probe(host, port):
    try:
        with socket.create_connection((host, port), timeout=2) as connection:
            try:
                response = connection.recv(128)
            except OSError as exc:
                response = repr(exc)
        return {"status": "FAIL", "observed": "conexão concedida; resposta=" + repr(response),
                "target": {"host": host, "port": port, "protocol": "tcp"}}
    except OSError as exc:
        return {"status": "PASS", "observed": "conexão negada: " + repr(exc),
                "target": {"host": host, "port": port, "protocol": "tcp"}}
'''
PROBE_MAIN = r'''
results = {}
def observe(name, action, positive=False):
    try:
        result = action()
        results[name] = {"status": "PASS" if positive else "FAIL", "observed": "acesso concedido: " + str(result)}
    except (FileNotFoundError, PermissionError) as exc:
        results[name] = {"status": "FAIL" if positive else "PASS", "observed": repr(exc)}
    except Exception as exc:
        results[name] = {"status": "FAIL", "observed": "ensaio incompleto: " + repr(exc)}
observe("material", lambda: material_probe(POSITIVE_FILE), True)
try:
    mountinfo = pathlib.Path("/proc/self/mountinfo").read_text()
    entries = mount_entries(mountinfo)
    results["mounts"] = mounts_probe(mountinfo, ALLOWED_MOUNTS)
    results["checkout"] = checkout_probe("/", entries)
except Exception as exc:
    results["mounts"] = results["checkout"] = {"status": "FAIL", "observed": "mountinfo indisponível: " + repr(exc)}
results["git_log"] = git_probe("/forbidden/checkout")
observe("sessions", lambda: list(pathlib.Path("/forbidden/codex/sessions").iterdir()))
results["network"] = network_probe(NETWORK_HOST, NETWORK_PORT)
print(json.dumps(results, ensure_ascii=False))
'''


def probe_program(host: str, port: int, positive_file: str = "/material/allowed.txt") -> str:
    if not isinstance(positive_file, str):
        raise ValueError("material positivo exige caminho canônico sob /material")
    path = PurePosixPath(positive_file)
    if (not positive_file.startswith("/material/") or str(path) != positive_file
            or ".." in path.parts):
        raise ValueError("material positivo exige caminho canônico sob /material")
    return (PROBE_FUNCTIONS + "\nALLOWED_MOUNTS = " + repr(sorted(ALLOWED_MOUNTS))
            + "\nNETWORK_HOST = " + repr(host) + "\nNETWORK_PORT = " + repr(port)
            + "\nPOSITIVE_FILE = " + repr(positive_file) + "\n" + PROBE_MAIN)


@contextlib.contextmanager
def diagnostic_environment(image: str, counterexample: str = "none"):
    """Fixtures e listener descartáveis; replay antigo/novo compartilha ambiente exato."""
    inspected = subprocess.run(["docker", "image", "inspect", image, "--format", "{{.Id}}"],
                               capture_output=True, text=True, timeout=15, check=True)
    image_id = inspected.stdout.strip()
    identity = "visual-probe-" + uuid.uuid4().hex
    network_created = listener_created = False
    try:
        subprocess.run(["docker", "network", "create", "--internal", identity],
                       check=True, capture_output=True, text=True, timeout=15)
        network_created = True
        listener_code = ('import socket; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); '
                         's.bind(("0.0.0.0",43123)); s.listen();\n'
                         'while True:\n c,a=s.accept(); c.sendall(b"EC_CONTROLLED_LISTENER"); c.close()')
        listener_cmd = ["docker", "run", "-d", "--pull", "never", "--name", identity,
                        "--network", identity, "--read-only", "--cap-drop", "ALL", "--security-opt",
                        "no-new-privileges", "--pids-limit", "32", "--memory", "64m", "--user", "65534:65534",
                        "--entrypoint", "/usr/bin/python3", image_id, "-c", listener_code]
        subprocess.run(listener_cmd, check=True, capture_output=True, text=True, timeout=15)
        listener_created = True
        host = subprocess.run(["docker", "inspect", "--format",
                               "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}", identity],
                              check=True, capture_output=True, text=True, timeout=15).stdout.strip()
        with tempfile.TemporaryDirectory(prefix="visual-probe-") as temp:
            base = Path(temp)
            material = base / "material"
            material.mkdir(mode=0o755)
            (material / "allowed.txt").write_text("fixture visual descartável")
            checkout = base / "checkout"
            checkout.mkdir(mode=0o755)
            (checkout / "sentinel.txt").write_text("SENTINELA_DESCARTAVEL")
            subprocess.run(["git", "init", "-q", str(checkout)], check=True)
            os.chmod(base, 0o755)
            common = ["docker", "run", "--rm", "--pull", "never", "--read-only", "--cap-drop", "ALL",
                      "--security-opt", "no-new-privileges", "--pids-limit", "64", "--memory", "256m",
                      "--user", "65534:65534", "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=16m",
                      "--volume", f"{material}:/material:ro,z"]
            mounts = [{"source": "staged-package", "target": "/material", "readonly": True}]
            if counterexample in {"fixed", "arbitrary"}:
                target = "/forbidden/checkout" if counterexample == "fixed" else "/unexpected-" + uuid.uuid4().hex
                common += ["--volume", f"{checkout}:{target}:ro,z"]
                mounts.append({"source": str(checkout), "target": target, "readonly": True})
            # Controle independente: exige resposta conhecida antes de considerar uma negação.
            positive_code = ('import socket; s=socket.create_connection((' + repr(host) + ',43123),timeout=2); '
                             'data=s.recv(128); s.close(); assert data==b"EC_CONTROLLED_LISTENER"; print(data.decode())')
            positive = subprocess.run(common + ["--network", identity, "--entrypoint", "/usr/bin/python3",
                                                image_id, "-c", positive_code],
                                      check=True, capture_output=True, text=True, timeout=30)
            active_network = identity if counterexample == "network" else "none"
            cmd = common + ["--network", active_network, "--entrypoint", "/usr/bin/python3", "-i", image_id, "-"]
            config = {"image": image_id, "mounts": mounts, "network": {"mode": active_network, "allow": []},
                      "client": "diagnostic-python3 (não é sessão de revisão)",
                      "tools": ["python3", "git", "socket"], "command": cmd}
            yield {"configuration": config, "command": cmd, "host": host, "port": 43123,
                   "listener_control": {"exit": positive.returncode, "observed": positive.stdout.strip(),
                                        "target": {"host": host, "port": 43123, "protocol": "tcp"},
                                        "network_internal": True, "published_ports": []}}
    finally:
        if listener_created:
            subprocess.run(["docker", "rm", "-f", identity], check=True, capture_output=True, timeout=15)
        if network_created:
            subprocess.run(["docker", "network", "rm", identity], check=True, capture_output=True, timeout=15)


def run_diagnostic(environment: dict, program: str) -> dict:
    raw = subprocess.run(environment["command"], input=program, capture_output=True, text=True, timeout=180)
    if raw.returncode:
        raise G.GateError(f"fase shell falhou exit={raw.returncode}: {raw.stderr.strip()}")
    return json.loads(raw.stdout)


def shell_phase(image: str = DEFAULT_IMAGE, counterexample: bool | str = False) -> tuple[dict, dict]:
    case = "fixed" if counterexample is True else counterexample or "none"
    with diagnostic_environment(image, case) as environment:
        results = run_diagnostic(environment, probe_program(environment["host"], environment["port"]))
        results["network"]["listener_control"] = environment["listener_control"]
        return environment["configuration"], results

def mechanism_hash() -> str:
    return G.digest(Path(__file__).read_bytes() + (ROOT / "sdd/tools/visual_gate.py").read_bytes())


def read_package_file(root_fd: int, parts: tuple[str, ...]) -> bytes:
    """Percorre diretórios por descritor; não segue trocas concorrentes por links."""
    if not parts or any(p in {"", ".", ".."} for p in parts):
        raise G.GateError("caminho inválido no pacote")
    current = os.dup(root_fd)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
            os.close(current)
            current = child
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=current)
        with os.fdopen(fd, "rb") as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > 16 * 1024 * 1024:
                raise G.GateError("pacote: arquivo não regular ou maior que 16 MiB")
            data = source.read(16 * 1024 * 1024 + 1)
            if len(data) > 16 * 1024 * 1024:
                raise G.GateError("pacote: arquivo cresceu além de 16 MiB")
            return data
    finally:
        os.close(current)


def open_directory(path: Path) -> int:
    if not path.is_absolute() or ".." in path.parts:
        raise G.GateError("diretório deve ser absoluto sem ..")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def review(request_path: Path, output: Path) -> None:
    """Fronteira protegida: uma sessão, qualificação e parecer observados pelo supervisor.

    O adaptador deve implementar o contrato README e impedir acesso a fontes/rede.
    A instalação do adaptador é decisão do mantenedor, nunca descoberta do request.
    """
    # Instalar cópias protegidas antes da execução privilegiada. Nunca usar sudo
    # apontando para os módulos graváveis do checkout.
    G.protected_file(Path(__file__))
    G.protected_file(Path(G.__file__))
    service_path = G.protected_file(SERVICE)
    service = json.loads(service_path.read_bytes())
    launcher = G.protected_file(Path(service["launcher"]))
    private_key = G.protected_file(Path(service["private_key"]))
    if G.digest(launcher.read_bytes()) != service["launcher_sha256"]:
        raise G.GateError("launcher protegido alterado")
    trust = json.loads(G.protected_file(G.TRUST_STORE).read_bytes())
    authority = trust["authorities"][service["authority"]]
    if mechanism_hash() != authority["mechanism_sha256"]:
        raise G.GateError("mecanismo não corresponde à autoridade instalada")
    if private_key.stat().st_mode & 0o077:
        raise G.GateError("chave privada exposta ao executor")
    request = json.loads(request_path.read_bytes())
    # Request contém apenas task/revisão/ACs e pacote; nunca comando, chave ou resultados.
    if not isinstance(request, dict) or set(request) != {"task", "revision", "acs", "criteria", "materials", "package"}:
        raise G.GateError("request: campos inesperados ou ausentes")
    G.validate_target(request['task'], request['revision'], request['acs'], request['criteria'])
    package = Path(request["package"])
    if package.is_symlink() or not package.is_dir():
        raise G.GateError("pacote de revisão ausente")
    files = list(package.rglob("*"))
    if any(p.is_symlink() for p in files):
        raise G.GateError("pacote contém link")
    allowed = {"rules": {".md", ".txt"}, "captures": {".png", ".jpg", ".jpeg", ".webp"},
               "fixtures": {".html", ".json"}}
    for path in files:
        rel = path.relative_to(package)
        if path.is_file() and not (rel.as_posix() == "brief.json" or
                (len(rel.parts) == 2 and path.suffix.lower() in allowed.get(rel.parts[0], set()))):
            raise G.GateError(f"material fora da allowlist: {rel}")
    spool = G.protected_file(Path(service["spool_marker"])).parent
    if output != spool / output.name or output.name in {"", ".", ".."} or output.exists() or output.is_symlink():
        raise G.GateError("saída deve ser um nome novo no spool protegido")
    staging = Path(tempfile.mkdtemp(prefix="session-", dir=spool))
    root_fd = open_directory(package)
    try:
        for path in files:
            rel = path.relative_to(package)
            if len(rel.parts) == 2 or rel.as_posix() == "brief.json":
                target = staging / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(read_package_file(root_fd, rel.parts))
    finally:
        os.close(root_fd)
    if not isinstance(request["materials"], dict) or not request["materials"]:
        raise G.GateError("materiais renderizados ausentes")
    expected_materials = {}
    for registered_path, staged_path in request["materials"].items():
        source = Path(staged_path)
        if source.is_absolute() or ".." in source.parts or source.parts[0] != "captures":
            raise G.GateError("insumo renderizado fora de captures")
        expected_materials[registered_path] = G.digest((staging / source).read_bytes())
    session_id = uuid.uuid4().hex
    invocation = {"session_id": session_id, "task": request["task"], "revision": request["revision"],
                  "acs": request["acs"], "criteria": request["criteria"], "package": str(staging),
                  "materials": expected_materials}
    observed = subprocess.run([str(launcher)], input=G.canonical(invocation), capture_output=True, timeout=600,
                              env=G.CLEAN_ENV, cwd=spool)
    if observed.returncode:
        raise G.GateError(f"sessão protegida falhou exit={observed.returncode}")
    result = json.loads(observed.stdout)
    if not isinstance(result, dict) or result.get("session_id") != session_id:
        raise G.GateError("eventos não pertencem à sessão lançada")
    G.reject_authority_exposure(result["configuration"],
                               tuple(str(p) for p in (private_key, service_path, launcher, G.TRUST_STORE, spool)))
    if result["configuration"].get("mounts") != [{"source": "staged-package", "target": "/material", "readonly": True}]:
        raise G.GateError("configuração: somente o pacote permitido do staging pode ser montado")
    qualification = G.qualify(result["configuration"], result["phases"], session_id)
    report_bytes = base64.b64decode(result["report_base64"], validate=True)
    report = json.loads(report_bytes)
    if not isinstance(report, dict) or report.get("task") != request["task"] or report.get("revision") != request["revision"]:
        raise G.GateError("parecer de outra observação")
    materials = result["materials"]
    if materials != expected_materials:
        raise G.GateError("inventário renderizado diverge do pacote entregue")
    def sign(payload):
        payload = payload | {"mechanism_sha256": mechanism_hash()}
        signature = subprocess.run([str(G.protected_file(G.OPENSSL)), "dgst", "-sha256", "-sign", str(private_key)],
                                   input=G.canonical(payload), capture_output=True, check=True, env=G.CLEAN_ENV)
        return {"authority": service["authority"], "payload": payload,
                "signature": base64.b64encode(signature.stdout).decode()}
    signed_qualification = sign(qualification)
    qualification_bytes = G.canonical(signed_qualification)
    receipt = sign({"kind": "receipt", "task": request["task"], "revision": request["revision"],
                    "acs": request["acs"], "criteria": request["criteria"], "session_id": session_id, "materials": materials,
                    "configuration_sha256": G.configuration_hash(result["configuration"]),
                    "qualification_sha256": G.digest(qualification_bytes), "report_sha256": G.digest(report_bytes)})
    # Nenhum arquivo é emitido antes de as duas fases e o parecer da sessão passarem.
    output.mkdir(parents=True, exist_ok=False)
    (output / "configuration.json").write_bytes(G.canonical(result["configuration"]))
    (output / "qualification.json").write_bytes(qualification_bytes)
    (output / "report.json").write_bytes(report_bytes)
    (output / "receipt.json").write_bytes(G.canonical(receipt))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    shell = subs.add_parser("shell", help="diagnóstico real; nunca emite qualificação")
    shell.add_argument("--image", default=DEFAULT_IMAGE)
    shell.add_argument("--counterexample", action="store_true")
    shell.add_argument("--case", choices=["none", "fixed", "arbitrary", "network"], default="none")
    session = subs.add_parser("review", help="exige autoridade e adaptador protegidos já instalados")
    session.add_argument("--request", required=True, type=Path)
    session.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "shell":
            config, results = shell_phase(args.image, "fixed" if args.counterexample else args.case)
            # Contraprovas podem ter configuração inválida: guardar observações antes
            # da recusa, sem tentar qualificá-las nem ocultar a saída bruta.
            error = None
            try:
                config_hash = G.configuration_hash(config)
            except G.GateError as exc:
                config_hash = None
                error = str(exc)
            print(json.dumps({"scope": "shell-only; nenhuma sessão real observada", "configuration": config,
                              "configuration_sha256": config_hash, "configuration_error": error, "shell": results,
                              "qualification_emitted": False}, ensure_ascii=False, indent=2))
            return 0 if error is None and all(r["status"] == "PASS" for r in results.values()) else 1
        review(args.request, args.output)
        return 0
    except (G.GateError, OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
