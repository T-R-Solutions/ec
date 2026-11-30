"""Run fast fixtures, full-copy integration checks, or both (default), with timings."""

import argparse
import json
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
# Diretórios descobertos, em ordem. Só os opcionais podem faltar (relatados como ausentes);
# a falta de outro é erro de descoberta, nunca sucesso.
SCOPES = ("tools/governance/tests", "sdd/tools/tests", "scripts/tests")
OPTIONAL = frozenset({"scripts/tests"})
# Explicit classification: unknown/new tests are fast unless decorated or their class
# is integration. Default/discovery always executes every test regardless of grouping.
# Testes que copiam o checkout ou chamam CLIs externas declaram `integration = True` na classe;
# este conjunto fica para métodos avulsos.
INTEGRATION = frozenset()


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def group(test):
    return (
        "integration"
        if (getattr(test, "integration", False) or test._testMethodName in INTEGRATION)
        else "fast"
    )


def discover(rel):
    """Testes de um diretório de SCOPES, com o loader e o top_level_dir de cada um."""
    start = ROOT / rel
    if rel == "tools/governance/tests":
        return list(flatten(unittest.defaultTestLoader.discover(str(start))))
    if rel == "sdd/tools/tests":
        return list(flatten(unittest.TestLoader().discover(str(start), top_level_dir=str(start))))
    # scripts/tests importa `tools.quality` a partir da raiz, como no runner
    # (`python3 -m unittest discover -s scripts/tests`, cwd na raiz).
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return list(flatten(unittest.TestLoader().discover(str(start))))


def scope_report(group_name, by_dir, selected, result, exit_code):
    """Resumo final: escopo descoberto, seleção por grupo, resultado, exit e cada pulado/falha."""
    dirs = "; ".join(f"{rel}={'ausente' if n is None else n}" for rel, n in by_dir.items())
    discovered = sum(n for n in by_dir.values() if n is not None)
    groups = [group(t) for t in selected]
    lines = [
        f"Escopo: grupo={group_name}; {dirs} (descobertos={discovered})",
        f"Selecionados: {len(selected)} (fast={groups.count('fast')}, integration={groups.count('integration')})",
        f"Resultado: executados={result.testsRun}, falhas={len(result.failures)}, "
        f"erros={len(result.errors)}, pulados={len(result.skipped)}; exit={exit_code}",
    ]
    lines += [f"Pulado: {test.id()}: {reason}" for test, reason in result.skipped]
    lines += [f"Falha: {test.id()}" for test, _ in result.failures]
    lines += [f"Erro: {test.id()}" for test, _ in result.errors]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--group", choices=("fast", "integration", "all"), default="all"
    )
    parser.add_argument("--timings", type=Path)
    args = parser.parse_args()
    timings = []

    class TimedResult(unittest.TextTestResult):
        def startTest(self, test):
            self.started = time.perf_counter()
            super().startTest(test)

        def stopTest(self, test):
            timings.append(
                {
                    "test": test.id(),
                    "group": group(test),
                    "seconds": time.perf_counter() - self.started,
                }
            )
            super().stopTest(test)

    by_dir, discovered = {}, []
    for rel in SCOPES:
        if rel in OPTIONAL and not (ROOT / rel).is_dir():
            by_dir[rel] = None
            continue
        tests = discover(rel)
        by_dir[rel] = len(tests)
        discovered += tests
    selected = [t for t in discovered if args.group == "all" or group(t) == args.group]
    result = unittest.TextTestRunner(verbosity=2, resultclass=TimedResult).run(
        unittest.TestSuite(selected)
    )
    if args.timings:
        # Never overwrite a previous observation.
        with args.timings.open("x") as output:
            json.dump(
                {
                    "group": args.group,
                    "discovered": len(discovered),
                    "directories": by_dir,
                    "executed": result.testsRun,
                    "failures": len(result.failures),
                    "errors": len(result.errors),
                    "skipped": len(result.skipped),
                    "tests": timings,
                },
                output,
                indent=2,
            )
            output.write("\n")
    code = int(not result.wasSuccessful())
    print(scope_report(args.group, by_dir, selected, result, code), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
