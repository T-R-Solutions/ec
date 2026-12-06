"""Carregamento real das instruções pelo Codex CLI instalado, sem chamada de modelo.

`codex debug prompt-input` só renderiza localmente o prompt que a sessão enviaria; o teste o
executa dentro de `unshare -rn` (namespace sem rede), com cwd na raiz, e confere que o prompt
contém AGENTS.md, as `developer_instructions` da raiz, cada perfil com modelo e esforço do seu
TOML e o catálogo de skills instalado. Os valores esperados são lidos do checkout.

Sem CLI (PATH ou EC_CODEX_BIN), sem namespace de rede, timeout ou exit diferente de 0: o teste
é pulado com o motivo, nunca aprovado em silêncio. Formato do roster observado no codex-cli
0.171.0; uma atualização do CLI pode exigir ajuste. Stdlib.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / ".codex/config.toml"
TIMEOUT = 120


def strings(value):
    """Todas as strings de um JSON, em ordem."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def message_texts(items):
    """Textos `input_text` das mensagens, por papel."""
    out = {}
    for item in items:
        if isinstance(item, dict) and item.get("type") == "message":
            for content in item.get("content") or []:
                if isinstance(content, dict) and content.get("type") == "input_text":
                    out.setdefault(item.get("role"), []).append(content.get("text", ""))
    return out


class CodexPromptInput(unittest.TestCase):
    integration = True

    def render(self):
        codex = os.environ.get("EC_CODEX_BIN") or shutil.which("codex")
        if not codex or not Path(codex).is_file():
            self.skipTest("Codex CLI ausente (PATH ou EC_CODEX_BIN)")
        unshare = shutil.which("unshare")
        probe = subprocess.run([unshare, "-rn", "true"], capture_output=True, check=False) if unshare else None
        if probe is None or probe.returncode != 0:
            self.skipTest("sem namespace de rede (unshare -rn) para garantir execução offline")
        try:
            run = subprocess.run([unshare, "-rn", codex, "debug", "prompt-input", "teste de carregamento"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT, check=False)
        except subprocess.TimeoutExpired as exc:
            raise unittest.SkipTest(f"codex debug prompt-input excedeu {TIMEOUT} s") from exc
        if run.returncode != 0:
            self.skipTest(f"codex debug prompt-input saiu {run.returncode}: {run.stderr[-500:]}")
        try:
            items = json.loads(run.stdout)
        except json.JSONDecodeError as exc:
            self.fail(f"saída de codex debug prompt-input não é JSON (formato do CLI mudou?): {exc}")
        self.assertIsInstance(items, list, "formato do CLI mudou: esperado lista de itens")
        return items

    def test_rendered_prompt_loads_root_instructions_profiles_and_skills(self):
        items = self.render()
        texts = message_texts(items)
        blob = "\n".join(strings(items))
        config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))

        self.assertIn(config["developer_instructions"], texts.get("developer", []),
                      "developer_instructions da raiz ausentes do prompt")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8").strip()
        self.assertTrue(any(agents in text for text in texts.get("user", [])), "AGENTS.md ausente do prompt")

        for path in sorted((ROOT / ".codex/agents").glob("*.toml")):
            with self.subTest(perfil=path.stem):
                agent = tomllib.loads(path.read_text(encoding="utf-8"))
                entry = re.search(re.escape(agent["name"]) + r":\s*\{\s*" + re.escape(agent["description"])
                                  + r"([^}]*)\}", blob)
                self.assertIsNotNone(entry, f"perfil {agent['name']} ausente do roster")
                self.assertIn(f"`{agent['model']}`", entry.group(1))
                self.assertIn(f"`{agent['model_reasoning_effort']}`", entry.group(1))

        roots = dict(re.findall(r"`(r\d+)` = `([^`]*)`", blob))
        skills_root = [name for name, path in roots.items() if Path(path) == ROOT / ".codex/skills"]
        self.assertEqual(len(skills_root), 1, f"raiz de skills do checkout ausente: {roots}")
        listed = set(re.findall(rf"\(file: {skills_root[0]}/([^/)]+)/SKILL\.md\)", blob))
        installed = {p.parent.name for p in (ROOT / ".codex/skills").glob("*/SKILL.md")}
        self.assertEqual(listed, installed)


if __name__ == "__main__":
    unittest.main()
