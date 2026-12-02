"""Conferência factual independente das fontes do diagnóstico; sem ensaio externo."""
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "sdd/tools"))
import sddtask

expected = [
    ("AUDITORIA-KIT-20261128", "incompleta", 147, 3, False),
    ("PILOTO-FLUXO-SDD-20261128", "concluída", 228, 4, False),
    ("PLANO-FLUXO-SDD-20261128", "concluída", 103, 3, False),
    ("SDD-CATALOGO-20261130", "concluída", 98, 3, False),
    ("SDD-ESTADO-20261130", "concluída", 80, 1, False),
]
observed = []
tracked = subprocess.check_output(["git", "ls-files", "sdd/tasks"], cwd=ROOT, text=True).splitlines()
for name in tracked:
    path = ROOT / name
    if len(Path(name).parts) != 3 or path.suffix != ".md" or path.name.endswith(".review.md"):
        continue
    task = sddtask.parse(path)
    if task.meta.get("Rota", "").startswith("Local"):
        observed.append((task.id, task.meta.get("Estado"), len(path.read_text().splitlines()),
                         len(task.criteria), path.with_suffix(".review.md").exists()))
assert observed == expected, observed
print("PASS população Local: cinco registros rastreados, quatro concluídos/um incompleto, 80–228 linhas, 14 ACs; nenhum parecer local.")
data = json.loads((ROOT / "sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/metricas-casos.json").read_text())
expected_cases = {
    "C2-vigente": (182.7, 12, "incompleta", 96, 943),
    "C2-proposto": (182.7, 9, "concluída", 83, 942),
    "C3-vigente": (225.6, 40, "incompleta", 101, 0),
    "C3-proposto": (366.0, 14, "concluída", 89, 11412),
    "C4-proposto": (78.7, 8, "bloqueada", 103, 1764),
}
for case, expected in expected_cases.items():
    row = data[case]
    record = row["registros"][0]
    assert (row["duracao_s"], row["comandos"], record["estado"].split(" — ")[0],
            record["linhas"], record["evidencia_bytes"]) == expected, case
print("PASS cinco variantes históricas do piloto: duração de parede, comandos, estado, linhas e bytes coincidem com JSON original; nenhum ensaio novo.")
kit = Path('/home/rodrigo/Projetos/ec-auditoria')
for name in ["/etc/ec-visual-review", "/opt/ec-visual-review", "/var/lib/ec-visual-review",
             str(kit / "revisor-visual/bin/session-adapter"), str(kit / "revisor-visual/bin/sonda_mcp.py")]:
    assert not Path(name).exists(), name
print("PASS host: cinco caminhos operacionais ausentes na conferência atual.")
status = subprocess.check_output(["git", "status", "--short", "--", "revisor-visual"], cwd=kit, text=True)
assert "?? revisor-visual/" in status
out = Path(__file__).resolve().parent
readme = (kit / "revisor-visual/README.md").read_bytes()
plan = (kit / "planos/revisor-visual.md").read_bytes()
assert (out / "kit-readme-status.md.txt").read_bytes() == readme[:readme.index(b"## Uso")]
assert (out / "kit-plano-etapas.md.txt").read_bytes() == plan[plan.index(b"## 3. "):plan.index(b"## 6. ")]
print("PASS cópias literais preservam trechos observados da árvore local do kit; revisor-visual/ está untracked, HEAD não versiona esses bytes.")
print("LIMITE: 86 testes/16,270 s são observação recebida da raiz em observacao-visual.txt; esta conferência não repete ensaio, rede, API, instalação ou sessão real.")
