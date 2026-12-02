#!/usr/bin/env python3
"""Contrato público de `sddtask view`, com subprocessos reais e fixtures independentes."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "sddtask.py"
ID = "VIEW-20261201"
AC1 = "- AC-01: saída correta | método: leitura | esperado: texto conferido"
AC2 = "- AC-02: revisão documentada | método: inspeção | esperado: seção presente"
AC3 = "- AC-03: PENDENTE: Q-1"


def sha(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def inputs(*rows: str) -> str:
    return "| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n" + "\n".join(rows) + "\n\n"


def observations(*rows: str) -> str:
    return ("| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n"
            "|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n\n")


def obs(ac: str = AC1, refs: str = "I-1", state: str = "APPROVED", result: str = "conferido") -> str:
    return f"| {ac.split(':')[0][2:]} | `{sha(ac)}` | inspeção | {refs} | {result} | {state} |"


def record(evidence: str, *, declared: str = "r1", state: str = "aberta", criteria: str = AC1,
           extra: str = "") -> str:
    return f"""# {ID} — Visão de retomada

- Rota: Local — fixture
- Revisão atual: {declared}
- Estado: {state}

## 1. Prompt

### 4 - Critérios de Aceitação

{criteria}

## 8. Validação

{evidence}

## 9. Fechamento

- Pendências: revisão externa → sem sessão → provisionar
- Estado final: incompleta
{extra}
"""


class TaskViewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "sdd/tasks").mkdir(parents=True)
        self.path = self.root / f"sdd/tasks/{ID}.md"
        self.material = self.root / "material.md"
        self.material.write_text("primeira\nsegunda\n", encoding="utf-8")
        self.ev = inputs(f"| I-1 | `material.md` | material | `{sha(self.material.read_bytes())}` |")

    def put(self, text: str) -> None:
        self.path.write_text(text, encoding="utf-8")

    def cli(self, *args: str, target: str = ID, default_root: bool = False) -> subprocess.CompletedProcess:
        # Não depender de -B/env para a ausência de arquivos __pycache__ durante a consulta.
        env = dict(os.environ)
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        cmd = [sys.executable, str(CLI), "view", "--task", target]
        if not default_root:
            cmd += ["--root", str(self.root)]
        return subprocess.run(cmd + list(args), cwd=self.root, env=env, capture_output=True,
                              text=True, encoding="utf-8", timeout=15, check=False)

    def view(self, *args: str) -> dict:
        result = self.cli("--json", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def snapshot(self) -> dict:
        return {str(p.relative_to(self.root)): (p.stat().st_mode, p.read_bytes() if p.is_file() else None)
                for p in self.root.rglob("*")}

    def test_r1_json_has_recorded_state_current_criterion_and_initial_origin(self) -> None:
        self.put(record(self.ev + observations(obs())))
        view = self.view()
        self.assertEqual(view["schema_version"], 1)
        self.assertEqual(view["task"], {"id": ID, "title": "Visão de retomada",
                         "path": f"sdd/tasks/{ID}.md", "route": "Local — fixture", "recorded_state": "aberta",
                         "declared_revision": "r1", "observed_revision": "r1", "revision_matches": True})
        criterion = view["criteria"][0]
        self.assertEqual((criterion["text"], criterion["sha256"], criterion["recorded_state"]),
                         (AC1, sha(AC1), "APPROVED"))
        self.assertEqual(criterion["observation"]["origin"],
                         {"layer": "initial", "revision": "r1", "line": 21, "inherited": False})
        self.assertFalse(criterion["needs_reobservation"])
        self.assertEqual(view["pending"]["evidence_problems"], [])
        self.assertEqual([r["status"] for r in view["freshness"]], ["fresh", "fresh"])

    def test_r2_replaces_observation_and_inherits_other_ac(self) -> None:
        changed_ac = AC1.replace("saída correta", "saída revisada")
        revision = ("\n## Revisão r2 — 2026-12-01\n\n### 1. Prompt\n\n" + changed_ac
                    + "\n\n### 8. Validação\n\n" + inputs(
                        f"| I-2 | `material.md` | material | `{sha(self.material.read_bytes())}` |")
                    + observations(obs(changed_ac, "I-2", "REJECTED", "resultado da r2")))
        self.put(record(self.ev + observations(obs(), obs(AC2)), declared="r2",
                        criteria=f"{AC1}\n{AC2}", extra=revision))
        view = self.view()
        current, inherited = view["criteria"]
        self.assertEqual(current["text"], changed_ac)
        self.assertEqual(current["recorded_state"], "REJECTED")
        self.assertEqual(current["observation"]["Resultado observado"], "resultado da r2")
        self.assertEqual(current["observation"]["origin"]["revision"], "r2")
        self.assertFalse(current["observation"]["origin"]["inherited"])
        self.assertTrue(inherited["observation"]["origin"]["inherited"])
        self.assertEqual(inherited["observation"]["origin"]["revision"], "r1")
        self.assertTrue(view["closure"]["origin"]["inherited"])
        self.assertEqual(view["task"]["observed_revision"], "r2")
        self.assertIn("AC-01", view["pending"]["without_accepted_state"])

    def test_replaced_inputs_are_historical_and_not_read(self) -> None:
        revision = ("\n## Revisão r2 — agora\n\n### 8. Validação\n\n" + inputs(
            f"| I-2 | `material.md` | material | `{sha(self.material.read_bytes())}` |")
            + observations(obs(refs="I-2")))
        old = inputs(f"| I-1 | `historico-ausente` | material | `{'0' * 64}` |")
        self.put(record(old + observations(obs()), declared="r2", extra=revision))
        view = self.view()
        self.assertEqual(next(r["status"] for r in view["freshness"] if r["id"] == "I-1"), "unreferenced")
        self.assertEqual(view["pending"]["evidence_problems"], [])

    def test_obsolete_fenced_and_commented_structures_do_not_replace_observation(self) -> None:
        fake = observations(obs(state="REJECTED", result="não vigente"))
        ev = (self.ev + observations(obs()) + "\n```md\n## Revisão r99 — falsa\n"
              "### 8. Validação\n" + fake + "```\n<!--\n## Revisão r98 — falsa\n-->\n"
              "### Observações obsoletas\n\n" + fake)
        self.put(record(ev))
        view = self.view()
        self.assertEqual(view["task"]["observed_revision"], "r1")
        self.assertEqual(view["criteria"][0]["recorded_state"], "APPROVED")
        self.assertEqual(view["pending"]["evidence_problems"], [])

    def test_stale_input_preserves_closed_state_and_reports_dependents(self) -> None:
        self.put(record(self.ev + observations(obs()), state="concluída"))
        self.material.write_text("alterado\n")
        view = self.view()
        self.assertEqual(view["task"]["recorded_state"], "concluída")
        self.assertEqual(view["criteria"][0]["recorded_state"], "APPROVED")
        self.assertTrue(view["criteria"][0]["needs_reobservation"])
        self.assertEqual(view["pending"]["dependents"], {"AC-01": ["I-1"]})
        row = next(r for r in view["freshness"] if r["kind"] == "input")
        self.assertEqual((row["status"], row["phase"]), ("stale", "pós-fechamento"))

    def test_missing_input_is_read_success_with_actionable_pending(self) -> None:
        self.put(record(self.ev + observations(obs())))
        self.material.unlink()
        view = self.view()
        self.assertEqual(view["pending"]["dependents"], {"AC-01": ["I-1"]})
        self.assertEqual(view["pending"]["evidence_problems"][0]["status"], "missing")

    def test_derived_input_uses_repeat_and_dependency_change_outside_excerpt(self) -> None:
        ev = self.ev + inputs(f"| I-2 | derivado `linhas:1-1` de I-1 | material | `{sha('primeira\n')}` |")
        self.put(record(ev + observations(obs(refs="I-2"))))
        self.material.write_text("primeira\nfora do trecho alterado\n")
        view = self.view()
        statuses = {r["id"]: r["status"] for r in view["freshness"] if r["kind"] == "input"}
        self.assertEqual(statuses, {"I-1": "dependency-changed", "I-2": "repeated"})
        self.assertEqual(view["pending"]["dependents"], {})
        self.assertEqual(view["pending"]["evidence_problems"], [])

    def test_no_observation_and_pending_question_are_explicit(self) -> None:
        self.put(record("", criteria=f"{AC1}\n{AC3}"))
        view = self.view()
        self.assertEqual(view["pending"]["unobserved"], ["AC-01", "AC-03"])
        self.assertEqual(view["pending"]["questions"], [{"criterion": "AC-03", "question": "Q-1"}])
        self.assertEqual([c["recorded_state"] for c in view["criteria"]], ["UNVERIFIED", "UNVERIFIED"])
        self.assertTrue(all(c["observation"] is None for c in view["criteria"]))
        self.assertTrue(all(c["needs_reobservation"] for c in view["criteria"]))

    def test_changed_criterion_preserves_observation_and_identifies_reobservation(self) -> None:
        revision = "\n## Revisão r2 — agora\n\n### 1. Prompt\n\n" + AC1.replace("correta", "alterada")
        self.put(record(self.ev + observations(obs()), declared="r2", extra=revision))
        view = self.view()
        self.assertEqual(view["pending"]["dependents"], {"AC-01": ["AC-01"]})
        self.assertEqual(view["criteria"][0]["freshness"][0]["status"], "stale")
        self.assertTrue(view["criteria"][0]["observation"]["origin"]["inherited"])

    def test_declared_revision_divergence_and_latest_closure_are_visible(self) -> None:
        revision = "\n## Revisão r2 — agora\n\n### 9. Fechamento\n\n- Pendências: nova condição\n"
        self.put(record(self.ev + observations(obs()), declared="r3", extra=revision))
        view = self.view()
        self.assertEqual(view["task"]["observed_revision"], "r2")
        self.assertFalse(view["task"]["revision_matches"])
        self.assertEqual(view["closure"]["origin"]["revision"], "r2")
        self.assertIn("- Pendências: nova condição", view["closure"]["lines"])
        self.assertNotIn("- Estado final: incompleta", view["closure"]["lines"])

    def test_human_default_root_has_context_freshness_pending_and_closure(self) -> None:
        self.put(record(self.ev + observations(obs()), criteria=f"{AC1}\n{AC3}"))
        result = self.cli(default_root=True)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        for text in (ID, "Revisão declarada: r1; camada observada: r1", "Estado registrado: aberta",
                     "UNVERIFIED — sem observação", "bytes conferidos 1", "AC-03 → Q-1",
                     "Pendências da última seção 9", "revisão externa → sem sessão → provisionar"):
            self.assertIn(text, result.stdout)

    def test_view_creates_no_files_and_does_not_execute_cited_commands(self) -> None:
        malicious = f"saída de `touch {self.root / 'executado'}`"
        ev = self.ev + inputs(f"| I-2 | {malicious} | oráculo | `{'a' * 64}` |")
        self.put(record(ev + observations(obs(refs="I-1, I-2"))))
        before = self.snapshot()
        self.view()
        self.cli()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.root / "executado").exists())

    def test_control_characters_are_escaped_in_human_output_and_roundtrip_json(self) -> None:
        self.put(record(self.ev + observations(obs(result="texto\x1b[31m"))))
        self.assertEqual(self.view()["criteria"][0]["observation"]["Resultado observado"], "texto\x1b[31m")
        result = self.cli()
        self.assertNotIn("\x1b", result.stdout)
        self.assertIn("texto\\x1b[31m", result.stdout)

    def test_duplicate_observation_is_explicit_problem_without_new_verdict(self) -> None:
        self.put(record(self.ev + observations(obs(), obs(state="REJECTED"))))
        view = self.view()
        self.assertEqual(view["criteria"][0]["recorded_state"], "APPROVED")
        self.assertTrue(view["criteria"][0]["needs_reobservation"])
        self.assertTrue(any(p["kind"] == "duplicate-observation" and p["status"] == "duplicate"
                            for p in view["pending"]["evidence_problems"]))
        self.assertIn("duplicate-observation AC-01: duplicate", self.cli().stdout)

    def test_observation_missing_hash_column_is_reported_not_rejected_as_read_error(self) -> None:
        incomplete = "| AC | Estado |\n|---|---|\n| AC-01 | APPROVED |\n"
        self.put(record(self.ev + incomplete))
        view = self.view()
        problems = {p["status"] for p in view["pending"]["evidence_problems"]}
        self.assertEqual(problems, {"malformed", "no-inputs", "unobserved"})
        self.assertTrue(view["criteria"][0]["needs_reobservation"])
        self.assertEqual(view["criteria"][0]["recorded_state"], "APPROVED")

    def test_digest_only_observation_needs_reobservation_despite_current_criterion(self) -> None:
        ev = inputs(f"| I-1 | saída de comando citado | oráculo | `{'a' * 64}` |")
        self.put(record(ev + observations(obs())))
        view = self.view()
        self.assertEqual(view["criteria"][0]["freshness"][0]["status"], "fresh")
        self.assertTrue(view["criteria"][0]["needs_reobservation"])
        self.assertTrue(any(p["status"] == "no-checked-input" for p in view["pending"]["evidence_problems"]))

    def test_empty_latest_closure_retains_its_revision_origin(self) -> None:
        self.put(record(self.ev + observations(obs()), declared="r2",
                        extra="\n## Revisão r2 — agora\n\n### 9. Fechamento"))
        view = self.view()
        self.assertEqual(view["closure"]["origin"]["revision"], "r2")
        self.assertTrue(all(not line for line in view["closure"]["lines"]))

    def test_error_uses_stderr_exit2_and_empty_stdout(self) -> None:
        for target in ("INEXISTENTE-20261201", "../escape"):
            with self.subTest(target=target):
                result = self.cli("--json", target=target)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertTrue(result.stderr)
        self.path.write_bytes(b"\xff")
        result = self.cli("--json")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("erro de leitura", result.stderr)
        self.put("texto sem cabeçalho")
        result = self.cli()
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("sem cabeçalho", result.stderr)

    def test_help_and_invalid_arguments(self) -> None:
        help_result = self.cli("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("schema_version=1", help_result.stdout)
        self.assertIn("Exit 0", help_result.stdout)
        result = self.cli("--write")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("--write", result.stderr)


if __name__ == "__main__":
    unittest.main()
