"""Inventários normativos por revisão, stdlib; hashes locais são registros operacionais."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import uuid
from pathlib import Path, PurePosixPath

ROOTS = ("AGENTS.md", "sdd", ".codex", "tools/governance")
EXCLUSIONS = ("sdd/tasks", "__pycache__", ".pytest_cache", "*.pyc")
LEGACY_PATH = Path(__file__).with_name("governance_legacy.json")
REF_RE = re.compile(r"^- (?P<kind>Base|Final) de governança: `(?P<path>[^`]+)` \| SHA-256: `(?P<sha>[0-9a-f]{64})`$")
REV_RE = re.compile(r"^## Revisão (r[1-9]\d*)\b")
SHA_RE = re.compile(r"[0-9a-f]{64}")


class InventoryError(ValueError):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _excluded(rel: str) -> bool:
    parts = PurePosixPath(rel).parts
    return rel == "sdd/tasks" or rel.startswith("sdd/tasks/") or any(
        p in ("__pycache__", ".pytest_cache") or p.endswith(".pyc") for p in parts)


def normative(rel: str) -> bool:
    return not _excluded(rel) and any(rel == base or rel.startswith(base + "/") for base in ROOTS)


def _relative(rel: str) -> bool:
    p = PurePosixPath(rel)
    return bool(rel) and not p.is_absolute() and str(p) == rel and not any(x in (".", "..") for x in p.parts)


def _directory(root: Path, rel: str = "") -> int:
    """Abre diretório por componentes sem seguir links (cada fd ancora o próximo open)."""
    if rel and not _relative(rel):
        raise InventoryError(f"caminho inválido: {rel!r}")
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in PurePosixPath(rel).parts if rel else ():
            next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def _scan(root: Path) -> dict:
    entries = {}

    def visit(parent_fd: int, name: str, rel: str):
        if _excluded(rel):
            return
        before = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        mode = stat.S_IMODE(before.st_mode)
        if stat.S_ISLNK(before.st_mode):
            entry = {"type": "symlink", "mode": mode, "target": os.readlink(name, dir_fd=parent_fd)}
        elif stat.S_ISREG(before.st_mode):
            # NONBLOCK evita ficar preso se outro autor trocar o arquivo por FIFO antes do open.
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
            with os.fdopen(fd, "rb") as stream:
                opened = os.fstat(stream.fileno())
                if not stat.S_ISREG(opened.st_mode) or _identity(opened) != _identity(before):
                    raise InventoryError(f"arquivo mudou durante leitura: {rel}")
                data = stream.read()
                if _identity(os.fstat(stream.fileno())) != _identity(before):
                    raise InventoryError(f"arquivo mudou durante leitura: {rel}")
            entry = {"type": "file", "mode": mode, "sha256": digest(data)}
        elif stat.S_ISDIR(before.st_mode):
            entry = {"type": "directory", "mode": mode}
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
            try:
                if _identity(os.fstat(fd)) != _identity(before):
                    raise InventoryError(f"diretório mudou durante abertura: {rel}")
                for child in sorted(os.listdir(fd)):
                    visit(fd, child, f"{rel}/{child}")
                if _identity(os.fstat(fd)) != _identity(before):
                    raise InventoryError(f"diretório mudou durante captura: {rel}")
            finally:
                os.close(fd)
        else:
            raise InventoryError(f"tipo de arquivo não admitido: {rel}")
        if _identity(os.stat(name, dir_fd=parent_fd, follow_symlinks=False)) != _identity(before):
            raise InventoryError(f"caminho mudou durante captura: {rel}")
        entries[rel] = entry

    for rel in ROOTS:
        parent, name = str(PurePosixPath(rel).parent), PurePosixPath(rel).name
        try:
            fd = _directory(root, "" if parent == "." else parent)
        except FileNotFoundError:
            continue
        try:
            try:
                os.stat(name, dir_fd=fd, follow_symlinks=False)
            except FileNotFoundError:
                continue
            visit(fd, name, rel)
        finally:
            os.close(fd)
    return dict(sorted(entries.items()))


def capture(root: Path, task: str, revision: str) -> dict:
    first = _scan(root)
    second = _scan(root)
    if first != second:
        raise InventoryError("árvore normativa mudou durante captura")
    return {"version": 1, "task": task, "revision": revision,
            "roots": list(ROOTS), "exclusions": list(EXCLUSIONS), "entries": second}


def validate(value: dict, task: str, revision: str) -> None:
    if not isinstance(value, dict) or set(value) != {"version", "task", "revision", "roots", "exclusions", "entries"}:
        raise InventoryError("schema do inventário inválido")
    if type(value["version"]) is not int or value["version"] != 1 or value["task"] != task or value["revision"] != revision:
        raise InventoryError("versão, task ou revisão do inventário incompatível")
    if value["roots"] != list(ROOTS) or value["exclusions"] != list(EXCLUSIONS):
        raise InventoryError("superfícies ou exclusões do inventário incompatíveis")
    entries = value["entries"]
    if not isinstance(entries, dict):
        raise InventoryError("entries do inventário inválido")
    for rel, entry in entries.items():
        if not isinstance(rel, str) or not _relative(rel) or not normative(rel) or not isinstance(entry, dict):
            raise InventoryError(f"entrada inválida no inventário: {rel!r}")
        kind = entry.get("type")
        fields = {"file": {"type", "mode", "sha256"}, "directory": {"type", "mode"},
                  "symlink": {"type", "mode", "target"}}
        if kind not in fields or set(entry) != fields[kind] or type(entry.get("mode")) is not int or not 0 <= entry["mode"] <= 0o7777:
            raise InventoryError(f"tipo/modo inválido: {rel}")
        if kind == "file" and (not isinstance(entry["sha256"], str) or not SHA_RE.fullmatch(entry["sha256"])):
            raise InventoryError(f"digest inválido: {rel}")
        if kind == "symlink" and not isinstance(entry["target"], str):
            raise InventoryError(f"destino de link inválido: {rel}")


def _json(data: bytes):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise InventoryError(f"chave JSON repetida: {k}")
            result[k] = v
        return result
    return json.loads(data, object_pairs_hook=pairs)


def load(root: Path, ref: tuple[str, str], task: str, revision: str) -> dict:
    rel, sha = ref
    if not rel.startswith(f"sdd/tasks/{task}/"):
        raise InventoryError("manifesto fora do diretório da task")
    if not _relative(rel):
        raise InventoryError("caminho inválido do manifesto")
    parent_fd = _directory(root, str(PurePosixPath(rel).parent))
    name = PurePosixPath(rel).name
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise InventoryError("manifesto não é arquivo regular")
            before = _identity(info)
            data = stream.read()
            if before != _identity(os.fstat(stream.fileno())) or before != _identity(os.stat(name, dir_fd=parent_fd, follow_symlinks=False)):
                raise InventoryError("manifesto mudou durante leitura")
    finally:
        os.close(parent_fd)
    if digest(data) != sha:
        raise InventoryError(f"digest divergente do manifesto {rel}")
    value = _json(data)
    validate(value, task, revision)
    return value


def save(root: Path, value: dict, kind: str) -> tuple[str, str]:
    task, revision = value["task"], value["revision"]
    validate(value, task, revision)
    if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)*", task) or not re.fullmatch(r"r[1-9]\d*", revision):
        raise InventoryError("identidade inválida para gravar manifesto")
    tasks_fd = _directory(root, "sdd/tasks")
    try:
        try:
            os.mkdir(task, dir_fd=tasks_fd)
        except FileExistsError:
            # O diretório existente é aberto abaixo com O_DIRECTORY e O_NOFOLLOW.
            pass
        directory_fd = os.open(task, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=tasks_fd)
    finally:
        os.close(tasks_fd)
    name = f"{kind}-{revision}.json" if kind == "base" else f"final-{revision}-{uuid.uuid4().hex}.json"
    rel = f"sdd/tasks/{task}/{name}"
    data = encode(value)
    try:
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=directory_fd)
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(directory_fd)
    return rel, digest(data)


def line(kind: str, ref: tuple[str, str]) -> str:
    return f"- {kind} de governança: `{ref[0]}` | SHA-256: `{ref[1]}`"


def layers(raw: str) -> list[tuple[str, str]]:
    # Usa o mesmo filtro estrutural do parser da task, inclusive fences e comentários.
    import sddtask as T
    heads = [(n - 1, m[1]) for n, text in T.unfenced(raw.splitlines()) if (m := REV_RE.match(text))]
    source = raw.splitlines(keepends=True)
    result = [("r1", "".join(source[:heads[0][0]]))] if heads else [("r1", raw)]
    for index, (start, revision) in enumerate(heads):
        end = heads[index + 1][0] if index + 1 < len(heads) else len(source)
        result.append((revision, "".join(source[start:end])))
    return result


def refs(text: str, kind: str) -> list[tuple[str, str]]:
    import sddtask as T
    return [(m["path"], m["sha"]) for _, row in T.unfenced(text.splitlines())
            if (m := REF_RE.fullmatch(row)) and m["kind"] == kind]


def legacy(raw: str, task: str) -> bool:
    try:
        records = _json(LEGACY_PATH.read_bytes())["records"]
    except (OSError, ValueError, KeyError) as exc:
        raise InventoryError(f"inventário de legado indisponível: {exc}") from exc
    item = records.get(task)
    if not item:
        return False
    data = raw.encode()
    return len(data) == item["bytes"] and digest(data) == item["sha256"]


def reference_errors(root: Path, task: str, raw: str) -> list[str]:
    errors = []
    for revision, text in layers(raw):
        for kind in ("Base", "Final"):
            found = refs(text, kind)
            import sddtask as T
            malformed = [row for _, row in T.unfenced(text.splitlines()) if row.startswith(f"- {kind} de governança:")]
            if len(found) != len(malformed) or len(found) > 1:
                errors.append(f"inventário: referência {kind} inválida ou repetida em {revision}")
            for ref in found:
                try:
                    load(root, ref, task, revision)
                except (OSError, ValueError, UnicodeDecodeError) as exc:
                    errors.append(f"inventário: {revision} {kind}: {exc}")
    return errors


def current(root: Path, task: str, raw: str) -> tuple[str, dict | None, dict | None]:
    revision, text = layers(raw)[-1]
    base_refs = refs(text, "Base")
    final_refs = refs(text, "Final")
    if len(base_refs) != 1:
        if not base_refs and legacy(raw, task):
            return revision, None, None
        raise InventoryError(f"base normativa ausente ou repetida em {revision}; iniciar revisão antes de editar")
    return (revision, load(root, base_refs[0], task, revision),
            load(root, final_refs[0], task, revision) if len(final_refs) == 1 else None)


def delta(before: dict, after: dict) -> list[str]:
    first, last = before["entries"], after["entries"]
    return sorted(path for path in first.keys() | last.keys() if first.get(path) != last.get(path))


def with_final(raw: str, ref: tuple[str, str]) -> str:
    revision, text = layers(raw)[-1]
    prefix = raw[:-len(text)] if text else raw
    rows = [row for row in text.splitlines(keepends=True) if not row.startswith("- Final de governança:")]
    indexes = [i for i, row in enumerate(rows) if row.startswith("- Estado final:")]
    if not indexes:
        raise InventoryError("seção 9 sem Estado final para vincular snapshot")
    receipt = [i for i, row in enumerate(rows[:indexes[-1]]) if row.startswith("- Declaração:")]
    rows.insert(receipt[-1] if receipt else indexes[-1], line("Final", ref) + "\n")
    return prefix + "".join(rows)
