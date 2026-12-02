"""Uma regra vive num único documento: nenhum trecho de 8 palavras se repete entre arquivos
normativos (Markdown inteiro; dos TOMLs, comentários, `description` e `developer_instructions`).

Links contam só pelo texto e código inline vira um token: apontar para a fonte única ou citar
um nome de coluna não é cópia de regra. Falha pede revisão editorial; não há lista de exceções.
Portado de `test_instruction_routes.py` do Ox. Stdlib.
"""

import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
NORMATIVE = ("AGENTS.md", "sdd/constitution.md", "sdd/project.md", "sdd/workflow.md",
             "sdd/templates/task.md", "sdd/templates/spec.md")
SHINGLE = 8
MESSAGE = "trecho de 8 palavras repetido: revisão editorial; aponte para a fonte única ou reformule"


def normalize(text):
    """Link → só o texto; código inline → um token de referência."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"`[^`]*`", " ref ", text)


def toml_paths(root):
    return [".codex/config.toml", *sorted(p.relative_to(root).as_posix()
                                          for p in (Path(root) / ".codex/agents").glob("*.toml"))]


def normative_texts(root):
    """Texto de regra por arquivo: Markdown inteiro; TOML, comentários e os dois campos de texto."""
    root = Path(root)
    texts = {rel: [(root / rel).read_text(encoding="utf-8")] for rel in NORMATIVE}
    for rel in toml_paths(root):
        raw = (root / rel).read_text(encoding="utf-8")
        data = tomllib.loads(raw)
        texts[rel] = [line for line in raw.splitlines() if line.lstrip().startswith("#")]
        texts[rel] += [str(data[k]) for k in ("description", "developer_instructions") if k in data]
    return texts


def shingles(text):
    words = re.findall(r"\w+", text.lower())
    return {" ".join(words[i:i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def repeated(root, transform=normalize):
    """Shingle → arquivos, só para os que aparecem em mais de um arquivo."""
    owners = {}
    for rel, parts in normative_texts(root).items():
        for piece in set().union(*(shingles(transform(part)) for part in parts)):
            owners.setdefault(piece, set()).add(rel)
    return {piece: sorted(paths) for piece, paths in owners.items() if len(paths) > 1}


class RuleTextRepetition(unittest.TestCase):
    def test_checkout_has_no_repeated_rule_text(self):
        self.assertEqual(repeated(ROOT), {}, MESSAGE)


class RepetitionFixtures(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        for rel in normative_texts(ROOT):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, self.root / rel)

    def append(self, rel, extra):
        path = self.root / rel
        path.write_text(path.read_text(encoding="utf-8") + extra, encoding="utf-8")

    def first_plain_sentence(self, rel):
        """Primeira linha de texto corrido do arquivo, sem link nem código, com 8+ palavras."""
        for line in (ROOT / rel).read_text(encoding="utf-8").splitlines():
            if (not re.match(r"\s*(?:#|\||```)", line) and "`" not in line and "](" not in line
                    and len(re.findall(r"\w+", line)) >= SHINGLE):
                return line.strip()
        self.fail(f"{rel}: sem linha de texto corrido para a fixture")

    def test_copied_sentence_is_reported_with_both_files(self):
        self.assertEqual(repeated(self.root), {})
        sentence = self.first_plain_sentence("sdd/constitution.md")
        self.append("sdd/project.md", f"\n{sentence}\n")
        found = repeated(self.root)
        self.assertTrue(found, MESSAGE)
        self.assertTrue(all(paths == ["sdd/constitution.md", "sdd/project.md"] for paths in found.values()), found)

    def test_normalization_accepts_repeated_inline_references(self):
        # Contraprova estável: independe de o checkout repetir hoje um título longo.
        example = "\n`alpha bravo charlie delta echo foxtrot golf hotel india juliet`.\n"
        self.append("sdd/project.md", example)
        self.append("sdd/workflow.md", example)
        self.assertGreater(len(repeated(self.root, transform=lambda text: text)), 0)
        self.assertEqual(repeated(self.root), {})

    def test_repeated_link_or_column_title_is_not_rule_text(self):
        self.append("sdd/project.md",
                    "\nVer [regras de telas e imagens](../docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md) e "
                    "`AC visual | Configuração | Qualificação | Recibo | Parecer`.\n")
        self.assertEqual(repeated(self.root), {})


if __name__ == "__main__":
    unittest.main()
