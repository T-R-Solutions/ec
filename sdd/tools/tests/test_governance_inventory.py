"""Inventário normativo, CLI de abertura e fechamento por delta observado (stdlib)."""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
G = importlib.import_module("governance_inventory")
T = importlib.import_module("sddtask")
C = importlib.import_module("closure")
TV = importlib.import_module("test_validate")
TC = importlib.import_module("test_closure")
REPO = TOOLS.parents[1]
ID = "FIX-20261124"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "sdd/templates").mkdir(parents=True)
        (self.root / "sdd/tasks").mkdir()
        (self.root / "tools/governance").mkdir(parents=True)
        (self.root / "AGENTS.md").write_text("entrada\n")
        shutil.copyfile(REPO / "sdd/templates/task.md", self.root / "sdd/templates/task.md")

    def capture(self):
        return G.capture(self.root, ID, "r1")

    def cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = T.main([args[0], "--root", str(self.root), *args[1:]])
        return code, output.getvalue()

    def test_snapshot_records_untracked_bytes_modes_and_links(self):
        p = self.root / "sdd/novo"
        p.write_bytes(b"\x00conteudo")
        p.chmod(0o640)
        (self.root / "sdd/link").symlink_to("/arquivo-externo")
        value = self.capture()
        self.assertEqual(value["entries"]["sdd/novo"], {"type": "file", "mode": 0o640, "sha256": G.digest(p.read_bytes())})
        self.assertEqual(value["entries"]["sdd/link"]["target"], "/arquivo-externo")
        self.assertNotIn("sdd/tasks", value["entries"])
        ref = G.save(self.root, value, "base")
        self.assertEqual(G.load(self.root, ref, ID, "r1"), value)

    def test_new_captures_before_record_and_refuses_overwrite(self):
        before = self.capture()
        code, out = self.cli("new", "--task", ID, "--route", "Local", "--title", "Teste")
        self.assertEqual(code, 0, out)
        path = self.root / f"sdd/tasks/{ID}.md"
        raw = path.read_bytes()
        ref = G.refs(raw.decode(), "Base")[0]
        self.assertEqual(G.load(self.root, ref, ID, "r1"), before)
        self.assertEqual(self.cli("new", "--task", ID, "--route", "Local", "--title", "Teste")[0], 2)
        self.assertEqual(path.read_bytes(), raw)

    def test_record_creation_failure_preserves_identified_base(self):
        real = Path.open
        def fail_record(path, *args, **kwargs):
            if path.name == f"{ID}.md" and args and args[0] == "xb":
                raise OSError("falha do registro")
            return real(path, *args, **kwargs)
        with patch.object(Path, "open", fail_record):
            code, out = self.cli("new", "--task", ID, "--route", "Local", "--title", "Teste")
        self.assertEqual(code, 2)
        self.assertIn("base preservada sem registro", out)
        self.assertFalse((self.root / f"sdd/tasks/{ID}.md").exists())
        base = self.root / f"sdd/tasks/{ID}/base-r1.json"
        saved = base.read_bytes()
        self.assertEqual(self.cli("new", "--task", ID, "--route", "Local", "--title", "Teste")[0], 2)
        self.assertEqual(base.read_bytes(), saved)

    def test_manifest_tampering_identity_and_schema_rejected(self):
        value = self.capture()
        ref = G.save(self.root, value, "base")
        path = self.root / ref[0]
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(G.InventoryError, "digest divergente"):
            G.load(self.root, ref, ID, "r1")
        for mutation in ({"version": 2}, {"task": "OTHER"}, {"revision": "r2"}, {"roots": []}, {"entries": {"../fora": {}}}):
            with self.subTest(mutation=mutation), self.assertRaises(G.InventoryError):
                G.validate(value | mutation, ID, "r1")

    def test_manifest_symlink_and_traversal_do_not_read_external(self):
        ref = G.save(self.root, self.capture(), "base")
        path = self.root / ref[0]
        path.unlink()
        path.symlink_to(self.root / "AGENTS.md")
        with self.assertRaises(OSError):
            G.load(self.root, ref, ID, "r1")
        with self.assertRaises(G.InventoryError):
            G.load(self.root, (f"sdd/tasks/{ID}/../../AGENTS.md", ref[1]), ID, "r1")

    def test_task_artifacts_symlink_refuses_save(self):
        (self.root / f"sdd/tasks/{ID}").symlink_to(self.root / "tools", target_is_directory=True)
        with self.assertRaises(OSError):
            G.save(self.root, self.capture(), "base")
        self.assertFalse((self.root / "tools/base-r1.json").exists())

    def test_directory_replaced_by_symlink_is_never_followed(self):
        target = self.root / "tools/governance/dir"
        target.mkdir()
        external = self.root / "external"
        external.mkdir()
        (external / "private").write_text("não ler")
        real = os.open
        swapped = False
        def opening(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == "dir" and flags & os.O_DIRECTORY and not swapped:
                swapped = True
                target.rmdir()
                target.symlink_to(external, target_is_directory=True)
            return real(path, flags, *args, **kwargs)
        with patch.object(os, "open", opening), self.assertRaises(OSError):
            self.capture()
        self.assertTrue(swapped)

    def test_regular_replaced_by_fifo_does_not_block(self):
        path = self.root / "AGENTS.md"
        real = os.open
        def opening(name, flags, *args, **kwargs):
            if name == "AGENTS.md" and flags & os.O_NONBLOCK:
                path.unlink()
                os.mkfifo(path)
            return real(name, flags, *args, **kwargs)
        with patch.object(os, "open", opening), self.assertRaisesRegex(G.InventoryError, "mudou"):
            self.capture()

    def test_changed_second_scan_fails(self):
        real = G._scan
        count = 0
        def scan(root):
            nonlocal count
            count += 1
            if count == 2:
                (root / "AGENTS.md").write_text("outro autor")
            return real(root)
        with patch.object(G, "_scan", scan), self.assertRaisesRegex(G.InventoryError, "mudou durante captura"):
            self.capture()

    def test_begin_revision_appends_base_and_preserves_original_bytes(self):
        self.assertEqual(self.cli("new", "--task", ID, "--route", "Local", "--title", "Teste")[0], 0)
        path = self.root / f"sdd/tasks/{ID}.md"
        opened = path.read_bytes()
        code, out = self.cli("begin-revision", "--task", ID, "--reason", "prematura")
        self.assertEqual(code, 2, out)
        self.assertEqual(path.read_bytes(), opened)
        raw = opened.decode().replace("- Estado: aberta", "- Estado: concluída")
        raw = raw.replace("- Estado final: <concluída | incompleta | bloqueada>", "- Estado final: concluída")
        path.write_text(raw)
        before = path.read_bytes()
        code, out = self.cli("begin-revision", "--task", ID, "--reason", "retomada")
        self.assertEqual(code, 0, out)
        restored_header = path.read_text().replace("- Revisão atual: r2", "- Revisão atual: r1", 1)
        restored_header = restored_header.replace("- Estado: aberta", "- Estado: concluída", 1)
        self.assertTrue(restored_header.encode().startswith(before))
        self.assertEqual(T.parse(path).meta["Revisão atual"], "r2")
        revision, base, final = G.current(self.root, ID, path.read_text())
        self.assertEqual(revision, "r2")
        self.assertIsNone(final)
        self.assertEqual(base["entries"], self.capture()["entries"])

    def test_closed_legacy_prose_without_final_marker_can_begin_revision(self):
        path = self.root / f"sdd/tasks/{ID}.md"
        raw = (f"# {ID} — Legado\n\n- Estado: bloqueada\n\n"
               "## 9. Fechamento\n\nA task está bloqueada por falta de sessão real.\n")
        path.write_text(raw)
        config = self.root / "legacy.json"
        config.write_text(json.dumps({"version": 1, "records": {
            ID: {"bytes": len(raw.encode()), "sha256": G.digest(raw.encode())}}}))
        terminal_config = self.root / "terminal-legacy.json"
        data = C.E.layer_bytes("r1", raw)
        terminal_config.write_text(json.dumps({"records": {ID: {"r1": {
            "bytes": len(data), "sha256": G.digest(data)}}}}))
        with patch.object(G, "LEGACY_PATH", config), patch.object(C.E, "LEGACY_PATH", terminal_config):
            code, out = self.cli("begin-revision", "--task", ID, "--reason", "retomada real")
            self.assertEqual(code, 0, out)
            restored = path.read_text().replace("- Revisão atual: r2\n", "", 1)
            self.assertTrue(restored.replace("- Estado: aberta", "- Estado: bloqueada", 1).startswith(raw))
            self.assertEqual(T.parse(path).meta["Estado"], "aberta")
            self.assertEqual(T.parse(path).meta["Revisão atual"], "r2")
            self.assertEqual(G.current(self.root, ID, path.read_text())[0], "r2")
            path.write_text(raw + "edição fora do corte\n")
            code, out = self.cli("begin-revision", "--task", ID, "--reason", "sem identidade")
            self.assertEqual(code, 2, out)
            self.assertIn("revisão ativa ainda não fechada", out)

    def test_legacy_exact_identity_and_new_revision_without_base(self):
        legacy = json.loads(G.LEGACY_PATH.read_text())["records"]
        # Cópias com bytes idênticos aos de sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/, que o
        # pacote da auditoria independente exclui; a identidade vem de governance_legacy.json.
        fixtures = TOOLS / "tests/fixtures/legado"
        for task in legacy:
            # Uma revisão real atualiza o cabeçalho, então o corte deve ser
            # conferido contra os bytes históricos, sem depender do registro ativo.
            original = (fixtures / f"{task}.md.txt").read_text(encoding="utf-8")
            self.assertTrue(G.legacy(original, task), task)
            self.assertFalse(G.legacy(original + "\n## Revisão r99 — 2026-11-30\n", task))
        self.assertFalse(G.legacy("registro", "OUTRO-20200101"))


class CloseInventoryTests(TC.Base):
    def declare_paths(self, paths):
        raw = self.path.read_text()
        table = "| Item | Arquivos alterados | Teste executado | Exit | Observação |\n|---|---|---|---|---|\n| T-01 | " + ", ".join(f"`{p}`" for p in paths) + " | teste | 0 | observado |\n\n"
        self.path.write_text(raw.replace("## 7. Execução\n\n", "## 7. Execução\n\n" + table, 1))

    def test_add_remove_change_omitted_is_rejected_then_reconciled(self):
        for change in ("add", "remove", "change"):
            with self.subTest(change=change):
                # Cada cenário tem sua base de entrada e seus próprios artefatos descartáveis.
                path = self.root / "sdd/project.md"
                if not path.exists():
                    path.write_text("# x\n")
                self.inventory_base = G.capture(self.root, ID, "r1")
                self.inventory_ref = None
                shutil.rmtree(self.root / f"sdd/tasks/{ID}", ignore_errors=True)
                self.write(self.record())
                if change == "add":
                    path = self.root / "sdd/novo.md"
                    path.write_text("novo")
                elif change == "remove":
                    path.unlink()
                else:
                    path.write_text("alterado")
                code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertIn("omitida", out)
                self.assertIn(path.relative_to(self.root).as_posix(), out)
                code, out = self.close("--declare", "--governance")
                self.assertEqual(code, 1, out)
                self.assertIn("omitida", out)
                self.declare_paths([path.relative_to(self.root).as_posix()])
                # Remover project é erro estrutural real, por isso só os outros dois fecham.
                if change != "remove":
                    code, out = self.close("--declare", "--governance")
                    self.assertEqual(code, 0, out)
                if change == "add":
                    path.unlink()

    def test_141_preexisting_changes_are_only_entry_context(self):
        directory = self.root / "tools/governance"
        directory.mkdir(parents=True)
        for i in range(141):
            (directory / f"pre-{i}.txt").write_text(f"de outro autor {i}")
        self.inventory_base = G.capture(self.root, ID, "r1")
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        changed = directory / "pre-7.txt"
        changed.write_text("mudança de outro intervalo")
        code, out = self.close()
        self.assertEqual(code, 0, out)
        self.assertIn("outro intervalo", out)
        self.assertEqual(changed.read_text(), "mudança de outro intervalo")

    def test_mutation_during_checks_rejects_without_overwriting(self):
        self.write(self.record())
        path = self.root / "sdd/project.md"
        def runner(argv, cwd):
            path.write_text("outro autor")
            return 0, "PASS\n"
        before = self.path.read_bytes()
        code, out = self.close("--declare", "--governance", runner=runner)
        self.assertEqual(code, 1, out)
        self.assertIn("mudou durante os checks", out)
        self.assertEqual(path.read_text(), "outro autor")
        self.assertEqual(self.path.read_bytes(), before)

    def test_own_post_close_drift_fails_unrelated_is_info(self):
        self.write(self.record())
        path = self.root / "sdd/project.md"
        path.write_text("alteração própria")
        self.declare_paths(["sdd/project.md"])
        self.assertEqual(self.close("--declare", "--governance")[0], 0)
        (self.root / "sdd/novo.md").write_text("outro intervalo")
        code, out = self.close()
        self.assertEqual(code, 0, out)
        self.assertIn("outro intervalo", out)
        path.write_text("mudou depois")
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertIn("norma alterada após o fechamento", out)

    def test_removed_base_cannot_be_hidden_by_backdated_id(self):
        self.write(self.record())
        raw = self.path.read_text()
        self.path.write_text("\n".join(row for row in raw.splitlines() if not row.startswith("- Base de governança:")) + "\n")
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertIn("base normativa ausente", out)

    def test_prior_revision_declaration_cannot_cover_current_omission(self):
        self.write(self.record())
        self.declare_paths(["sdd/project.md"])
        self.assertEqual(self.close("--declare", "--governance")[0], 0)
        code, out = self.cli("begin-revision", "--task", ID, "--reason", "nova mudança")
        self.assertEqual(code, 0, out)
        (self.root / "sdd/project.md").write_text("nova alteração")
        self.path.write_text(self.path.read_text() + "\n### 9. Fechamento\n" + TV.ValidatorTests.FULL9)
        code, out = self.close("--declare", "--governance")
        self.assertEqual(code, 1, out)
        self.assertIn("omitida", out)

    def test_mutation_before_and_during_persistence_is_preserved(self):
        for instant in ("before", "after"):
            with self.subTest(instant=instant):
                path = self.root / "sdd/project.md"
                path.write_text("entrada")
                self.inventory_base = G.capture(self.root, ID, "r1")
                self.inventory_ref = None
                shutil.rmtree(self.root / f"sdd/tasks/{ID}", ignore_errors=True)
                self.write(self.record())
                before = self.path.read_bytes()
                real_eval = C.evaluate
                real_replace = C._atomic_replace
                count = 0
                def evaluating(*args, instant=instant, path=path, real_eval=real_eval, **kwargs):
                    nonlocal count
                    result = real_eval(*args, **kwargs)
                    count += 1
                    if instant == "before" and count == 1:
                        path.write_text("outro autor")
                    return result
                def replacing(record, data, *, instant=instant, path=path, real_replace=real_replace):
                    real_replace(record, data)
                    if instant == "after":
                        path.write_text("outro autor")
                with patch.object(C, "evaluate", side_effect=evaluating), patch.object(C, "_atomic_replace", side_effect=replacing):
                    code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertEqual(path.read_text(), "outro autor")
                self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_snapshot_during_final_precondition_is_diagnostic(self):
        self.write(self.record())
        original = C.evaluate
        def evaluating(*args, **kwargs):
            result = original(*args, **kwargs)
            (self.root / "sdd/fifo").touch()
            (self.root / "sdd/fifo").unlink()
            os.mkfifo(self.root / "sdd/fifo")
            return result
        with patch.object(C, "evaluate", side_effect=evaluating):
            code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertIn("captura antes da gravação falhou", out)
        self.assertNotIn("Traceback", out)

    def test_directory_declaration_uses_component_boundary(self):
        directory = self.root / "sdd/specs"
        self.write(self.record())
        (directory / "novo.txt").write_text("nova norma")
        self.declare_paths(["sdd/spec"])
        self.assertIn("omitida", self.close("--declare", "--governance")[1])
        self.path.write_text(self.path.read_text().replace("`sdd/spec`", "`sdd/specs/`"))
        self.assertEqual(self.close("--declare", "--governance")[0], 0)


# Reutilizamos só os helpers do harness de fechamento, sem duplicar seus testes.
for name in dir(TC.Base):
    if name.startswith("test_"):
        setattr(CloseInventoryTests, name, None)

if __name__ == "__main__":
    unittest.main()
