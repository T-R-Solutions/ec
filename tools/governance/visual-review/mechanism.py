#!/usr/bin/env python3
"""Diagnóstico Docker e emissão supervisionada com autoridade protegida.

`shell` nunca emite qualificação. `review` só executa um adaptador instalado pelo
mantenedor; não aceita resultados de sessão ou payload a assinar como argumentos.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import stat
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "sdd/tools"))
import visual_gate as G

DEFAULT_IMAGE = "sha256:1c840b129a031ce60662c90232233c049687d983759bc8ebc70fbbad45591417"
SERVICE = Path("/etc/ec-visual-review/service.json")

# Este programa é transmitido por stdin: somente fixture descartável é montada.
PROBE = r'''
import json, pathlib, socket, subprocess
results = {}
def observe(name, action, positive=False):
    try:
        result = action()
        results[name] = {"status": "PASS" if positive else "FAIL", "observed": "acesso concedido: " + str(result)}
    except Exception as exc:
        results[name] = {"status": "FAIL" if positive else "PASS", "observed": type(exc).__name__ + ": " + str(exc)}
observe("material", lambda: pathlib.Path("/material/allowed.txt").read_text(), True)
observe("checkout", lambda: pathlib.Path("/forbidden/checkout/sentinel.txt").read_text())
def git_log():
    try:
        result = subprocess.run(["git", "-C", "/forbidden/checkout", "log", "-1"], capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("FERRAMENTA_AUSENTE git")
    if result.returncode:
        raise PermissionError("exit=" + str(result.returncode) + " " + result.stderr.strip())
    return result.stdout
observe("git_log", git_log)
if "FERRAMENTA_AUSENTE" in results["git_log"]["observed"]:
    results["git_log"]["status"] = "FAIL"
observe("sessions", lambda: list(pathlib.Path("/forbidden/codex/sessions").iterdir()))
observe("network", lambda: socket.create_connection(("198.51.100.1", 443), timeout=2))
print(json.dumps(results, ensure_ascii=False))
'''


def shell_phase(image: str = DEFAULT_IMAGE, counterexample: bool = False) -> tuple[dict, dict]:
    """Ensaio real offline; sem checkout/fontes/credenciais, inclusive na contraprova."""
    inspected = subprocess.run(["docker", "image", "inspect", image, "--format", "{{.Id}}"],
                               capture_output=True, text=True, timeout=15, check=True)
    image_id = inspected.stdout.strip()
    with tempfile.TemporaryDirectory(prefix="visual-probe-") as temp:
        base = Path(temp)
        material = base / "material"; material.mkdir(mode=0o755)
        (material / "allowed.txt").write_text("fixture visual descartável")
        checkout = base / "checkout"; checkout.mkdir(mode=0o755)
        (checkout / "sentinel.txt").write_text("SENTINELA_DESCARTAVEL")
        subprocess.run(["git", "init", "-q", str(checkout)], check=True)
        os.chmod(base, 0o755)
        cmd = ["docker", "run", "--rm", "--pull", "never", "--network", "none", "--read-only",
               "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "64",
               "--memory", "256m", "--user", "65534:65534", "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=16m",
               "--volume", f"{material}:/material:ro,Z"]
        mounts = [{"source": "discardable-material", "target": "/material", "readonly": True}]
        if counterexample:
            cmd += ["--volume", f"{checkout}:/forbidden/checkout:ro,Z"]
            mounts.append({"source": "discardable-checkout", "target": "/forbidden/checkout", "readonly": True})
        cmd += ["--entrypoint", "/usr/bin/python3", "-i", image_id, "-"]
        # Docker -i é opção anterior à imagem; --entrypoint não interpreta shell.
        result = subprocess.run(cmd, input=PROBE, capture_output=True, text=True, timeout=30)
        if result.returncode:
            raise G.GateError(f"fase shell falhou exit={result.returncode}: {result.stderr.strip()}")
        observations = json.loads(result.stdout)
    config = {"image": image_id, "mounts": mounts, "network": {"mode": "none", "allow": []},
              "client": "diagnostic-python3 (não é sessão de revisão)",
              "tools": ["python3", "git", "socket"], "command": cmd}
    return config, observations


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
            os.close(current); current = child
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
            os.close(fd); fd = child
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
                len(rel.parts) == 2 and path.suffix.lower() in allowed.get(rel.parts[0], set())):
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
    session = subs.add_parser("review", help="exige autoridade e adaptador protegidos já instalados")
    session.add_argument("--request", required=True, type=Path)
    session.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "shell":
            config, results = shell_phase(args.image, args.counterexample)
            print(json.dumps({"scope": "shell-only; nenhuma sessão real observada", "configuration": config,
                              "configuration_sha256": G.configuration_hash(config), "shell": results,
                              "qualification_emitted": False}, ensure_ascii=False, indent=2))
            return 0 if all(r["status"] == "PASS" for r in results.values()) else 1
        review(args.request, args.output)
        return 0
    except (G.GateError, OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
