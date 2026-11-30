"""Contratos das instruções do Ec: AGENTS.md, .codex/config.toml, perfis, âncoras do workflow,
etapas 8 e 9 e tabelas do template lidas pelo parser.

Portado de `test_instruction_routes.py` do Ox. Cada contrato é uma função `*_errors(root)` que
devolve a lista de erros de uma raiz qualquer (checkout real ou cópia mutada); a asserção é por
estrutura (campos, âncoras, posições, valores lidos das fontes), nunca por frase. Stdlib.
"""

import importlib.machinery
import importlib.util
import os
import re
import sys
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
# test_contract_mutations.py pode carregar uma cópia deste arquivo fora do checkout
# (contraprova por INSTRUCTION_CONTRACTS_SUBJECT); nesse caso semeia ROOT antes da execução.
ROOT = globals().get("ROOT") or Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "tools/governance/scripts/check-ox.py"
WORKFLOW = "sdd/workflow.md"
CONFIG = ".codex/config.toml"
AGENTS = "AGENTS.md"
TEMPLATE = "sdd/templates/task.md"
NORMATIVE = (AGENTS, "sdd/constitution.md", "sdd/project.md", WORKFLOW, TEMPLATE, "sdd/templates/spec.md")
# Perfis só apontam para o workflow: script, flag ou ferramenta citados são procedimento copiado.
COMMAND_RE = re.compile(r"\b[\w-]+\.(?:py|sh)\b|(?<![\w-])--[a-z]|\b(?:python3?|cargo|git|bash)\b")
WORKFLOW_ANCHOR_RE = re.compile(r"sdd/workflow\.md#([\w-]+)")
PROFILE_RE = re.compile(r"`(ec_[a-z_]+)`")
PROFILE_FIELDS = ("description", "model", "model_reasoning_effort", "developer_instructions")
CONFIG_FIELDS = ("model", "model_reasoning_effort", "developer_instructions")
# Colunas lidas por validate.plan_items, item_skill_errors e a conferência de prontidão.
ITEM_COLUMNS = ("D", "Teste", "Pronto quando", "Skill")
# Colunas lidas por sddtask.recorded_inputs.
INPUT_COLUMNS = ("Caminho ou saída", "Papel", "SHA-256")
STAGE9_COMMANDS = ("validate.py --root .", "check-ox.py", "run-tests.py")


def load(path, name):
    """Carrega um módulo por caminho (aceita hífen e cópias `.py.txt` da contraprova)."""
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(SCRIPT.parent))
OX = load(os.environ.get("CHECK_OX_SUBJECT", SCRIPT), "check_ox_contracts")
# Oráculo das tabelas: o parser e o validador reais do checkout, não uma cópia da regra.
VALIDATE = load(ROOT / "sdd/tools/validate.py", "ec_contracts_validate")
SDDTASK = VALIDATE.T


def read(root, rel):
    return (Path(root) / rel).read_text(encoding="utf-8")


def sections(text):
    """Corpo de cada `## ` (sem confundir com `### `), até o próximo `## `."""
    return dict(re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL))


def stage(text, number):
    """Corpo de `### <n>. ` até o próximo `### ` ou `## `; vazio se a etapa não existe."""
    match = re.search(rf"^### {number}\. [^\n]*\n(.*?)(?=^### |^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def profile_paths(root):
    return sorted(p.relative_to(root).as_posix() for p in (Path(root) / ".codex/agents").glob("*.toml"))


def toml_paths(root):
    return [CONFIG, *profile_paths(root)]


def load_tomls(root):
    """TOMLs válidos por caminho e erros dos inválidos (que saem do dicionário)."""
    data, errors = {}, []
    for rel in toml_paths(root):
        try:
            data[rel] = tomllib.loads(read(root, rel))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"TOML inválido: {rel}: {exc}")
    return data, errors


def profiles(data):
    return {rel: value for rel, value in data.items() if rel != CONFIG}


def workflow_anchors(root):
    return OX.anchors(Path(root) / WORKFLOW, {})


def blank(value):
    return not str(value if value is not None else "").strip()


def toml_errors(root):
    data, errors = load_tomls(root)
    for rel, agent in profiles(data).items():
        stem = Path(rel).stem
        if agent.get("name") != stem:
            errors.append(f"{rel}: name '{agent.get('name')}' difere do arquivo '{stem}'")
        errors += [f"{rel}: {key} vazio" for key in PROFILE_FIELDS if blank(agent.get(key))]
    if CONFIG in data:
        config = data[CONFIG]
        errors += [f"{CONFIG}: {key} vazio" for key in CONFIG_FIELDS if blank(config.get(key))]
        threads = config.get("agents", {}).get("max_concurrent_threads_per_session")
        if not isinstance(threads, int) or isinstance(threads, bool):
            errors.append(f"{CONFIG}: agents.max_concurrent_threads_per_session não é inteiro")
    if "max_concurrent_threads_per_session" not in read(root, WORKFLOW):
        errors.append(f"{WORKFLOW}: vagas não lidas de max_concurrent_threads_per_session")
    return errors


def profile_route_errors(root):
    data, _ = load_tomls(root)
    known = workflow_anchors(root)
    texts = []
    if CONFIG in data:
        texts.append((CONFIG, "developer_instructions", data[CONFIG].get("developer_instructions", "")))
    for rel, agent in profiles(data).items():
        texts.append((rel, "developer_instructions", agent.get("developer_instructions", "")))
        texts.append((rel, "description", agent.get("description", "")))
    errors = []
    for rel, key, text in texts:
        text = str(text)
        cited = WORKFLOW_ANCHOR_RE.findall(text)
        if key == "developer_instructions" and not cited:
            errors.append(f"{rel}: {key} sem âncora de {WORKFLOW}")
        errors += [f"{rel}: âncora inexistente {a}" for a in sorted(set(cited) - known)]
        if COMMAND_RE.search(text):
            errors.append(f"{rel}: {key} com comando ou procedimento fora do workflow")
    named = set(PROFILE_RE.findall(sections(read(root, WORKFLOW)).get("Agentes", "")))
    installed = {Path(rel).stem for rel in profile_paths(root)}
    if named != installed:
        errors.append(f"{WORKFLOW}#agentes: perfis instalados sem citação {sorted(installed - named)}; "
                      f"citados sem TOML {sorted(named - installed)}")
    return errors


def local_links(root, rel):
    """Alvos de links de um Markdown, fora de blocos cercados e de código inline."""
    lines = SDDTASK.unfenced(read(root, rel).splitlines())
    return [t for _, line in lines for t in OX.LINK_RE.findall(re.sub(r"`[^`]*`", "", line))]


def agents_entry_errors(root):
    root = Path(root)
    workflow = (root / WORKFLOW).resolve()
    plain = fragments = False
    for target in local_links(root, AGENTS):
        parsed = urlsplit(target.strip("<>"))
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        if (root / unquote(parsed.path)).resolve() != workflow:
            continue
        plain |= not parsed.fragment
        fragments |= unquote(parsed.fragment) == "triagem"
    errors = []
    if not plain:
        errors.append(f"{AGENTS}: sem link para {WORKFLOW}")
    if not fragments:
        errors.append(f"{AGENTS}: sem link para {WORKFLOW}#triagem")
    if workflow.is_file() and "triagem" not in workflow_anchors(root):
        errors.append(f"{WORKFLOW}: âncora triagem ausente")
    data, _ = load_tomls(root)
    instructions = str(data.get(CONFIG, {}).get("developer_instructions", ""))
    for needle in (AGENTS, f"{WORKFLOW}#triagem"):
        if needle not in instructions:
            errors.append(f"{CONFIG}: developer_instructions não cita {needle}")
    return errors


def model_names(model):
    """Identificador e forma de exibição (`gpt-<versão>-<nome>` → `<Nome> <versão>`)."""
    names = {model}
    match = re.fullmatch(r"gpt-([\d.]+)-([a-z]+)", model)
    if match:
        names.add(f"{match.group(2).capitalize()} {match.group(1)}")
    return names


def model_effort_errors(root):
    data, _ = load_tomls(root)
    config = data.get(CONFIG, {})
    agents = config.get("agents", {})
    models = [config.get("model"), agents.get("default_subagent_model")]
    efforts = [config.get("model_reasoning_effort"), agents.get("default_subagent_reasoning_effort")]
    for agent in profiles(data).values():
        models.append(agent.get("model"))
        efforts.append(agent.get("model_reasoning_effort"))
    names = set().union(*(model_names(str(m)) for m in models if not blank(m)))
    efforts = {str(e) for e in efforts if not blank(e)}
    errors = []
    for rel in NORMATIVE:
        text = read(root, rel)
        errors += [f"{rel}: repete o modelo {n}" for n in sorted(names) if n.lower() in text.lower()]
        errors += [f"{rel}: repete o esforço {e}" for e in sorted(efforts)
                   if re.search(rf"\b{re.escape(e)}\b", text)]
    return errors


def stage8_errors(root):
    workflow = read(root, WORKFLOW)
    body = stage(workflow, 8)
    write, check = body.find("--write"), body.find("--check --require-all")
    errors = []
    if write < 0:
        errors.append(f"{WORKFLOW}#8-validar: etapa 8 sem --write")
    elif check <= write:
        errors.append(f"{WORKFLOW}#8-validar: --check --require-all precisa vir depois de --write")
    everywhere = sum(read(root, rel).count("--write") for rel in (*NORMATIVE, *toml_paths(root)))
    if everywhere != body.count("--write"):
        errors.append(f"--write só na etapa 8: {everywhere} ocorrências, {body.count('--write')} na etapa 8")
    for rel in (WORKFLOW, TEMPLATE, *toml_paths(root)):
        for number, line in enumerate(read(root, rel).splitlines(), 1):
            if "validate.py" in line and "--task" in line and "--matrix" not in line:
                errors.append(f"{rel}:{number}: validate.py --task sem --matrix")
    return errors


def stage9_errors(root):
    body = stage(read(root, WORKFLOW), 9)
    return [f"{WORKFLOW}#9-fechar: etapa 9 sem {command}" for command in STAGE9_COMMANDS
            if command not in body]


def template_errors(root):
    task = SDDTASK.parse(Path(root) / TEMPLATE)
    errors = []
    for number, known in VALIDATE.STAGE_TABLES.items():
        found = {t.header[0] for t in task.tables(number) if t.header}
        if found != set(known):
            errors.append(f"{TEMPLATE}: seção {number} com tabelas {sorted(found)}; "
                          f"o validador lê {sorted(known)}")
    items = task.table(5, "Item")
    missing = [c for c in ITEM_COLUMNS if c not in (items.header if items else [])]
    if missing:
        errors.append(f"{TEMPLATE}: tabela Item da seção 5 sem {missing}")
    evidence = [t.header[0] for t in task.tables(8) if t.header]
    if evidence != ["Input", "AC"]:
        errors.append(f"{TEMPLATE}: seção 8 com tabelas {evidence}; esperado ['Input', 'AC']")
    inputs = task.table(8, "Input")
    missing = [c for c in INPUT_COLUMNS if c not in (inputs.header if inputs else [])]
    if missing:
        errors.append(f"{TEMPLATE}: tabela Input da seção 8 sem {missing}")
    return errors


CONTRACTS = (toml_errors, profile_route_errors, agents_entry_errors, model_effort_errors,
             stage8_errors, stage9_errors, template_errors)


class CheckoutContracts(unittest.TestCase):
    """O checkout real cumpre cada contrato (lista de erros vazia)."""

    def test_tomls_are_valid_and_profiles_named_by_file(self):
        self.assertEqual(toml_errors(ROOT), [])

    def test_profiles_point_only_to_existing_workflow_roles(self):
        self.assertEqual(profile_route_errors(ROOT), [])

    def test_agents_md_links_workflow_and_triage(self):
        self.assertEqual(agents_entry_errors(ROOT), [])

    def test_model_and_effort_values_live_only_in_toml(self):
        self.assertEqual(model_effort_errors(ROOT), [])

    def test_stage_8_writes_before_full_check_and_owns_the_sequence(self):
        self.assertEqual(stage8_errors(ROOT), [])

    def test_stage_9_requires_governance_checks(self):
        self.assertEqual(stage9_errors(ROOT), [])

    def test_template_keeps_the_tables_the_validator_reads(self):
        self.assertEqual(template_errors(ROOT), [])


if __name__ == "__main__":
    unittest.main()
