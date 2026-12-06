"""Contrato do mapa de skills (`## Skills` de `sdd/workflow.md`) com `.codex/skills/`.

Na árvore real e em cópias com uma mutação cada:
- o mapa é a única tabela `Skill | Área | Etapa | Usar quando` do workflow;
- cada nome do mapa tem diretório com `SKILL.md`, e vice-versa;
- frontmatter com `name` igual ao diretório e `description` não vazia;
- etapas em 1-9 ou `fora do fluxo`; exceções só para nomes da linha;
- um gatilho `` `nome`: texto `` não vazio por nome (a indicação técnica de uso);
- nenhum arquivo de `.codex/skills/` com as formulações que apresentam o fluxo como dispensável
  (corrigidas em SKILLS-TRIAGEM-20261128).

Leitura própria, sem importar `check-ox.py`, `sddtask.py` nem os scripts da task. Stdlib.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
HEADER = ["Skill", "Área", "Etapa", "Usar quando"]
STAGES = {str(n) for n in range(1, 10)} | {"fora do fluxo"}
# (arquivos a que se aplica, formulação) — IGNORECASE, por arquivo UTF-8 de .codex/skills/.
DISPENSA = [
    (r"SKILL\.md$", r"funciona sem SDD"),
    (r"SKILL\.md$", r"requires no SDD|without SDD|or SDD is (required|needed)"
                    r"|without any skill or SDD|supplies the complete workflow"),
    (r"", r"Optional SDD mapping"),
    (r"", r"No SDD installation|SDD when selected"),
    (r"", r"project workflow bridge is optional"),
]


def skills_section(text):
    out, inside, fence = [], False, False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith("## "):
            inside = line.strip() == "## Skills"
            continue
        if inside and not fence:
            out.append(line)
    return out


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def stage_set(cell, where, errors):
    out = set()
    for part in (p.strip() for p in cell.split(",")):
        m = re.fullmatch(r"(\d)\s*[\u2013-]\s*(\d)", part)
        if m and int(m[1]) <= int(m[2]):
            out |= {str(n) for n in range(int(m[1]), int(m[2]) + 1)}
        elif part in STAGES:
            out.add(part)
        else:
            errors.append(f"{where}: etapa inválida {part!r}")
    return out


def map_errors(root):
    """Erros do mapa e o conjunto de nomes lidos."""
    errors, names_seen = [], set()
    text = (root / "sdd/workflow.md").read_text(encoding="utf-8")
    headers = [line for line in text.splitlines()
               if line.startswith("|") and cells(line) == HEADER]
    if len(headers) != 1:
        errors.append(f"workflow: {len(headers)} tabelas de mapa (esperado 1, em ## Skills)")
    rows, cols = [], None
    for line in skills_section(text):
        if not line.startswith("|"):
            continue
        row = cells(line)
        if row == HEADER:
            cols = row
        elif cols and not all(re.fullmatch(r":?-+:?", c) for c in row):
            rows.append(row)
    if cols is None:
        return errors + ["## Skills: tabela do mapa ausente"], names_seen
    for row in rows:
        if len(row) != len(HEADER):
            errors.append(f"linha com {len(row)} colunas: {row[:1]}")
            continue
        skill, _area, stage, trigger = row
        names = [m[1] if (m := re.fullmatch(r"`([^`]+)`", c.strip())) else None
                 for c in skill.split("<br>")]
        if None in names:
            errors.append(f"nome ilegível na linha {skill!r}")
            continue
        for n in names:
            if n in names_seen:
                errors.append(f"{n}: nome repetido no mapa")
            names_seen.add(n)
        base, *exc = stage.split("; exceções:")
        if not stage_set(base, names[0], errors):
            errors.append(f"{names[0]}: sem etapa")
        for item in (exc[0].split(";") if exc else []):
            m = re.fullmatch(r"\s*`([^`]+)`: (.+?)\s*", item)
            if not m or m[1] not in names:
                errors.append(f"{names[0]}: exceção inválida {item.strip()!r}")
            else:
                stage_set(m[2], m[1], errors)
        triggers = {}
        for item in trigger.split("<br>"):
            m = re.fullmatch(r"`([^`]+)`:(.*)", item.strip())
            if not m or m[1] not in names or m[1] in triggers:
                errors.append(f"{names[0]}: gatilho inválido {item.strip()!r}")
                continue
            triggers[m[1]] = m[2].strip()
        for n in names:
            if not triggers.get(n):
                errors.append(f"{n}: sem gatilho (indicação técnica de uso)")
    return errors, names_seen


def frontmatter(path):
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    data = {}
    for line in (m[1].splitlines() if m else []):
        k = re.match(r"([a-z-]+):\s?(.*)$", line)
        if k:
            data[k[1]] = k[2].strip()
    return data


def tree_errors(root, names):
    errors, base = [], root / ".codex/skills"
    dirs = {p.parent.name for p in base.glob("*/SKILL.md")}
    for n in sorted(names - dirs):
        errors.append(f"{n}: no mapa sem .codex/skills/{n}/SKILL.md")
    for n in sorted(dirs - names):
        errors.append(f"{n}: diretório sem linha no mapa")
    for n in sorted(dirs):
        fm = frontmatter(base / n / "SKILL.md")
        if fm.get("name") != n:
            errors.append(f"{n}: frontmatter name {fm.get('name')!r}")
        if not fm.get("description"):
            errors.append(f"{n}: description vazia")
    for path in sorted(p for p in base.rglob("*") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for files, form in DISPENSA:
            if re.search(files, path.name) and re.search(form, text, re.I):
                errors.append(f"{path.relative_to(root)}: formulação de dispensa ({form})")
    return errors


def contract_errors(root):
    root = Path(root)
    errors, names = map_errors(root)
    return errors + tree_errors(root, names)


class SkillMapContract(unittest.TestCase):
    def test_real_tree(self):
        self.assertEqual(contract_errors(ROOT), [])


class SkillMapMutations(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "sdd").mkdir()
        shutil.copy2(ROOT / "sdd/workflow.md", self.root / "sdd/workflow.md")
        shutil.copytree(ROOT / ".codex/skills", self.root / ".codex/skills")
        self.workflow = self.root / "sdd/workflow.md"

    def replace(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def assertFails(self, fragment):
        errors = contract_errors(self.root)
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_control_copy_passes(self):
        self.assertEqual(contract_errors(self.root), [])

    def test_name_in_map_without_directory(self):
        self.replace(self.workflow, "<br>`cicd-scheduler` | Grafo", "<br>`cicd-schedulerx` | Grafo")
        self.replace(self.workflow, "`cicd-scheduler`: Elegibilidade", "`cicd-schedulerx`: Elegibilidade")
        self.assertFails("cicd-schedulerx: no mapa sem")

    def test_directory_without_map_row(self):
        shutil.copytree(self.root / ".codex/skills/rust", self.root / ".codex/skills/rust-extra")
        self.assertFails("rust-extra: diretório sem linha no mapa")

    def test_frontmatter_name_differs_from_directory(self):
        self.replace(self.root / ".codex/skills/rust/SKILL.md", "name: rust\n", "name: rusty\n")
        self.assertFails("rust: frontmatter name 'rusty'")

    def test_empty_description(self):
        path = self.root / ".codex/skills/rust/SKILL.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"(?m)^description:.*$", "description:", text, count=1),
                        encoding="utf-8")
        self.assertFails("rust: description vazia")

    def test_invalid_stage(self):
        self.replace(self.workflow, "| Grafo e alocação | 4, 7 |", "| Grafo e alocação | 4, 10 |")
        self.assertFails("etapa inválida '10'")

    def test_exception_for_name_outside_row(self):
        self.replace(self.workflow, "exceções: `http-api-contracts`: 4 |",
                     "exceções: `cicd-scheduler`: 4 |")
        self.assertFails("exceção inválida")

    def test_trigger_without_text(self):
        text = self.workflow.read_text(encoding="utf-8")
        new = re.sub(r"`cicd-scheduler`: [^<|]+", "`cicd-scheduler`:", text, count=1)
        self.assertNotEqual(new, text)
        self.workflow.write_text(new, encoding="utf-8")
        self.assertFails("cicd-scheduler: sem gatilho")

    def test_trigger_missing_for_name(self):
        text = self.workflow.read_text(encoding="utf-8")
        new = re.sub(r"<br>`cicd-scheduler`: [^<|]+", "", text, count=1)
        self.assertNotEqual(new, text)
        self.workflow.write_text(new, encoding="utf-8")
        self.assertFails("cicd-scheduler: sem gatilho")

    def test_second_map_table(self):
        with self.workflow.open("a", encoding="utf-8") as fh:
            fh.write("\n## Outra\n\n| Skill | Área | Etapa | Usar quando |\n|---|---|---|---|\n")
        self.assertFails("2 tabelas de mapa")

    def test_dispensation_wording_planted(self):
        with (self.root / ".codex/skills/rust/SKILL.md").open("a", encoding="utf-8") as fh:
            fh.write("\nA skill funciona sem SDD.\n")
        self.assertFails("formulação de dispensa")

    def test_optional_mapping_banner_planted(self):
        ref = next(p for p in sorted((self.root / ".codex/skills").glob("*/references/*.md")))
        with ref.open("a", encoding="utf-8") as fh:
            fh.write("\n> Optional SDD mapping: none.\n")
        self.assertFails("formulação de dispensa")


if __name__ == "__main__":
    unittest.main()
