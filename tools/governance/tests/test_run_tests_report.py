"""Relatório de escopo e resultado do run-tests.py, com resultado simulado (sem rodar o runner,
para não haver recursão). Stdlib."""

import importlib.machinery
import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
LOADER = importlib.machinery.SourceFileLoader("run_tests_subject", str(ROOT / "tools/governance/scripts/run-tests.py"))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
RT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RT)
BY_DIR = {"tools/governance/tests": 3, "sdd/tools/tests": 2, "scripts/tests": 1}


def fake_test(name, integration=False):
    return SimpleNamespace(_testMethodName=name, integration=integration, id=lambda: f"pacote.Classe.{name}")


def fake_result(tests, failures=(), errors=(), skipped=()):
    return SimpleNamespace(testsRun=len(tests), failures=list(failures), errors=list(errors),
                           skipped=list(skipped), wasSuccessful=lambda: not failures and not errors)


class ScopeReport(unittest.TestCase):
    def setUp(self):
        self.tests = [fake_test("test_a"), fake_test("test_b"), fake_test("test_c", integration=True)]

    def lines(self, text):
        return text.splitlines()

    def test_success_reports_scope_counts_and_exit_zero(self):
        report = self.lines(RT.scope_report("all", BY_DIR, self.tests, fake_result(self.tests), 0))
        self.assertEqual(report[0], "Escopo: grupo=all; tools/governance/tests=3; sdd/tools/tests=2; "
                                    "scripts/tests=1 (descobertos=6)")
        self.assertEqual(report[1], "Selecionados: 3 (fast=2, integration=1)")
        self.assertEqual(report[2], "Resultado: executados=3, falhas=0, erros=0, pulados=0; exit=0")
        self.assertEqual(len(report), 3)

    def test_failure_reports_exit_one_and_failed_id(self):
        result = fake_result(self.tests, failures=[(self.tests[0], "traceback")])
        report = self.lines(RT.scope_report("all", BY_DIR, self.tests, result, 1))
        self.assertIn("Resultado: executados=3, falhas=1, erros=0, pulados=0; exit=1", report)
        self.assertIn("Falha: pacote.Classe.test_a", report)

    def test_skip_is_listed_with_reason(self):
        result = fake_result(self.tests, skipped=[(self.tests[2], "Codex CLI ausente")])
        report = self.lines(RT.scope_report("all", BY_DIR, self.tests, result, 0))
        self.assertIn("Pulado: pacote.Classe.test_c: Codex CLI ausente", report)
        self.assertIn("Resultado: executados=3, falhas=0, erros=0, pulados=1; exit=0", report)

    def test_missing_optional_directory_is_reported_as_absent(self):
        by_dir = dict(BY_DIR, **{"scripts/tests": None})
        report = self.lines(RT.scope_report("all", by_dir, self.tests, fake_result(self.tests), 0))
        self.assertIn("scripts/tests=ausente (descobertos=5)", report[0])

    def test_integration_group_counts_only_selected(self):
        selected = [t for t in self.tests if RT.group(t) == "integration"]
        report = self.lines(RT.scope_report("integration", BY_DIR, selected, fake_result(selected), 0))
        self.assertTrue(report[0].startswith("Escopo: grupo=integration;"))
        self.assertEqual(report[1], "Selecionados: 1 (fast=0, integration=1)")


if __name__ == "__main__":
    unittest.main()
