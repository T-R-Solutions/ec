#!/usr/bin/env python3
"""Diagnósticos de evidência, saída derivada e retomada seletiva (SDD-EVIDENCIA-20261128).

Um caso por partição de AC-01 (input relevante, arquivo alheio, saída derivada, input histórico),
AC-02 (repetição, dependência alterada dentro e fora do trecho, extratores e declarações
rejeitadas) e AC-03 (ACs dependentes). O oráculo é o status, o diagnóstico e o exit sobre bytes
relidos do disco, não a implementação. Stdlib apenas.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
T = importlib.import_module("sddtask")
V = importlib.import_module("validate")
C = importlib.import_module("closure")
TV = importlib.import_module("test_validate")  # módulo, não a classe: a descoberta não repete a suíte
TS = importlib.import_module("test_sddtask")

ID = "FIX-20261124"
HOLE = "`<64 hex>`"
AC3 = "- AC-03: h() documentada | método: leitura | esperado: seção presente"
DOC = "# Doc\n\nintro\n\n## Alvo\n\nlinha alvo 1\nlinha alvo 2\n\n## Outra\n\ntexto outra\n"
DADOS = {"a": [{"b": 1}], "x/y": "barra"}
FULL9 = TV.ValidatorTests.FULL9
BLOCKED9 = FULL9.replace("- Estado final: concluída", "- Estado final: bloqueada")


def inputs(*rows: str) -> str:
    return TS.inputs_table("\n".join(rows))


def observations(*rows: str) -> str:
    return TS.ac_table("\n".join(rows))


def obs(ac: str, refs: str, state: str = "APPROVED") -> str:
    return f"| {ac} | {HOLE} | unittest | {refs} | exit 0 | {state} |"


def record(evidence: str, *, state: str = "aberta", three: bool = False) -> str:
    """Registro Completa válido (fixture de test_validate) com a seção 8 substituída."""
    section9 = {"aberta": "- Estado final: aberta", "concluída": FULL9}.get(state.split()[0], BLOCKED9)
    kw = {}
    if three:
        kw = {"ac2": f"{TV.AC2}\n{AC3}", "reqs": "- REQ-01: f\n- REQ-02: g\n- AC-01 → REQ-01\n- AC-02 → REQ-02\n"
              "- AC-03 → REQ-02", "items": "| T-01 | D-01 | `src/f.py` | — | AC-01 | exit 0 | `software-testing` |\n"
              "| T-02 | D-01 | `src/g.py` | T-01 | AC-02, AC-03 | exit 0 | nenhuma: só renomeia |"}
    base = TV.task("0" * 64, state=state, section9=section9, **kw)
    start, end = base.index("## 8. Validação\n"), base.index("## 9. Fechamento")
    return base[:start] + "## 8. Validação\n\n" + evidence + "\n" + base[end:]


class Base(TV.ValidatorTests):
    def setUp(self) -> None:
        super().setUp()
        self.path = self.root / f"sdd/tasks/{ID}.md"
        (self.root / "src/outro.py").write_text("outro = 1\n")
        (self.root / "doc.md").write_text(DOC)
        (self.root / "dados.json").write_text(json.dumps(DADOS))

    def put(self, text: str) -> None:
        self.path.write_text(text)

    def cli(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = T.main(["evidence", "--root", str(self.root), "--task", ID, *args])
        return code, out.getvalue(), err.getvalue()

    def rows(self) -> list[dict[str, str]]:
        return T.freshness(T.parse(self.path), self.root)

    def row(self, iid: str, kind: str = "input") -> dict[str, str]:
        return next(r for r in self.rows() if r["kind"] == kind and r["id"] == iid)

    def deps(self) -> dict[str, list[str]]:
        task = T.parse(self.path)
        return T.dependents(task, T.freshness(task, self.root))

    def edit(self, rel: str, old: str, new: str) -> None:
        p = self.root / rel
        text = p.read_text()
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1))

    def digest(self) -> str:
        return hashlib.sha256(self.path.read_bytes()).hexdigest()

    def stage8_errors(self) -> list[str]:
        return [e for e in V.task_errors(self.root, self.path, self.pattern) if e.startswith("etapa 8")]


for _name in list(TV.ValidatorTests.__dict__):
    if _name.startswith("test_"):
        setattr(Base, _name, None)


class InputDiagnosisTests(Base):
    """AC-01: quatro fixtures, quatro diagnósticos; bytes do registro preservados; digest nunca conferido."""

    def scenario(self, case: str, state: str = "aberta") -> dict[str, str]:
        """Prepara a fixture do caso, grava os hashes, aplica a alteração e devolve a linha afetada."""
        if case == "derivada":
            ev = inputs("| I-01 | `doc.md` | material | " + HOLE + " |",
                        "| I-02 | derivado `secao:Alvo` de I-01 | material | " + HOLE + " |",
                        "| I-03 | `src/t.py` | oráculo | " + HOLE + " |")
            self.put(record(ev + "\n" + observations(obs("AC-01", "I-02, I-03")), state=state))
        else:
            ev = inputs("| I-01 | `src/f.py` | material | " + HOLE + " |", "| I-02 | `src/t.py` | oráculo | " + HOLE + " |")
            self.put(record(ev + "\n" + observations(obs("AC-01", "I-01, I-02")), state=state))
        self.assertEqual(self.cli("--write")[0], 0)
        self.before = self.rows()
        if case == "relevante" or case == "histórico":
            self.edit("src/f.py", "f = 2", "f = 3")
        elif case == "alheio":
            self.edit("src/outro.py", "outro = 1", "outro = 2")
        elif case == "derivada":
            self.edit("doc.md", "linha alvo 2", "linha alvo 2 alterada")
        affected = {"relevante": "I-01", "alheio": "I-01", "histórico": "I-01", "derivada": "I-02"}[case]
        return self.row(affected)

    def test_relevant_input_changed(self) -> None:
        r = self.scenario("relevante")
        self.assertEqual((r["status"], r["diagnosis"], r["phase"]), ("stale", "bytes divergentes", ""))
        code, out, _ = self.cli("--check")
        self.assertEqual(code, 1, out)
        self.assertIn("stale              input      I-01", out)
        self.assertEqual(self.deps(), {"AC-01": ["I-01"]})
        self.assertIn("ACs a reobservar: AC-01\n", out)

    def test_unrelated_file_changed(self) -> None:
        r = self.scenario("alheio")
        self.assertEqual(self.rows(), self.before, "arquivo que nenhum input cita não muda nenhuma linha")
        self.assertEqual((r["status"], r["diagnosis"]), ("fresh", "bytes conferidos"))
        code, out, _ = self.cli("--check")
        self.assertEqual(code, 0, out)
        self.assertIn("ACs a reobservar: nenhum\n", out)

    def test_derived_output_changed(self) -> None:
        r = self.scenario("derivada")
        self.assertEqual((r["status"], r["diagnosis"]), ("stale", "repetição divergente"))
        self.assertEqual(self.deps(), {"AC-01": ["I-02"]})
        code, out, _ = self.cli("--check")
        self.assertEqual(code, 1, out)
        self.assertIn("retomada  AC-01 ← I-02 (repetição divergente)", out)

    def test_digest_cell_is_reported_apart(self) -> None:
        ev = inputs("| I-01 | `doc.md` | material | " + HOLE + " |",
                    "| I-02 | derivado `secao:Alvo` de I-01 | material | " + HOLE + " |",
                    f"| I-03 | saída de `cmd` | oráculo | `{'a' * 64}` |")
        self.put(record(ev + "\n" + observations(obs("AC-01", "I-02, I-03"))))
        self.cli("--write")
        for change in (None, ("doc.md", "linha alvo 1", "outra coisa")):
            if change:
                self.edit(*change)
            r = self.row("I-03")
            self.assertEqual((r["status"], r["diagnosis"]), ("unverifiable", "digest sem conferência automática"))
        self.edit("doc.md", "outra coisa", "linha alvo 1")
        code, out, _ = self.cli()
        self.assertEqual(code, 0, out)
        self.assertIn("classes: bytes conferidos 1; repetição conferida 1; digest sem conferência 1; "
                      "após o fechamento 0; divergentes 0\n", out)
        self.assertRegex(out, r"unverifiable +input +I-03 .* — digest sem conferência automática\n")

    def test_historical_input_changed(self) -> None:
        for state in ("concluída", "bloqueada — falta parecer"):
            with self.subTest(state=state):
                self.assertEqual(self.stage8_errors() if self.path.exists() else [], [])
                (self.root / "src/f.py").write_text("f = 2\n")
                r = self.scenario("histórico", state=state)
                self.assertEqual((r["status"], r["phase"], r["diagnosis"]),
                                 ("stale", "pós-fechamento", "alterado após o fechamento (bytes divergentes)"))
                self.assertEqual(self.stage8_errors(), [], "drift pós-fechamento é retomada, não falha")
                code, out, _ = self.cli("--check")
                self.assertEqual(code, 1, "o check da própria task continua apontando a retomada")
                self.assertIn("após o fechamento 1", out)
        # Contraprova: a mesma alteração em task aberta é falha corrente da etapa 8.
        (self.root / "src/f.py").write_text("f = 2\n")
        r = self.scenario("relevante")
        self.assertEqual(r["phase"], "")
        self.assertTrue(any("AC-01 APPROVED com input I-01 stale" in e for e in self.stage8_errors()))

    def test_four_cases_have_distinct_diagnoses(self) -> None:
        seen = {}
        for case, state in (("relevante", "aberta"), ("alheio", "aberta"), ("derivada", "aberta"),
                            ("histórico", "concluída")):
            for rel, text in (("src/f.py", "f = 2\n"), ("src/outro.py", "outro = 1\n"), ("doc.md", DOC)):
                (self.root / rel).write_text(text)
            seen[case] = self.scenario(case, state=state)["diagnosis"]
        self.assertEqual(len(set(seen.values())), 4, seen)

    def test_record_bytes_preserved(self) -> None:
        for case in ("relevante", "alheio", "derivada", "histórico"):
            with self.subTest(case=case):
                for rel, text in (("src/f.py", "f = 2\n"), ("src/outro.py", "outro = 1\n"), ("doc.md", DOC)):
                    (self.root / rel).write_text(text)
                self.scenario(case, state="concluída" if case == "histórico" else "aberta")
                self.assertNotIn("<64 hex>", self.path.read_text())
                before = self.digest()
                for args in ((), ("--check",), ("--check", "--require-all"), ("--write",)):
                    self.cli(*args)
                    self.assertEqual(self.digest(), before, args)

    def test_digest_alone_is_never_checked(self) -> None:
        ev = inputs(f"| I-02 | saída de `sha256sum kit/a` | material | `{'b' * 64}` |",
                    f"| I-03 | saída de `sha256sum kit/b` | oráculo | `{'c' * 64}` |",
                    "| I-04 | `src/f.py` | material | " + HOLE + " |",
                    "| I-05 | `src/t.py` | oráculo | " + HOLE + " |")
        rows = observations(obs("AC-01", "I-02, I-03"), obs("AC-02", "I-04, I-05"))
        self.put(record(ev + "\n" + rows))
        self.cli("--write")
        code, out, _ = self.cli("--check")
        self.assertEqual(code, 0, out)
        code, out, _ = self.cli("--check", "--require-all")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"no-checked-input +reference +AC-01 ")
        self.assertNotRegex(out, r"no-checked-input +reference +AC-02 ")
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"observação +FAIL AC-01 .*no-checked-input")
        self.assertRegex(out, r"observação +INFO AC-01→I-02 +input I-02 unverifiable \(digest sem conferência")
        self.edit(f"sdd/tasks/{ID}.md", "| I-02, I-03 |", "| I-02, I-03, I-04 |")
        self.cli("--write")
        code, out, _ = self.cli("--check", "--require-all")
        self.assertEqual(code, 0, out)

    def close(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = C.main_close(self.root, self.path)
        return code, out.getvalue()


class DerivedOutputTests(Base):
    """AC-02: derivada conferida por repetição; dependência alterada no trecho → stale."""

    def derived(self, spec: str = "secao:Alvo", dep: str = "`doc.md`", extra: str = "") -> None:
        ev = inputs(f"| I-01 | {dep} | material | {HOLE} |", f"| I-02 | derivado `{spec}` de I-01 | material | {HOLE} |",
                    f"| I-03 | `src/t.py` | oráculo | {HOLE} |" + extra)
        self.put(record(ev + "\n" + observations(obs("AC-01", "I-02, I-03"), obs("AC-02", "I-02, I-03"))))

    def test_repetition_without_change_is_checked(self) -> None:
        self.derived()
        code, _, err = self.cli("--write")
        self.assertEqual((code, err), (0, ""))
        text = self.path.read_text()
        excerpt = "## Alvo\n\nlinha alvo 1\nlinha alvo 2\n\n".encode()
        self.assertIn(f"| I-02 | derivado `secao:Alvo` de I-01 | material | `{hashlib.sha256(excerpt).hexdigest()}` |", text)
        self.assertIn(f"| I-01 | `doc.md` | material | `{hashlib.sha256(DOC.encode()).hexdigest()}` |", text)
        r = self.row("I-02")
        self.assertEqual((r["status"], r["diagnosis"]), ("repeated", "repetição conferida"))
        self.assertEqual(self.cli("--check", "--require-all")[0], 0)
        self.assertEqual(self.stage8_errors(), [])

    def test_dependency_changed_inside_excerpt_is_stale(self) -> None:
        self.derived()
        self.cli("--write")
        self.edit("doc.md", "linha alvo 1", "linha alvo 1 mudou")
        self.assertEqual(self.row("I-02")["status"], "stale")
        self.assertEqual(self.cli("--check")[0], 1)
        self.assertTrue(any("com input I-02 stale" in e for e in self.stage8_errors()))

    def test_dependency_changed_outside_excerpt(self) -> None:
        self.derived()
        self.cli("--write")
        self.edit("doc.md", "texto outra", "texto outra mudou")
        r = self.row("I-02")
        self.assertEqual(r["status"], "repeated")
        self.assertIn("fora do trecho", r["diagnosis"])
        self.assertEqual(self.row("I-01")["status"], "dependency-changed")
        code, out, _ = self.cli("--check", "--require-all")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.deps(), {})

    def test_extractors(self) -> None:
        doc = DOC.encode()
        cases = [
            ("linhas", "2-3", doc, b"\nintro\n"),
            ("linhas", "2-99", doc, "trecho ausente"),
            ("json", "/a/0/b", json.dumps(DADOS).encode(), b"1"),
            ("json", "/x~1y", json.dumps(DADOS).encode(), '"barra"'.encode()),
            ("json", "", b'{"b": 1, "a": [2]}', b'{"a":[2],"b":1}'),
            ("json", "/nao", json.dumps(DADOS).encode(), "trecho ausente"),
            ("json", "/a", b"{nao json", "não é JSON"),
            ("secao", "Alvo", doc, b"## Alvo\n\nlinha alvo 1\nlinha alvo 2\n\n"),
            ("secao", "Alvo", doc + b"\n## Alvo\n\nde novo\n", "trecho ambíguo"),
            ("secao", "Escondida", b"# D\n\n```\n## Escondida\n```\n", "trecho ausente"),
            ("secao", "Alvo", b"\xff\xfe", "não é UTF-8"),
        ]
        for name, arg, data, expected in cases:
            with self.subTest(extractor=name, arg=arg):
                fn = T.EXTRACTORS[name][1]
                if isinstance(expected, bytes):
                    self.assertEqual(fn(data, arg), expected)
                else:
                    with self.assertRaises(T.ExtractionError) as ctx:
                        fn(data, arg)
                    self.assertIn(expected, str(ctx.exception))
        self.derived(spec="linhas:2-99")
        self.cli("--write")
        r = self.row("I-02")
        self.assertEqual(r["status"], "stale", "trecho ausente nos bytes atuais não é conferido")
        self.assertIn("trecho ausente", r["diagnosis"])

    def test_lines_split_only_on_newline(self) -> None:
        """`linhas:` conta linhas como editor e Git: só "\\n" quebra; "\\r\\n" fica no fim da linha."""
        fn = T.EXTRACTORS["linhas"][1]
        for sep in ("\f", "\v", "\x1c", "\x1d", "\x1e", "\x85", " ", " ", "\r"):
            with self.subTest(sep=repr(sep)):
                data = f"um\ndois{sep}meio\ntres\n".encode()
                self.assertEqual(fn(data, "2-2"), f"dois{sep}meio\n".encode())
                self.assertEqual(fn(data, "3-3"), b"tres\n")
                with self.assertRaises(T.ExtractionError) as ctx:
                    fn(data, "4-4")
                self.assertIn("além do fim (3 linhas)", str(ctx.exception))
        crlf = b"um\r\ndois\r\ntres"
        self.assertEqual(fn(crlf, "1-2"), b"um\r\ndois\r\n")
        self.assertEqual(fn(crlf, "3-3"), b"tres")
        self.assertEqual(fn(b"um\n\n", "2-2"), b"\n")
        with self.assertRaises(T.ExtractionError):
            fn(b"um\n\n", "3-3")

    def test_section_heading_only_at_physical_line_start(self) -> None:
        """SDD-EVIDENCIA-20261128, AC-06: `secao:` divide como `linhas:` (só "\\n"); `# ` depois de
        separador Unicode ou de controle no meio de uma linha física não é título. Oráculo
        independente: os bytes divididos em b"\\n", sem decodificar."""
        fn = T.EXTRACTORS["secao"][1]
        for sep in ("\u2028", "\u2029", "\x85", "\f", "\v", "\x1c", "\x1d", "\x1e"):
            with self.subTest(sep=repr(sep)):
                data = f"# Doc\n\n## Alvo\n\ntexto{sep}# Segundo\nmais{sep}## Outra\r\nfim\n\n## Real\n\nx\n".encode()
                physical = data.split(b"\n")
                start = physical.index(b"## Alvo")
                end = physical.index(b"## Real")
                expected = b"\n".join(physical[start:end]) + b"\n"
                self.assertEqual(fn(data, "Alvo"), expected)
                self.assertIn(f"texto{sep}# Segundo".encode(), fn(data, "Alvo"))
                for title in ("Segundo", "Outra"):
                    with self.assertRaises(T.ExtractionError) as ctx:
                        fn(data, title)
                    self.assertIn("trecho ausente", str(ctx.exception))
                self.assertEqual(fn(data, "Alvo"), T.EXTRACTORS["linhas"][1](data, f"{start + 1}-{end}"))

    def test_rejected_declarations(self) -> None:
        (self.root / "link.md").symlink_to(self.root / "doc.md")
        (self.root / "big.md").write_text("x" * 11)
        cases = [
            ("sh:ls", "`doc.md`", "", "malformed", "fora da lista"),
            ("linhas:3-1", "`doc.md`", "", "malformed", "linhas"),
            ("json:a", "`dados.json`", "", "malformed", "ponteiro"),
            ("secao:Alvo", "`doc.md`", "I-99", "malformed", "inexistente"),
            ("secao:Alvo", "derivado `linhas:1-2` de I-03", "", "malformed", "derivado de derivado"),
            ("secao:Alvo", f"`sdd/tasks/{ID}.md`", "", "malformed", "próprio registro"),
            ("secao:Alvo", "`/etc/hostname`", "", "escaping", "fora da raiz"),
            ("secao:Alvo", "`link.md`", "", "missing", "symlink"),
            ("secao:Alvo", "`big.md`", "", "malformed", "acima de 10 bytes"),
            ("secao:Alvo", "saída de `cat doc.md`", "", "malformed", "sem caminho"),
        ]
        for spec, dep, other, status, fragment in cases:
            with self.subTest(spec=spec, dep=dep, other=other):
                self.derived(spec=spec, dep=dep)
                if other:
                    self.edit(f"sdd/tasks/{ID}.md", "de I-01 |", f"de {other} |")
                with patch.object(T, "MAX_DERIVED_SOURCE", 10):
                    code, _, err = self.cli("--write")
                    r = self.row("I-02")
                self.assertEqual(r["status"], status, r)
                self.assertIn(fragment, r["diagnosis"])
                self.assertIn("I-02 não preenchido", err)
                self.assertEqual(code, 1)
                self.assertIn(f"| I-02 | derivado `{spec}` de {other or 'I-01'} | material | {HOLE} |",
                              self.path.read_text(), "célula da derivada inválida continua vazia")
        malformed = T.derived_spec("derivado `linhas 2-3` de I-01")
        self.assertTrue(malformed and malformed.error.startswith("sintaxe"))
        self.assertIsNone(T.derived_spec("saída de `ls`"), "outra forma continua digest")

    def test_no_process_is_started(self) -> None:
        self.derived()
        guards = [patch.object(subprocess, "run", side_effect=AssertionError("subprocess.run")),
                  patch.object(subprocess, "Popen", side_effect=AssertionError("subprocess.Popen")),
                  patch.object(os, "system", side_effect=AssertionError("os.system")),
                  patch.object(os, "popen", side_effect=AssertionError("os.popen"))]
        with contextlib.ExitStack() as stack:
            for guard in guards:
                stack.enter_context(guard)
            T.write_hashes(T.parse(self.path), self.root)
            T.freshness(T.parse(self.path), self.root)
            code, out, _ = self.cli("--check", "--require-all")
        self.assertEqual(code, 0, out)
        source = (TOOLS / "sddtask.py").read_text()
        self.assertNotRegex(source, r"\bimport subprocess\b|os\.system|os\.popen|\beval\(|\bexec\(")

    def test_write_refuses_with_divergent_dependency(self) -> None:
        self.derived()
        dep_sha = hashlib.sha256(DOC.encode()).hexdigest()
        self.edit(f"sdd/tasks/{ID}.md", f"| I-01 | `doc.md` | material | {HOLE} |", f"| I-01 | `doc.md` | material | `{dep_sha}` |")
        self.edit("doc.md", "linha alvo 1", "linha alvo 1 nova")
        code, _, err = self.cli("--write")
        self.assertEqual(code, 1)
        self.assertIn("I-02 não preenchido: sha256 registrado de I-01 difere dos bytes atuais", err)
        self.assertIn(f"| I-02 | derivado `secao:Alvo` de I-01 | material | {HOLE} |", self.path.read_text())
        self.assertEqual(self.row("I-02")["status"], "malformed")
        self.assertEqual(self.cli("--check")[0], 1)

    def test_validate_tolerates_derived_after_close(self) -> None:
        for state in ("concluída", "aberta"):
            with self.subTest(state=state):
                (self.root / "doc.md").write_text(DOC)
                self.derived()
                if state == "concluída":
                    self.put(self.path.read_text().replace("- Estado: aberta", "- Estado: concluída")
                             .replace("- Estado final: aberta", FULL9))
                self.cli("--write")
                self.assertEqual(V.task_errors(self.root, self.path, self.pattern), [])
                self.edit("doc.md", "linha alvo 1", "linha alvo 1 depois")
                errs = self.stage8_errors()
                if state == "concluída":
                    self.assertEqual(errs, [])
                    self.assertEqual(self.row("I-02")["diagnosis"], "alterado após o fechamento (repetição divergente)")
                    (self.root / "doc.md").unlink()
                    self.assertEqual(self.stage8_errors(), [], "dependência removida depois do fechamento")
                else:
                    self.assertTrue(any("AC-01 APPROVED com input I-02 stale" in e for e in errs), errs)

    def test_validate_rejects_dependency_in_local(self) -> None:
        (self.root / ".local/x").mkdir(parents=True)
        (self.root / ".local/x/doc.md").write_text(DOC)
        for state in ("aberta", "concluída"):
            with self.subTest(state=state):
                self.derived(dep="`.local/x/doc.md`")
                if state == "concluída":
                    self.put(self.path.read_text().replace("- Estado: aberta", "- Estado: concluída")
                             .replace("- Estado final: aberta", FULL9))
                self.cli("--write")
                self.assertEqual(self.row("I-02")["status"], "repeated")
                errs = self.stage8_errors()
                self.assertTrue(any("com input I-02 em .local/" in e for e in errs), errs)


class ResumeTests(Base):
    """AC-03: só os ACs que citam o input alterado (direto ou por derivada) são indicados."""

    def three(self, *, state: str = "aberta", derived: bool = False) -> None:
        rows = [f"| I-02 | `doc.md` | material | {HOLE} |", f"| I-03 | `src/f.py` | material | {HOLE} |"]
        if derived:
            rows.append(f"| I-04 | derivado `secao:Alvo` de I-02 | material | {HOLE} |")
        alone = "; sem oráculo separado: esperado no critério"
        obs_rows = [obs("AC-01", "I-02" + alone), obs("AC-02", ("I-04" if derived else "I-02") + alone),
                    obs("AC-03", "I-03" + alone)]
        self.put(record(inputs(*rows) + "\n" + observations(*obs_rows), state=state, three=True))
        self.assertEqual(self.cli("--write")[0], 0)
        self.assertEqual(self.deps(), {})

    def test_resume_lists_only_dependents(self) -> None:
        for state in ("aberta", "concluída"):
            with self.subTest(state=state):
                (self.root / "doc.md").write_text(DOC)
                self.three(state=state)
                self.edit("doc.md", "intro", "intro alterada")
                self.assertEqual(list(self.deps()), ["AC-01", "AC-02"])
                _, out, _ = self.cli("--check")
                self.assertIn("ACs a reobservar: AC-01, AC-02\n", out)

    def test_resume_through_derived(self) -> None:
        self.three(derived=True)
        self.edit("doc.md", "linha alvo 2", "linha alvo 2 alterada")
        self.assertEqual(self.deps(), {"AC-01": ["I-02"], "AC-02": ["I-04", "I-02"]},
                         "derivada divergente traz a dependência alterada como causa")
        self.edit("doc.md", "linha alvo 2 alterada", "linha alvo 2")
        self.edit("doc.md", "texto outra", "texto fora do trecho")
        self.assertEqual(list(self.deps()), ["AC-01"], "fora do trecho só o AC que cita o arquivo")

    def test_reobservation_preserves_previous_lines(self) -> None:
        self.three()
        self.edit("doc.md", "intro", "intro alterada")
        before = self.path.read_bytes()
        rev = ("\n## Revisão r2 — 2026-11-28\n\n### 8. Validação\n\n"
               + inputs(f"| I-05 | `doc.md` | material | {HOLE} |", f"| I-06 | `doc.md` | material | {HOLE} |")
               + "\n" + observations(obs("AC-01", "I-05"), obs("AC-02", "I-06")))
        self.path.write_bytes(before + rev.encode())
        self.assertEqual(self.cli("--write")[0], 0)
        code, out, _ = self.cli("--check", "--require-all")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.path.read_bytes()[:len(before)], before, "linhas anteriores com os mesmos bytes")
        current, _ = T.effective_observations(T.parse(self.path))
        self.assertEqual({ac: o["_layer"] for ac, o in current.items()}, {"AC-01": "r2", "AC-02": "r2", "AC-03": "r0"})

    def test_close_targets_only_dependents(self) -> None:
        self.three()
        self.edit("doc.md", "intro", "intro alterada")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = C.main_close(self.root, self.path)
        self.assertEqual(code, 1)
        targets = re.findall(r"^observação +FAIL (\S+)", out.getvalue(), re.M)
        self.assertEqual(sorted({t.split("→")[0] for t in targets}), ["AC-01", "AC-02"], out.getvalue())
        self.assertNotIn("alterado após o fechamento", out.getvalue(), "task aberta: o candidato não é fechamento")
        self.assertIn("AC-01→I-02", targets)
        self.assertIn("AC-02→I-02", targets)


@unittest.skipIf(os.geteuid() == 0, "root lê arquivo com permissão 000")
class UnreadableInputTests(Base):
    """SDD-FECHAMENTO-20261128 AC-15 (r3, D-16): input ilegível é status `unreadable` com o erro no
    diagnóstico e conta como problema; `evidence --check` sai 1, sem traceback nem exit 2."""

    def unreadable(self, rel: str) -> None:
        target = self.root / rel
        os.chmod(target, 0)

        def restore() -> None:  # tearDown remove a raiz antes das limpezas registradas
            with contextlib.suppress(FileNotFoundError):
                os.chmod(target, 0o644)

        self.addCleanup(restore)

    def test_direct_input(self) -> None:
        ev = inputs("| I-01 | `src/f.py` | material | " + HOLE + " |", "| I-02 | `src/t.py` | oráculo | " + HOLE + " |")
        self.put(record(ev + "\n" + observations(obs("AC-01", "I-01, I-02"))))
        self.assertEqual(self.cli("--write")[0], 0)
        self.unreadable("src/f.py")
        r = self.row("I-01")
        self.assertEqual(r["status"], "unreadable")
        self.assertTrue(r["diagnosis"].startswith("leitura falhou: PermissionError: "), r["diagnosis"])
        self.assertIn("src/f.py", r["diagnosis"])
        self.assertIn("unreadable", T.PROBLEM_STATUSES)
        self.assertEqual(self.deps(), {"AC-01": ["I-01"]})
        code, out, err = self.cli("--check")
        self.assertEqual(code, 1, out + err)
        self.assertEqual(err, "", "sem traceback nem 'erro de leitura'")
        self.assertRegex(out, r"unreadable +input +I-01 .* — leitura falhou: PermissionError")
        self.assertIn("retomada  AC-01 ← I-01 (leitura falhou: PermissionError", out)
        self.assertIn("ACs a reobservar: AC-01\n", out)
        self.assertTrue(any("AC-01 APPROVED com input I-01 unreadable" in e for e in self.stage8_errors()))
        # Pela CLI real (processo separado): exit 1, stderr vazio, sem traceback.
        proc = subprocess.run([sys.executable, "-B", str(TOOLS / "sddtask.py"), "evidence", "--root", str(self.root),
                               "--task", ID, "--check"], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "", "sem traceback nem 'erro de leitura'")
        self.assertRegex(proc.stdout, r"unreadable +input +I-01 .* — leitura falhou: PermissionError")

    def test_derived_dependency(self) -> None:
        ev = inputs("| I-01 | `doc.md` | material | " + HOLE + " |",
                    "| I-02 | derivado `secao:Alvo` de I-01 | material | " + HOLE + " |",
                    "| I-03 | `src/t.py` | oráculo | " + HOLE + " |")
        self.put(record(ev + "\n" + observations(obs("AC-01", "I-02, I-03"))))
        self.assertEqual(self.cli("--write")[0], 0)
        self.unreadable("doc.md")
        r = self.row("I-02")
        self.assertEqual(r["status"], "unreadable")
        self.assertIn("dependência I-01 ilegível: PermissionError", r["diagnosis"])
        code, out, err = self.cli("--check")
        self.assertEqual(code, 1, out + err)
        self.assertEqual(err, "")
        self.assertIn("ACs a reobservar: AC-01\n", out)


class ClosedStatesTests(unittest.TestCase):
    def test_single_definition(self) -> None:
        self.assertIs(V.CLOSED_STATES, T.CLOSED_STATES)
        source = (TOOLS / "closure.py").read_text() + (TOOLS / "validate.py").read_text()
        self.assertNotIn('("concluída", "incompleta", "bloqueada")', source)


if __name__ == "__main__":
    unittest.main()
