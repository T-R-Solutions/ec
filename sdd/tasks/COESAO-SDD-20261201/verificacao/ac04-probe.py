"""Sonda independente: expectativas derivadas de D-04, sem importar implementação/testes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[4]
CLI = REPO / "sdd/tools/sddtask.py"
OUT = Path(__file__).resolve().parent
ID = "INDEPENDENTE-20261201"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def invoke(root, *extra, target=ID):
    return subprocess.run([sys.executable, str(CLI), "view", "--root", str(root),
                           "--task", target, *extra], capture_output=True, text=True,
                          encoding="utf-8", timeout=15)


def tree(root):
    return {str(p.relative_to(root)): (p.stat().st_mode, p.read_bytes() if p.is_file() else None)
            for p in root.rglob("*")}


with tempfile.TemporaryDirectory(prefix="coesao-verificador-") as tmp:
    root = Path(tmp)
    task = root / f"sdd/tasks/{ID}.md"
    task.parent.mkdir(parents=True)
    material = root / "fonte.txt"
    material.write_text("observado\nfora do trecho\n")
    ac1 = "- AC-01: trecho atual | método: comparar | esperado: observado"
    ac2 = "- AC-02: estado herdado | método: conferir | esperado: histórico"
    ac3 = "- AC-03: PENDENTE: Q-9"
    table = "| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n|---|---|---|---|---|---|\n"
    text = f"""# {ID} — Sonda independente
- Rota: Local
- Revisão atual: r2
- Estado: concluída
## 1. Prompt
### 4 - Critérios de Aceitação
{ac1}
{ac2}
## 8. Validação
| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-1 | `fonte.txt` | material | `{digest(material.read_text())}` |
| I-2 | derivado `linhas:1-1` de I-1 | oráculo | `{digest('observado'+chr(10))}` |

{table}| AC-01 | `{digest(ac1)}` | primeira | I-2 | r1 substituída | REJECTED |
| AC-02 | `{digest(ac2)}` | segunda | I-1 | r1 herdada | NOT APPLICABLE |
## 9. Fechamento
- Pendências: primeira pendência
## Revisão r2 — 2026-12-01
### 1. Prompt
{ac3}
### 8. Validação
{table}| AC-01 | `{digest(ac1)}` | terceira | I-2 | r2 vigente | APPROVED |
#### Observações obsoletas
{table}| AC-01 | `{digest(ac1)}` | falsa | I-2 | obsoleta | REJECTED |
~~~md
## Revisão r99 — falsa
~~~
### 9. Fechamento
- Pendências: provisionar recurso → mantenedor → sem sessão real
"""
    task.write_text(text)
    before = tree(root)
    result = invoke(root, "--json")
    assert result.returncode == 0 and result.stderr == "", result
    view = json.loads(result.stdout)
    by_id = {c["id"]: c for c in view["criteria"]}
    assert view["task"]["observed_revision"] == "r2"
    assert by_id["AC-01"]["recorded_state"] == "APPROVED"
    assert by_id["AC-01"]["observation"]["Resultado observado"] == "r2 vigente"
    assert by_id["AC-02"]["observation"]["origin"]["inherited"] is True
    assert by_id["AC-02"]["recorded_state"] == "NOT APPLICABLE"
    assert by_id["AC-03"]["recorded_state"] == "UNVERIFIED"
    assert view["pending"]["questions"] == [{"criterion": "AC-03", "question": "Q-9"}]
    assert view["closure"]["origin"]["revision"] == "r2"
    assert tree(root) == before
    print("PASS revisão parcial, herança, substituição, obsoletas, cerca, pergunta, fechamento ativo e ausência de escrita")
    material.write_text("observado\nnovo fora do trecho\n")
    view = json.loads(invoke(root, "--json").stdout)
    statuses = {r["id"]: r["status"] for r in view["freshness"] if r["kind"] == "input"}
    assert statuses == {"I-1": "stale", "I-2": "repeated"}, statuses
    assert view["pending"]["dependents"] == {"AC-02": ["I-1"]}
    assert view["criteria"][0]["recorded_state"] == "APPROVED"
    assert view["criteria"][0]["needs_reobservation"] is False
    print("PASS derivada repetida; alteração fora do trecho invalida somente AC que usa o arquivo inteiro")
    material.unlink()
    result = invoke(root, "--json")
    view = json.loads(result.stdout)
    assert result.returncode == 0
    assert set(view["pending"]["dependents"]) == {"AC-01", "AC-02"}
    assert "I-2" in view["pending"]["dependents"]["AC-01"]
    assert "I-1" in view["pending"]["dependents"]["AC-02"]
    assert view["task"]["recorded_state"] == "concluída"
    print("PASS ausência do arquivo invalida os dois dependentes sem reescrever estado nem retornar falha de leitura")
    for target, extra in [("../escape", []), ("AUSENTE-20261201", []), (ID, ["--write"])]:
        result = invoke(root, *extra, target=target)
        assert result.returncode == 2 and result.stdout == "" and result.stderr
    task.write_bytes(b"\xff")
    result = invoke(root, "--json")
    assert result.returncode == 2 and result.stdout == "" and "erro de leitura" in result.stderr
    print("PASS alvo inválido/ausente, argumento inválido e UTF-8 inválido: exit 2 e diagnóstico somente stderr")

result = invoke(REPO, "--json", target="PILOTO-FLUXO-SDD-20261128")
assert result.returncode == 0 and result.stderr == ""
view = json.loads(result.stdout)
assert view["task"]["observed_revision"] == "r3"
assert [c["id"] for c in view["criteria"]] == ["AC-01", "AC-02", "AC-03", "AC-04"]
by_id = {c["id"]: c for c in view["criteria"]}
assert by_id["AC-04"]["observation"]["origin"]["revision"] == "r3"
assert by_id["AC-03"]["observation"]["origin"]["inherited"] is True
assert view["closure"]["origin"]["revision"] == "r3"
human = invoke(REPO, target="PILOTO-FLUXO-SDD-20261128")
assert human.returncode == 0 and human.stderr == ""
assert "ec_orquestrador_normal" in human.stdout and "recibo real de E8" in human.stdout
(OUT / "ac04-real-piloto.txt").write_text(human.stdout)
print("PASS registro real PILOTO: r3, quatro ACs, AC-04 da r3, AC-03 herdado e pendências operacionais da r3")
print("RESULTADO: todas as asserções independentes passaram")
