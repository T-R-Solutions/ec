#!/usr/bin/env python3
"""Testes do parser único de tasks (sdd/tools/sddtask.py). Stdlib apenas.

Execute da raiz: PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s sdd/tools/tests -v
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib
import io
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sddtask = importlib.import_module("sddtask")
validate = importlib.import_module("validate")
TEMPLATE = Path(__file__).resolve().parents[2] / "templates" / "task.md"

AC1 = "- AC-01: a() retorna 2 | método: `python3 -m unittest` | esperado: exit 0"
AC2 = "- AC-02: doc revisada | método: leitura | esperado: seção X presente"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def record(evidence: str, extra: str = "", criteria: str = f"{AC1}\n{AC2}") -> str:
    return f"""# FIX-1 — Corrigir

- Rota: Local — reparo
- Impacto de layout: não — fixture de parser sem superfície renderizada
- Estado: aberta

## 1. Prompt

### 1 - Objetivos

x

### 4 - Critérios de Aceitação

{criteria}

## 3. Especificação

- REQ-01: a
- AC-01 → REQ-01
- AC-02 → REQ-01

## 8. Validação

{evidence}
{extra}"""


def inputs_table(rows: str) -> str:
    return "| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n" + rows + "\n"


def ac_table(rows: str) -> str:
    return ("| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n"
            "|---|---|---|---|---|---|\n" + rows + "\n")


class ParserTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()
        (self.root / "src/a.py").write_text("a = 2\n")
        self.a_sha = hashlib.sha256(b"a = 2\n").hexdigest()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, text: str) -> sddtask.Task:
        path = self.root / "FIX-1.md"
        path.write_text(text)
        return sddtask.parse(path)

    def statuses(self, task: sddtask.Task) -> dict[tuple[str, str], str]:
        return {(r["kind"], r["id"]): r["status"] for r in sddtask.freshness(task, self.root)}

    def base(self) -> str:
        return (inputs_table(f"| I-01 | `src/a.py` | material | `{self.a_sha}` |")
                + "\n" + ac_table(f"| AC-01 | `{sha(AC1)}` | unittest | I-01 | exit 0 | APPROVED |"))

    def test_happy_path(self) -> None:
        task = self.write(record(self.base()))
        self.assertEqual([c.id for c in task.criteria], ["AC-01", "AC-02"])
        st = self.statuses(task)
        self.assertEqual(st, {("criterion", "AC-01"): "fresh", ("input", "I-01"): "fresh"})

    def test_revision_overrides_state_and_inputs(self) -> None:
        rev = ("## Revisão r2 — 2026-11-24\n\n### 8. Validação\n\n"
               + inputs_table(f"| I-02 | `src/a.py` | material | `{'0' * 64}` |") + "\n"
               + ac_table(f"| AC-01 | `{sha(AC1)}` | rerun | I-02 | falhou | UNVERIFIED |"))
        task = self.write(record(self.base(), extra="\n" + rev))
        obs, _ = sddtask.effective_observations(task)
        self.assertEqual(obs["AC-01"]["Estado"], "UNVERIFIED")
        self.assertEqual(obs["AC-01"]["_layer"], "r2")
        st = self.statuses(task)
        self.assertEqual(st[("input", "I-02")], "stale", "input de revisão também é verificado")

    def test_revised_criterion_is_the_current_one(self) -> None:
        ac1b = "- AC-01: a() retorna 2 em 3 execuções | método: `python3 -m unittest` | esperado: exit 0"
        base = (inputs_table(f"| I-01 | `src/a.py` | material | `{'0' * 64}` |") + "\n"
                + ac_table(f"| AC-01 | `{sha(AC1)}` | unittest | I-01 | exit 0 | APPROVED |"))
        rev = ("## Revisão r2 — 2026-11-24\n\n### 1. Prompt\n\n" + ac1b + "\n\n### 8. Validação\n\n"
               + inputs_table(f"| I-02 | `src/a.py` | material | `{self.a_sha}` |") + "\n"
               + ac_table(f"| AC-01 | `{sha(ac1b)}` | rerun | I-02 | exit 0 | APPROVED |"))
        task = self.write(record(base, extra="\n" + rev))
        self.assertEqual(next(c for c in task.criteria if c.id == "AC-01").line, ac1b)
        self.assertEqual([c.id for c in task.criteria], ["AC-01", "AC-02"])
        st = self.statuses(task)
        self.assertEqual(st[("criterion", "AC-01")], "fresh", "o critério revisado é o vigente")
        self.assertEqual(st[("input", "I-02")], "fresh")
        self.assertEqual(st[("input", "I-01")], "unreferenced",
                         "input só da observação substituída é histórico, não problema")
        problems = [r for r in sddtask.freshness(task, self.root) if r["status"] in sddtask.PROBLEM_STATUSES]
        self.assertEqual(problems, [])

    def test_revision_remaps_ac_to_req(self) -> None:
        rev = "## Revisão r2 — 2026-11-24\n\n### 3. Especificação\n\n- REQ-02: b\n- AC-02 → REQ-02\n"
        task = self.write(record(self.base(), extra="\n" + rev))
        self.assertEqual(task.ac_req["AC-02"], ["REQ-02"])
        self.assertEqual(task.ac_req["AC-01"], ["REQ-01"])
        self.assertIn("REQ-02", task.reqs)

    def test_obsolete_subsection_is_ignored(self) -> None:
        old = "### Observações r0 (obsoletas)\n\n" + ac_table("| AC-02 | `abc` | antigo | — | — | APPROVED |")
        task = self.write(record("### Observações r1 (vigentes)\n\n" + self.base() + "\n" + old))
        obs, _ = sddtask.effective_observations(task)
        self.assertNotIn("AC-02", obs)

    def test_inline_inputs_without_ids_are_reported(self) -> None:
        inline = ac_table(f"| AC-01 | `{sha(AC1)}` | unittest | `src/a.py` · material · `{'0' * 64}` | exit 0 | APPROVED |")
        st = self.statuses(self.write(record(inline)))
        self.assertEqual(st[("reference", "AC-01")], "no-inputs",
                         "formato inline não verificável não pode passar despercebido")

    def test_missing_reference(self) -> None:
        ev = (inputs_table(f"| I-01 | `src/a.py` | material | `{self.a_sha}` |") + "\n"
              + ac_table(f"| AC-01 | `{sha(AC1)}` | unittest | I-01, I-09 | exit 0 | APPROVED |"))
        st = self.statuses(self.write(record(ev)))
        self.assertEqual(st[("reference", "AC-01→I-09")], "missing")

    def test_duplicate_input_cannot_hide_stale_hash(self) -> None:
        ev = (inputs_table(f"| I-01 | `src/a.py` | material | `{'0' * 64}` |\n"
                           f"| I-01 | `src/a.py` | material | `{self.a_sha}` |") + "\n"
              + ac_table(f"| AC-01 | `{sha(AC1)}` | unittest | I-01 | exit 0 | APPROVED |"))
        st = self.statuses(self.write(record(ev)))
        self.assertEqual(st[("input", "I-01")], "stale", "vale a primeira definição")
        self.assertEqual(st[("duplicate-input", "I-01")], "duplicate")

    def test_duplicate_observation_in_same_layer(self) -> None:
        ev = self.base() + f"| AC-01 | `{sha(AC1)}` | outro | I-01 | ok | APPROVED |\n"
        st = self.statuses(self.write(record(ev.replace("APPROVED |\n\n|", "APPROVED |\n|"))))
        self.assertEqual(st[("duplicate-observation", "AC-01")], "duplicate")

    def test_missing_input_file_and_stale_criterion(self) -> None:
        ev = (inputs_table(f"| I-01 | `src/nope.py` | material | `{self.a_sha}` |") + "\n"
              + ac_table(f"| AC-01 | `{sha(AC1 + ' x')}` | unittest | I-01 | exit 0 | APPROVED |"))
        st = self.statuses(self.write(record(ev)))
        self.assertEqual(st[("input", "I-01")], "missing")
        self.assertEqual(st[("criterion", "AC-01")], "stale")

    def test_truncated_hash_is_malformed(self) -> None:
        ev = self.base().replace(sha(AC1), sha(AC1)[:16])
        self.assertEqual(self.statuses(self.write(record(ev)))[("criterion", "AC-01")], "malformed")

    def test_fenced_heading_does_not_change_section(self) -> None:
        criteria = f"{AC1}\n\n```markdown\n## 8. Validação\n- AC-09: exemplo | método: x | esperado: y\n```\n\n{AC2}"
        task = self.write(record(self.base(), criteria=criteria))
        self.assertEqual([c.id for c in task.criteria], ["AC-01", "AC-02"],
                         "título e AC dentro de bloco cercado não são estrutura")

    def test_html_comment_is_not_structure(self) -> None:
        criteria = f"{AC1}\n<!-- exemplo:\n- AC-08: comentado | método: x | esperado: y\n## Revisão r9\n-->\n{AC2}"
        task = self.write(record(self.base(), criteria=criteria))
        self.assertEqual([c.id for c in task.criteria], ["AC-01", "AC-02"])
        self.assertEqual(task.revisions, [])

    def test_fenced_tilde_and_longer_fence(self) -> None:
        criteria = f"{AC1}\n~~~~\n```\n- AC-07: dentro | método: x | esperado: y\n```\n~~~~\n{AC2}"
        task = self.write(record(self.base(), criteria=criteria))
        self.assertEqual([c.id for c in task.criteria], ["AC-01", "AC-02"])

    def test_duplicate_criterion_and_unknown_observation(self) -> None:
        ev = self.base() + f"| AC-05 | `{'1' * 64}` | x | I-01 | ok | APPROVED |\n"
        task = self.write(record(ev.replace("APPROVED |\n\n|", "APPROVED |\n|"), criteria=f"{AC1}\n{AC1}"))
        st = self.statuses(task)
        self.assertEqual(st[("duplicate-criterion", "AC-01")], "duplicate")
        self.assertEqual(st[("criterion", "AC-05")], "unknown-criterion")

    def test_real_template_parses(self) -> None:
        task = sddtask.parse(TEMPLATE)
        self.assertEqual(sorted(task.sections), list(range(1, 10)))
        self.assertEqual(sorted(task.divisions), [1, 2, 3, 4, 5])
        self.assertEqual([c.id for c in task.criteria], ["AC-01"])
        self.assertEqual(task.revisions, [])
        tables = sddtask.parse_tables(task.sections[8])
        self.assertEqual([t.header[0] for t in tables][:2], ["Input", "AC"],
                         "o template usa o formato único de inputs (tabela I-n)")



class EvidenceCommandTests(unittest.TestCase):
    """`evidence --write/--check`: hashes vêm dos bytes reais, nunca do registro."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()
        (self.root / "src/a.py").write_text("a = 2\n")
        (self.root / "sdd/tasks").mkdir(parents=True)
        self.path = self.root / "sdd/tasks/FIX-20261124.md"
        self.placeholder = "<64 hex>"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cmd(self, *args: str) -> int:
        return sddtask.main(["evidence", "--root", str(self.root), "--task", "FIX-20261124", *args])

    def write_record(self, obsolete: str = "") -> None:
        evidence = (inputs_table(f"| I-01 | `src/a.py` | material | `{self.placeholder}` |\n"
                                 f"| I-02 | `src/missing.py` | oráculo | `{self.placeholder}` |") + "\n"
                    + ac_table(f"| AC-01 | `{self.placeholder}` | unittest | I-01 | exit 0 | APPROVED |"))
        self.path.write_text(record(evidence, extra=obsolete))

    def test_write_fills_hashes_from_real_bytes_and_check_passes(self) -> None:
        self.write_record()
        self.assertEqual(self.run_cmd("--check"), 1, "placeholder não é hash atual")
        self.assertEqual(self.run_cmd("--write"), 0)
        text = self.path.read_text()
        self.assertIn(f"`{sha(AC1)}`", text)
        self.assertIn(f"`{hashlib.sha256(b'a = 2' + bytes([10])).hexdigest()}`", text)
        self.assertIn(f"| I-02 | `src/missing.py` | oráculo | `{self.placeholder}` |", text,
                      "input não referenciado não é tocado")
        self.assertEqual(self.run_cmd("--check"), 0)

    def test_write_never_renews_a_stale_observation(self) -> None:
        self.write_record()
        self.run_cmd("--write")
        recorded = self.path.read_text()
        (self.root / "src/a.py").write_text("a = 3\n")
        self.assertEqual(self.run_cmd("--check"), 1)
        self.assertEqual(self.run_cmd("--write"), 1, "stale continua problema depois de --write")
        self.assertEqual(self.path.read_text(), recorded, "hash válido registrado não é sobrescrito")
        (self.root / "src/a.py").write_text("a = 2\n")
        self.assertEqual(self.run_cmd("--check"), 0)
        self.path.write_text(self.path.read_text().replace(AC1, AC1.replace("exit 0", "exit 1"), 1))
        self.assertEqual(self.run_cmd("--check"), 1, "critério alterado fica stale")
        self.assertEqual(self.run_cmd("--write"), 1)

    def test_missing_referenced_input_stays_a_problem(self) -> None:
        evidence = (inputs_table(f"| I-01 | `src/missing.py` | material | `{self.placeholder}` |") + "\n"
                    + ac_table(f"| AC-01 | `{self.placeholder}` | unittest | I-01 | exit 0 | APPROVED |"))
        self.path.write_text(record(evidence))
        self.assertEqual(self.run_cmd("--write"), 1)
        self.assertIn(f"| I-01 | `src/missing.py` | material | `{self.placeholder}` |", self.path.read_text())

    def test_obsolete_observations_are_not_rewritten(self) -> None:
        old = ("\n### Observações antigas (obsoletas)\n\n"
               + ac_table(f"| AC-02 | `{'1' * 64}` | antigo | I-01 | ok | APPROVED |"))
        self.write_record(obsolete=old)
        self.run_cmd("--write")
        self.assertIn(f"| AC-02 | `{'1' * 64}` | antigo |", self.path.read_text())

    def test_write_keeps_any_recorded_hash_form(self) -> None:
        stale = "a" * 64
        for cell in (f"`{stale}` (r0)", f"`{stale.upper()}`", f"sha256:{stale}", f"`{stale[:16]}`"):
            with self.subTest(cell=cell):
                evidence = (inputs_table(f"| I-01 | `src/a.py` | material | {cell} |") + "\n"
                            + ac_table(f"| AC-01 | {cell} | unittest | I-01 | exit 0 | APPROVED |"))
                self.path.write_text(record(evidence))
                before = self.path.read_text()
                self.assertEqual(self.run_cmd("--write"), 1)
                self.assertEqual(self.path.read_text(), before, "só célula vazia ou marcador é preenchida")

    def test_write_uses_real_column_with_repeated_header_names(self) -> None:
        evidence = (inputs_table(f"| I-01 | `src/a.py` | material | `{self.placeholder}` |") + "\n"
                    "| AC | Nota | Nota | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n"
                    "|---|---|---|---|---|---|---|---|\n"
                    f"| AC-01 | n1 | n2 | `{self.placeholder}` | unittest | I-01 | exit 0 | APPROVED |\n")
        self.path.write_text(record(evidence))
        self.run_cmd("--write")
        self.assertIn(f"| AC-01 | n1 | n2 | `{sha(AC1)}` | unittest |", self.path.read_text())

    def test_unknown_or_invalid_task_exits_2(self) -> None:
        self.assertEqual(sddtask.main(["evidence", "--root", str(self.root), "--task", "NOPE-20261124"]), 2)
        self.assertEqual(sddtask.main(["evidence", "--root", str(self.root), "--task", "../../x"]), 2)
        self.assertEqual(sddtask.main(["evidence", "--root", str(self.root), "--task", "FIX-20261124\n"]), 2)

    def test_input_outside_repository_is_a_problem_and_not_hashed(self) -> None:
        evidence = (inputs_table(f"| I-01 | `/etc/hostname` | material | `{self.placeholder}` |\n"
                                 f"| I-02 | `../fora.txt` | oráculo | `{self.placeholder}` |") + "\n"
                    + ac_table(f"| AC-01 | `{self.placeholder}` | unittest | I-01, I-02 | exit 0 | APPROVED |"))
        (self.root.parent / "fora.txt").write_text("x") if self.root.parent.is_dir() else None
        self.path.write_text(record(evidence))
        self.assertEqual(self.run_cmd("--write"), 1)
        text = self.path.read_text()
        self.assertEqual(text.count(f"`{self.placeholder}` |\n"), 2, "input fora da raiz não recebe hash")
        statuses = {(r["kind"], r["id"]): r["status"] for r in sddtask.freshness(sddtask.parse(self.path), self.root)}
        self.assertEqual(statuses[("input", "I-01")], "escaping")
        self.assertEqual(statuses[("input", "I-02")], "escaping")

    def test_derived_input_needs_full_sha256(self) -> None:
        evidence = (inputs_table("| I-01 | saída de `ls` | material | `qualquer` |\n"
                                 f"| I-02 | saída de `cmd` | oráculo | `{'a' * 64}` |") + "\n"
                    + ac_table(f"| AC-01 | `{sha(AC1)}` | x | I-01, I-02 | ok | APPROVED |"))
        self.path.write_text(record(evidence))
        statuses = {(r["kind"], r["id"]): r["status"] for r in sddtask.freshness(sddtask.parse(self.path), self.root)}
        self.assertEqual(statuses[("input", "I-01")], "malformed")
        self.assertEqual(statuses[("input", "I-02")], "unverifiable")
        self.assertEqual(self.run_cmd("--check"), 1)

    def test_escaped_pipe_and_unbalanced_backtick_rows_are_preserved(self) -> None:
        evidence = (inputs_table(f"| I-01 | `src/a.py` | material \\| extra | `{self.placeholder}` |") + "\n"
                    + ac_table(f"| AC-01 | `{self.placeholder}` | unit`test | I-01 | exit 0 | APPROVED |"))
        self.path.write_text(record(evidence))
        self.run_cmd("--write")
        text = self.path.read_text()
        self.assertIn("| material \\| extra |", text, "pipe escapado continua na mesma célula")
        self.assertIn(f"| AC-01 | `{self.placeholder}` | unit`test |", text, "linha com crase desbalanceada não é reescrita")

    def test_require_all_needs_a_fresh_row_per_criterion(self) -> None:
        self.path.write_text(record(""))
        self.assertEqual(self.run_cmd("--check"), 0, "sem --require-all, registro vazio não tem problema")
        self.assertEqual(self.run_cmd("--check", "--require-all"), 1)
        self.write_record()
        self.run_cmd("--write")
        self.assertEqual(self.run_cmd("--check", "--require-all"), 1, "AC-02 sem observação")


class EvidenceAtomicWriteTests(unittest.TestCase):
    """AC-17: snapshot único, falhas antes da troca e conflito detectável preservam o disco."""

    setUp = EvidenceCommandTests.setUp
    tearDown = EvidenceCommandTests.tearDown
    run_cmd = EvidenceCommandTests.run_cmd
    write_record = EvidenceCommandTests.write_record

    def prepared(self, mode: int = 0o640) -> tuple[sddtask.Task, bytes]:
        self.write_record()
        self.path.chmod(mode)
        return sddtask.parse(self.path), self.path.read_bytes()

    def assert_preserved(self, before: bytes, mode: int = 0o640) -> None:
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), mode)
        self.assertEqual(sorted(p.name for p in self.path.parent.iterdir()), [self.path.name],
                         "nenhum temporário deve sobrar")

    def cli(self) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = self.run_cmd("--write")
        return code, output.getvalue()

    def test_success_preserves_exact_bytes_eol_and_mode_at_swap(self) -> None:
        real_replace = sddtask.os.replace
        for eol, ending, mode in ((b"\n", True, 0o600), (b"\r\n", True, 0o640),
                                  (b"\r\n", False, 0o600)):
            with self.subTest(eol=eol, ending=ending, mode=oct(mode)):
                self.prepared(mode)
                before = self.path.read_bytes().replace(b"\n", eol)
                if not ending:
                    before = before.rstrip(b"\r\n")
                self.path.write_bytes(before)
                task = sddtask.parse(self.path)
                expected = before.replace(
                    b"| I-01 | `src/a.py` | material | `<64 hex>` |",
                    f"| I-01 | `src/a.py` | material | `{sha('a = 2' + chr(10))}` |".encode(),
                ).replace(b"| AC-01 | `<64 hex>` |", f"| AC-01 | `{sha(AC1)}` |".encode())
                seen = []

                def replace(src, dst, *, before=before, expected=expected, seen=seen):
                    self.assertEqual(Path(src).parent, self.path.parent)
                    self.assertEqual(Path(dst), self.path)
                    self.assertEqual(self.path.read_bytes(), before, "original intacto até a troca")
                    self.assertEqual(Path(src).read_bytes(), expected, "candidato inteiro antes da troca")
                    seen.append(stat.S_IMODE(Path(src).stat().st_mode))
                    return real_replace(src, dst)

                with patch.object(sddtask.os, "replace", side_effect=replace):
                    self.assertEqual(sddtask.write_hashes(task, self.root), 2)
                self.assertEqual(seen, [mode])
                self.assert_preserved(expected, mode)

    def test_faults_before_swap_preserve_bytes_mode_and_clean_temporary(self) -> None:
        real_open = Path.open
        for stage in ("partial", "short", "flush", "fsync", "replace", "interrupt-fsync", "interrupt-replace"):
            for mode in (0o600, 0o640):
                with self.subTest(stage=stage, mode=oct(mode)):
                    task, before = self.prepared(mode)
                    reached = []

                    @contextlib.contextmanager
                    def failing_file(path, *args, reached=reached, stage=stage, **kwargs):
                        with real_open(path, *args, **kwargs) as fh:
                            real_write = fh.write

                            def partial(data, *, reached=reached, stage=stage):
                                reached.append(stage)
                                written = real_write(data[:19])
                                if stage == "partial":
                                    raise OSError("falha após escrita parcial")
                                return written

                            if stage == "flush":
                                with patch.object(fh, "flush", side_effect=OSError("falha flush")):
                                    reached.append(stage)
                                    yield fh
                            else:
                                with patch.object(fh, "write", side_effect=partial):
                                    yield fh

                    def open_path(path, *args, **kwargs):
                        if ".hashes-" in path.name:
                            return failing_file(path, *args, **kwargs)
                        return real_open(path, *args, **kwargs)

                    with contextlib.ExitStack() as stack:
                        if stage in ("partial", "short", "flush"):
                            stack.enter_context(patch.object(Path, "open", new=open_path))
                        else:
                            operation = "fsync" if stage.endswith("fsync") else "replace"

                            def fail(*args, reached=reached, stage=stage):
                                reached.append(stage)
                                if stage.startswith("interrupt"):
                                    raise KeyboardInterrupt
                                raise OSError(f"falha {stage}")

                            stack.enter_context(patch.object(sddtask.os, operation, side_effect=fail))
                        exception = KeyboardInterrupt if stage.startswith("interrupt") else OSError
                        with self.assertRaises(exception):
                            sddtask.write_hashes(task, self.root)
                    self.assertEqual(reached, [stage])
                    self.assert_preserved(before, mode)

    def test_snapshot_reparses_indices_and_criteria_instead_of_using_old_task(self) -> None:
        task, before = self.prepared()
        updated_ac = AC1.replace("retorna 2", "retorna 3")
        updated = before.decode().replace(AC1, updated_ac).replace("## 8. Validação", "linha nova\n\n## 8. Validação")
        self.path.write_bytes(updated.encode())
        self.assertEqual(sddtask.write_hashes(task, self.root), 2)
        expected = updated.replace("| AC-01 | `<64 hex>` |", f"| AC-01 | `{sha(updated_ac)}` |")
        expected = expected.replace("| I-01 | `src/a.py` | material | `<64 hex>` |",
                                    f"| I-01 | `src/a.py` | material | `{sha('a = 2' + chr(10))}` |")
        self.assert_preserved(expected.encode())

    def test_concurrent_edit_during_calculation_or_preparation_is_preserved(self) -> None:
        real_digest, real_fsync = sddtask.sha256_bytes, sddtask.os.fsync
        real_replace = sddtask.os.replace
        for stage in ("calculation", "preparation"):
            with self.subTest(stage=stage):
                task, before = self.prepared()
                external = before + b"\nEdicao concorrente\n"
                reached = []

                def digest(data, *, external=external, reached=reached, stage=stage):
                    if data == b"a = 2\n":
                        reached.append(stage)
                        self.path.write_bytes(external)
                    return real_digest(data)

                def sync(fd, *, external=external, reached=reached, stage=stage):
                    real_fsync(fd)
                    reached.append(stage)
                    self.path.write_bytes(external)

                operation, side_effect = ("sha256_bytes", digest) if stage == "calculation" else ("fsync", sync)
                target = sddtask if stage == "calculation" else sddtask.os
                with patch.object(target, operation, side_effect=side_effect), \
                        patch.object(sddtask.os, "replace", wraps=real_replace) as swap:
                    with self.assertRaisesRegex(sddtask.WriteConflictError, "bytes alterados"):
                        sddtask.write_hashes(task, self.root)
                    swap.assert_not_called()
                self.assertEqual(reached, [stage])
                self.assert_preserved(external)

    def test_disappeared_destination_is_conflict_and_is_not_recreated(self) -> None:
        task, _ = self.prepared()
        real_fsync = sddtask.os.fsync

        def remove_after_sync(fd):
            real_fsync(fd)
            self.path.unlink()

        with patch.object(sddtask.os, "fsync", side_effect=remove_after_sync):
            with self.assertRaisesRegex(sddtask.WriteConflictError, "destino ausente"):
                sddtask.write_hashes(task, self.root)
        self.assertEqual(list(self.path.parent.iterdir()), [])

    def test_existing_temporary_is_not_removed_or_overwritten(self) -> None:
        task, before = self.prepared()
        tmp = self.path.with_name(f".{self.path.name}.hashes-{os.getpid()}")
        tmp.write_bytes(b"outro autor")
        with self.assertRaises(FileExistsError):
            sddtask.write_hashes(task, self.root)
        self.assertEqual(tmp.read_bytes(), b"outro autor")
        self.assertEqual(self.path.read_bytes(), before)

    def test_cli_success_and_stale_hash_stays_unchanged_when_other_cells_fill(self) -> None:
        _, before = self.prepared()
        stale = "0" * 64
        text = before.decode().replace("| I-01 | `src/a.py` | material | `<64 hex>` |",
                                      f"| I-01 | `src/a.py` | material | `{stale}` |")
        self.path.write_bytes(text.encode())
        code, output = self.cli()
        self.assertEqual(code, 1, output)
        self.assertIn("1 célula(s)", output)
        self.assertIn("stale", output)
        expected = text.replace("| AC-01 | `<64 hex>` |", f"| AC-01 | `{sha(AC1)}` |")
        self.assert_preserved(expected.encode())
        self.prepared()
        code, output = self.cli()
        self.assertEqual(code, 0, output)
        self.assertIn("2 célula(s)", output)
        self.assertIn("0 problema(s)", output)

    def test_cli_write_error_and_conflict_have_pertinent_diagnostics(self) -> None:
        _, before = self.prepared()
        with patch.object(sddtask.os, "replace", side_effect=OSError("disco indisponível")):
            code, output = self.cli()
        self.assertEqual(code, 2, output)
        self.assertIn("erro ao gravar hashes", output)
        self.assertNotIn("erro de leitura", output)
        self.assertNotIn("célula(s) SHA-256 preenchida(s)", output)
        self.assert_preserved(before)
        external = before + b"\nOutro autor\n"
        real_fsync = sddtask.os.fsync

        def edit_after_sync(fd):
            real_fsync(fd)
            self.path.write_bytes(external)

        with patch.object(sddtask.os, "fsync", side_effect=edit_after_sync):
            code, output = self.cli()
        self.assertEqual(code, 1, output)
        self.assertIn("conflito de escrita de hashes", output)
        self.assertNotIn("erro de leitura", output)
        self.assert_preserved(external)


class NewCommandTests(unittest.TestCase):
    """`new`: registro inicial a partir do template real; nunca sobrescreve."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdd/templates").mkdir(parents=True)
        (self.root / "sdd/tasks").mkdir()
        shutil.copyfile(TEMPLATE, self.root / "sdd/templates/task.md")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def new(self, tid: str, route: str, title: str = "Ajuste") -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return sddtask.main(["new", "--root", str(self.root), "--task", tid, "--route", route,
                                 "--title", title])

    def test_local_record_has_only_the_local_sections_and_validates(self) -> None:
        self.assertEqual(self.new("FIX-20261124", "Local", "Corrigir link"), 0)
        path = self.root / "sdd/tasks/FIX-20261124.md"
        text = path.read_text()
        task = sddtask.parse(path)
        self.assertEqual((task.id, task.title), ("FIX-20261124", "Corrigir link"))
        self.assertEqual(task.meta["Data de abertura"], "2026-11-24")
        self.assertEqual(task.meta["Estado"], "aberta")
        self.assertTrue(task.meta["Rota"].startswith("Local — "))
        self.assertNotIn("<!--", text)
        self.assertEqual(sorted(task.sections), [1, 2, 4, 7, 8, 9], "etapas 3, 5 e 6 inferidas da rota")
        self.assertNotIn(sddtask.LOCAL_NA, text)
        self.assertEqual(text.count("Contexto do validador:"), 1)
        self.assertIn("sessão Codex nova por rodada", task.section_text(8))
        self.assertNotIn("\n\n\n", text, "seção omitida não deixa linhas em branco repetidas")
        self.assertEqual([t.header[0] for t in task.tables(4)], ["SKILL.md"])
        self.assertEqual([t.header[0] for t in task.tables(8)], ["Input", "AC"])
        self.assertIn(validate.PROMPT_SKILL, task.section_text(4))
        self.assertNotIn("ADR:", task.section_text(4))
        self.assertTrue(any('impacto de layout' in e for e in validate.task_errors(self.root, path, None)))
        path.write_text(text.replace('- Impacto de layout: <sim — superfícies afetadas | não — motivo>',
                                     '- Impacto de layout: não — correção documental sem superfície renderizada'))
        self.assertEqual(validate.task_errors(self.root, path, None), [])

    def test_full_route_keeps_every_template_section(self) -> None:
        self.assertEqual(self.new("PLAN-20261124-2", "Completa"), 0)
        task = sddtask.parse(self.root / "sdd/tasks/PLAN-20261124-2.md")
        template = sddtask.parse(TEMPLATE)
        self.assertTrue(task.meta["Rota"].startswith("Completa — "))
        for num in range(1, 10):
            self.assertEqual(task.section_text(num), template.section_text(num), f"seção {num}")

    def test_existing_record_is_never_overwritten(self) -> None:
        with self.subTest("arquivo existente"):
            path = self.root / "sdd/tasks/FIX-20261124.md"
            path.write_text("trabalho existente\n")
            self.assertEqual(self.new("FIX-20261124", "Local"), 2)
            self.assertEqual(path.read_text(), "trabalho existente\n")
        with self.subTest("symlink pendente"):
            link = self.root / "sdd/tasks/LINK-20261124.md"
            link.symlink_to(self.root / "alvo-inexistente.md")
            self.assertEqual(self.new("LINK-20261124", "Local"), 2)
            self.assertFalse((self.root / "alvo-inexistente.md").exists(), "symlink não é seguido")

    def test_invalid_id_date_or_title_writes_nothing(self) -> None:
        cases = [("../x-20261124", "t"), ("FIX-20261340", "t"), ("FIX-20261124-20261340", "t"),
                 ("FIX-20261124-0", "t"), ("FIX-20261124-1", "t"),
                 ("FIX-20261124", " "), ("FIX-20261124", "a\udcffb")]
        cases += [("FIX-20261124", f"a{sep}b") for sep in ("\n", "\r", "\v", "\f", "\x1c", "\x85", "\u2028")]
        for tid, title in cases:
            with self.subTest(tid=tid, title=title):
                self.assertEqual(self.new(tid, "Local", title), 2)
                self.assertEqual(list((self.root / "sdd/tasks").iterdir()), [], "nada é escrito, nem vazio")

    def test_date_comes_from_the_group_before_the_repeat_suffix(self) -> None:
        self.assertEqual(self.new("FIX-20261124-20261125", "Local"), 0)
        task = sddtask.parse(self.root / "sdd/tasks/FIX-20261124-20261125.md")
        self.assertEqual(task.meta["Data de abertura"], "2026-11-25")
        self.assertEqual(self.new("FIX-20261124-2", "Local"), 0)
        task = sddtask.parse(self.root / "sdd/tasks/FIX-20261124-2.md")
        self.assertEqual(task.meta["Data de abertura"], "2026-11-24")

    def test_missing_or_redirected_tasks_dir_and_template_without_skills(self) -> None:
        tasks = self.root / "sdd/tasks"
        with self.subTest("sdd/tasks ausente"):
            tasks.rmdir()
            self.assertEqual(self.new("FIX-20261124", "Local"), 2)
            tasks.mkdir()
        with self.subTest("sdd/tasks symlink para fora da raiz"):
            outside = Path(self.tmp.name + "-fora")
            outside.mkdir()
            self.addCleanup(shutil.rmtree, outside)
            tasks.rmdir()
            tasks.symlink_to(outside, target_is_directory=True)
            self.assertEqual(self.new("FIX-20261124", "Local"), 2)
            self.assertEqual(list(outside.iterdir()), [], "nada escrito fora da raiz")
            tasks.unlink()
            tasks.mkdir()
        with self.subTest("template sem Skills lidas"):
            template = self.root / "sdd/templates/task.md"
            template.write_text(template.read_text().replace("Skills lidas:", "Leituras:"))
            self.assertEqual(self.new("FIX-20261124", "Local"), 2)
            self.assertEqual(list(tasks.iterdir()), [])

    def test_evidence_reports_next_free_input_including_obsolete(self) -> None:
        path = self.root / "sdd/tasks/FIX-20261124.md"
        obsolete = "\n### Antigas (obsoletas)\n\n" + inputs_table("| I-07 | `x` | material | — |")
        fenced = "\n```\n| I-90 | `x` | material | — |\n```\n<!--\n| I-91 | `x` | material | — |\n-->\n"
        path.write_text(record(inputs_table("| I-01 | `x` | material | — |\n| `I-03` | `x` | material | — |"),
                               extra=obsolete + fenced))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sddtask.main(["evidence", "--root", str(self.root), "--task", "FIX-20261124"])
        self.assertIn("próximo input livre: I-08", out.getvalue())
        path.write_text(record(""))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sddtask.main(["evidence", "--root", str(self.root), "--task", "FIX-20261124"])
        self.assertIn("próximo input livre: I-01", out.getvalue())


class ElevateCommandTests(unittest.TestCase):
    """`elevate`: Local aberta → Completa sem alterar IDs, critérios, observações nem hashes."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        sdd = self.root / "sdd"
        for name in validate.REQUIRED_FILES:
            (sdd / name).parent.mkdir(parents=True, exist_ok=True)
            (sdd / name).write_text("# x\n")
        shutil.copyfile(TEMPLATE, sdd / "templates/task.md")
        shutil.copyfile(TEMPLATE.parents[1] / "workflow.md", sdd / "workflow.md")
        for name in validate.REQUIRED_DIRS:
            (sdd / name).mkdir(exist_ok=True)
        for name in ("prompt", "software-testing"):
            (self.root / ".codex/skills" / name).mkdir(parents=True)
            (self.root / ".codex/skills" / name / "SKILL.md").write_text(f"# {name}\n")
        (self.root / "src").mkdir()
        (self.root / "src/a.py").write_text("a = 2\n")
        self.path = sdd / "tasks/FIX-20261124.md"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cmd(self, *args: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return sddtask.main([args[0], "--root", str(self.root), *args[1:]])

    def local_record(self, legacy: bool, legacy_context: bool = True) -> None:
        """Local nova (formato atual) ou antiga (seções 3, 5 e 6 em NOT APPLICABLE), com
        observação e hashes gravados por `evidence`."""
        shutil.rmtree(self.root / "sdd/tasks/FIX-20261124", ignore_errors=True)
        self.assertEqual(self.run_cmd("new", "--task", "FIX-20261124", "--route", "Local", "--title", "Ajuste"), 0)
        text = self.path.read_text()
        text = text.replace("- AC-01: <condição> | método: <…> | esperado: <…>", f"{AC1}\n{AC2}")
        text = text.replace("- Impacto de layout: <sim — superfícies afetadas | não — motivo>",
                            "- Impacto de layout: não — fixture sem superfície renderizada")
        text = text.replace("| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n",
                            "| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n"
                            "| I-01 | `src/a.py` | material | <64 hex> |\n")
        text = text.replace("| Estado |\n|---|---|---|---|---|---|\n",
                            "| Estado |\n|---|---|---|---|---|---|\n"
                            "| AC-01 | <64 hex> | unittest | I-01; sem oráculo separado: exit no critério | exit 0 | APPROVED |\n"
                            "| AC-02 | <64 hex> | leitura | I-01 | pendente de execução | UNVERIFIED |\n")
        text += "\n## Revisão r2 — 2026-11-25 — ajuste\n\nMotivo: nova observação.\n\n### 8. Validação\n\nsem mudança\n"
        context = next(line for line in text.splitlines() if line.startswith("Contexto do validador:"))
        if legacy:
            text = text.replace(context + "\n", "")
            na = f"\n\n{sddtask.LOCAL_NA}\n\n"
            text = text.replace("## 4. Plano", f"## 3. Especificação{na}## 4. Plano")
            text = text.replace("## 7. Execução", f"## 5. Itens de trabalho{na}## 6. Coerência{na}## 7. Execução")
            if legacy_context:
                text = text.replace("\n## 9. Fechamento", "Contexto do validador: raiz, rota Local\n\n## 9. Fechamento")
        else:
            text = text.replace(context, "Contexto do validador: sessão Codex rodada 1, pacote neutro conferido, checkout compartilhado")
        self.path.write_text(text)
        self.assertEqual(self.run_cmd("evidence", "--task", "FIX-20261124", "--write"), 0)

    def snapshot(self) -> dict:
        task = sddtask.parse(self.path)
        observations, _ = sddtask.effective_observations(task)
        inputs, _ = sddtask.recorded_inputs(task)
        def keep(row):
            return {k: v for k, v in row.items() if k not in ("_line", "line")}
        return {
            "criteria": [(c.id, c.sha256) for c in task.criteria],
            "inputs": {k: v["sha256"] for k, v in inputs.items()},
            "observations": {k: keep(v) for k, v in observations.items()},
            "freshness": [keep(r) for r in sddtask.freshness(task, self.root)],
            "sections": {n: task.section_text(n) for n in (1, 2, 7, 8, 9) if n != 8}
                        | {8: [line for _, line in task.sections[8]  # elevate só acrescenta o contexto do validador
                             if line.strip() and not line.startswith("Contexto do validador")]},
            "revisions": [(r.rev, r.stages) for r in task.revisions],
            "meta": {k: v for k, v in task.meta.items() if k != "Rota"},
        }

    def test_elevate_preserves_ids_hashes_and_observations(self) -> None:
        for legacy, legacy_context in ((False, True), (True, True), (True, False)):
            with self.subTest(legacy=legacy, contexto=legacy_context):
                self.path.unlink(missing_ok=True)
                self.local_record(legacy, legacy_context)
                before = self.snapshot()
                raw_before = self.path.read_text()
                self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "risco de migração"), 0)
                after = self.snapshot()
                raw = self.path.read_text()
                for key in before:
                    if key == "revisions":
                        self.assertEqual([r for r, _ in after[key]], [r for r, _ in before[key]])
                        self.assertEqual([[(n, [line for _, line in ls]) for n, ls in s.items()] for _, s in after[key]],
                                         [[(n, [line for _, line in ls]) for n, ls in s.items()] for _, s in before[key]])
                    else:
                        self.assertEqual(after[key], before[key], key)
                task = sddtask.parse(self.path)
                self.assertEqual(task.meta["Rota"], "Completa — risco de migração")
                contexts_before = [line for line in raw_before.splitlines() if line.startswith("Contexto do validador:")]
                contexts_after = [line for line in raw.splitlines() if line.startswith("Contexto do validador:")]
                if contexts_before:
                    self.assertEqual(contexts_after, contexts_before, "contexto existente preservado literalmente")
                else:
                    template_context = next(line for line in TEMPLATE.read_text().splitlines()
                                            if line.startswith("Contexto do validador:"))
                    self.assertEqual(contexts_after, [template_context], "legado recebe somente o campo ausente")
                self.assertEqual(sorted(task.sections), list(range(1, 10)))
                self.assertNotIn(sddtask.LOCAL_NA, raw)
                self.assertEqual([t.header[0] for t in task.tables(4)], ["Decisão", "SKILL.md"])
                self.assertIn("ADR:", task.section_text(4))
                self.assertLess(raw.index("## 3."), raw.index("## 4."))
                self.assertLess(raw.index("## 6."), raw.index("## 7."))
                kept = [line for line in raw_before.splitlines() if not line.startswith("- Rota:")
                        and line != sddtask.LOCAL_NA]
                self.assertTrue(all(line in raw.splitlines() for line in kept), "nenhuma linha removida")
                errs = validate.task_errors(self.root, self.path, None)
                self.assertTrue(any(e.startswith(("etapa 3", "etapa 4", "etapa 5", "etapa 6")) for e in errs), errs)
                filled = (raw.replace("- REQ-01: <…>", "- REQ-01: a() retorna 2\n- AC-02 → REQ-01")
                          .replace("| D-01 | REQ-01 | | |", "| D-01 | REQ-01 | ajuste | nenhuma: reparo |")
                          .replace("| T-01 | D-01 | | — | | | |",
                                   "| T-01 | D-01 | `src/a.py` (implementador) | — | AC-01, AC-02 | exit 0 | `software-testing` |")
                          .replace("| `.codex/skills/prompt/SKILL.md` | etapas 1\u20132 | <…> |",
                                   "| `.codex/skills/prompt/SKILL.md` | etapas 1\u20132 | ACs |\n"
                                   "| `.codex/skills/software-testing/SKILL.md` | etapa 5 | casos |"))
                self.path.write_text(filled)
                self.assertEqual(self.validate_matrix(), 0, "seções 3\u20135 preenchidas: matriz exit 0")
                self.path.unlink()

    def validate_matrix(self) -> int:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = validate.main(["--root", str(self.root), "--task", "FIX-20261124", "--matrix"])
        self.assertEqual(code, 0, out.getvalue())
        return code

    def test_elevate_refuses_closed_or_full(self) -> None:
        self.local_record(legacy=False)
        text = self.path.read_text()
        for label, mutated in (("concluída", text.replace("- Estado: aberta", "- Estado: concluída")),
                               ("bloqueada", text.replace("- Estado: aberta", "- Estado: bloqueada — x")),
                               ("Completa", text.replace("- Rota: Local", "- Rota: Completa"))):
            with self.subTest(label):
                self.path.write_text(mutated)
                before = self.path.read_bytes()
                self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "x"), 2)
                self.assertEqual(self.path.read_bytes(), before)
        self.path.write_text(text)
        self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "a\nb"), 2)
        self.assertEqual(self.run_cmd("elevate", "--task", "../x", "--reason", "x"), 2)

    def test_elevate_conflict(self) -> None:
        self.local_record(legacy=False)
        external = "# FIX-20261124 — edição de outro autor\n"
        real = sddtask.new_record

        def edit_then_build(*args):
            self.path.write_text(external)
            return real(*args)

        with patch.object(sddtask, "new_record", side_effect=edit_then_build):
            self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "x"), 1)
        self.assertEqual(self.path.read_text(), external)
        self.assertEqual([p.name for p in self.path.parent.iterdir() if ".elevating-" in p.name], [])

    def test_elevate_preserves_mode(self) -> None:
        """SDD-FECHAMENTO-20261128, AC-11: a troca atômica mantém o modo do registro (umask 022
        fixado, para que o modo padrão do temporário seja 0644 e diferente do registro)."""
        old_umask = os.umask(0o022)
        self.addCleanup(os.umask, old_umask)
        for mode in (0o600, 0o640):
            with self.subTest(modo=oct(mode)):
                self.path.unlink(missing_ok=True)
                self.local_record(legacy=False)
                os.chmod(self.path, mode)
                before = self.path.read_bytes()
                self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "risco"), 0)
                self.assertNotEqual(self.path.read_bytes(), before, "o registro foi regravado")
                self.assertEqual(stat.S_IMODE(os.stat(self.path).st_mode), mode)
                self.assertEqual([p.name for p in self.path.parent.iterdir() if ".elevating-" in p.name], [])

    def test_atomic_replace_mode_at_replace_instant(self) -> None:
        """SDD-FECHAMENTO-20261128, AC-14: o modo é aplicado ao temporário antes de `os.replace`;
        medir só depois da troca não distingue `chmod` posterior (janela com o modo errado)."""
        old_umask = os.umask(0o022)
        self.addCleanup(os.umask, old_umask)
        real = sddtask.os.replace
        for mode in (0o600, 0o640):
            with self.subTest(modo=oct(mode)):
                self.local_record(legacy=False)
                os.chmod(self.path, mode)
                seen: list[int] = []

                def replace(src, dst, *, seen=seen):
                    seen.append(stat.S_IMODE(os.stat(src).st_mode))
                    return real(src, dst)

                with patch.object(sddtask.os, "replace", side_effect=replace):
                    self.assertEqual(self.run_cmd("elevate", "--task", "FIX-20261124", "--reason", "risco"), 0)
                self.assertEqual(seen, [mode])
                self.path.unlink()


if __name__ == "__main__":
    unittest.main()
