#!/usr/bin/env python3
"""Contraprovas do gate terminal com materiais temporários, sem ler históricos de tasks."""
from __future__ import annotations

import hashlib
import importlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
TC = importlib.import_module("test_closure")
E = importlib.import_module("terminal_gate")


class TerminalGateTests(TC.Base):
    def setUp(self):
        super().setUp()
        self.condition = self.root / "external.txt"
        self.condition.write_text("host sem perfil externo disponível\n")
        self.i3 = ("| I-03 | `external.txt` | material | "
                   + hashlib.sha256(self.condition.read_bytes()).hexdigest() + " |\n")

    def terminal(self, state="bloqueada", *, covered="AC-02", reason="dependência externa"):
        text = self.record(obs2=TC.approved(TC.TV.AC2).replace("APPROVED", "REJECTED"))
        text = text.replace("- Estado: aberta", "- Estado: " + state)
        text = text.replace(TC.MARK, "- Estado final: " + state)
        text = text.replace("- Pendências: nenhuma", "- Pendências: AC-02")
        text = text.replace("\n\n| AC | Critério", "\n" + self.i3 + "\n| AC | Critério")
        return text + ("\n| Pendência | Tipo | Condição | Inputs | Retomada |\n|---|---|---|---|---|\n"
                       f"| {covered} | {reason} | perfil ausente no host observado | I-03 | disponibilizar perfil e revalidar |\n")

    def gate(self, text):
        return E.errors(self.root, self.path, text)

    def test_rejection_never_justifies_terminal_and_no_write(self):
        for state in ("incompleta", "bloqueada", "bloqueada: Ruff", "incompleta por Ruff"):
            with self.subTest(state=state):
                raw = self.terminal(state).split("\n| Pendência |")[0]
                before = self.write(raw)
                self.assertTrue(self.gate(self.path.read_text()))
                self.assertTrue(any("gate terminal:" in e for e in TC.V.task_errors(self.root, self.path, self.pattern)))
                for flags in ((), ("--declare",)):
                    code, out = self.close(*flags)
                    self.assertEqual(code, 1, out)
                    self.assertIn("etapa 2", out)
                    self.assertEqual(self.path.read_bytes(), before)
                with patch.object(TC.C, "candidate_text", side_effect=AssertionError("gate deve vir antes")):
                    self.assertEqual(self.close("--declare")[0], 1)

    def test_valid_impediment_is_not_acceptance(self):
        for kind in E.TYPES:
            raw = self.terminal(reason=kind)
            self.write(raw)
            self.assertEqual(self.gate(self.path.read_text()), [])
            self.assertFalse([e for e in TC.V.task_errors(self.root, self.path, self.pattern) if "gate terminal:" in e])
            self.assertEqual(self.close()[0], 1)
            self.assertEqual(self.close("--declare")[0], 1)

    def test_impediment_for_one_ac_cannot_hide_another(self):
        raw = self.terminal().replace(TC.approved(TC.TV.AC1), TC.approved(TC.TV.AC1).replace("APPROVED", "REJECTED"))
        errors = self.gate(raw)
        self.assertTrue(any("AC-01: pendência obrigatória sem impedimento próprio" in e for e in errors), errors)

    def test_stale_approved_ac_also_needs_own_impediment(self):
        (self.root / "src/f.py").write_text("f = 999\n")
        errors = self.gate(self.terminal())
        self.assertTrue(any("AC-01: pendência obrigatória" in e for e in errors), errors)

    def test_invalid_fields_inputs_and_fenced_rows(self):
        raw = self.terminal()
        cases = [raw.replace("dependência externa", "falha de teste"),
                 raw.replace("perfil ausente no host observado", "<condição>"),
                 raw.replace("disponibilizar perfil e revalidar", "—"),
                 raw.replace("| I-03 | disponibilizar", "| I-99 | disponibilizar"),
                 raw.replace("| I-03 | disponibilizar", "| comando digest | disponibilizar"),
                 raw.replace("\n| Pendência |", "\n```md\n| Pendência |") + "\n```\n",
                 raw.replace("\n| Pendência |", "\n<!--\n| Pendência |") + "\n-->\n",
                 raw + "| AC-02 | dependência externa | condição | I-03 | retomar |\n"]
        for text in cases:
            with self.subTest(text=text[-250:]):
                self.assertTrue(self.gate(text))
        self.condition.write_text("host mudou\n")
        self.assertTrue(any("I-03" in e for e in self.gate(raw)))
        self.condition.unlink()
        self.assertTrue(self.gate(raw))

    def test_missing_final_or_header_discrepancy_does_not_skip_gate(self):
        for raw in (self.terminal().replace("- Estado final: bloqueada", "- Estado final: aberta"),
                    self.terminal().replace("- Estado final: bloqueada", ""),
                    self.terminal().replace("- Estado: bloqueada", "- Estado: aberta"),
                    self.terminal() + "\n## Revisão r2 — 2026-12-04\n\nMotivo: esconder terminal\n"):
            with self.subTest(raw=raw[-200:]):
                self.assertTrue(self.gate(raw))

    def test_old_layer_evidence_and_table_are_not_inherited(self):
        raw = self.terminal() + "\n## Revisão r2 — 2026-12-04\n\n### 9. Fechamento\n\n- Pendências: AC-02\n- Estado final: bloqueada\n"
        self.assertTrue(self.gate(raw))
        raw += "\n| Pendência |" + self.terminal().partition("\n| Pendência |")[2]
        self.assertTrue(self.gate(raw))

    def test_current_derived_input_and_stale_dependency(self):
        raw = self.terminal()
        derived = "| I-04 | derivado `linhas:1-1` de I-03 | material | " + hashlib.sha256(self.condition.read_bytes()).hexdigest() + " |\n"
        raw = raw.replace(self.i3, self.i3 + derived).replace("| I-03 | disponibilizar", "| I-04 | disponibilizar")
        self.assertEqual(self.gate(raw), [])
        self.condition.write_text("host sem perfil externo disponível\nlinha adicionada\n")
        self.assertTrue(any("I-04" in e for e in self.gate(raw)), "dependência atual também é obrigatória")

    def test_duplicate_final_does_not_hide_terminal(self):
        raw = self.terminal().replace("- Estado: bloqueada", "- Estado: aberta")
        raw += "\n- Estado final: concluída\n"
        self.assertTrue(any("Estado final" in e for e in self.gate(raw)))

    def test_extra_pending_obligation_requires_own_row(self):
        raw = self.terminal().replace("- Pendências: AC-02", "- Pendências: AC-02, P-01")
        self.assertTrue(any("P-01: pendência obrigatória" in e for e in self.gate(raw)))
        raw += "| P-01 | autorização ausente | publicação não autorizada | I-03 | obter autorização explícita |\n"
        self.assertEqual(self.gate(raw), [])

    def test_additional_pending_with_all_acs_approved_cannot_be_declared(self):
        raw = self.terminal().replace("REJECTED", "APPROVED")
        raw = raw.replace("- Pendências: AC-02", "- Pendências: P-01").replace("| AC-02 | dependência", "| P-01 | dependência")
        self.assertEqual(self.gate(raw), [])
        for state in ("bloqueada", "aberta"):
            with self.subTest(state=state):
                text = raw.replace("- Estado: bloqueada", "- Estado: " + state)
                text = text.replace("- Estado final: bloqueada", "- Estado final: " + state)
                before = self.write(text)
                code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertEqual(self.path.read_bytes(), before)

    def test_explicit_pending_without_table_cannot_be_declared(self):
        for pending in ("P-01", "AC-01", "AC-01, P-02", "P-01,", "P-01; P-02", "AC-01; P-02"):
            with self.subTest(pending=pending):
                raw = self.record().replace("- Pendências: nenhuma", "- Pendências: " + pending)
                before = self.write(raw)
                candidate = TC.C.candidate_text(self.path.read_text())
                self.assertTrue(self.gate(candidate), "pendência explícita impede candidato concluído")
                for flags in ((), ("--declare",)):
                    code, out = self.close(*flags)
                    self.assertEqual(code, 1, out)
                    self.assertIn("impedimentos ativos não concedem conclusão", out)
                    self.assertEqual(self.path.read_bytes(), before)

    def test_free_historical_prose_is_not_an_explicit_pending_list(self):
        for pending in ("nenhuma", "auditoria externa pendente — AC-01 com aceite técnico vigente",
                        "P-01a é uma referência histórica livre", "AC-01_extra é texto livre"):
            with self.subTest(pending=pending):
                self.write(self.record().replace("- Pendências: nenhuma", "- Pendências: " + pending))
                code, out = self.close("--declare")
                self.assertEqual(code, 0, out)

    def test_pending_lists_in_old_layer_fence_or_comment_are_not_active(self):
        raw = self.record().replace("- Pendências: nenhuma", "- Pendências: P-01")
        raw += ("\n## Revisão r2 — 2026-12-04\n\n### 9. Fechamento\n"
                "\n- Pendências: nenhuma\n- Estado final: concluída\n"
                "\n```md\n- Pendências: AC-01\n```\n"
                "\n<!--\n- Pendências: P-02\n-->\n")
        self.assertEqual(self.gate(TC.C.candidate_text(raw)), [])

    def test_begin_revision_rejects_invalid_terminal_without_manifest_or_write(self):
        before = self.write(self.terminal().split("\n| Pendência |")[0])
        inventory = list((self.root / "sdd/tasks").rglob("*.json"))
        code, out = self.cli("begin-revision", "--task", TC.ID, "--reason", "retomar")
        self.assertEqual(code, 2, out)
        self.assertIn("gate terminal", out)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list((self.root / "sdd/tasks").rglob("*.json")), inventory)

    def drift_terminal(self, state="bloqueada"):
        """A reprovação tem seu próprio input; somente AC-01 depende do arquivo que muda."""
        return self.terminal(state).replace(
            TC.approved(TC.TV.AC2).replace("APPROVED", "REJECTED"),
            TC.approved(TC.TV.AC2, "I-03").replace("APPROVED", "REJECTED"))

    def assert_revision_reobserves_drift(self, raw, *, changes=None, expected=None, strict_target="AC-01: pendência obrigatória"):
        changes = {"src/f.py": "f = 999\n"} if changes is None else changes
        expected = {"AC-01": ["I-01"]} if expected is None else expected
        before = self.write(raw)
        self.assertEqual(self.gate(before.decode()), [])
        observations = TC.T.effective_observations(TC.T.parse(self.path))[0]
        inputs = TC.T.recorded_inputs(TC.T.parse(self.path))[0]
        for source, content in changes.items():
            (self.root / source).write_text(content)
        self.assertTrue(any(strict_target in e for e in self.gate(before.decode())))
        self.assertTrue(any("gate terminal:" in e for e in TC.V.task_errors(self.root, self.path, self.pattern)))
        for flags in ((), ("--declare",)):
            code, out = self.close(*flags)
            self.assertEqual(code, 1, out)
            self.assertEqual(self.path.read_bytes(), before)
        (self.root / "sdd/current.md").write_text("base atual da retomada\n")
        expected_base = TC.C.G.capture(self.root, TC.ID, "r2")
        code, out = self.cli("begin-revision", "--task", TC.ID, "--reason", "reobservar input alterado")
        self.assertEqual(code, 0, out)
        for ac, refs in expected.items():
            self.assertIn(ac, out)
            for ref in refs:
                self.assertIn(ref, out)
        after = self.path.read_bytes()
        historical = after.decode().partition("\n## Revisão r2")[0]
        self.assertEqual(E.layer_bytes("r1", historical), E.layer_bytes("r1", before.decode()))
        task = TC.T.parse(self.path)
        self.assertEqual(task.meta["Estado"], "aberta")
        self.assertEqual(TC.T.effective_observations(task)[0], observations)
        self.assertEqual(TC.T.recorded_inputs(task)[0], inputs)
        self.assertEqual(TC.C.G.current(self.root, TC.ID, after.decode())[1], expected_base)
        rows = TC.T.freshness(task, self.root)
        self.assertEqual(TC.T.dependents(task, rows), expected)
        for refs in expected.values():
            for ref in refs:
                self.assertEqual(next(r["status"] for r in rows if r["kind"] == "input" and r["id"] == ref), "stale")
        code, out = self.cli("evidence", "--task", TC.ID, "--check", "--require-all")
        self.assertEqual(code, 1, out)
        self.assertIn("ACs a reobservar: " + ", ".join(expected), out)
        for flags in ((), ("--declare",)):
            code, out = self.close(*flags)
            self.assertEqual(code, 1, out)
        self.assertEqual(self.path.read_bytes(), after)

    def test_begin_revision_allows_approved_input_drift_without_accepting_it(self):
        self.assert_revision_reobserves_drift(self.drift_terminal())

    def test_begin_revision_allows_justified_not_applicable_input_drift(self):
        raw = self.drift_terminal("incompleta").replace(
            TC.approved(TC.TV.AC1), TC.approved(TC.TV.AC1).replace("exit 0", "fora do escopo observado")
            .replace("APPROVED", "NOT APPLICABLE"))
        self.assert_revision_reobserves_drift(raw)

    def test_begin_revision_allows_changed_impediment_without_accepting_it(self):
        self.assert_revision_reobserves_drift(
            self.drift_terminal(), changes={"external.txt": "perfil agora disponível\n"},
            expected={"AC-02": ["I-03"]}, strict_target="AC-02: input I-03")

    def test_begin_revision_reports_changed_condition_without_observation_reference(self):
        before = self.write(self.terminal())
        self.condition.write_text("perfil agora disponível\n")
        self.assertEqual(TC.T.dependents(TC.T.parse(self.path), TC.T.freshness(TC.T.parse(self.path), self.root)), {})
        self.assertTrue(self.gate(before.decode()))
        code, out = self.cli("begin-revision", "--task", TC.ID, "--reason", "reobservar condição alterada")
        self.assertEqual(code, 0, out)
        self.assertIn("retomada  AC-02 ← I-03", out)
        historical = self.path.read_text().partition("\n## Revisão r2")[0]
        self.assertEqual(E.layer_bytes("r1", historical), E.layer_bytes("r1", before.decode()))
        self.assertEqual(self.close()[0], 1)

    def test_begin_revision_drift_exception_rejects_invalid_terminal_or_evidence_without_writes(self):
        raw = self.drift_terminal()
        cases = {
            "missing-table": raw.split("\n| Pendência |")[0],
            "declared-drift-without-row": raw.replace("- Pendências: AC-02", "- Pendências: AC-02, AC-01"),
            "omitted-original-rejection": raw.replace("- Pendências: AC-02", "- Pendências: P-01").replace("| AC-02 | dependência", "| P-01 | dependência"),
            "omitted-rejection": raw.replace(TC.approved(TC.TV.AC1), TC.approved(TC.TV.AC1).replace("APPROVED", "REJECTED")),
            "omitted-unverified": raw.replace(TC.approved(TC.TV.AC1), TC.approved(TC.TV.AC1).replace("APPROVED", "UNVERIFIED")),
            "unjustified-na": raw.replace(TC.approved(TC.TV.AC1), TC.approved(TC.TV.AC1).replace("exit 0", "—").replace("APPROVED", "NOT APPLICABLE")),
            "changed-criterion": raw.replace(TC.TV.AC1, TC.TV.AC1 + " alterado"),
            "invalid-criterion-hash": raw.replace(TC.TV.sha(TC.TV.AC1), "invalido"),
            "invalid-input-hash": raw.replace(self.src_sha, "invalido"),
            "unchecked-companion": raw.replace("`src/t.py` | oráculo", "digest sem caminho | oráculo"),
            "derived-input": raw.replace("`src/f.py` | material", "derivado `linhas:1-1` de I-02 | material"),
            "self-input": raw.replace("`src/f.py` | material", f"`sdd/tasks/{TC.ID}.md` | material"),
            "local-input": raw.replace("`src/f.py` | material", "`.local/input.txt` | material"),
            "symlink-parent": raw.replace("`src/f.py` | material", "`link-src/f.py` | material"),
            "symlink": raw,
            "missing-file": raw,
            "missing-impediment": raw.replace("`external.txt`", "`nonexistent.txt`"),
            "derived-impediment": raw.replace("`external.txt`", "derivado `linhas:1-1` de I-01"),
            "invalid-impediment-hash": raw.replace(hashlib.sha256(self.condition.read_bytes()).hexdigest(), "invalido"),
            "symlink-impediment": raw.replace("`external.txt`", "`linked-external.txt`"),
        }
        (self.root / ".local").mkdir(exist_ok=True)
        (self.root / ".local/input.txt").write_text("input alterado\n")
        (self.root / "link-src").symlink_to(self.root / "src", target_is_directory=True)
        (self.root / "linked-external.txt").symlink_to(self.condition)
        source = self.root / "src/f.py"
        for name, text in cases.items():
            with self.subTest(case=name):
                if source.is_symlink():
                    source.unlink()
                source.write_text("f = 999\n")
                self.condition.write_text("host sem perfil externo disponível\n")
                before = self.write(text)
                if name in {"symlink", "missing-file"}:
                    source.unlink()
                    if name == "symlink":
                        source.symlink_to(self.root / "src/t.py")
                inventory = sorted((self.root / "sdd/tasks").rglob("*.json"))
                code, out = self.cli("begin-revision", "--task", TC.ID, "--reason", "retomar")
                self.assertEqual(code, 2, out)
                self.assertIn("gate terminal", out)
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(sorted((self.root / "sdd/tasks").rglob("*.json")), inventory)

    def test_frozen_legacy_exact_identity_bytes_only_and_can_resume(self):
        raw = self.terminal().split("\n| Pendência |")[0]
        before = self.write(raw)
        data = E.layer_bytes("r1", before.decode())
        manifest = self.root / "terminal_legacy.json"
        manifest.write_text(json.dumps({"records": {TC.ID: {"r1": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}}}}))
        with patch.object(E, "LEGACY_PATH", manifest):
            self.assertEqual(self.gate(before.decode()), [])
            self.assertTrue(self.gate(before.decode().replace("REJECTED", "UNVERIFIED")))
            changed = before.decode().replace(TC.ID, "OTHER-20261124")
            self.assertTrue(E.errors(self.root, self.path.with_name("OTHER-20261124.md"), changed))
            self.assertTrue(self.gate(before.decode() + "\n## Revisão r2 — 2026-12-04\n### 9. Fechamento\n- Estado final: bloqueada\n"))
            code, out = self.cli("begin-revision", "--task", TC.ID, "--reason", "retomar correção")
            self.assertEqual(code, 0, out)
            self.assertEqual(TC.T.parse(self.path).meta["Estado"], "aberta")
            self.assertEqual(self.gate(self.path.read_text()), [])

    def test_removing_governance_marker_does_not_grant_legacy(self):
        self.write(self.terminal().split("\n| Pendência |")[0])
        raw = "\n".join(row for row in self.path.read_text().splitlines() if not row.startswith("- Base de governança:"))
        self.assertTrue(self.gate(raw))


if __name__ == "__main__":
    unittest.main()
