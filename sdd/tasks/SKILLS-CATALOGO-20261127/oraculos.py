#!/usr/bin/env python3
"""Oráculos locais da task; stdlib, sem importar o parser de produção.

Comandos: catalogo, referencias, protegidas, escopo, contraprova.
Escopo observa a união do manifesto inicial com git ls-files e não grava outro
manifesto: sua saída é o resumo verificável, evitando um hash autocircular.
Não demonstra isolamento nem exclui corridas com escritores externos.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True
TASK = "SKILLS-CATALOGO-20261127"
ARTIFACTS = PurePosixPath("sdd/tasks") / TASK
ROOT = Path(__file__).resolve().parents[3]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def section(text, heading, following):
    start = text.index(heading + "\n")
    end = text.index(following + "\n", start)
    return text[start:end]


def catalog_contracts(text):
    """Leitura independente de células e contratos, sem sddtask/check-ox."""
    skills = section(text, "## Skills", "## Agentes")
    contracts = {}
    columns = None
    for line in skills.splitlines():
        if not line.startswith("|"):
            continue
        cells = [value.strip() for value in line.strip("|").split("|")]
        if cells[0] == "Skill":
            columns = cells
            continue
        if columns is None or all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        if len(cells) != len(columns):
            raise ValueError("Número de colunas divergente")
        row = dict(zip(columns, cells))
        names = row["Skill"].split("<br>")
        names = [re.fullmatch(r"`([^`]+)`", item.strip()).group(1) for item in names]
        if len(set(names)) != len(names) or set(names) & contracts.keys():
            raise ValueError("Skill duplicada no catálogo")
        base, *exception_text = row["Etapa"].split("; exceções:")
        stages = dict.fromkeys(names, base.strip())
        if exception_text:
            if len(exception_text) != 1:
                raise ValueError("Exceções de etapas ambíguas")
            seen = set()
            for item in exception_text[0].split(";"):
                match = re.fullmatch(r"\s*`([^`]+)`: (.+?)\s*", item)
                if not match or match[1] not in names or match[1] in seen:
                    raise ValueError("Exceção sem skill única da linha")
                seen.add(match[1])
                stages[match[1]] = match[2]
        triggers = {}
        if "Área" not in row:
            if len(names) != 1:
                raise ValueError("Formato antigo exige uma skill por linha")
            triggers[names[0]] = row["Usar quando"]
        else:
            for item in row["Usar quando"].split("<br>"):
                match = re.fullmatch(r"\s*`([^`]+)`: (.+?)\s*", item)
                if not match or match[1] not in names or match[1] in triggers:
                    raise ValueError("Gatilho sem skill única da linha")
                triggers[match[1]] = match[2]
        if set(triggers) != set(names) or not all(triggers.values()):
            raise ValueError("Skill sem gatilho de uso")
        contracts.update({name: {"etapas": stages[name], "gatilho": triggers[name]} for name in names})
    return contracts, len(skills.splitlines())


def check_catalog(root):
    expected = json.loads((root / ARTIFACTS / "catalogo-antes.json").read_text())
    observed, lines = catalog_contracts((root / "sdd/workflow.md").read_text())
    changed = sorted(name for name in expected.keys() | observed.keys() if expected.get(name) != observed.get(name))
    result = {"skills": len(observed), "linhas": lines, "contratos_alterados": changed}
    if len(expected) != 67 or len(observed) != 67 or changed or lines > 45:
        raise ValueError(json.dumps(result, ensure_ascii=False))
    return result


def git_paths(root):
    proc = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "ls-files",
                           "--cached", "--others", "--exclude-standard", "-z"],
                          capture_output=True, check=True)
    return {os.fsdecode(item) for item in proc.stdout.split(b"\0") if item}


def references(root):
    constitution = (root / "sdd/constitution.md").read_text()
    defined = set(re.findall(r"^- ((?:POL|GOV|RQ)-\d+):", constitution, re.M))
    inventory = {}
    for name in sorted(git_paths(root)):
        path = root / name
        if not name.startswith("tools/governance/") or not path.is_file() or path.is_symlink():
            continue
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            for rid in sorted(set(re.findall(r"\b(?:POL|GOV|RQ)-\d+\b", line))):
                inventory.setdefault(rid, []).append(f"{name}:{number}")
    missing = sorted(inventory.keys() - defined)
    if missing:
        raise ValueError(f"IDs ausentes: {missing}")
    workflow = (root / "sdd/workflow.md").read_text()
    agents = (root / "AGENTS.md").read_text()
    routes = section(workflow, "## Rotas", "## Identificação e revisões")
    gov03 = re.search(r"^- GOV-03:.*?(?=^- (?:POL|GOV|RQ)-|\Z)", constitution, re.M | re.S).group()
    gov03 = " ".join(gov03.split())
    visual = agents.split("## Trabalho visual\n", 1)[1].split("\n## ", 1)[0]
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", visual)
    adr = (root / "docs/decisions/ADR-005-inspecao-estudos-externos.md").read_text()
    checks = {
        "R3_rota_sem_GOV03": "Risco novo reclassifica para a rota Completa." in routes and "GOV-03" not in routes,
        "R4_GOV03_entrada_permissoes_comando": all(item in gov03 for item in (
            "[AGENTS.md](../AGENTS.md)", "entrada operacional", "permissões que exigem pedido explícito",
            "comando da verificação completa")),
        "R5_link_unico_RQ01": len(links) == 1 and links[0] == "sdd/constitution.md#requisitos-inegociáveis-do-produto"
            and "RQ-01" in visual and not re.search(r"DESIGN\.md|EC-REGRAS-DE-DESIGN|EC-REGRAS-CRIACAO", visual),
        "R6_numeracao": "IDs POL/GOV/RQ não são reaproveitados para outra regra; lacunas na numeração são permitidas."
            in constitution,
        "R7_ADR": all(item in adr for item in ("## Decisão", "## Alternativa descartada", "## Motivo e consequências",
            "## Gatilho de revisão", "GOV-01", "INSPECTED_PREFIXES", "INSPECTED_ROOT", "EXTERNAL_DOCUMENTS", "POL-07")),
    }
    if not all(checks.values()):
        raise ValueError(f"Inspeção normativa falhou: {checks}")
    return {"ids_ausentes": missing, "referencias": inventory, "inspecao": checks,
            "limites": "IDs inventariados em todos os arquivos versionáveis de tools/governance; "
                       "assertivas textuais não substituem revisão semântica do ADR"}


def protected_hashes(text):
    before, _, after = text.partition(section(text, "## Skills", "## Agentes"))
    # Única alteração autorizada fora do catálogo no workflow.
    before = before.replace("Risco novo reclassifica para a rota Completa (GOV-03).",
                            "Risco novo reclassifica para a rota Completa.")
    regions = {
        "fora_de_skills_prefixo": before,
        "fora_de_skills_sufixo": after,
        "etapa_9": section(text, "### 9. Fechar", "## Evidência e retomada"),
        "evidencia": section(text, "## Evidência e retomada", "## Skills"),
        "revisor_visual": text[text.index("### Papel revisor visual\n"):],
    }
    return {name: digest(content.encode()) for name, content in regions.items()}


def check_protected(root):
    expected = json.loads((root / ARTIFACTS / "secoes-protegidas-antes.json").read_text())["sha256"]
    observed = protected_hashes((root / "sdd/workflow.md").read_text())
    changed = [name for name in expected.keys() | observed.keys() if expected.get(name) != observed.get(name)]
    if changed:
        raise ValueError(f"Seções protegidas alteradas: {sorted(changed)}")
    return {"secoes_preservadas": sorted(observed)}


def safe_name(name):
    path = PurePosixPath(name)
    if not name or path.is_absolute() or ".." in path.parts or path.as_posix() != name:
        raise ValueError(f"Caminho inválido: {name!r}")
    return path


def allowed(name):
    path = safe_name(name)
    if name in {"AGENTS.md", "sdd/workflow.md", "sdd/constitution.md", "sdd/project.md", f"sdd/tasks/{TASK}.md"}:
        return True
    if ARTIFACTS in path.parents:
        return True
    if path.parent.as_posix() in {"tools/governance/scripts", "tools/governance/tests"}:
        return path.suffix == ".py"
    return (path.parent.as_posix() == "docs/decisions" and path.name.startswith("ADR-005-")
            and path.name.endswith(".md"))


def state(root, name):
    path = root / safe_name(name)
    try:
        info = path.lstat()
    except FileNotFoundError:
        return ("ausente", "-", "-")
    mode = f"{stat.S_IMODE(info.st_mode):04o}"
    if stat.S_ISLNK(info.st_mode):
        return ("symlink", mode, digest(os.fsencode(os.readlink(path))))
    if stat.S_ISREG(info.st_mode):
        return ("arquivo", mode, digest(path.read_bytes()))
    return ("diretorio" if stat.S_ISDIR(info.st_mode) else "outro", mode, "-")


def read_manifest(path):
    entries = {}
    for line in path.read_text().splitlines():
        kind, mode, sha, encoded = line.split(" ", 3)
        name = json.loads(encoded)
        safe_name(name)
        if name in entries:
            raise ValueError(f"Caminho duplicado no manifesto: {name}")
        entries[name] = (kind, mode, sha)
    return entries


def scope_diff(root, baseline, current_names):
    names = baseline.keys() | current_names
    changes = []
    for name in sorted(names):
        before = baseline.get(name, ("ausente", "-", "-"))
        after = state(root, name)
        if before != after:
            changes.append({"caminho": name, "antes": before, "depois": after, "permitido": allowed(name)})
    return {"caminhos_iniciais": len(baseline), "caminhos_uniao": len(names), "mudancas": changes,
            "fora_de_escopo": [item["caminho"] for item in changes if not item["permitido"]],
            "limites": "lstat e conteúdo observados sequencialmente; sem snapshot atômico nem arquivos ignorados; "
                       "nenhum manifesto final usado como input; a saída ainda não gravada não integra esta observação"}


def check_scope(root):
    baseline = read_manifest(root / ARTIFACTS / "arvore-antes.txt")
    result = scope_diff(root, baseline, git_paths(root))
    if result["fora_de_escopo"]:
        raise ValueError(json.dumps(result, ensure_ascii=False))
    return result


def counterexample(root):
    tests = root / "tools/governance/tests"
    original = root / ARTIFACTS / "check-ox-antes.py.txt"
    expected = {"test_code_knowledge_graph_engineering_excluded", "test_iced_engineering_excluded"}
    cases = ["test_agent_usage_accounting_excluded", "test_code_context_engineering_excluded", *sorted(expected)]
    env = dict(os.environ, CHECK_OX_SUBJECT=str(original), PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v",
                           *[f"test_check_ox.ExcludedSkillTests.{case}" for case in cases]],
                          cwd=tests, env=env, capture_output=True, text=True, check=False)
    failed = set(re.findall(r"^FAIL: (\w+) \(", proc.stderr, re.M))
    result = {"comando": proc.args, "exit_testes": proc.returncode, "falhas": sorted(failed),
              "stdout": proc.stdout, "stderr": proc.stderr,
              "sha256_parser_antes": digest(original.read_bytes())}
    if proc.returncode != 1 or failed != expected or "Ran 4 tests" not in proc.stderr or "ERROR:" in proc.stderr:
        raise ValueError(json.dumps(result, ensure_ascii=False))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comando", choices=("catalogo", "referencias", "protegidas", "escopo", "contraprova"))
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    checks = {"catalogo": check_catalog, "referencias": references, "protegidas": check_protected,
              "escopo": check_scope, "contraprova": counterexample}
    try:
        result = checks[args.comando](args.root.resolve())
    except (OSError, ValueError, AttributeError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}")
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
