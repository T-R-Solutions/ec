"""Contratos do check-ox.py: mapa de skills do workflow, links locais e inspeção de conteúdo
externo (GOV-01). Raízes temporárias; stdlib."""

import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "tools/governance/scripts/check-ox.py"
SUBJECT = Path(os.environ.get("CHECK_OX_SUBJECT", SCRIPT))
# SourceFileLoader permite a contraprova com os bytes .py.txt preservados.
sys.path.insert(0, str(SCRIPT.parent))
LOADER = importlib.machinery.SourceFileLoader("check_ox_subject", str(SUBJECT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
OX = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OX)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


class TempRoot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data)
        return path


class SkillMapTests(TempRoot):
    WORKFLOW = ("# W\n\n## Skills\n\nRegras.\n\n| Skill | Etapa | Usar quando |\n|---|---|---|\n"
                "| `alpha` | 1 | x |\n| `beta` | 4 | y |\n\nFora do perfil: `gamma` não é instalada.\n\n"
                "## Agentes\n\n| Skill | x |\n|---|---|\n| `fora-da-secao` | z |\n")

    def setUp(self):
        super().setUp()
        self.write("sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
        self.write("sdd/workflow.md", self.WORKFLOW)
        self.write(".codex/skills/alpha/SKILL.md", "x")
        self.write(".codex/skills/beta/SKILL.md", "x")

    def test_inventory_equal_to_workflow_table_passes(self):
        self.assertEqual(OX.skill_errors(self.root), [])

    def test_unmapped_missing_and_excluded_skills_fail(self):
        self.write(".codex/skills/delta/SKILL.md", "x")
        self.write(".codex/skills/gamma/SKILL.md", "x")
        (self.root / ".codex/skills/beta/SKILL.md").unlink()
        errors = OX.skill_errors(self.root)
        self.assertIn("Skill not mapped in sdd/workflow.md#skills: delta", errors)
        self.assertIn("Mapped skill not installed: beta", errors)
        self.assertIn("Excluded skill installed: gamma", errors)
        self.assertNotIn("Mapped skill not installed: fora-da-secao", errors, "só a seção Skills conta")

    def test_missing_or_duplicate_table_fails(self):
        self.write("sdd/workflow.md", "# W\n\n## Skills\n\nsem tabela\n")
        self.assertEqual(OX.skill_errors(self.root), ["Skill table missing in sdd/workflow.md#skills"])
        self.write("sdd/workflow.md", self.WORKFLOW.replace("| `beta` | 4 | y |", "| `beta` | 4 | y |\n| `alpha` | 5 | z |"))
        self.assertIn("Duplicate skill in sdd/workflow.md#skills", OX.skill_errors(self.root))

    def grouped_workflow(self):
        return ("# W\n\n## Skills\n\n| Skill | Área | Etapa | Usar quando |\n|---|---|---|---|\n"
                "| `alpha`<br>`beta` | Código | 4, 7; exceções: `beta`: 4 | "
                "`alpha`: referência `nao-e-skill`<br>`beta`: y |\n\n"
                "Fora do perfil: `gamma` não é instalada.\n\n## Agentes\n"
                "Fora do perfil: `alpha` não conta.\n\n| Skill | Etapa | Usar quando |\n"
                "|---|---|---|\n| `fora-da-secao` | 4 | z |\n")

    def test_grouped_names_pass_without_reading_other_columns_or_next_section(self):
        self.write("sdd/workflow.md", self.grouped_workflow())
        self.assertEqual(OX.skill_errors(self.root), [])

    def test_duplicate_within_grouped_cell_fails(self):
        self.write("sdd/workflow.md", self.grouped_workflow().replace(
            "`alpha`<br>`beta` | Código", "`alpha`<br>`beta`<br>`alpha` | Código"))
        self.assertEqual(OX.skill_errors(self.root), ["Duplicate skill in sdd/workflow.md#skills"])

    def test_duplicate_between_grouped_rows_fails(self):
        self.write("sdd/workflow.md", self.grouped_workflow().replace(
            "\n\nFora do perfil:", "\n| `alpha` | Código | 4 | `alpha`: x |\n\nFora do perfil:", 1))
        self.assertEqual(OX.skill_errors(self.root), ["Duplicate skill in sdd/workflow.md#skills"])

    def test_grouped_unmapped_and_not_installed_diagnostics(self):
        self.write("sdd/workflow.md", self.grouped_workflow())
        self.write(".codex/skills/delta/SKILL.md", "x")
        (self.root / ".codex/skills/beta/SKILL.md").unlink()
        self.assertEqual(OX.skill_errors(self.root), [
            "Skill not mapped in sdd/workflow.md#skills: delta", "Mapped skill not installed: beta"])


class ExcludedSkillTests(TempRoot):
    # Tabela antiga e quebra ORIGINAL: a contraprova isola apenas a continuação.
    WORKFLOW = ("# W\n\n## Skills\n\n| Skill | Etapa | Usar quando |\n|---|---|---|\n"
                "| `alpha` | 1 | x |\n\n"
                "Fora do perfil: `agent-usage-accounting`, `code-context-engineering`,\n"
                "`code-knowledge-graph-engineering` e `iced-engineering` não são instaladas.\n\n"
                "Outro parágrafo menciona `alpha`.\n\n## Agentes\n"
                "Fora do perfil: `alpha` não conta.\n")

    def setUp(self):
        super().setUp()
        self.write("sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
        self.write("sdd/workflow.md", self.WORKFLOW)
        self.write(".codex/skills/alpha/SKILL.md", "x")

    def assert_excluded(self, name):
        self.write(f".codex/skills/{name}/SKILL.md", "x")
        self.assertEqual(OX.skill_errors(self.root), [
            f"Skill not mapped in sdd/workflow.md#skills: {name}", f"Excluded skill installed: {name}"])

    def test_agent_usage_accounting_excluded(self):
        self.assert_excluded("agent-usage-accounting")

    def test_code_context_engineering_excluded(self):
        self.assert_excluded("code-context-engineering")

    def test_code_knowledge_graph_engineering_excluded(self):
        self.assert_excluded("code-knowledge-graph-engineering")

    def test_iced_engineering_excluded(self):
        self.assert_excluded("iced-engineering")

    def test_exclusions_stop_at_blank_line(self):
        self.assertEqual(OX.skill_errors(self.root), [])

    def test_exclusions_stop_at_heading_without_blank_line(self):
        text = self.WORKFLOW.replace("\n\nOutro parágrafo menciona `alpha`.\n", "\n### Nota\n`alpha`\n")
        self.write("sdd/workflow.md", text)
        self.assertEqual(OX.skill_errors(self.root), [])


class NormativeIdTests(TempRoot):
    def test_unique_ids_pass_and_duplicates_fail(self):
        self.write("sdd/constitution.md", "# C\n\n- POL-01: a.\n- GOV-01: b\n  continua.\n- RQ-01: c.\n")
        self.assertEqual(OX.normative_errors(self.root), [])
        self.write("sdd/constitution.md", "# C\n\n- POL-01: a.\n- POL-01: de novo.\n- GOV-02: x.\n")
        self.assertEqual(OX.normative_errors(self.root), ["Duplicate local normative ID: POL-01"])


class LinkTests(TempRoot):
    def setUp(self):
        super().setUp()
        self.write("sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
        self.write("sdd/workflow.md", "# W\n\n### 9. Fechar\n\n### 3. Especificar (o quê e por quê)\n\n## Dup\n\n## Dup\n")

    def errors(self, text, rel="docs/a.md"):
        self.write(rel, text)
        return OX.link_errors(self.root, OX.governance_files(self.root))

    def test_valid_links_and_unicode_anchors(self):
        text = ("[w](../sdd/workflow.md#9-fechar) [e](../sdd/workflow.md#3-especificar-o-quê-e-por-quê) "
                "[d](../sdd/workflow.md#dup-1) [web](https://example.com/x) [dir](../sdd/)\n")
        self.assertEqual(self.errors(text), [])

    def test_broken_escaping_and_bad_anchor(self):
        text = "[a](missing.md) [b](../../outside.md) [c](../sdd/workflow.md#nao-existe)\n"
        errors = self.errors(text)
        self.assertEqual(errors, ["Broken/escaping link: docs/a.md: missing.md",
                                  "Broken/escaping link: docs/a.md: ../../outside.md",
                                  "Broken/escaping link: docs/a.md: ../sdd/workflow.md#nao-existe"])

    def test_code_is_ignored_and_every_markdown_is_checked(self):
        text = "```\n[x](missing.md)\n```\n`[y](missing.md)`\n"
        self.assertEqual(self.errors(text), [])
        self.assertEqual(self.errors("[z](gone.md)\n", rel="docs/antigo/old.md"),
                         ["Broken/escaping link: docs/antigo/old.md: gone.md"], "não há mais pasta isenta")


class ExternalContentTests(TempRoot):
    STUDY = "linha um do estudo\nlinha dois\nlinha tres\nlinha quatro\nlinha cinco\nlinha seis\n"

    def setUp(self):
        super().setUp()
        hashes = [sha(line.strip()) for line in self.STUDY.encode().splitlines() if line.strip()]
        self.write(OX.FINGERPRINTS, json.dumps({"estudo.md": {"sha256": sha(self.STUDY), "line_hashes": hashes}}))

    def errors(self):
        return OX.external_errors(self.root, OX.governance_files(self.root))

    def test_clean_tree_passes(self):
        self.write("docs/ok.md", "nada\n")
        self.assertEqual(self.errors(), [])

    def test_embedded_study_and_name_are_rejected(self):
        self.write("docs/copia.md", "prefixo\n" + self.STUDY + "sufixo\n")
        self.write("docs/Ox_Roadmap_Arquitetura_v0.2.md", "x")
        errors = self.errors()
        self.assertIn("External document content: docs/copia.md: estudo.md", errors)
        self.assertIn("External document name: docs/Ox_Roadmap_Arquitetura_v0.2.md", errors)

    def test_archive_content_and_unsafe_member(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("dentro/estudo.txt", self.STUDY)
            z.writestr("../fora.txt", "x")
        self.write("docs/pacote.zip", buf.getvalue())
        errors = self.errors()
        self.assertIn("External document content: docs/pacote.zip::dentro/estudo.txt: estudo.md", errors)
        self.assertIn("Unsafe archive path: docs/pacote.zip::../fora.txt", errors)


class InventoryTests(TempRoot):
    def git(self, *args):
        # Somente Git da fixture, argv explícito; nunca o repositório consumidor.
        result = subprocess.run(
            ["git", "--no-optional-locks", "-C", str(self.root), *args],
            capture_output=True, text=True, check=False,
            env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_ignored_fixture_inside_parent_repository_still_checks_links_and_content(self):
        self.git("init", "--quiet")
        self.write(".gitignore", ".cache/\n")
        self.write("README.md", "parent\n")
        self.write(".cache/fixture/sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
        self.write(".cache/fixture/docs/broken.md", "[broken](missing.md)\n")
        self.write(".cache/fixture/docs/copy.md", ExternalContentTests.STUDY)
        self.write(".cache/fixture/" + OX.FINGERPRINTS, json.dumps({
            "study.md": {"sha256": sha(ExternalContentTests.STUDY), "line_hashes": []},
        }))
        fixture = self.root / ".cache/fixture"
        names = OX.governance_files(fixture)
        self.assertIn("docs/broken.md", names)
        self.assertIn("Broken/escaping link: docs/broken.md: missing.md", OX.link_errors(fixture, names))
        self.assertIn("External document content: docs/copy.md: study.md", OX.external_errors(fixture, names))
        # A raiz Git real continua excluindo seu próprio cache transitório.
        parent_names = OX.governance_files(self.root)
        self.assertIn("README.md", parent_names)
        self.assertFalse(any(name.startswith(".cache/") for name in parent_names))

    def test_worktree_git_file_and_untracked_files_remain_supported(self):
        self.git("init", "--quiet")
        self.write("README.md", "tracked\n")
        self.write(".gitignore", ".cache/\n")
        self.git("add", "README.md", ".gitignore")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "--quiet", "-m", "fixture")
        worktree = self.root / ".cache/worktree"
        self.git("worktree", "add", "--quiet", "--detach", str(worktree))
        self.assertTrue((worktree / ".git").is_file())
        (worktree / "new.md").write_text("untracked\n")
        (worktree / ".cache").mkdir()
        (worktree / ".cache/ignored.md").write_text("transient\n")
        names = OX.governance_files(worktree)
        self.assertIn("README.md", names)
        self.assertIn("new.md", names)
        self.assertFalse(any(name.startswith(".cache/") for name in names))


class CliTests(TempRoot):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, check=False)

    def test_configuration_error_exits_2(self):
        res = self.run_cli("--root", str(self.root))
        self.assertEqual(res.returncode, 2)
        self.assertTrue(res.stdout.startswith("FAIL:"))



class RealRepositoryTests(unittest.TestCase):
    integration = True

    def test_real_repository_passes(self):
        res = subprocess.run([sys.executable, "-B", str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stdout[-4000:] + res.stderr[-2000:])
        self.assertTrue(res.stdout.startswith("PASS:"))


if __name__ == "__main__":
    unittest.main()
