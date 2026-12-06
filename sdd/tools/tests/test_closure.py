#!/usr/bin/env python3
"""Testes do fechamento por task (sdd/tools/closure.py, `sddtask.py close`). Stdlib apenas.

Um caso por condição de aceite ou rejeição (SDD-FECHAMENTO-20261128, AC-01 a AC-04, AC-07 e,
na revisão r2, AC-09 a AC-14, e na r3, AC-12 e AC-15),
sobre a fixture de test_validate (workflow real copiado para a raiz temporária). O exit e as
linhas `FAIL`/`OK` por bloco e alvo são o oráculo; o arquivo é relido do disco.
"""
from __future__ import annotations

import contextlib
import importlib
import io
import os
import re
import shutil
import stat
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
REPO = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
T = importlib.import_module("sddtask")
V = importlib.import_module("validate")
C = importlib.import_module("closure")
TV = importlib.import_module("test_validate")  # módulo, não a classe: a descoberta não repete a suíte
TG = importlib.import_module("test_visual_gate")

ID = "FIX-20261124"
MARK = "- Estado final: <concluída | incompleta | bloqueada>"
OPEN9 = TV.ValidatorTests.FULL9.replace("- Estado final: concluída", MARK)
PLACEHOLDER_RE = re.compile(r"<(?!!--)[^<>\n]+>")  # mesma regex de marcadores do piloto (metricas.py.txt)


def approved(ac: str, inputs: str = "I-01, I-02") -> str:
    return f"| {ac[2:7]} | `{TV.sha(ac)}` | unittest | {inputs} | exit 0 | APPROVED |"


def passing_runner(argv, cwd):
    return 0, "PASS\n"


class Base(TV.ValidatorTests):
    def setUp(self) -> None:
        super().setUp()
        self.path = self.root / f"sdd/tasks/{ID}.md"
        self.inventory_base = C.G.capture(self.root, ID, "r1")
        self.inventory_ref = None

    def record(self, *, obs2: str | None = None, **kw) -> str:
        obs = approved(TV.AC1) + "\n" + (approved(TV.AC2) if obs2 is None else obs2)
        kw.setdefault("obs", obs.rstrip("\n"))
        kw.setdefault("section9", OPEN9)
        return TV.task(self.src_sha, oracle_sha=self.t_sha, **kw)

    def write(self, text: str) -> bytes:
        if not C.G.refs(text, "Base"):
            if self.inventory_ref is None:
                self.inventory_ref = C.G.save(self.root, self.inventory_base, "base")
            text = text.replace("- Estado:", C.G.line("Base", self.inventory_ref) + "\n- Estado:", 1)
        self.path.write_text(text)
        return self.path.read_bytes()

    def close(self, *args: str, path: Path | None = None, runner=passing_runner) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = C.main_close(self.root, path or self.path, mode="declare" if "--declare" in args else "check",
                                governance="--governance" in args, runner=runner)
        return code, out.getvalue()

    def cli(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = T.main([*args[:1], "--root", str(self.root), *args[1:]])
        return code, out.getvalue()

    def fail_lines(self, out: str, block: str) -> list[str]:
        return [line for line in out.splitlines() if line.startswith(f"{block:<11} FAIL ")]

    def assert_analysis_resume(self, resume: str) -> None:
        self.assertTrue(resume.startswith("retornar à análise (workflow, etapa 2)"), resume)
        self.assertIn("replanejar, executar, testar e validar em nova sessão", resume)
        self.assertIn("bloqueio com condição de retomada", resume)
        self.assertLess(resume.index("análise"), resume.index("reobservar"), resume)

    def assertFail(self, out: str, block: str, target: str, fragment: str = "") -> None:
        lines = [line for line in self.fail_lines(out, block) if line[17:].startswith(target) and fragment in line]
        self.assertTrue(lines, f"esperado {block} FAIL {target} '{fragment}' em:\n{out}")


# Herança reutiliza setUp e helpers; não registrar outra cópia dos testes de test_validate.
for _name in list(TV.ValidatorTests.__dict__):
    if _name.startswith("test_"):
        setattr(Base, _name, None)


class VerdictTests(Base):
    """AC-01: exit 0 só com todos os ACs aceitos e observação atual; um caso por condição."""

    def test_all_accepted_closes(self) -> None:
        self.write(self.record())
        code, out = self.close("--declare")
        self.assertEqual(code, 0, out)
        text = self.path.read_text()
        self.assertIn("- Estado: concluída\n", text)
        self.assertTrue(text.rstrip().endswith("- Estado final: concluída"), text[-200:])
        code, out = self.close()
        self.assertEqual(code, 0, out)
        self.assertIn("veredito 2/2 aceitos", out)
        self.assertEqual(V.task_errors(self.root, self.path, self.pattern), [])

    def test_not_applicable_with_reason_is_accepted(self) -> None:
        na = f"| AC-02 | `{TV.sha(TV.AC2)}` | leitura do escopo | — | g() removida do escopo pelo usuário | NOT APPLICABLE |"
        self.write(self.record(obs2=na))
        code, out = self.close("--declare")
        self.assertEqual(code, 0, out)
        self.assertIn("NOT APPLICABLE com motivo", out)

    def test_not_applicable_without_reason_is_rejected(self) -> None:
        na = f"| AC-02 | `{TV.sha(TV.AC2)}` | leitura | — | — | NOT APPLICABLE |"
        before = self.write(self.record(obs2=na))
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertFail(out, "veredito", "AC-02", "NOT APPLICABLE sem motivo")
        self.assertEqual(self.path.read_bytes(), before, "declaração recusada não escreve")

    def test_missing_observation_is_rejected(self) -> None:
        self.write(self.record(obs2=""))
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertFail(out, "veredito", "AC-02", "sem observação vigente")

    def test_unverified_rejected_inconclusive_are_rejected(self) -> None:
        for state in ("UNVERIFIED", "REJECTED", "INCONCLUSIVE"):
            with self.subTest(state=state):
                row = approved(TV.AC2).replace("| APPROVED |", f"| {state} |")
                before = self.write(self.record(obs2=row))
                code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertFail(out, "veredito", "AC-02", state)
                self.assertIn("retornar à análise (workflow, etapa 2) e replanejar, executar, testar e validar "
                              "em nova sessão, ou registrar bloqueio com condição de retomada", out)
                self.assertNotIn("corrigir na etapa 7 e reobservar", out)
                self.assertEqual(self.path.read_bytes(), before)
                # Contraprova (A03): o gate anterior aceita o mesmo registro com hashes atuais.
                code, out = self.cli("evidence", "--task", ID, "--check", "--require-all")
                self.assertEqual(code, 0, out)

    def test_pending_criterion_is_rejected(self) -> None:
        pend = "- AC-02: limite de g() | PENDENTE: Q-1"
        self.write(self.record(ac2=pend, obs2="", questions="| Q-1 | Qual limite? | — | AC-02 |"))
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertFail(out, "veredito", "AC-02", "pendente de Q-1")

    def test_stale_input_is_rejected_even_after_conclusion(self) -> None:
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        (self.root / "src/f.py").write_text("f = 3\n")
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertFail(out, "observação", "AC-01→I-01", "input I-01 stale")
        self.assertEqual(V.task_errors(self.root, self.path, self.pattern), [],
                         "validate.py tolera o drift pós-fechamento; o close aponta a retomada")

    def test_layout_without_proof_is_rejected(self) -> None:
        text = self.record().replace("- Impacto de layout: não — fixture de lógica sem superfície renderizada",
                                     "- Impacto de layout: sim — tela X\n- ACs visuais: AC-01")
        before = self.write(text)
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertFail(out, "observação", "AC-01", "gate visual")
        self.assertEqual(self.path.read_bytes(), before)

    def test_unhashed_cells_point_to_evidence_and_are_not_written(self) -> None:
        text = self.record().replace(f"`{self.src_sha}`", "`<64 hex>`").replace(f"`{TV.sha(TV.AC1)}`", "`<64 hex>`")
        before = self.write(text)
        for args in (("--declare",), ()):
            with self.subTest(args=args):
                code, out = self.close(*args)
                self.assertEqual(code, 1, out)
                self.assertFail(out, "observação", "AC-01", "malformed")
                self.assertIn("evidence --task", out)
                self.assertEqual(self.path.read_bytes(), before, "close não grava hashes")


class DiagnosticTests(Base):
    """AC-02: blocos estrutura, observação e veredito com alvo e retomada; outra task separada."""

    def test_blocks_targets_and_resume(self) -> None:
        section9 = OPEN9.replace("- Pendências: nenhuma", "- Pendências:")
        self.write(self.record(section9=section9, obs2=approved(TV.AC2).replace("APPROVED", "UNVERIFIED")))
        (self.root / "src/f.py").write_text("f = 3\n")
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "seção 9", "Pendências")
        self.assertFail(out, "observação", "AC-01→I-01", "stale")
        self.assertFail(out, "veredito", "AC-02", "UNVERIFIED")
        self.assertFail(out, "estrutura", "registro", "estado persistido 'aberta'")
        blocks = [line[:11].strip() for line in out.splitlines() if line[:11].strip() in C.BLOCKS]
        order = [C.BLOCKS.index(b) for b in blocks]
        self.assertEqual(order, sorted(order), out)
        for line in out.splitlines():
            if " FAIL " in line[:17]:
                target, _, resume = line[17:].partition(" → retomada: ")
                self.assertTrue(target.split()[0] and resume.strip(), line)

    def resume(self, out: str, block: str, target: str, fragment: str) -> str:
        self.assertFail(out, block, target, fragment)
        line = next(line for line in self.fail_lines(out, block) if line[17:].startswith(target) and fragment in line)
        return line.partition(" → retomada: ")[2]

    def test_closed_task_resume_opens_revision(self) -> None:
        """Task corrente já fechada: retomada em `## Revisão rN`, linhas antigas como estão."""
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        before = self.path.read_bytes()
        (self.root / "src/f.py").write_text("f = 3\n")
        code, out = self.close()
        self.assertEqual(code, 1, out)
        resume = self.resume(out, "observação", "AC-01→I-01", "alterado após o fechamento")
        self.assert_analysis_resume(resume)
        self.assertIn("## Revisão rN — <data>", resume)
        self.assertIn("novos I-n", resume)
        self.assertIn("as linhas antigas ficam como estão", resume)
        self.assertNotIn("obsoletas", resume)
        self.assertEqual(self.path.read_bytes(), before)
        (self.root / "src/f.py").unlink()
        code, out = self.close()
        self.assertEqual(code, 1, out)
        resume = self.resume(out, "observação", "AC-01→I-01", "missing")
        self.assert_analysis_resume(resume)
        self.assertIn("restaurar o arquivo", resume)
        self.assertIn("## Revisão rN", resume)
        self.assertEqual(self.path.read_bytes(), before)

    def test_open_task_resume_keeps_obsolete_subsection(self) -> None:
        """Antes do fechamento, observação substituída vai para `### … (obsoletas)` (GOV-05)."""
        before = self.write(self.record())
        (self.root / "src/f.py").write_text("f = 3\n")
        for args in ((), ("--declare",)):
            with self.subTest(args=args):
                code, out = self.close(*args)
                self.assertEqual(code, 1, out)
                resume = self.resume(out, "observação", "AC-01→I-01", "stale")
                self.assert_analysis_resume(resume)
                self.assertIn("(obsoletas)", resume)
                self.assertNotIn("Revisão", resume)
                self.assertEqual(self.path.read_bytes(), before)
        (self.root / "src/f.py").unlink()
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        resume = self.resume(out, "observação", "AC-01→I-01", "missing")
        self.assert_analysis_resume(resume)
        self.assertIn("restaurar o arquivo", resume)
        self.assertNotIn("Revisão", resume)
        self.assertEqual(self.path.read_bytes(), before)

    def test_unchecked_inputs_resume_requires_analysis(self) -> None:
        text = self.record().replace("`src/f.py` | material", "saída sem conferência | material")
        text = text.replace("`src/t.py` | oráculo", "oráculo sem conferência | oráculo")
        before = self.write(text)
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        resume = self.resume(out, "observação", "AC-01", "no-checked-input")
        self.assert_analysis_resume(resume)
        self.assertIn("citar input conferido", resume)
        self.assertEqual(self.path.read_bytes(), before)

    def test_fixable_failure_suggests_fix_before_hand_mark(self) -> None:
        """Falha corrigível (hashes vazios): corrigir e repetir `--declare` antes de marcar à mão."""
        text = self.record().replace(f"`{self.src_sha}`", "`<64 hex>`")
        before = self.write(text)
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertIn(f"evidence --task {ID} --write", self.resume(out, "observação", "AC-01→I-01", "malformed"))
        resume = self.resume(out, "estrutura", "registro", "estado persistido 'aberta'")
        self.assertTrue(resume.startswith("corrigir"), resume)
        self.assertIn(f"close --task {ID} --declare", resume)
        self.assertLess(resume.index("corrigir"), resume.index("impedimento externo"), resume)
        self.assertIn("por pendência, com condição, input atual e retomada", resume)
        self.assertIn("gate terminal", resume)
        self.assertEqual(self.path.read_bytes(), before)

    def historical(self, *, state: str = "concluída", section9: str = TV.ValidatorTests.FULL9, broken: bool = False,
                   tid: str = "HIST-20261120") -> Path:
        h = self.root / "src/h.py"
        h.write_text("h = 1\n")
        text = self.record(state=state, section9=section9).replace(f"# {ID} —", f"# {tid} —")
        text = text.replace(f"| I-01 | `src/f.py` | material | `{self.src_sha}` |",
                            f"| I-01 | `src/h.py` | material | `{TV.sha(h.read_bytes())}` |")
        if broken:
            text = text.replace("## 2. Esclarecimentos\n", "")
        path = self.root / f"sdd/tasks/{tid}.md"
        path.write_text(text)
        return path

    def test_historical_drift_is_not_current_failure(self) -> None:
        hist = self.historical()
        self.assertEqual(V.task_errors(self.root, hist, self.pattern), [])
        (self.root / "src/h.py").write_text("h = 2\n")
        self.write(self.record())
        code, out = self.close("--declare")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"outra task +INFO HIST-20261120 +I-01 stale \(AC-01, AC-02\) → retomada: reobservar")
        self.assertEqual(self.close()[0], 0)
        code, out = self.close(path=hist)
        self.assertEqual(code, 1, out)
        self.assertFail(out, "observação", "AC-01→I-01", "stale")

    def test_governance_classifies_other_tasks(self) -> None:
        self.historical(broken=True)
        self.historical(state="aberta", section9="- Estado final: aberta", broken=True, tid="OPEN-20261125")
        calls = []

        def runner(argv, cwd):
            calls.append(argv)
            if argv[2].endswith("validate.py"):
                return 1, "FAIL: sdd/tasks/OPEN-20261125.md: seções ausentes: ## 2.\n1 falha(s).\n"
            if argv[2].endswith("check-ox.py"):
                return 1, ("FAIL: SDD: sdd/tasks/OPEN-20261125.md: seções ausentes: ## 2.\n"
                           "FAIL: SDD: sdd/tasks/HIST-20261120.md: seções ausentes: ## 2.\n"
                           "FAIL: AGENTS.md: link quebrado sdd/x.md\n")
            return 1, "Resultado: executados=3, falhas=1\nFalha: test_x.T.test_y\n"

        self.write(self.record())
        code, out = self.close("--declare", "--governance", runner=runner)
        self.assertEqual(code, 1, out)
        self.assertEqual([Path(a[2]).name for a in calls], ["validate.py", "check-ox.py", "run-tests.py"])
        self.assertEqual(calls[0][-2:], ["--root", str(self.root)])
        self.assertEqual(calls[1][-2:], ["--root", str(self.root)])
        self.assertFail(out, "estrutura", "validate.py", "exit 1: só linhas de registros de task")
        self.assertRegex(out, r"estrutura +INFO validate\.py +sdd/tasks/OPEN-20261125\.md: seções ausentes",
                         "linha de task do validate.py vira diagnóstico com o registro de origem (D-14)")
        self.assertRegex(out, r"estrutura +INFO validate\.py +exit 1: ")
        self.assertFail(out, "estrutura", "check-ox.py", "AGENTS.md: link quebrado")
        self.assertFail(out, "estrutura", "run-tests.py", "Falha: test_x.T.test_y")
        self.assertFail(out, "outra task", "HIST-20261120", "seções ausentes")
        self.assertRegex(out, r"outra task +INFO OPEN-20261125 +registro aberto com \d+ falha")
        self.assertRegex(out, r"estrutura +INFO check-ox\.py +SDD: sdd/tasks/OPEN-20261125\.md: ")
        self.assertIn("- Estado: aberta", self.path.read_text())
        (self.root / "sdd/tasks/HIST-20261120.md").unlink()
        code, out = self.close("--declare", "--governance")
        self.assertEqual(code, 0, out)

    def test_governance_guard_from_section_7(self) -> None:
        table = ("| Item | Arquivos alterados | Teste executado | Exit | Observação |\n|---|---|---|---|---|\n"
                 "| T-01 | `sdd/tasks/FIX-20261124/log.txt`, `{}` | unittest | 0 | — |")
        for rel, guarded in (("src/f.py", False), ("sdd/tools/validate.py", True), ("tools/governance/x.py", True),
                             ("AGENTS.md", True), (".codex/config.toml", True)):
            with self.subTest(rel=rel):
                self.write(self.record().replace("## 7. Execução\n\nnada", "## 7. Execução\n\n" + table.format(rel)))
                code, out = self.close("--declare")
                self.assertEqual(code, 1 if guarded else 0, out)
                if guarded:
                    self.assertFail(out, "estrutura", "governança", rel)
                    code, out = self.close("--declare", "--governance")
                    self.assertEqual(code, 0, out)


class PersistenceTests(Base):
    """AC-03: escrita de hashes, declaração e verificação separadas; falha não deixa `concluída`."""

    def leftovers(self) -> list[str]:
        return [p.name for p in (self.root / "sdd/tasks").iterdir() if ".closing-" in p.name]

    def test_failure_on_replace_leaves_original(self) -> None:
        before = self.write(self.record())
        with patch.object(T.os, "replace", side_effect=OSError("disco cheio")):
            code, out = self.close("--declare")
        self.assertEqual(code, 2, out)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.leftovers(), [])

    def test_failed_recheck_restores_original(self) -> None:
        before = self.write(self.record())
        real = C.evaluate
        calls = []

        def second_fails(*a, **kw):
            calls.append(kw.get("text"))
            if len(calls) == 2:
                self.assertIn("- Estado: concluída", self.path.read_text(), "a releitura vê o disco gravado")
                return [C.Finding("observação", "FAIL", "AC-01", "falha injetada", "x")]
            return real(*a, **kw)

        with patch.object(C, "evaluate", side_effect=second_fails):
            code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertIsNone(calls[1], "a reverificação lê o disco, não o candidato")
        self.assertIn("declaração revertida", out)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertNotIn("Estado: concluída", self.path.read_text())
        self.assertEqual(self.leftovers(), [])

    def test_concurrent_edit_is_not_overwritten(self) -> None:
        external = "# FIX-20261124 — edição de outro autor\n"
        real = C.evaluate
        with self.subTest("antes da troca"):
            self.write(self.record())

            def edit_during_first(*a, **kw):
                result = real(*a, **kw)
                self.path.write_text(external)
                return result

            with patch.object(C, "evaluate", side_effect=edit_during_first):
                code, out = self.close("--declare")
            self.assertEqual(code, 1, out)
            self.assertIn("nada escrito", out)
            self.assertEqual(self.path.read_text(), external)
        with self.subTest("depois da troca, antes da releitura"):
            self.write(self.record())
            real_replace = C._atomic_replace

            def replace_then_edit(path, data):
                real_replace(path, data)
                path.write_text(external)

            calls = []

            def recheck_fails(*a, **kw):
                calls.append(1)
                if len(calls) == 2:
                    return [C.Finding("observação", "FAIL", "AC-01", "falha injetada", "x")]
                return real(*a, **kw)

            with patch.object(C, "_atomic_replace", side_effect=replace_then_edit), \
                    patch.object(C, "evaluate", side_effect=recheck_fails):
                code, out = self.close("--declare")
            self.assertEqual(code, 1, out)
            self.assertIn("conflito", out)
            self.assertEqual(self.path.read_text(), external, "não restaura sobre trabalho mais novo (POL-05)")

    def test_check_reads_persisted_state(self) -> None:
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        text = self.path.read_text()
        self.path.write_text(text.replace(approved(TV.AC2), approved(TV.AC2).replace("APPROVED", "UNVERIFIED")))
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertFail(out, "veredito", "AC-02", "UNVERIFIED")
        self.path.write_text(text.replace("- Estado: concluída", "- Estado: aberta"))
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "registro", "estado persistido 'aberta'")
        self.assertIn("close --task FIX-20261124 --declare", out)

    def test_cli_entry_and_usage_errors(self) -> None:
        self.write(self.record())
        self.assertEqual(self.cli("close", "--task", ID)[0], 1, "aberta: check não aceita")
        self.assertEqual(self.cli("close", "--task", ID, "--declare")[0], 0)
        self.assertEqual(self.cli("close", "--task", ID)[0], 0)
        self.assertEqual(self.cli("close", "--task", "../x")[0], 2)
        self.assertEqual(self.cli("close", "--task", "NADA-20261124")[0], 2)
        with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stderr(io.StringIO()):
            T.main(["close", "--root", str(self.root), "--task", ID, "--check", "--declare"])
        self.assertEqual(ctx.exception.code, 2)


def _mode(path: Path) -> int:
    return stat.S_IMODE(os.stat(path).st_mode)


class GovernanceOnceTests(Base):
    """AC-10: os checks de governança rodam uma vez, na declaração; a releitura confere o persistido."""

    TABLE = ("| Item | Arquivos alterados | Teste executado | Exit | Observação |\n|---|---|---|---|---|\n"
             "| T-01 | `sdd/tools/validate.py` | unittest | 0 | — |")

    def governance_record(self) -> bytes:
        return self.write(self.record().replace("## 7. Execução\n\nnada", "## 7. Execução\n\n" + self.TABLE))

    def test_checks_run_once_and_reread_needs_no_option(self) -> None:
        before = self.governance_record()
        calls: list[str] = []

        def counting(argv, cwd):
            calls.append(Path(argv[2]).name)
            self.assertEqual(cwd, self.root)
            return 0, "PASS\n"

        code, out = self.close("--declare", runner=counting)
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "governança", "sdd/tools/validate.py")
        self.assertIn("--declare --governance", out)
        self.assertEqual(calls, [], "declaração recusada não roda checks")
        self.assertEqual(self.path.read_bytes(), before)
        code, out = self.close("--declare", "--governance", runner=counting)
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(calls), ["check-ox.py", "run-tests.py", "validate.py"], "uma execução de cada")
        for rel, tail in (("sdd/tools/validate.py", f" --root {self.root}"),
                          ("tools/governance/scripts/check-ox.py", f" --root {self.root}"),
                          ("tools/governance/scripts/run-tests.py", "")):
            self.assertRegex(out, rf"estrutura +INFO {re.escape(Path(rel).name)} +exit 0: "
                                  rf"\S*python\S* -B {re.escape(str(self.root / rel) + tail)}\n")
        self.assertIn("- Estado: concluída", self.path.read_text())
        code, out = self.close(runner=counting)
        self.assertEqual(code, 0, out)
        self.assertNotIn("governança", out)
        with patch.object(C.subprocess, "run", side_effect=AssertionError("checks repetidos na releitura")):
            code, out = self.cli("close", "--task", ID)
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(calls), ["check-ox.py", "run-tests.py", "validate.py"], "releitura não repete")

    def test_raw_exit_shown_and_judged(self) -> None:
        """Exit bruto de cada comando na saída; exit 1 só com linhas de registro de task também
        reprova (D-14), e essas linhas ficam como INFO com o registro de origem; exit fora de 0/1 e
        falha de `run-tests.py` reprovam."""
        before = self.governance_record()
        task_only = "FAIL: SDD: sdd/tasks/OUTRA-20261125.md: seções ausentes: ## 2.\n"
        cases = [
            ({"validate.py": (1, "FAIL: sdd/tasks/OUTRA-20261125.md: seções ausentes: ## 2.\n1 falha(s).\n"),
              "check-ox.py": (1, task_only), "run-tests.py": (0, "OK\n")}, 1,
             [("validate.py", "exit 1: só linhas de registros de task"),
              ("check-ox.py", "exit 1: só linhas de registros de task")]),
            ({"validate.py": (2, "erro de leitura: x\n"), "check-ox.py": (0, "PASS\n"),
              "run-tests.py": (5, "Resultado: executados=0\n")}, 1,
             [("validate.py", "exit 2 sem diagnóstico"), ("run-tests.py", "exit 5")]),
        ]
        for exits, expected, fails in cases:
            with self.subTest(exits={k: v[0] for k, v in exits.items()}):
                self.write(before.decode())
                code, out = self.close("--declare", "--governance", runner=lambda argv, cwd, *, exits=exits: exits[Path(argv[2]).name])
                self.assertEqual(code, expected, out)
                for name, (raw, _) in exits.items():
                    self.assertRegex(out, rf"estrutura +INFO {re.escape(name)} +exit {raw}: ")
                for name, fragment in fails:
                    self.assertFail(out, "estrutura", name, fragment)
                self.assertFalse([line for line in out.splitlines() if "OUTRA-20261125" in line and " FAIL " in line],
                                 "linha de outro registro não vira FAIL própria")
                if expected:
                    self.assertEqual(self.path.read_bytes(), before, "nada escrito")

    def test_any_nonzero_exit_refuses(self) -> None:
        """AC-13 (D-14): exit 1 de qualquer dos três checks recusa a declaração, inclusive quando as
        únicas linhas `FAIL:` vêm de outro registro de task, que ficam como INFO com a origem."""
        before = self.governance_record()
        outputs = {"validate.py": "FAIL: sdd/tasks/OUTRA-20261125.md: seções ausentes: ## 2.\n1 falha(s).\n",
                   "check-ox.py": "FAIL: SDD: sdd/tasks/OUTRA-20261125.md: seções ausentes: ## 2.\n",
                   "run-tests.py": "Resultado: executados=3, falhas=1\nFalha: test_x.T.test_y\n"}
        for failing in ("validate.py", "check-ox.py", "run-tests.py"):
            with self.subTest(falha=failing):
                self.write(before.decode())

                def runner(argv, cwd, failing=failing):
                    name = Path(argv[2]).name
                    return (1, outputs[name]) if name == failing else (0, "PASS\n")

                code, out = self.close("--declare", "--governance", runner=runner)
                self.assertEqual(code, 1, out)
                self.assertRegex(out, rf"estrutura +INFO {re.escape(failing)} +exit 1: ")
                self.assertFail(out, "estrutura", failing, "exit 1")
                if failing != "run-tests.py":
                    self.assertRegex(out, rf"estrutura +INFO {re.escape(failing)} +(SDD: )?sdd/tasks/OUTRA-20261125\.md: "
                                          r".* → retomada: diagnóstico de OUTRA-20261125")
                self.assertIn("declaração recusada; nada escrito", out)
                self.assertEqual(self.path.read_bytes(), before, "nada escrito, sem recibo")


class ReceiptTests(Base):
    """AC-12 (D-13): o recibo `- Declaração:` da declaração com `--governance` é exigido na
    releitura de registro de governança `concluída`; marcação à mão não passa."""

    TABLE = GovernanceOnceTests.TABLE
    governance_record = GovernanceOnceTests.governance_record

    def counting(self):
        calls: list[str] = []

        def runner(argv, cwd):
            calls.append(Path(argv[2]).name)
            return 0, "PASS\n"

        return calls, runner

    def receipt(self) -> str:
        return (f"- Declaração: close --declare --governance em {C.today()}; validate.py exit 0; "
                "check-ox.py exit 0; run-tests.py exit 0")

    def test_hand_marked_without_receipt_fails_both_commands(self) -> None:
        text = self.governance_record().decode()
        hand = text.replace("- Estado: aberta", "- Estado: concluída", 1).replace(MARK, "- Estado final: concluída")
        before = self.write(hand)
        calls, runner = self.counting()
        code, out = self.close(runner=runner)
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "governança", "sem recibo `- Declaração:`")
        self.assertIn(f"close --task {ID} --declare --governance", out)
        code, out = self.close("--declare", runner=runner)
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "governança", "seção 7 altera sdd/tools/validate.py")
        self.assertIn(f"close --task {ID} --declare --governance", out)
        self.assertEqual(calls, [], "nenhum check executado")
        self.assertEqual(self.path.read_bytes(), before, "nada escrito")
        code, out = self.close("--declare", "--governance", runner=runner)
        self.assertEqual(code, 0, out)
        self.assertIn(self.receipt() + "\n- Estado final: concluída", self.path.read_text())
        self.assertEqual(self.close(runner=runner)[0], 0)

    def test_normal_flow_writes_receipt_and_reread_runs_nothing(self) -> None:
        self.governance_record()
        calls, runner = self.counting()
        code, out = self.close("--declare", "--governance", runner=runner)
        self.assertEqual(code, 0, out)
        disk = self.path.read_text()
        self.assertEqual(disk.count("- Declaração: "), 1)
        self.assertIn(self.receipt() + "\n- Estado final: concluída", disk, "imediatamente antes de Estado final")
        self.assertIsNone(PLACEHOLDER_RE.search(self.receipt()), "sem marcador de template")
        self.assertEqual(V.task_errors(self.root, self.path, V.term_pattern(V.forbidden_terms(self.root))), [])
        calls.clear()
        code, out = self.close(runner=runner)
        self.assertEqual(code, 0, out)
        self.assertEqual(calls, [], "passo 4 não executa checks")
        with patch.object(C.subprocess, "run", side_effect=AssertionError("checks na releitura")):
            self.assertEqual(self.cli("close", "--task", ID)[0], 0)
        code, out = self.close("--declare", "--governance", runner=runner)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.path.read_text().count("- Declaração: "), 1, "nova declaração substitui o recibo")

    def test_receipt_removed_or_not_zero_fails_reread(self) -> None:
        self.governance_record()
        self.assertEqual(self.close("--declare", "--governance")[0], 0)
        text = self.path.read_text()
        for name, mutated in (("removido", text.replace(self.receipt() + "\n", "")),
                              ("exit 1", text.replace("run-tests.py exit 0", "run-tests.py exit 1"))):
            with self.subTest(recibo=name):
                self.path.write_text(mutated)
                code, out = self.close()
                self.assertEqual(code, 1, out)
                self.assertFail(out, "estrutura", "governança")
                self.assertIn("--declare --governance", out)

    def test_receipt_goes_to_last_closing_block(self) -> None:
        text = ("# X\n\n- Estado: concluída\n\n## 9. Fechamento\n\n- Pendências: nenhuma\n- Estado final: concluída\n\n"
                "## Revisão r2 — 2026-11-28\n\nMotivo: m\n\n### 9. Fechamento\n\n"
                "- Declaração: close --declare --governance em 2026-01-01; validate.py exit 0; check-ox.py exit 0; "
                "run-tests.py exit 0\n- Pendências: nenhuma\n- Estado final: concluída\n")
        out = C.with_receipt(text, {"validate.py": 0, "check-ox.py": 0, "run-tests.py": 0}, "2026-11-28")
        head, rev = out.split("## Revisão r2")
        self.assertNotIn("Declaração", head, "bloco anterior intacto")
        self.assertEqual(rev.count("- Declaração: "), 1, "recibo anterior do bloco substituído")
        self.assertIn("- Pendências: nenhuma\n- Declaração: close --declare --governance em 2026-11-28; "
                      "validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0\n- Estado final: concluída\n", rev)
        self.assertEqual(C._receipt(out, "X"), [])
        self.assertTrue(C._receipt(head, "X"), "recibo só em bloco anterior não conta")

    REVISION = ("\n## Revisão r2 — 2026-11-28\n\nMotivo: m\n\n### 7. Execução\n\n"
                "| Item | Arquivos alterados | Teste executado | Exit | Observação |\n|---|---|---|---|---|\n"
                "| T-01 | `sdd/tools/validate.py` | teste | 0 | revisão normativa |\n\n"
                "### 9. Fechamento\n\n- Pendências: nenhuma\n{}- Estado final: concluída\n")

    def test_valid_receipt_only_in_previous_block_fails_reread(self) -> None:
        """AC-12 (r3, D-17): recibo válido (três exits 0) só num bloco anterior ao último bloco de
        fechamento não vale; `close --task` sai 1 com a retomada `--declare --governance`. Controle:
        o mesmo recibo no último bloco sai 0, então a falha vem só do bloco do recibo."""
        self.governance_record()
        self.assertEqual(self.close("--declare", "--governance")[0], 0)
        declared = self.path.read_text()
        self.assertEqual(declared.count(self.receipt()), 1)
        snapshot = C.G.capture(self.root, ID, "r2")
        base = C.G.save(self.root, snapshot, "base")
        final = C.G.save(self.root, snapshot, "final")
        revision = self.REVISION.replace("Motivo: m\n", "Motivo: m\n" + C.G.line("Base", base) + "\n")
        revision = C.G.with_final(revision.format(""), final)
        self.path.write_text(declared + revision)
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertFail(out, "estrutura", "governança", "sem recibo `- Declaração:` no último bloco")
        fails = [line for block in C.BLOCKS for line in self.fail_lines(out, block)]
        self.assertEqual(len(fails), 1, f"única falha: o recibo\n{out}")
        self.assertIn(f"close --task {ID} --declare --governance", out)
        code, out = self.cli("close", "--task", ID)
        self.assertEqual(code, 1, out)
        # Controle: recibo no último bloco (e só nele) é aceito.
        self.path.write_text(declared.replace(self.receipt() + "\n", "")
                             + C.G.with_final(self.REVISION.replace("Motivo: m\n", "Motivo: m\n" + C.G.line("Base", base) + "\n").format(self.receipt() + "\n"), final))
        code, out = self.close()
        self.assertEqual(code, 0, out)


@unittest.skipIf(os.geteuid() == 0, "root lê arquivo com permissão 000")
class UnreadableInputTests(Base):
    """AC-15 (r3, D-16): input ilegível (permissão 000) na releitura vira diagnóstico, nunca exit 2
    nem traceback: de outro registro fechado, `outra task INFO` com registro e input, sem mudar o
    exit; da task corrente, falha `observação` com AC e input, exit 1."""

    historical = DiagnosticTests.historical

    def unreadable(self, rel: str):
        target = self.root / rel
        os.chmod(target, 0)

        def restore() -> None:  # tearDown remove a raiz antes das limpezas registradas
            with contextlib.suppress(FileNotFoundError):
                os.chmod(target, 0o644)

        self.addCleanup(restore)

    def proc(self, *args: str) -> tuple[int, str]:
        """CLI real em processo separado: traceback ou exit 2 apareceriam aqui."""
        r = subprocess.run([sys.executable, "-B", str(TOOLS / "sddtask.py"), *args[:1], "--root", str(self.root),
                            *args[1:]], capture_output=True, text=True, check=False)
        return r.returncode, r.stdout + r.stderr

    def assertNoCrash(self, code: int, out: str) -> None:
        self.assertNotEqual(code, 2, out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn("erro de leitura", out)

    def test_other_closed_task_input_is_info_and_keeps_exit(self) -> None:
        self.historical()
        self.write(self.record())
        self.unreadable("src/h.py")
        info = (r"outra task +INFO HIST-20261120 +I-01 unreadable \(AC-01, AC-02\) → retomada: restaurar a leitura "
                r"do input ou reobservar AC-01, AC-02 numa revisão rN de HIST-20261120 — leitura falhou: PermissionError")
        code, out = self.close("--declare")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, info)
        self.assertIn("- Estado: concluída", self.path.read_text())
        for code, out in (self.close(), self.cli("close", "--task", ID), self.proc("close", "--task", ID)):
            self.assertEqual(code, 0, out)
            self.assertRegex(out, info)
            self.assertNoCrash(code, out)
        self.assertEqual(self.fail_lines(out, "outra task"), [], "o aviso não falha a task corrente")
        # Com --governance, a leitura do outro registro fechado (V.task_errors) vira FAIL com a origem.
        code, out = self.close("--declare", "--governance")
        self.assertEqual(code, 1, out)
        self.assertNoCrash(code, out)
        self.assertFail(out, "outra task", "HIST-20261120", "com input I-01 unreadable")

    def test_other_task_read_error_becomes_finding(self) -> None:
        """Qualquer OSError restante na leitura de outro registro vira achado com a origem."""
        self.historical()
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        real_fresh, real_errors = T.freshness, V.task_errors

        def fresh(task, *a, **kw):
            if task.path.stem == "HIST-20261120":
                raise PermissionError(13, "negado (injetado)")
            return real_fresh(task, *a, **kw)

        def errors(root, p, *a, **kw):
            if p.stem == "HIST-20261120":
                raise PermissionError(13, "negado (injetado)")
            return real_errors(root, p, *a, **kw)

        with patch.object(T, "freshness", side_effect=fresh):
            code, out = self.close()
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"outra task +INFO HIST-20261120 +erro de leitura: PermissionError")
        with patch.object(V, "task_errors", side_effect=errors):
            code, out = self.close("--governance")
        self.assertEqual(code, 1, out)
        self.assertFail(out, "outra task", "HIST-20261120", "erro de leitura: PermissionError")

    def test_own_task_input_fails_observation(self) -> None:
        before = self.write(self.record())
        self.unreadable("src/f.py")
        code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertNoCrash(code, out)
        for target in ("AC-01→I-01", "AC-02→I-01"):
            self.assertFail(out, "observação", target, "input I-01 unreadable (leitura falhou: PermissionError")
            line = next(line for line in self.fail_lines(out, "observação") if line[17:].startswith(target))
            self.assert_analysis_resume(line.partition(" → retomada: ")[2])
        self.assertEqual(self.path.read_bytes(), before, "declaração recusada não escreve")
        os.chmod(self.root / "src/f.py", 0o644)
        self.assertEqual(self.close("--declare")[0], 0)
        os.chmod(self.root / "src/f.py", 0)
        for code, out in (self.close(), self.cli("close", "--task", ID), self.proc("close", "--task", ID)):
            self.assertEqual(code, 1, out)
            self.assertNoCrash(code, out)
            self.assertFail(out, "observação", "AC-01→I-01", "unreadable")
            self.assertIn("restaurar a leitura do arquivo", out)
            self.assertNotRegex(out, r"outra task +(INFO|FAIL)", "input da própria task não é outra task")


class InterruptAndParserTests(Base):
    """AC-14 (D-15): interrupção na releitura reverte antes de propagar; erro inesperado no passo 4
    sai 2 com diagnóstico e sem traceback."""

    def test_keyboard_interrupt_on_recheck_reverts_then_propagates(self) -> None:
        before = self.write(self.record())
        real = C.evaluate
        seen: list[str] = []

        def interrupt_recheck(*a, **kw):
            if kw.get("text") is None:
                seen.append(self.path.read_text())
                raise KeyboardInterrupt
            return real(*a, **kw)

        out = io.StringIO()
        with patch.object(C, "evaluate", side_effect=interrupt_recheck), self.assertRaises(KeyboardInterrupt), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            C.main_close(self.root, self.path, mode="declare")
        self.assertIn("- Estado: concluída", seen[0], "a interrupção vem depois da troca")
        self.assertEqual(self.path.read_bytes(), before, "disco volta aos bytes anteriores")
        self.assertIn("releitura interrompida: KeyboardInterrupt", out.getvalue())
        self.assertIn("declaração revertida", out.getvalue())
        self.assertEqual([p.name for p in (self.root / "sdd/tasks").iterdir() if ".closing-" in p.name], [])

    def test_system_exit_on_recheck_reverts_then_propagates(self) -> None:
        before = self.write(self.record())
        real = C.evaluate

        def recheck(*args, **kwargs):
            if kwargs.get("text") is None:
                raise SystemExit(7)
            return real(*args, **kwargs)

        with patch.object(C, "evaluate", side_effect=recheck), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                C.declare(self.root, self.path)
        self.assertEqual(caught.exception.code, 7)
        self.assertEqual(self.path.read_bytes(), before)

    def test_unexpected_translation_preserves_cause(self) -> None:
        cause = ValueError("falha de parser")
        with patch.object(T, "parse", side_effect=cause):
            with self.assertRaises(C.ClosureError) as caught:
                C._checked(T.parse, self.path)
        self.assertIs(caught.exception.__cause__, cause)

    def test_post_write_reporting_error_does_not_claim_nothing_written(self) -> None:
        self.write(self.record())
        output = io.StringIO()
        with patch.object(C, "report", side_effect=ValueError("saída indisponível")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            with self.assertRaisesRegex(ValueError, "saída indisponível"):
                C.declare(self.root, self.path)
        self.assertIn("- Estado: concluída", self.path.read_text())
        self.assertNotIn("nada escrito", output.getvalue())

    def test_parser_error_exits_2_without_traceback(self) -> None:
        self.write(self.record())
        self.assertEqual(self.close("--declare")[0], 0)
        for args in ((), ("--declare",)):
            with self.subTest(args=args):
                before = self.path.read_bytes()
                with patch.object(T, "parse", side_effect=ValueError("falha injetada no parser")):
                    code, out = self.close(*args)
                self.assertEqual(code, 2, out)
                self.assertIn("erro inesperado: ValueError: falha injetada no parser", out)
                self.assertNotIn("Traceback", out)
                self.assertEqual(self.path.read_bytes(), before)
        with patch.object(T, "parse", side_effect=ValueError("falha injetada no parser")):
            code, out = self.cli("close", "--task", ID)
        self.assertEqual(code, 2, out)
        self.assertNotIn("Traceback", out)


class RecheckExceptionTests(Base):
    """AC-09: exceção na releitura depois da troca reprova a releitura: reversão com o disco igual
    ao gravado; conflito sem reversão caso contrário; exit 1, nunca 0 nem traceback."""

    def declare_with(self, after_swap, *, patches=(), raised: bool = True) -> tuple[int, str, bytes]:
        before = self.write(self.record())
        real = C._atomic_replace
        writes: list[bytes] = []

        def replace(path, data):
            real(path, data)
            writes.append(data)
            if len(writes) == 1:
                after_swap()

        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(C, "_atomic_replace", side_effect=replace))
            for p in patches:
                stack.enter_context(p)
            code, out = self.close("--declare")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        if raised:
            self.assertIn("releitura interrompida", out)
        self.assertIn("- Estado: concluída".encode(), writes[0], "a exceção vem depois da troca")
        return code, out, before

    def assertReverted(self, out: str, before: bytes, exc: str) -> None:
        self.assertFail(out, "estrutura", "registro", f"releitura interrompida: {exc}")
        self.assertIn("declaração revertida", out)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual([p.name for p in (self.root / "sdd/tasks").iterdir() if ".closing-" in p.name], [])

    @unittest.skipIf(os.geteuid() == 0, "root lê arquivo com permissão 000")
    def test_unreadable_input_oserror(self) -> None:
        """Input da própria task ilegível depois da troca: falha de observação `unreadable` (r3,
        D-16), não exceção; a releitura reprovada reverte."""
        src = self.root / "src/f.py"
        try:
            _, out, before = self.declare_with(lambda: os.chmod(src, 0), raised=False)
        finally:
            os.chmod(src, 0o644)
        self.assertFail(out, "observação", "AC-01→I-01", "unreadable (leitura falhou: PermissionError")
        self.assertNotIn("releitura interrompida", out)
        self.assertIn("declaração revertida", out)
        self.assertEqual(self.path.read_bytes(), before)

    def test_decode_error(self) -> None:
        workflow = self.root / "sdd/workflow.md"
        _, out, before = self.declare_with(lambda: workflow.write_bytes(b"\xff\xfe invalido\n"))
        self.assertReverted(out, before, "UnicodeDecodeError")

    def test_parser_exception(self) -> None:
        real = T.parse
        armed: list[bool] = []

        def parse(*a, **kw):
            if armed:
                raise ValueError("falha injetada no parser")
            return real(*a, **kw)

        _, out, before = self.declare_with(lambda: armed.append(True), patches=[patch.object(T, "parse", side_effect=parse)])
        self.assertReverted(out, before, "ValueError: falha injetada no parser")

    def test_removed_record_is_conflict(self) -> None:
        _, out, _ = self.declare_with(self.path.unlink)
        self.assertFail(out, "estrutura", "registro", "releitura interrompida: FileNotFoundError")
        self.assertIn("conflito", out)
        self.assertNotIn("declaração revertida", out)
        self.assertFalse(self.path.exists(), "nada recriado (POL-05)")

    def test_unreadable_record_is_conflict_left_concluded(self) -> None:
        """AC-13 (passo 3 da etapa 9): registro ilegível depois da troca é conflito sem reversão; o
        disco fica com `concluída`."""
        try:
            _, out, _ = self.declare_with(lambda: os.chmod(self.path, 0))
        finally:
            os.chmod(self.path, 0o644)
        self.assertIn("conflito", out)
        self.assertNotIn("declaração revertida", out)
        self.assertIn("- Estado: concluída", self.path.read_text())

    def test_failed_revert_exits_2_left_concluded(self) -> None:
        """AC-13 (passo 3 da etapa 9): reversão que falha sai 2 e deixa `concluída` não verificada."""
        self.write(self.record())
        real = C._atomic_replace
        real_eval = C.evaluate
        writes: list[bytes] = []

        def replace(path, data):
            writes.append(data)
            if len(writes) == 2:
                raise PermissionError("reversão injetada")
            real(path, data)

        def recheck_raises(*a, **kw):
            if kw.get("text") is None:
                raise ValueError("releitura injetada")
            return real_eval(*a, **kw)

        with patch.object(C, "_atomic_replace", side_effect=replace), \
                patch.object(C, "evaluate", side_effect=recheck_raises):
            code, out = self.close("--declare")
        self.assertEqual(code, 2, out)
        self.assertIn("erro ao reverter: reversão injetada", out)
        self.assertNotIn("Traceback", out)
        self.assertIn("- Estado: concluída", self.path.read_text())


class ModeTests(Base):
    """AC-11: o modo do registro sobrevive a `--declare` e à reversão (umask 022 fixado, para que o
    modo padrão do temporário seja 0644 e diferente do registro)."""

    def setUp(self) -> None:
        super().setUp()
        old = os.umask(0o022)
        self.addCleanup(os.umask, old)

    def test_declare_preserves_mode(self) -> None:
        for mode in (0o600, 0o640):
            with self.subTest(modo=oct(mode)):
                self.write(self.record())
                os.chmod(self.path, mode)
                code, out = self.close("--declare")
                self.assertEqual(code, 0, out)
                self.assertIn("- Estado: concluída", self.path.read_text())
                self.assertEqual(_mode(self.path), mode)

    def test_revert_preserves_mode(self) -> None:
        real = C.evaluate
        for mode in (0o600, 0o640):
            with self.subTest(modo=oct(mode)):
                before = self.write(self.record())
                os.chmod(self.path, mode)
                seen: list[int] = []

                def second_fails(*a, seen=seen, **kw):
                    if kw.get("text") is None:
                        seen.append(_mode(self.path))
                        return [C.Finding("observação", "FAIL", "AC-01", "falha injetada", "x")]
                    return real(*a, **kw)

                with patch.object(C, "evaluate", side_effect=second_fails):
                    code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertIn("declaração revertida", out)
                self.assertEqual(seen, [mode], "modo do registro gravado, antes da reversão")
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(_mode(self.path), mode)

    def test_mode_at_replace_instant(self) -> None:
        """AC-14: o temporário já tem o modo do registro no instante de `os.replace` (pega o modo
        aplicado depois da troca)."""
        real = T.os.replace
        for mode in (0o600, 0o640):
            with self.subTest(modo=oct(mode)):
                self.write(self.record())
                os.chmod(self.path, mode)
                seen: list[int] = []

                def replace(src, dst, *, seen=seen):
                    seen.append(_mode(src))
                    return real(src, dst)

                with patch.object(T.os, "replace", side_effect=replace):
                    code, out = self.close("--declare")
                self.assertEqual(code, 0, out)
                self.assertEqual(seen, [mode])


class LocalEndToEndTests(Base):
    """AC-04: Local nova gerada, preenchida, validada e fechada sem seções vazias."""

    def assert_local_placeholders(self, text: str) -> None:
        """AC-16: inventário literal; a multiplicidade faz parte do contrato do template."""
        self.assertEqual(Counter(PLACEHOLDER_RE.findall(text)), Counter({
            "<…>": 8,
            "<motivo em uma linha>": 1,
            "<sim — superfícies afetadas | não — motivo>": 1,
            "<AC-n | nenhum>": 1,
            "<capacidade>": 1,
            "<texto do usuário>": 1,
            "<condição>": 1,
            "<`SUPOSIÇÃO: …` | nenhuma>": 1,
            "<… | nenhuma>": 1,
            "<superfícies consideradas, mudança efetiva e fundamento; extensão é sinal de inspeção, não decisão>": 1,
            "<sessão Codex nova por rodada, identificador, pacote neutro, contexto observado e limites — workflow.md#papel-verificador>": 1,
            "<caminhos | sem impacto: motivo>": 1,
            "<atualizado | sem mudança>": 1,
            "<nenhum | ACs reobservados>": 1,
            "<comandos e exits | NOT APPLICABLE — motivo>": 1,
            "<item → motivo → retomada | nenhuma>": 1,
            "<concluída | incompleta | bloqueada>": 1,
        }))

    def test_placeholder_inventory_rejects_same_count_substitution(self) -> None:
        text = T.new_record((REPO / "sdd/templates/task.md").read_text(), ID, "Local", "Corrigir f", "2026-11-24")
        self.assert_local_placeholders(text)
        for old, new in (("<motivo em uma linha>", "<marcador inesperado>"),
                         ("<…>", "<condição>")):
            with self.subTest(troca=(old, new)):
                mutated = text.replace(old, new, 1)
                self.assertEqual(len(PLACEHOLDER_RE.findall(text)), len(PLACEHOLDER_RE.findall(mutated)))
                with self.assertRaises(AssertionError):
                    self.assert_local_placeholders(mutated)

    def test_new_local_end_to_end(self) -> None:
        shutil.copyfile(REPO / "sdd/templates/task.md", self.root / "sdd/templates/task.md")
        self.assertEqual(self.cli("new", "--task", ID, "--route", "Local", "--title", "Corrigir f")[0], 0)
        text = self.path.read_text()
        task = T.parse(self.path)
        self.assertEqual(sorted(task.sections), [1, 2, 4, 7, 8, 9])
        self.assertNotIn(T.LOCAL_NA, text)
        self.assertLessEqual(len(text.splitlines()), 83)  # inclui o campo de contexto e sua separação
        self.assert_local_placeholders(text)
        fills = [
            ("- Rota: Local — <motivo em uma linha>", "- Rota: Local — reparo reversível de f"),
            ("- Impacto de layout: <sim — superfícies afetadas | não — motivo>",
             "- Impacto de layout: não — lógica sem superfície renderizada"),
            ("- ACs visuais: <AC-n | nenhum>", "- ACs visuais: nenhum"),
            ("- Spec(s): <`sdd/specs/<capacidade>.md` | NOT APPLICABLE — motivo>", "- Spec(s): NOT APPLICABLE — reparo"),
            ('"<texto do usuário>"', '"corrija f"'),
            ("### 1 - Objetivos\n\n<…>", "### 1 - Objetivos\n\nCorrigir f."),
            ("### 2 - Requisitos\n\n- <…>", "### 2 - Requisitos\n\n- f() retorna 2."),
            ("- NÃO <…>", "- NÃO alterar `src/h.py`."),
            ("- Permissões: <…>", "- Permissões: editar `src/f.py`."),
            ("- AC-01: <condição> | método: <…> | esperado: <…>", TV.AC1),
            ("- Arquivos/saídas: <…>", "- Arquivos/saídas: `src/f.py`."),
            ("Suposições: <`SUPOSIÇÃO: …` | nenhuma>", "Suposições: nenhuma"),
            ("| etapas 1\u20132 | <…> |", "| etapas 1\u20132 | AC-01 com método e esperado |"),
            ("Falhas e tentativas abandonadas: <… | nenhuma>", "Falhas e tentativas abandonadas: nenhuma"),
            ("Conferência de impacto de layout: <superfícies consideradas, mudança efetiva e fundamento; extensão é "
             "sinal de inspeção, não decisão>.", "Conferência de impacto de layout: só `src/f.py`, sem tela."),
            ("| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n",
             "| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n"
             "| I-01 | `src/f.py` | material | <64 hex> |\n| I-02 | `src/t.py` | oráculo | <64 hex> |\n"),
            ("| Estado |\n|---|---|---|---|---|---|\n",
             "| Estado |\n|---|---|---|---|---|---|\n| AC-01 | <64 hex> | unittest | I-01, I-02 | exit 0 | APPROVED |\n"),
            ("Contexto do validador: <sessão Codex nova por rodada, identificador, pacote neutro, contexto observado "
             "e limites — workflow.md#papel-verificador>",
             "Contexto do validador: fixture de sessão nova rodada 1, pacote neutro, checkout compartilhado"),
            ("- Documentação: <caminhos | sem impacto: motivo>", "- Documentação: sem impacto: só código"),
            ("- `sdd/project.md`: <atualizado | sem mudança>", "- `sdd/project.md`: sem mudança"),
            ("- Inputs da seção 8 alterados no fechamento: <nenhum | ACs reobservados>",
             "- Inputs da seção 8 alterados no fechamento: nenhum"),
            ("- Checks de governança: <comandos e exits | NOT APPLICABLE — motivo>",
             "- Checks de governança: NOT APPLICABLE — sem governança alterada"),
            ("- Pendências: <item → motivo → retomada | nenhuma>", "- Pendências: nenhuma"),
        ]
        for old, new in fills:
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        self.path.write_text(text)
        left = [m for m in PLACEHOLDER_RE.findall(text) if m != "<64 hex>"]
        self.assertEqual(left, ["<concluída | incompleta | bloqueada>"], "só o Estado final fica para o --declare")
        self.assertEqual(self.cli("evidence", "--task", ID, "--write")[0], 0)
        self.assertEqual(self.cli("evidence", "--task", ID, "--check", "--require-all")[0], 0)
        code, out = self.close("--declare")
        self.assertEqual(code, 0, out)
        code, out = self.close()
        self.assertEqual(code, 0, out)
        self.assertEqual(V.task_errors(self.root, self.path, self.pattern), [])
        self.assertEqual(PLACEHOLDER_RE.findall(self.path.read_text()), [])


class LocalLayoutTests(Base):
    """AC-07: Local com impacto de layout continua exigindo parecer assinado."""

    def test_local_layout_requires_signed_review(self) -> None:
        layout = "- Impacto de layout: sim — tela X\n- ACs visuais: AC-01"
        cases = {"APPROVED sem recibo": approved(TV.AC1),
                 "UNVERIFIED": approved(TV.AC1).replace("APPROVED", "UNVERIFIED"),
                 "NOT APPLICABLE": f"| AC-01 | `{TV.sha(TV.AC1)}` | leitura | — | tela fora do escopo | NOT APPLICABLE |"}
        for name, row in cases.items():
            with self.subTest(name):
                text = self.record(route="Local — ajuste de tela").replace(approved(TV.AC1), row)
                text = text.replace("- Impacto de layout: não — fixture de lógica sem superfície renderizada", layout)
                before = self.write(text)
                code, out = self.close("--declare")
                self.assertEqual(code, 1, out)
                self.assertTrue([line for line in out.splitlines() if " FAIL AC-01" in line], out)
                self.assertEqual(self.path.read_bytes(), before)


class SignedLocalLayoutTests(TG.VisualGateTests):
    """AC-07, contraprova positiva: a fixture assinada de test_visual_gate, em rota Local, fecha."""

    def test_close_signed_local_fixture(self) -> None:
        text = self.path.read_text().replace("- Rota: Completa — risco", "- Rota: Local — ajuste de tela")
        row = approved(TV.AC2)
        text = re.sub(r"(\| observação simulada \| APPROVED \|\n)", lambda m: m.group(1) + row + "\n", text, count=1)
        text = text.replace("- Estado final: aberta", OPEN9)
        base = C.G.save(self.root, C.G.capture(self.root, self.path.stem, "r1"), "base")
        text = text.replace("- Estado:", C.G.line("Base", base) + "\n- Estado:", 1)
        self.path.write_text(text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main_close(self.root, self.path, mode="declare")
        self.assertEqual(code, 0, out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main_close(self.root, self.path)
        self.assertEqual(code, 0, out.getvalue())
        self.binding = ""
        self.save_record()
        broken = self.path.read_text().replace("- Rota: Completa — risco", "- Rota: Local — ajuste de tela")
        self.path.write_text(re.sub(r"(\| observação simulada \| APPROVED \|\n)", lambda m: m.group(1) + row + "\n",
                                    broken, count=1).replace("- Estado final: aberta", OPEN9))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(C.main_close(self.root, self.path, mode="declare"), 1, "sem vínculo assinado")


for _name in list(dir(TG.VisualGateTests)):
    if _name.startswith("test_") and _name not in SignedLocalLayoutTests.__dict__:
        setattr(SignedLocalLayoutTests, _name, None)


if __name__ == "__main__":
    unittest.main()
