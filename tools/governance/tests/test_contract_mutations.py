"""Mutações isoladas numa cópia temporária do checkout efetivo (C01, C02).

Cada teste parte de uma cópia íntegra dos arquivos de governança, aplica uma única quebra
(catálogo de skills, link, âncora, TOML, nome de perfil, etapa 8 ou 9, tabela do template) e
confere que o check responsável a rejeita. Para os checks do check-ox.py a asserção é
diferencial (erros da cópia mutada menos os da íntegra), porque a cópia íntegra herda os
registros de tasks em preenchimento. As funções de contrato exigem `[]` na cópia íntegra.

Contraprova: `CHECK_OX_SUBJECT` e `INSTRUCTION_CONTRACTS_SUBJECT` trocam o checker e os
contratos por cópias sabotadas, sem editar o repositório. Stdlib.
"""

import importlib.machinery
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "tools/governance/scripts"
CHECK_OX = Path(os.environ.get("CHECK_OX_SUBJECT", SCRIPTS / "check-ox.py"))
CONTRACTS = Path(os.environ.get("INSTRUCTION_CONTRACTS_SUBJECT",
                                ROOT / "tools/governance/tests/test_instruction_contracts.py"))
sys.path.insert(0, str(SCRIPTS))


def load(path, name, **seed):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    module.__dict__.update(seed)
    spec.loader.exec_module(module)
    return module


# Nomes próprios: as classes TestCase dos módulos carregados não entram neste namespace.
SUPPORT = load(SCRIPTS / "governance_support.py", "contract_mutations_support")
OX = load(CHECK_OX, "contract_mutations_check_ox")
C = load(CONTRACTS, "contract_mutations_contracts", ROOT=ROOT)
SKILL_UNMAPPED = "Skill not mapped in sdd/workflow.md#skills: {}"
BROKEN_LINK = "Broken/escaping link: {}: {}"


def run_cli(root):
    """CLI do check-ox.py sobre `root`; PYTHONPATH permite uma cópia sabotada fora do checkout."""
    env = dict(os.environ, PYTHONPATH=str(SCRIPTS))
    return subprocess.run([sys.executable, "-B", str(CHECK_OX), "--root", str(root)],
                          capture_output=True, text=True, check=False, env=env)


class ContractMutations(unittest.TestCase):
    integration = True

    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.TemporaryDirectory()
        cls.pristine = Path(cls.base.name) / "pristine"
        for rel in SUPPORT.governance_files(ROOT):
            target = cls.pristine / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, target, follow_symlinks=False)
        saved = sys.path[:]
        cls.skill_base = set(OX.skill_errors(cls.pristine))
        cls.link_base = set(OX.link_errors(cls.pristine, OX.governance_files(cls.pristine)))
        sys.path[:] = saved

    @classmethod
    def tearDownClass(cls):
        cls.base.cleanup()

    def setUp(self):
        saved = sys.path[:]
        self.addCleanup(sys.path.__setitem__, slice(None), saved)
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name) / "m"
        shutil.copytree(self.pristine, self.root, symlinks=True)

    # Mutação: exige exatamente uma ocorrência, para nunca ficar vazia em silêncio.
    def replace_once(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, f"{rel}: alvo da mutação deve ocorrer uma vez: {old!r}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def append(self, rel, extra):
        path = self.root / rel
        path.write_text(path.read_text(encoding="utf-8") + extra, encoding="utf-8")

    def skill_delta(self):
        return set(OX.skill_errors(self.root)) - self.skill_base

    def link_delta(self):
        return set(OX.link_errors(self.root, OX.governance_files(self.root))) - self.link_base

    def assert_contract(self, function, expected):
        """A cópia íntegra cumpre o contrato e a mutada produz o erro esperado."""
        self.assertEqual(function(self.pristine), [])
        errors = function(self.root)
        self.assertIn(expected, errors)
        return errors

    def test_m01_unmapped_skill_rejected_by_function_and_cli(self):
        skill = self.root / ".codex/skills/zz-mutacao/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("x\n", encoding="utf-8")
        expected = SKILL_UNMAPPED.format("zz-mutacao")
        self.assertEqual(self.skill_delta(), {expected})
        mutated, pristine = run_cli(self.root), run_cli(self.pristine)
        self.assertIn(pristine.returncode, (0, 1), pristine.stdout[-2000:] + pristine.stderr[-2000:])
        self.assertNotIn(f"FAIL: {expected}", pristine.stdout.splitlines())
        self.assertEqual(mutated.returncode, 1, mutated.stderr[-2000:])
        self.assertIn(f"FAIL: {expected}", mutated.stdout.splitlines())

    def test_m02_catalog_row_removed(self):
        text = (self.root / C.WORKFLOW).read_text(encoding="utf-8")
        rows = re.findall(r"^\| `commit-governance` \|.*\n", text, re.MULTILINE)
        self.assertEqual(len(rows), 1)
        self.replace_once(C.WORKFLOW, rows[0], "")
        self.assertEqual(self.skill_delta(), {SKILL_UNMAPPED.format("commit-governance")})

    def test_m03_agents_link_to_missing_file(self):
        self.replace_once(C.AGENTS, "(sdd/workflow.md#triagem)", "(sdd/workflow-inexistente.md#triagem)")
        self.assertEqual(self.link_delta(), {BROKEN_LINK.format(C.AGENTS, "sdd/workflow-inexistente.md#triagem")})
        self.assert_contract(C.agents_entry_errors, f"{C.AGENTS}: sem link para {C.WORKFLOW}#triagem")

    def test_m04_agents_link_to_missing_anchor(self):
        self.replace_once(C.AGENTS, "#triagem)", "#triagem-x)")
        self.assertEqual(self.link_delta(), {BROKEN_LINK.format(C.AGENTS, "sdd/workflow.md#triagem-x")})

    def test_m05_triage_heading_renamed(self):
        self.replace_once(C.WORKFLOW, "### Triagem\n", "### Triagem da raiz\n")
        self.assertIn(BROKEN_LINK.format(C.AGENTS, "sdd/workflow.md#triagem"), self.link_delta())
        self.assert_contract(C.profile_route_errors, f"{C.CONFIG}: âncora inexistente triagem")
        self.assert_contract(C.agents_entry_errors, f"{C.WORKFLOW}: âncora triagem ausente")

    def test_m06_invalid_profile_toml_reported_without_aborting(self):
        rel = ".codex/agents/ec_planejador.toml"
        self.append(rel, "model = \n")
        self.assertEqual(C.toml_errors(self.pristine), [])
        errors = C.toml_errors(self.root)
        self.assertTrue(any(e.startswith(f"TOML inválido: {rel}") for e in errors), errors)
        for function in C.CONTRACTS:
            with self.subTest(contrato=function.__name__):
                self.assertIsInstance(function(self.root), list)

    def test_m07_profile_name_differs_from_file(self):
        rel = ".codex/agents/ec_verificador.toml"
        self.replace_once(rel, 'name = "ec_verificador"', 'name = "ec_revisor"')
        self.assert_contract(C.toml_errors, f"{rel}: name 'ec_revisor' difere do arquivo 'ec_verificador'")

    def test_m08_profile_renamed_without_workflow(self):
        old = self.root / ".codex/agents/ec_verificador.toml"
        new = old.with_name("ec_revisor.toml")
        new.write_text(old.read_text(encoding="utf-8").replace('"ec_verificador"', '"ec_revisor"'), encoding="utf-8")
        old.unlink()
        self.assertEqual(C.toml_errors(self.root), [], "nome coerente com o arquivo")
        self.assertEqual(C.profile_route_errors(self.pristine), [])
        errors = [e for e in C.profile_route_errors(self.root) if e.startswith(f"{C.WORKFLOW}#agentes:")]
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("['ec_revisor']", errors[0])
        self.assertIn("['ec_verificador']", errors[0])

    def test_m09_missing_anchor_in_profile_instructions(self):
        rel = ".codex/agents/ec_implementador.toml"
        self.replace_once(rel, '#papel-implementador."', '#papel-executor."')
        self.assert_contract(C.profile_route_errors, f"{rel}: âncora inexistente papel-executor")

    def test_m10_command_copied_into_profile(self):
        rel = ".codex/agents/ec_planejador.toml"
        instructions = tomllib.loads((self.root / rel).read_text(encoding="utf-8"))["developer_instructions"]
        self.replace_once(rel, f'"{instructions}"', f'"{instructions} Rode python3 sdd/tools/validate.py."')
        self.assert_contract(C.profile_route_errors,
                             f"{rel}: developer_instructions com comando ou procedimento fora do workflow")

    def test_m11_model_and_effort_copied_into_normative_files(self):
        data, _ = C.load_tomls(self.root)
        model = data[C.CONFIG]["model"]
        effort = next(iter(C.profiles(data).values()))["model_reasoning_effort"]
        self.append(C.WORKFLOW, f"\nModelo da raiz: {model}.\n")
        self.append("sdd/project.md", f"\nEsforço: {effort}.\n")
        self.assertEqual(C.model_effort_errors(self.pristine), [])
        self.assertEqual(set(C.model_effort_errors(self.root)),
                         {f"{C.WORKFLOW}: repete o modelo {model}", f"sdd/project.md: repete o esforço {effort}"})

    def test_m12_stage8_check_before_write(self):
        # Muta a sequência da etapa real, sem depender de conectores ou quebra de linha.
        body = C.stage((self.root / C.WORKFLOW).read_text(encoding="utf-8"), 8)
        self.assertEqual(body.count("`--write`"), 1)
        self.assertEqual(body.count("`--check --require-all`"), 1)
        swapped = body.replace("`--write`", "`__WRITE__`").replace(
            "`--check --require-all`", "`--write`").replace(
            "`__WRITE__`", "`--check --require-all`")
        self.replace_once(C.WORKFLOW, body, swapped)
        self.assert_contract(C.stage8_errors,
                             f"{C.WORKFLOW}#8-validar: --check --require-all precisa vir depois de --write")

    def test_m13_write_outside_stage8(self):
        self.append(C.TEMPLATE, "\n`sddtask.py evidence --write`\n")
        self.assertEqual(C.stage8_errors(self.pristine), [])
        errors = C.stage8_errors(self.root)
        self.assertTrue(any(e.startswith("--write só na etapa 8") for e in errors), errors)

    def test_m14_item_table_replaced(self):
        self.replace_once(C.TEMPLATE,
                          "| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |\n"
                          "|---|---|---|---|---|---|---|\n| T-01 | D-01 | | — | | | |\n",
                          "| Tarefa | Decisão | Arquivos | Teste |\n|---|---|---|---|\n| T-01 | D-01 | | |\n")
        self.assertEqual(C.template_errors(self.pristine), [])
        errors = C.template_errors(self.root)
        self.assertIn(f"{C.TEMPLATE}: seção 5 com tabelas ['Tarefa']; o validador lê ['Item']", errors)
        self.assertTrue(any(e.startswith(f"{C.TEMPLATE}: tabela Item da seção 5 sem") for e in errors), errors)

    def test_m15_input_table_replaced(self):
        self.replace_once(C.TEMPLATE, "| Input | Caminho ou saída | Papel | SHA-256 |",
                          "| Entrada | Caminho | Papel | Hash |")
        self.assert_contract(C.template_errors, f"{C.TEMPLATE}: seção 8 com tabelas ['Entrada', 'AC']; "
                                                "esperado ['Input', 'AC']")

    def test_m16_stage9_without_check_ox(self):
        self.replace_once(C.WORKFLOW, "`python3 tools/governance/scripts/check-ox.py`", "")
        self.assertEqual(C.stage9_errors(self.pristine), [])
        self.assertEqual(C.stage9_errors(self.root), [f"{C.WORKFLOW}#9-fechar: etapa 9 sem check-ox.py"])


if __name__ == "__main__":
    unittest.main()
