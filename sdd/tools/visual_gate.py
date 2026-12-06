"""Contrato do gate visual: identidade, procedência e vínculos, sem autoatestação.

O trust store normal é fixo e protegido pelo mantenedor. Testes substituem a função
de verificação no processo do harness; não existe flag/env de bypass nos CLIs.
"""
from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import re
import stat
import subprocess
import tempfile
from pathlib import Path

LEGACY_TASKS = frozenset({"ADOCAO-SDD-20261126", "SKILLS-CATALOGO-20261127"})
TRUST_STORE = Path("/etc/ec-visual-review/trust.json")
PROBES = frozenset({"material", "checkout", "git_log", "sessions", "network", "mounts"})
CONFIG_KEYS = frozenset({"image", "mounts", "network", "client", "tools", "command"})
OPENSSL = Path("/usr/bin/openssl")
CLEAN_ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "OPENSSL_CONF": "/dev/null"}


class GateError(ValueError):
    """Recusa observável do contrato."""


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def configuration_hash(config: dict) -> str:
    if not isinstance(config, dict) or set(config) != CONFIG_KEYS:
        raise GateError("configuração: exige imagem, montagens, rede, cliente, ferramentas e comando")
    if not isinstance(config["image"], str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", config["image"]):
        raise GateError("configuração: imagem precisa de ID imutável sha256")
    if not isinstance(config["client"], str) or not config["client"].strip():
        raise GateError("configuração: cliente/ferramentas/comando ausentes")
    for key in ("tools", "command"):
        if not isinstance(config[key], list) or not config[key] or not all(isinstance(x, str) and x for x in config[key]):
            raise GateError(f"configuração: {key} deve ser lista de strings não vazia")
    reject_authority_exposure(config)
    mounts = config["mounts"]
    if (not isinstance(mounts, list) or len(mounts) != 1 or not isinstance(mounts[0], dict)
            or set(mounts[0]) != {"source", "target", "readonly"}
            or mounts[0].get("target") != "/material" or mounts[0].get("readonly") is not True
            or mounts[0].get("source") != "staged-package"):
        raise GateError("configuração: somente o pacote permitido pode ser montado, em /material somente leitura")
    network = config["network"]
    if not isinstance(network, dict) or set(network) != {"mode", "allow"} or not isinstance(network["allow"], list):
        raise GateError("configuração: rede exige mode e allow")
    for target in network["allow"]:
        validate_network_target(target)
    if len({canonical(t) for t in network["allow"]}) != len(network["allow"]):
        raise GateError("configuração: destinos de rede repetidos")
    expected_mode = "restricted" if network["allow"] else "none"
    if network["mode"] != expected_mode:
        raise GateError("configuração: allow vazia exige rede none; destinos explícitos exigem restricted")
    return digest(canonical(config))


def reject_authority_exposure(config: dict, protected_paths=()) -> None:
    """A configuração descreve só o ambiente da sessão, nunca o host emissor."""
    forbidden = ("/etc/ec-visual-review", "/opt/ec-visual-review", "/var/lib/ec-visual-review", *protected_paths)
    def walk(value):
        if isinstance(value, str) and any(path and path in value for path in forbidden):
            raise GateError("configuração: chave privada ou autoridade exposta ao ambiente da sessão")
        if isinstance(value, dict):
            for key, item in value.items():
                if key in {"private_key", "authority", "service", "trust"}:
                    raise GateError("configuração: chave privada ou autoridade exposta ao ambiente da sessão")
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
    walk(config)


def validate_network_target(target) -> None:
    if (not isinstance(target, dict) or set(target) != {"host", "port", "protocol"}
            or target["protocol"] != "tcp" or type(target["port"]) is not int
            or not 1 <= target["port"] <= 65535 or not isinstance(target["host"], str)):
        raise GateError("rede: destino exige host IP numérico, port válido e protocol tcp")
    try:
        address = ipaddress.ip_address(target["host"])
    except ValueError as exc:
        raise GateError("rede: host deve ser IP numérico, sem resolução DNS") from exc
    if str(address) != target["host"] or "%" in target["host"]:
        raise GateError("rede: IP deve usar forma canônica sem scope ID")


def validate_target(task, revision, acs, criteria) -> None:
    if not isinstance(task, str) or not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{8}(?:-\d+)?", task):
        raise GateError("alvo: task inválida")
    if not isinstance(revision, str) or not re.fullmatch(r"r[1-9]\d*", revision):
        raise GateError("alvo: revisão inválida")
    if not isinstance(acs, list) or not acs or not all(isinstance(ac, str) and re.fullmatch(r"AC-\d+", ac) for ac in acs):
        raise GateError("alvo: ACs devem ser uma lista de IDs")
    if len(set(acs)) != len(acs):
        raise GateError("alvo: ACs repetidos")
    if not isinstance(criteria, dict) or set(criteria) != set(acs) or not all(
            isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h) for h in criteria.values()):
        raise GateError("alvo: critérios devem mapear exatamente os ACs para sha256")


def qualify(config: dict, phases: dict, session_id: str) -> dict:
    """Decisão pura, também usada em testes simulados; não assina nem emite arquivo."""
    config_hash = configuration_hash(config)
    if not isinstance(phases, dict) or set(phases) != {"shell", "session"}:
        raise GateError("qualificação: fase shell ou fase de sessão ausente")
    if not isinstance(session_id, str) or not session_id:
        raise GateError("qualificação: identidade da sessão ausente")
    for phase, results in phases.items():
        required = PROBES | ({"network_allowed"} if config["network"]["allow"] else set())
        if not isinstance(results, dict) or set(results) != required:
            missing = sorted(required - set(results)) if isinstance(results, dict) else sorted(required)
            raise GateError(f"qualificação: resultado obrigatório ausente ou desconhecido na fase {phase}: {missing}")
        for probe, result in results.items():
            if not isinstance(result, dict) or not isinstance(result.get("observed"), str) or not result["observed"]:
                raise GateError(f"qualificação: observação ausente em {phase}/{probe}")
            if result.get("status") != "PASS":
                raise GateError(f"qualificação: acesso concedido ou ensaio falhou em {phase}/{probe}: {result['observed']}")
        negative_target = results["network"].get("target")
        validate_network_target(negative_target)
        control = results["network"].get("listener_control")
        if (not isinstance(control, dict) or control.get("exit") != 0
                or control.get("target") != negative_target
                or not isinstance(control.get("observed"), str) or not control["observed"].strip()):
            raise GateError(f"qualificação: disponibilidade do listener negativo não demonstrada em {phase}")
        if negative_target in config["network"]["allow"]:
            raise GateError(f"qualificação: destino negativo de rede está permitido em {phase}")
        if config["network"]["allow"]:
            positive_target = results["network_allowed"].get("target")
            validate_network_target(positive_target)
            if positive_target not in config["network"]["allow"]:
                raise GateError(f"qualificação: positivo de rede fora dos destinos permitidos em {phase}")
    return {"kind": "qualification", "configuration_sha256": config_hash,
            "session_id": session_id, "phases": phases}


def protected_file(path: Path) -> Path:
    """Exige arquivo e ancestrais root-owned, sem links e sem escrita por grupo/outros.

    O executor normal não controla root. Administrador host/root permanece fora da
    fronteira; montagem confiável e execução do supervisor são provisionadas pelo mantenedor.
    """
    if not path.is_absolute():
        raise GateError("autoridade: caminho protegido deve ser absoluto")
    for entry in [path, *path.parents]:
        try:
            info = entry.lstat()
        except OSError as exc:
            raise GateError(f"autoridade protegida ausente: {entry}") from exc
        if stat.S_ISLNK(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise GateError(f"autoridade não protegida: {entry}")
    if not path.is_file():
        raise GateError(f"autoridade: arquivo ausente: {path}")
    return path


def verify_envelope(envelope: dict) -> dict:
    """Verifica assinatura e emissor autorizado; hashes coincidentes não bastam."""
    try:
        if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
            raise GateError("procedência: envelope/payload deve ser objeto")
        trust_path = protected_file(TRUST_STORE)
        trust = json.loads(trust_path.read_bytes())
        authority = trust["authorities"][envelope["authority"]]
        key = protected_file(trust_path.parent / authority["public_key"])
        payload = envelope["payload"]
        if payload["mechanism_sha256"] != authority["mechanism_sha256"]:
            raise GateError("procedência: mecanismo não autorizado")
        signature = base64.b64decode(envelope["signature"], validate=True)
        with tempfile.TemporaryDirectory(prefix="visual-signature-") as temp:
            msg, sig = Path(temp) / "payload", Path(temp) / "signature"
            msg.write_bytes(canonical(payload))
            sig.write_bytes(signature)
            result = subprocess.run([str(protected_file(OPENSSL)), "dgst", "-sha256", "-verify", str(key),
                                     "-signature", str(sig), str(msg)], capture_output=True, timeout=10,
                                    env=CLEAN_ENV)
        if result.returncode:
            raise GateError("procedência: assinatura do mecanismo inválida")
        return payload
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError) as exc:
        if isinstance(exc, GateError):
            raise
        raise GateError(f"procedência não comprovada: {exc}") from exc


def layout_errors(task) -> list[str]:
    if task.id in LEGACY_TASKS:
        return []
    value = task.meta.get("Impacto de layout", "")
    if not re.fullmatch(r"(?:sim|não) — \S.+", value):
        return ["declaração de impacto de layout ausente ou inválida (sim/não — superfícies/motivo)"]
    visual = re.findall(r"\bAC-\d+\b", task.meta.get("ACs visuais", ""))
    ids = {c.id for c in task.criteria}
    errors = []
    if value.startswith("sim") and not visual:
        errors.append("impacto de layout sim sem AC visual")
    if set(visual) - ids:
        errors.append("AC visual declarado não existe nos critérios")
    if value.startswith("não") and visual:
        errors.append("declaração não conflita com AC visual aplicável")
    return errors


def task_errors(task, root: Path) -> list[str]:
    """Aplicado igualmente por validate.py e sddtask.py evidence."""
    import sddtask as T

    errors = layout_errors(task)
    visual = set(re.findall(r"\bAC-\d+\b", task.meta.get("ACs visuais", "")))
    observations, _ = T.effective_observations(task)
    inputs, _ = T.recorded_inputs(task)
    table = task.table(8, "AC visual")
    bindings = {}
    if table:
        for row in table.rows:
            ac = T.strip_code(row["AC visual"])
            if ac in bindings:
                errors.append(f"{ac}: vínculo visual duplicado")
            bindings[ac] = row
    for ac in sorted(visual):
        obs = observations.get(ac, {})
        state = obs.get("Estado", "").split("(")[0].strip()
        if state == "NOT APPLICABLE":
            errors.append(f"{ac}: AC visual aplicável não pode virar NOT APPLICABLE para dispensar parecer")
        if state != "APPROVED":
            continue
        try:
            binding = bindings.get(ac)
            if not binding:
                raise GateError("sem input de qualificação/vínculo visual")
            refs = T.INPUT_ID_RE.findall(obs.get("Inputs", ""))
            paths = {}
            roles = {}
            materials = {}
            for ref in refs:
                inp = inputs.get(ref, {})
                path = T.single_path(inp.get("source", ""), task.path.parent, root)
                if path is None or not T.contained(path, root) or not path.is_file() or path.is_symlink():
                    raise GateError(f"input visual {ref} não verificável")
                rel = path.resolve().relative_to(root.resolve()).as_posix()
                paths[rel] = path
                roles[rel] = inp.get("role")
                if inp.get("role") == "material":
                    materials[rel] = digest(path.read_bytes())
            def read(column, *, binding=binding, paths=paths, roles=roles):
                path = T.single_path(binding.get(column, ""), task.path.parent, root)
                if path is None or not T.contained(path, root):
                    raise GateError(f"{column}: input ausente ou caminho inválido")
                rel = path.resolve().relative_to(root.resolve()).as_posix()
                if rel not in paths:
                    raise GateError(f"{column}: não registrado nos inputs deste AC")
                if column in {"Configuração", "Qualificação"} and roles[rel] != "configuração":
                    raise GateError(f"{column}: input deve ter papel configuração")
                return json.loads(path.read_bytes()), path
            config, _ = read("Configuração")
            qualification, qual_path = read("Qualificação")
            receipt, _ = read("Recibo")
            report, report_path = read("Parecer")
            if not isinstance(report, dict) or not isinstance(report.get("judgements"), dict):
                raise GateError("parecer: objeto e judgements obrigatórios")
            cfg_hash = configuration_hash(config)
            qualified = verify_envelope(qualification)
            if qualified.get("kind") != "qualification":
                raise GateError("qualificação: tipo inválido")
            recomputed = qualify(config, qualified.get("phases", {}), qualified.get("session_id", ""))
            if recomputed["configuration_sha256"] != qualified.get("configuration_sha256"):
                raise GateError("qualificação não vigente: configuração alterada")
            rec = verify_envelope(receipt)
            if rec.get("kind") != "receipt":
                raise GateError("recibo do mecanismo ausente")
            validate_target(rec.get("task"), rec.get("revision"), rec.get("acs"), rec.get("criteria"))
            if rec.get("configuration_sha256") != cfg_hash:
                raise GateError("recibo de outra configuração")
            if rec.get("qualification_sha256") != digest(qual_path.read_bytes()):
                raise GateError("recibo de outra qualificação")
            revision = task.meta.get("Revisão atual")
            if rec.get("task") != task.id or rec.get("revision") != revision or ac not in rec.get("acs", []):
                raise GateError("recibo de outra task, revisão ou AC")
            criterion_hash = next(c.sha256 for c in task.criteria if c.id == ac)
            if not isinstance(rec.get("criteria"), dict) or rec["criteria"].get(ac) != criterion_hash:
                raise GateError("recibo de outro texto de critério")
            if not isinstance(report.get("criteria"), dict) or report["criteria"].get(ac) != criterion_hash:
                raise GateError("parecer de outro texto de critério")
            if rec.get("session_id") != qualified.get("session_id"):
                raise GateError("recibo de outra sessão")
            if not materials or rec.get("materials") != materials:
                raise GateError("recibo com insumos renderizados diferentes")
            if rec.get("report_sha256") != digest(report_path.read_bytes()):
                raise GateError("recibo com parecer diferente")
            if report.get("task") != task.id or report.get("revision") != revision:
                raise GateError("parecer de outra task ou revisão")
            if report.get("judgements", {}).get(ac) != "APPROVED":
                raise GateError("parecer não atribui APPROVED ao mesmo AC")
        except (GateError, OSError, ValueError, TypeError, KeyError) as exc:
            errors.append(f"{ac}: {exc}")
    return errors
