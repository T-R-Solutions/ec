#!/usr/bin/env python3
"""Testes do oráculo catalogo.py: árvore real e mutações em cópias temporárias.

Uso (da raiz do Ec):
  python3 -B -m unittest discover -s sdd/tasks/SKILLS-TRIAGEM-20261128 -p test_catalogo.py -v
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPT = HERE / "catalogo.py"
ANTES = HERE / "catalogo-antes.json"
GATILHOS = HERE / "gatilhos-alterados.json"


def run(*args):
    proc = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout + proc.stderr


class CopiaTemporaria(unittest.TestCase):
    """Cada teste recebe uma cópia de sdd/workflow.md e dos SKILL.md, e a base extraída dela."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "sdd").mkdir()
        shutil.copy2(ROOT / "sdd/workflow.md", self.root / "sdd/workflow.md")
        for skill in sorted((ROOT / ".codex/skills").glob("*/SKILL.md")):
            dest = self.root / ".codex/skills" / skill.parent.name
            dest.mkdir(parents=True)
            shutil.copy2(skill, dest / "SKILL.md")
        code, out = run("extrair", self.root)
        self.assertEqual(code, 0, out)
        self.antes = self.root / "antes.json"
        self.antes.write_text(out, encoding="utf-8")
        self.allowed = self.root / "gatilhos.json"

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, f"âncora da mutação ausente ou repetida em {rel}: {old!r}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def compare(self, allowed=None):
        args = ["comparar", self.antes, self.root]
        if allowed is not None:
            self.allowed.write_text(json.dumps(allowed, ensure_ascii=False), encoding="utf-8")
            args.append(self.allowed)
        return run(*args)

    def assertFalha(self, esperado, allowed=None):
        code, out = self.compare(allowed)
        self.assertEqual(code, 1, out)
        self.assertIn(esperado, out)

    # Controles positivos: sem eles, as falhas abaixo poderiam vir de outra causa.
    def test_copia_sem_mutacao_sai_0(self):
        code, out = self.compare()
        self.assertEqual(code, 0, out)
        self.assertIn("0 diferenças", out)

    def test_gatilho_alterado_com_justificativa_sai_0(self):
        self.edit("sdd/workflow.md", "`cicd-scheduler`: Elegibilidade,", "`cicd-scheduler`: Reserva e elegibilidade,")
        code, out = self.compare({"cicd-scheduler": "fronteira com database-engineering (caso S-03)"})
        self.assertEqual(code, 0, out)

    def test_corpo_do_skill_md_alterado_sai_0(self):
        path = self.root / ".codex/skills/cicd-scheduler/SKILL.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nLinha nova do corpo.\n", encoding="utf-8")
        code, out = self.compare()
        self.assertEqual(code, 0, out)

    # Mutações: cada uma deve sair com 1 e nomear a diferença.
    def test_etapa_alterada_sai_1(self):
        self.edit("sdd/workflow.md", "| `cicd-pipeline-graph`<br>`cicd-scheduler` | Grafo e alocação | 4, 7 |",
                  "| `cicd-pipeline-graph`<br>`cicd-scheduler` | Grafo e alocação | 4, 7; exceções: `cicd-scheduler`: 4 |")
        self.assertFalha("etapas: cicd-scheduler: ['4', '7'] -> ['4']")

    def test_etapa_invalida_sai_1(self):
        self.edit("sdd/workflow.md", "| `commit-governance` | Commits e tags | fora do fluxo |",
                  "| `commit-governance` | Commits e tags | 0 |")
        self.assertFalha("etapa inválida: commit-governance")

    def test_gatilho_sem_justificativa_sai_1(self):
        self.edit("sdd/workflow.md", "`cicd-scheduler`: Elegibilidade,", "`cicd-scheduler`: Reserva e elegibilidade,")
        self.assertFalha("gatilho alterado sem justificativa: cicd-scheduler")

    def test_gatilho_vazio_sai_1(self):
        self.edit("sdd/workflow.md", "`commit-governance`: Só com pedido explícito de commit ou tag",
                  "`commit-governance`: ")
        self.assertFalha("gatilho vazio: commit-governance",
                         {"commit-governance": "mutação de teste"})

    def test_justificativa_sem_alteracao_sai_1(self):
        self.assertFalha("justificativa sem alteração: cicd-scheduler",
                         {"cicd-scheduler": "justificativa sem mudança no mapa"})

    def test_justificativa_vazia_sai_1(self):
        self.edit("sdd/workflow.md", "`cicd-scheduler`: Elegibilidade,", "`cicd-scheduler`: Reserva e elegibilidade,")
        self.assertFalha("justificativa vazia: cicd-scheduler", {"cicd-scheduler": "  "})

    def test_description_alterada_sai_1(self):
        path = ".codex/skills/cicd-scheduler/SKILL.md"
        text = (self.root / path).read_text(encoding="utf-8")
        desc = re.search(r"^description: (.+)$", text, re.M)[1]
        self.edit(path, f"description: {desc}", f"description: {desc} Texto plantado.")
        self.assertFalha("frontmatter: description alterada: cicd-scheduler")

    def test_description_vazia_sai_1(self):
        path = ".codex/skills/cicd-scheduler/SKILL.md"
        text = (self.root / path).read_text(encoding="utf-8")
        desc = re.search(r"^description: (.+)$", text, re.M)[1]
        self.edit(path, f"description: {desc}", "description:")
        self.assertFalha("frontmatter: description vazia: cicd-scheduler")

    def test_name_divergente_sai_1(self):
        self.edit(".codex/skills/cicd-scheduler/SKILL.md", "name: cicd-scheduler\n", "name: cicd-agendador\n")
        self.assertFalha("frontmatter: name 'cicd-agendador' != diretório cicd-scheduler")

    def test_skill_removida_do_mapa_sai_1(self):
        self.edit("sdd/workflow.md", "| `cicd-pipeline-graph`<br>`cicd-scheduler` |", "| `cicd-pipeline-graph` |")
        self.edit("sdd/workflow.md", "<br>`cicd-scheduler`: Elegibilidade, fila, reservas de capacidade, leases e recuperação", "")
        self.assertFalha("mapa: nome removido: cicd-scheduler")

    def test_diretorio_adicionado_sai_1(self):
        dest = self.root / ".codex/skills/skill-nova"
        dest.mkdir()
        (dest / "SKILL.md").write_text("---\nname: skill-nova\ndescription: Nova.\n---\n", encoding="utf-8")
        self.assertFalha("diretórios: nome adicionado: skill-nova")


class ArvoreReal(unittest.TestCase):
    def test_base_versionada_bate_com_a_arvore(self):
        args = ["comparar", ANTES, ROOT] + ([GATILHOS] if GATILHOS.exists() else [])
        code, out = run(*args)
        self.assertEqual(code, 0, out)
        self.assertIn("skills no mapa antes: 67", out)


if __name__ == "__main__":
    unittest.main()
