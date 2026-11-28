"""Sensibilidade dos oráculos: contratos, integridade e fronteiras de escopo."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).with_name("oraculos.py")
SPEC = importlib.util.spec_from_file_location("catalogo_oraculos", SCRIPT)
O = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(O)


class CatalogTests(unittest.TestCase):
    GROUPED = ("## Skills\n| Skill | Área | Etapa | Usar quando |\n|---|---|---|---|\n"
               "| `alpha`<br>`beta`<br>`gamma` | Código | 4, 7; exceções: `beta`: 4; `gamma`: 4, 8 | "
               "`alpha`: ler `nota`<br>`beta`: y<br>`gamma`: z |\n## Agentes\n")

    def test_grouped_stage_exceptions_and_exact_triggers(self):
        contracts, _ = O.catalog_contracts(self.GROUPED)
        self.assertEqual(contracts, {"alpha": {"etapas": "4, 7", "gatilho": "ler `nota`"},
                                    "beta": {"etapas": "4", "gatilho": "y"},
                                    "gamma": {"etapas": "4, 8", "gatilho": "z"}})

    def test_original_format(self):
        text = "## Skills\n| Skill | Etapa | Usar quando |\n|---|---|---|\n| `alpha` | 1–2 | x |\n## Agentes\n"
        self.assertEqual(O.catalog_contracts(text)[0], {"alpha": {"etapas": "1–2", "gatilho": "x"}})

    def test_duplicate_skill_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicada"):
            O.catalog_contracts(self.GROUPED.replace("`alpha`<br>`beta`", "`alpha`<br>`alpha`"))

    def test_missing_trigger_rejected(self):
        with self.assertRaisesRegex(ValueError, "sem gatilho"):
            O.catalog_contracts(self.GROUPED.replace("<br>`beta`: y", ""))

    def test_exception_of_unknown_skill_rejected(self):
        with self.assertRaisesRegex(ValueError, "Exceção"):
            O.catalog_contracts(self.GROUPED.replace("exceções: `beta`", "exceções: `unknown`"))

    def test_real_comparison_rejects_stage_and_trigger_mutations(self):
        original = (O.ROOT / "sdd/workflow.md").read_text()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / O.ARTIFACTS).mkdir(parents=True)
            (root / O.ARTIFACTS / "catalogo-antes.json").write_bytes((O.ROOT / O.ARTIFACTS / "catalogo-antes.json").read_bytes())
            with self.subTest("etapa"):
                (root / "sdd/workflow.md").write_text(original.replace("1–2", "1", 1))
                with self.assertRaisesRegex(ValueError, "prompt"):
                    O.check_catalog(root)
            with self.subTest("gatilho"):
                (root / "sdd/workflow.md").write_text(original.replace("Toda task com registro; criar ou revisar um prompt", "Gatilho alterado", 1))
                with self.assertRaisesRegex(ValueError, "prompt"):
                    O.check_catalog(root)


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, data="x"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)
        return path

    def observe(self):
        return {name: O.state(self.root, name) for name in O.git_paths(self.root)}

    def test_creation_outside_scope_with_space_is_detected(self):
        self.write("fora com espaço.txt")
        result = O.scope_diff(self.root, {}, O.git_paths(self.root))
        self.assertEqual(result["fora_de_escopo"], ["fora com espaço.txt"])
        self.assertEqual(result["mudancas"][0]["antes"], ("ausente", "-", "-"))

    def test_removal_remains_in_union(self):
        path = self.write("removido.txt")
        baseline = self.observe()
        path.unlink()
        result = O.scope_diff(self.root, baseline, O.git_paths(self.root))
        self.assertEqual(result["fora_de_escopo"], ["removido.txt"])
        self.assertEqual(result["mudancas"][0]["depois"], ("ausente", "-", "-"))

    def test_mode_change_detected_without_content_change(self):
        path = self.write("modo.txt")
        path.chmod(0o644)
        baseline = self.observe()
        path.chmod(0o755)
        result = O.scope_diff(self.root, baseline, O.git_paths(self.root))
        self.assertEqual(result["fora_de_escopo"], ["modo.txt"])
        self.assertEqual(result["mudancas"][0]["depois"][1], "0755")
        self.assertEqual(result["mudancas"][0]["antes"][2], result["mudancas"][0]["depois"][2])

    def test_symlink_hashes_nominal_target_and_detects_retarget(self):
        target = self.write("destino", "conteúdo")
        link = self.root / "link com espaço"
        link.symlink_to("destino")
        self.assertEqual(O.state(self.root, link.name), ("symlink", "0777", O.digest(b"destino")))
        baseline = self.observe()
        target.write_text("outro conteúdo")
        self.assertEqual(O.state(self.root, link.name), baseline[link.name], "Não deve seguir o destino")
        link.unlink()
        link.symlink_to("ausente")
        result = O.scope_diff(self.root, baseline, O.git_paths(self.root))
        self.assertIn(link.name, result["fora_de_escopo"])
        self.assertEqual(O.state(self.root, link.name)[2], O.digest(b"ausente"))

    def test_file_to_directory_type_change_is_detected(self):
        path = self.write("tipo")
        baseline = self.observe()
        path.unlink()
        path.mkdir()
        result = O.scope_diff(self.root, baseline, O.git_paths(self.root))
        self.assertEqual(result["fora_de_escopo"], ["tipo"])
        self.assertEqual(result["mudancas"][0]["depois"][0], "diretorio")

    def test_tracked_absence_and_ignored_files(self):
        self.write(".gitignore", "ignorado\n")
        self.write("ignorado")
        self.assertNotIn("ignorado", O.git_paths(self.root))
        baseline = {"ausente desde antes": ("ausente", "-", "-")}
        self.assertEqual(O.scope_diff(self.root, baseline, set())["mudancas"], [])

    def test_manifest_json_path_preserves_spaces_and_newline(self):
        name = "nome espaço\nquebra.txt"
        path = self.write(name)
        expected = O.state(self.root, name)
        manifest = self.root / "manifesto"
        manifest.write_text(" ".join(expected) + " " + json.dumps(name) + "\n")
        self.assertEqual(O.read_manifest(manifest), {name: expected})
        path.unlink()
        self.assertEqual(O.scope_diff(self.root, O.read_manifest(manifest), set())["fora_de_escopo"], [name])

    def test_read_manifest_rejects_duplicate_or_escaping_name(self):
        manifest = self.root / "manifesto"
        line = 'ausente - - "arquivo"\n'
        manifest.write_text(line + line)
        with self.assertRaisesRegex(ValueError, "duplicado"):
            O.read_manifest(manifest)
        manifest.write_text('ausente - - "../fora"\n')
        with self.assertRaisesRegex(ValueError, "inválido"):
            O.read_manifest(manifest)

    def test_scope_observes_each_path_once(self):
        from unittest.mock import patch
        with patch.object(O, "state", return_value=("arquivo", "0644", "hash")) as observed:
            O.scope_diff(self.root, {}, {"fora"})
        observed.assert_called_once_with(self.root, "fora")

    def test_allowlist_exact_component_boundaries(self):
        permitted = ["AGENTS.md", "sdd/workflow.md", "sdd/constitution.md", "sdd/project.md",
                     f"sdd/tasks/{O.TASK}.md", f"{O.ARTIFACTS}/fixture.json",
                     "tools/governance/scripts/x.py", "tools/governance/tests/x.py",
                     "docs/decisions/ADR-005-inspecao.md"]
        denied = ["AGENTS.md.copia", "sdd/workflow.md2", f"{O.ARTIFACTS}-fora/fixture.json",
                  "tools/governance/scripts/sub/x.py", "tools/governance/scripts/x.txt",
                  "tools/governance/tests-2/x.py", "docs/decisions/ADR-005.md",
                  "docs/decisions/ADR-006-outro.md", "application/com espaço.txt", ".codex/skills/a/SKILL.md"]
        for name in permitted:
            with self.subTest(name=name):
                self.assertTrue(O.allowed(name))
        for name in denied:
            with self.subTest(name=name):
                self.assertFalse(O.allowed(name))
        for name in ["/AGENTS.md", "../AGENTS.md", "sdd/../AGENTS.md", "sdd//workflow.md"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                O.allowed(name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
