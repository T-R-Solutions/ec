"""Receita da verificação completa: lida como argv da seção de AGENTS.md, com um único dono.

O bloco `bash` é lido por shlex (nunca avaliado): env exatamente `TOOLBOX_BIN` (absoluto) e
`TOOLBOX_SELINUX_LABEL=shared`, argv `bash scripts/automate.sh run --scope complete`. Nenhum
outro arquivo normativo, TOML ou `commit-governance` copia o comando, e o ramo **Sim** da skill
aponta para AGENTS.md, para a seção da receita e para scripts/README.md. Stdlib.
"""

import re
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
AGENTS = "AGENTS.md"
SKILL = ".codex/skills/commit-governance/SKILL.md"
NORMATIVE = (AGENTS, "sdd/constitution.md", "sdd/project.md", "sdd/workflow.md",
             "sdd/templates/task.md", "sdd/templates/spec.md")
ENV = {"TOOLBOX_BIN", "TOOLBOX_SELINUX_LABEL"}
ARGV = ["bash", "scripts/automate.sh", "run", "--scope", "complete"]
SECTION = "Verificação completa"
COPIED_COMMAND = re.compile(r"`(?:bash |\./)?scripts/automate\.sh[^`]*`")


def read(root, rel):
    return (Path(root) / rel).read_text(encoding="utf-8")


def sections(text):
    return dict(re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL))


def recipe_section(root):
    """Título e corpo da seção de AGENTS.md que contém o bloco `bash`."""
    found = [(title, body) for title, body in sections(read(root, AGENTS)).items() if "```bash\n" in body]
    return found[0] if len(found) == 1 else (None, None)


def complete_recipe(root):
    """(env, argv) do bloco `bash` da seção da receita; None se a seção ou o bloco faltam."""
    _, body = recipe_section(root)
    block = re.search(r"```bash\n(.*?)```", body or "", re.DOTALL)
    if not block:
        return None
    tokens = shlex.split(block.group(1).replace("\\\n", " "))
    env = {}
    while tokens and re.match(r"^[A-Z_]+=", tokens[0]):
        key, value = tokens.pop(0).split("=", 1)
        env[key] = value
    return env, tokens


def other_owners(root):
    root = Path(root)
    tomls = [".codex/config.toml", *sorted(p.relative_to(root).as_posix()
                                           for p in (root / ".codex/agents").glob("*.toml"))]
    return [rel for rel in (*NORMATIVE[1:], *tomls, SKILL) if "automate.sh run" in read(root, rel)]


def recipe_errors(root):
    title, _ = recipe_section(root)
    recipe = complete_recipe(root)
    errors = []
    if title != SECTION or recipe is None:
        return [f"{AGENTS}: seção '{SECTION}' com um único bloco bash ausente (encontrada: {title})"]
    env, argv = recipe
    if set(env) != ENV:
        errors.append(f"{AGENTS}: env da receita {sorted(env)}; esperado {sorted(ENV)}")
    if "TOOLBOX_BIN" in env and not Path(env["TOOLBOX_BIN"]).is_absolute():
        errors.append(f"{AGENTS}: TOOLBOX_BIN não é absoluto: {env['TOOLBOX_BIN']}")
    if env.get("TOOLBOX_SELINUX_LABEL") != "shared":
        errors.append(f"{AGENTS}: TOOLBOX_SELINUX_LABEL diferente de shared")
    if argv != ARGV:
        errors.append(f"{AGENTS}: argv da receita {argv}; esperado {ARGV}")
    errors += [f"{rel}: segundo dono da receita (automate.sh run)" for rel in other_owners(root)]
    choice = sections(read(root, SKILL)).get("Pre-commit automation choice", "")
    yes = choice.split("- **Sim:**", 1)[1].split("- **Não:**", 1)[0] if "- **Sim:**" in choice else ""
    for needle in (f"`{AGENTS}`", "`scripts/README.md`", title):
        if needle not in yes:
            errors.append(f"{SKILL}: ramo Sim não aponta para {needle}")
    if COPIED_COMMAND.search(yes):
        errors.append(f"{SKILL}: ramo Sim copia o comando executável")
    return errors


class CompleteRecipe(unittest.TestCase):
    def test_checkout_recipe_has_single_owner(self):
        self.assertEqual(recipe_errors(ROOT), [])


class RecipeMutations(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        files = [*NORMATIVE, SKILL, ".codex/config.toml",
                 *(p.relative_to(ROOT).as_posix() for p in (ROOT / ".codex/agents").glob("*.toml"))]
        for rel in files:
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, self.root / rel)
        self.assertEqual(recipe_errors(self.root), [], "cópia íntegra")

    def replace_once(self, rel, pattern, new):
        path = self.root / rel
        text, count = re.subn(pattern, new, path.read_text(encoding="utf-8"), flags=re.MULTILINE)
        self.assertEqual(count, 1, f"{rel}: alvo da mutação deve ocorrer uma vez: {pattern}")
        path.write_text(text, encoding="utf-8")

    def assert_error(self, prefix):
        errors = recipe_errors(self.root)
        self.assertTrue(any(e.startswith(prefix) for e in errors), errors)

    def test_r01_toolbox_bin_removed(self):
        self.replace_once(AGENTS, r"^TOOLBOX_BIN=\S+ \\\n", "")
        self.assert_error(f"{AGENTS}: env da receita")

    def test_r02_toolbox_bin_relative(self):
        self.replace_once(AGENTS, r"^TOOLBOX_BIN=/", "TOOLBOX_BIN=")
        self.assert_error(f"{AGENTS}: TOOLBOX_BIN não é absoluto")

    def test_r03_recipe_copied_to_workflow(self):
        path = self.root / "sdd/workflow.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nbash scripts/automate.sh run --scope complete\n",
                        encoding="utf-8")
        self.assertIn("sdd/workflow.md: segundo dono da receita (automate.sh run)", recipe_errors(self.root))

    def test_r04_scope_replaced(self):
        self.replace_once(AGENTS, r"automate\.sh run --scope complete$", "automate.sh run --surface docs")
        self.assert_error(f"{AGENTS}: argv da receita")


if __name__ == "__main__":
    unittest.main()
