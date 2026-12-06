#!/usr/bin/env python3
"""Fechamento da task (sdd/workflow.md, etapa 9): `sddtask.py close --task <ID>`.

Reúne, sobre o registro de uma task, o que já decide o fechamento em outros lugares, sem regra
nova de formato:
  - estrutura: `validate.task_errors` (inclui o gate visual de `visual_gate.py`);
  - observação: `sddtask.evidence_problems` sem tolerância de drift (critério e inputs atuais, e
    ao menos um input conferido por AC decidido), com alvo de `sddtask.dependents`;
  - veredito: o estado vigente de cada AC da seção 1 (APPROVED ou NOT APPLICABLE com motivo);
  - outra task: retomada pendente de outros registros fechados, que não falha esta task.

Modos: `--check` (padrão) só lê o registro gravado e sai 0 apenas com `Estado: concluída` aceito;
`--declare` avalia o texto com `Estado: concluída` antes de gravar, grava por troca atômica com
precondição de bytes e relê o disco, revertendo se a releitura falhar ou lançar exceção (com o
disco alterado por outro autor ou o registro removido, conflito sem reversão; interrupção propaga
depois do tratamento). `--governance` roda uma vez os checks da etapa 9 (`GOVERNANCE_COMMANDS`),
mostra o exit bruto de cada um, recusa a declaração com qualquer exit diferente de 0 e grava no
último bloco de fechamento o recibo `- Declaração:` (`RECEIPT_RE`); a releitura de registro de
governança já `concluída` não repete os checks e exige o recibo. Hashes continuam em
`sddtask.py evidence` (etapa 8). Exit 0 aceito, 1 rejeitado ou conflito, 2 uso, E/S ou erro
inesperado.
Python 3.11+ stdlib.
"""
from __future__ import annotations

import datetime
import importlib
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
# O bootstrap precisa impedir caches antes de carregar os módulos locais.
G = importlib.import_module("governance_inventory")
T = importlib.import_module("sddtask")
V = importlib.import_module("validate")
E = importlib.import_module("terminal_gate")

BLOCKS = ("estrutura", "observação", "veredito", "outra task")
ACCEPTED = ("APPROVED", "NOT APPLICABLE")
RESUME_ANALYSIS = ("retornar à análise (workflow, etapa 2) e replanejar, executar, testar e validar "
                   "em nova sessão, ou registrar bloqueio com condição de retomada somente por impedimento "
                   "externo ou autorização ausente de cada pendência, com input atual conferível")
# Superfícies de governança da etapa 9, passo 2; registros de task não contam.
GOVERNANCE_SURFACES = ("AGENTS.md", "sdd/", ".codex/", "tools/governance/")
# Checks da etapa 9, passo 2, executados uma vez por `--governance` na raiz do checkout; o exit
# bruto de cada um aparece na saída.
GOVERNANCE_COMMANDS = (("sdd/tools/validate.py", "--root", "{root}"),
                       ("tools/governance/scripts/check-ox.py", "--root", "{root}"),
                       ("tools/governance/scripts/run-tests.py",))
COMMAND_NAMES = frozenset(Path(spec[0]).name for spec in GOVERNANCE_COMMANDS)
# Linhas de falha de registro de task (validate.py e check-ox.py): diagnóstico INFO com o registro
# de origem; o exit bruto do comando decide a declaração (D-14).
TASK_LINE_RE = re.compile(r"^FAIL: (?:SDD: )?sdd/tasks/(?P<tid>[^/:]+)\.md: ")
# Recibo da declaração com `--governance`, no último bloco de fechamento da etapa 9 (D-13).
RECEIPT_PREFIX = "- Declaração: "
RECEIPT_RE = re.compile(r"^- Declaração: close --declare --governance em (?P<day>\d{4}-\d{2}-\d{2}); "
                        r"validate\.py exit (?P<v>-?\d+); check-ox\.py exit (?P<o>-?\d+); "
                        r"run-tests\.py exit (?P<r>-?\d+)\s*$")
STAGE_RE = re.compile(r"^etapa (\d):")
OBSERVATION_DUP_RE = re.compile(r"(?:com critério \S+|com input I-\d+ [\w-]+|sem inputs I-n)$")
TARGET_RE = re.compile(r"\bAC-\d+\b|\bI-\d+\b")


@dataclass(frozen=True)
class Finding:
    block: str
    level: str  # FAIL, INFO ou OK (OK só no veredito)
    target: str
    message: str
    resume: str = ""


class ClosureError(Exception):
    """Erro inesperado traduzido na fronteira CLI, com causa preservada."""


def _checked(operation, *args, **kwargs):
    try:
        return operation(*args, **kwargs)
    except Exception as exc:
        raise ClosureError(f"{type(exc).__name__}: {exc}") from exc


def run_command(argv: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout + proc.stderr


def _atomic_replace(path: Path, data: bytes) -> None:
    T.atomic_replace(path, data, "closing")


def _state(row: dict[str, str]) -> str:
    return row.get("Estado", "").split("(")[0].strip()


def _target(message: str, fallback: str) -> str:
    m = TARGET_RE.search(message)
    return m.group(0) if m else fallback


def candidate_text(text: str) -> str | None:
    """Texto com `Estado: concluída` no cabeçalho e no último `Estado final` da etapa 9
    (seção 9 ou `### 9.` da revisão mais recente). None se faltar uma das duas linhas."""
    lines = text.splitlines(keepends=True)
    structural = T.unfenced([line.rstrip("\r\n") for line in lines])
    header = None
    for n, line in structural:
        if T.SECTION_RE.match(line) or T.REVISION_RE.match(line):
            break
        if line.startswith("- Estado: "):
            header = n
            break
    task = T.parse(Path("candidato.md"), text=text)
    finals = [n for layer in task.stage_layers(9) for n, line in layer if line.startswith("- Estado final: ")]
    if header is None or not finals:
        return None
    for n, value in ((header, "- Estado: concluída"), (finals[-1], "- Estado final: concluída")):
        raw = lines[n - 1]
        lines[n - 1] = value + raw[len(raw.rstrip("\r\n")):]
    return "".join(lines)


def today() -> str:
    return datetime.datetime.now().astimezone().date().isoformat()


def _final_layer(text: str) -> list[tuple[int, str]]:
    """Linhas (número, texto) do último bloco de fechamento: a camada da etapa 9 (seção 9 ou
    `### 9.` de revisão) que tem a última linha `- Estado final:`; vazio se não houver."""
    layers = T.parse(Path("candidato.md"), text=text).stage_layers(9)
    with_final = [layer for layer in layers if any(line.startswith("- Estado final: ") for _, line in layer)]
    return with_final[-1] if with_final else []


def with_receipt(text: str, codes: dict[str, int], day: str) -> str:
    """Texto com o recibo `- Declaração:` imediatamente antes da última `- Estado final:`; recibo
    anterior no mesmo bloco é substituído."""
    layer = _final_layer(text)
    final = [n for n, line in layer if line.startswith("- Estado final: ")][-1]
    old = {n for n, line in layer if line.startswith(RECEIPT_PREFIX)}
    lines = text.splitlines(keepends=True)
    raw = lines[final - 1]
    eol = raw[len(raw.rstrip("\r\n")):] or "\n"
    receipt = (f"{RECEIPT_PREFIX}close --declare --governance em {day}; "
               + "; ".join(f"{Path(spec[0]).name} exit {codes[Path(spec[0]).name]}" for spec in GOVERNANCE_COMMANDS)
               + eol)
    out = []
    for n, line in enumerate(lines, 1):
        if n in old:
            continue
        if n == final:
            out.append(receipt)
        out.append(line)
    return "".join(out)


def _receipt(text: str, tid: str) -> list[Finding]:
    """Releitura de registro de governança `concluída`: exige o recibo com os três exits 0."""
    hits = [line for _, line in _final_layer(text) if line.startswith(RECEIPT_PREFIX)]
    m = RECEIPT_RE.match(hits[-1]) if hits else None
    if m and all(m.group(k) == "0" for k in ("v", "o", "r")):
        return []
    message = (f"recibo fora do formato ou com exit diferente de 0: {hits[-1].strip()}" if hits else
               "registro de governança `concluída` sem recibo `- Declaração:` no último bloco de fechamento")
    return [Finding("estrutura", "FAIL", "governança", message,
                    f"declarar com `close --task {tid} --declare --governance`")]


def _structure(root: Path, path: Path, text: str, pattern) -> list[Finding]:
    out = []
    for err in V.task_errors(root, path, pattern, text=text):
        stage = STAGE_RE.match(err)
        if stage and stage.group(1) == "8" and OBSERVATION_DUP_RE.search(err):
            continue  # frescor de critério e input: bloco observação, com alvo e retomada próprios
        if err.startswith("etapa 9: task concluída com"):
            continue  # estado de cada AC: bloco veredito
        if err.startswith("gate visual: ") and (m := re.match(r"gate visual: (AC-\d+): ", err)):
            out.append(Finding("observação", "FAIL", m.group(1), err,
                               f"obter recibo e parecer assinados do revisor visual e reobservar {m.group(1)}"))
        elif err.startswith("gate visual: "):
            out.append(Finding("estrutura", "FAIL", "cabeçalho", err,
                               "corrigir a declaração de impacto de layout (workflow, etapa 0)"))
        elif stage and stage.group(1) == "8":
            out.append(Finding("observação", "FAIL", _target(err, "seção 8"), err,
                               "corrigir a observação na seção 8 (workflow, etapa 8)"))
        elif stage and stage.group(1) == "9":
            out.append(Finding("estrutura", "FAIL", "seção 9", err, "preencher o campo na seção 9 (workflow, etapa 9)"))
        elif stage:
            n = stage.group(1)
            out.append(Finding("estrutura", "FAIL", _target(err, f"seção {n}"), err,
                               f"corrigir a seção {n} (workflow, etapa {n})"))
        else:
            out.append(Finding("estrutura", "FAIL", "registro", err, "corrigir o cabeçalho ou as seções do registro"))
    return out


def _observation(root: Path, task: T.Task, tid: str, closed: bool | None = None) -> list[Finding]:
    """Problemas de `sddtask.evidence_problems` (fonte única com `evidence --require-all`), com
    alvo `AC→I-n` dado por `sddtask.dependents`; digest e dependência alterada fora do trecho
    viram INFO. `unobserved` fica no bloco veredito ("sem observação vigente")."""
    rows = T.freshness(task, root, closed=closed)
    deps = T.dependents(task, rows)
    observations, _ = T.effective_observations(task)
    cited: dict[str, list[str]] = {}
    for ac, row in observations.items():
        for ref in T.INPUT_ID_RE.findall(row.get("Inputs", "")):
            cited.setdefault(ref, []).append(ac)
    out = []
    for r in T.evidence_problems(task, rows, require_all=True):
        status = r["status"]
        if status == "unobserved":
            continue
        if r["kind"] == "input":
            targets = [f"{ac}→{r['id']}" for ac, hits in deps.items() if r["id"] in hits] or [r["id"]]
        else:
            targets = [r["id"]]
        blank = T.PLACEHOLDER_RE.match(r.get("recorded", "")) is not None
        if status == "malformed" and blank:
            resume = f"rodar `sddtask.py evidence --task {tid} --write` (workflow, etapa 8, passo 2)"
        elif status == "malformed":
            resume = "registrar o SHA-256 completo ou reobservar o AC"
        elif status == "stale" and r.get("phase") == T.POST_CLOSE:
            what = "o AC" if r["kind"] == "input" else r["id"]
            resume = (f"reobservar {what} numa nova `## Revisão rN — <data>`, com novos I-n, "
                      "e as linhas antigas ficam como estão (Evidência e retomada)")
        elif status == "stale":
            what = "o AC" if r["kind"] == "input" else r["id"]
            resume = (f"reobservar {what} em nova linha e mover a anterior para `### … (obsoletas)` "
                      "(Evidência e retomada)")
        elif status == "missing" and r.get("phase") == T.POST_CLOSE:
            resume = "restaurar o arquivo ou reobservar o AC sem ele numa nova `## Revisão rN — <data>`"
        elif status == "missing":
            resume = "restaurar o arquivo ou reobservar o AC sem ele"
        elif status == "no-inputs":
            resume = "citar os inputs I-n da observação"
        elif status == "no-checked-input":
            resume = f"citar input conferido (caminho versionado ou derivado) e reobservar {r['id']}"
        elif status == "unknown-criterion":
            resume = "remover a observação ou criar o critério na seção 1"
        elif status == "escaping":
            resume = "versionar o input dentro do repositório (sdd/tasks/<ID>/)"
        elif status == "unreadable":
            resume = "restaurar a leitura do arquivo (permissão, E/S) e repetir `close`, ou reobservar o AC sem ele"
        else:
            resume = "manter uma linha por ID na camada"
        if status in ("stale", "missing", "no-checked-input", "unreadable"):
            resume = f"{RESUME_ANALYSIS}. Para a evidência, {resume}"
        diagnosis = f" ({r['diagnosis']})" if r.get("diagnosis") else ""
        for target in targets:
            out.append(Finding("observação", "FAIL", target, f"{r['kind']} {r['id']} {status}{diagnosis}", resume))
    for r in rows:
        notes = r["kind"] == "input" and (r["status"] == "unverifiable" or
                                          (r["status"] == "repeated" and "fora do trecho" in r.get("diagnosis", "")))
        for ac in cited.get(r["id"], []) if notes else []:
            out.append(Finding("observação", "INFO", f"{ac}→{r['id']}", f"input {r['id']} {r['status']} ({r['diagnosis']})",
                               "não conta como input conferido" if r["status"] == "unverifiable"
                               else "nenhuma: a repetição da extração decide"))
    return out


def _verdict(task: T.Task) -> list[Finding]:
    observations, _ = T.effective_observations(task)
    visual = set(re.findall(r"\bAC-\d+\b", task.meta.get("ACs visuais", "")))
    out = []
    for c in task.criteria:
        obs = observations.get(c.id)
        state = _state(obs) if obs else ""
        if c.pending:
            out.append(Finding("veredito", "FAIL", c.id, f"pendente de {c.pending}",
                               f"responder {c.pending} na seção 2 e reescrever o AC (workflow, etapa 2)"))
        elif obs is None:
            out.append(Finding("veredito", "FAIL", c.id, "sem observação vigente", RESUME_ANALYSIS))
        elif state == "APPROVED":
            out.append(Finding("veredito", "OK", c.id, "APPROVED"))
        elif state == "NOT APPLICABLE" and c.id in visual:
            out.append(Finding("veredito", "FAIL", c.id, "AC visual em NOT APPLICABLE",
                               "obter o parecer do revisor visual (workflow, Papel revisor visual)"))
        elif state == "NOT APPLICABLE" and obs.get("Resultado observado", "").strip() in V.EMPTY:
            out.append(Finding("veredito", "FAIL", c.id, "NOT APPLICABLE sem motivo",
                               "registrar o motivo em 'Resultado observado'"))
        elif state == "NOT APPLICABLE":
            out.append(Finding("veredito", "OK", c.id, "NOT APPLICABLE com motivo"))
        elif state == "UNVERIFIED":
            out.append(Finding("veredito", "FAIL", c.id, "UNVERIFIED", RESUME_ANALYSIS))
        elif state == "REJECTED":
            out.append(Finding("veredito", "FAIL", c.id, "REJECTED", RESUME_ANALYSIS))
        elif state == "INCONCLUSIVE":
            out.append(Finding("veredito", "FAIL", c.id, "INCONCLUSIVE", RESUME_ANALYSIS))
        else:
            out.append(Finding("veredito", "FAIL", c.id, f"estado '{state}' fora dos cinco estados",
                               "usar um dos cinco estados (GOV-05)"))
    return out


def governance_paths(task: T.Task, *, active: bool = False) -> list[str]:
    """Caminhos entre crases da coluna `Arquivos alterados` (seção 7 e revisões) em superfície de
    governança, fora de sdd/tasks/."""
    found = []
    tables = task.stage_tables(7)
    if active:
        lines = task.revisions[-1].stages.get(7, []) if task.revisions else task.sections.get(7, [])
        tables = T.parse_tables(lines)
    for table in tables:
        if not table.header or table.header[0] != "Item" or "Arquivos alterados" not in table.header:
            continue
        for row in table.rows:
            for rel in re.findall(r"`([^`\s]+)`", row.get("Arquivos alterados", "")):
                rel = rel.removeprefix("./")
                if rel.startswith(GOVERNANCE_SURFACES) and not rel.startswith("sdd/tasks/") and rel not in found:
                    found.append(rel)
    return found


def _inventory_findings(root: Path, path: Path, raw: str, *, rereading: bool):
    """Confronta a árvore observada com a base, ou com o final de uma declaração anterior."""
    out = []
    try:
        # O candidato muda apenas o estado; a dispensa histórica julga os bytes persistidos.
        source = path.read_text(encoding="utf-8")
        try:
            revision, base, final = G.current(root, path.stem, raw)
        except G.InventoryError:
            if not G.refs(G.layers(raw)[-1][1], "Base") and G.legacy(source, path.stem):
                return [], [], None
            raise
        if base is None:
            return [], [], None
        current = G.capture(root, path.stem, revision)
        changed = G.delta(base, final if rereading and final is not None else current)
        if rereading:
            if final is None:
                raise G.InventoryError("snapshot final ausente na declaração persistida")
            after = G.delta(final, current)
            for rel in after:
                own = rel in changed
                out.append(Finding("observação", "FAIL" if own else "INFO", rel,
                                   "norma alterada após o fechamento" if own else "norma de outro intervalo alterada após o fechamento",
                                   "reobservar a task em nova revisão antes de reutilizar o aceite" if own else "conferir os ACs dependentes na task responsável"))
        else:
            declared = set(governance_paths(T.parse(path, text=raw), active=True))
            for rel in changed:
                if not any(rel == item.rstrip("/") or rel.startswith(item.rstrip("/") + "/") for item in declared):
                    out.append(Finding("estrutura", "FAIL", rel, "mudança normativa omitida da seção 7",
                                       "reconciliar a mudança observada e registrar o caminho exato; declarar com --governance"))
        return out, changed, current
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return [Finding("estrutura", "FAIL", "inventário", str(exc),
                        "restaurar a base registrada ou iniciar revisão antes de editar; não recapturar para absorver alterações")], [], None


def _other_tasks(root: Path, path: Path, governance: bool, pattern) -> list[Finding]:
    """Retomada de outros registros fechados (INFO) e, com governança, regressão de leitura.
    Erro de leitura de outro registro ou de seus inputs vira achado com o registro de origem
    (INFO sem governança, FAIL com governança), nunca exceção (D-16)."""
    out: list[Finding] = []
    for other in T.find_tasks(root):
        if other.resolve() == path.resolve():
            continue
        tid = other.stem
        try:
            task = T.parse(other)
        except (OSError, UnicodeDecodeError) as exc:
            out.append(Finding("outra task", "FAIL" if governance else "INFO", tid, f"ilegível: {exc}",
                               "restaurar o registro"))
            continue
        try:
            _other_task(root, other, task, governance, pattern, out)
        except (OSError, UnicodeDecodeError) as exc:
            out.append(Finding("outra task", "FAIL" if governance else "INFO", tid,
                               f"erro de leitura: {type(exc).__name__}: {exc}",
                               f"restaurar a leitura do arquivo e repetir; `close --task {tid}` mostra o registro"))
    return out


def _other_task(root: Path, other: Path, task: T.Task, governance: bool, pattern, out: list[Finding]) -> None:
    """Achados de um outro registro, acrescentados a `out` (os anteriores a um erro ficam)."""
    tid = other.stem
    closed = task.meta.get("Estado", "").startswith(T.CLOSED_STATES)
    if closed:
        rows = T.freshness(task, root)
        deps = T.dependents(task, rows)
        for r in rows:
            acs = [ac for ac, hits in deps.items() if r["id"] in hits]
            if r["status"] == "unreadable":
                out.append(Finding("outra task", "INFO", tid, f"{r['id']} unreadable ({', '.join(acs) or '—'})",
                                   f"restaurar a leitura do input ou reobservar {', '.join(acs) or 'os ACs'} numa "
                                   f"revisão rN de {tid} — {r['diagnosis']}"))
            elif r.get("phase") == T.POST_CLOSE:
                out.append(Finding("outra task", "INFO", tid, f"{r['id']} {r['status']} ({', '.join(acs) or '—'})",
                                   f"reobservar {', '.join(acs) or 'os ACs'} numa revisão rN de {tid} — {r['diagnosis']}"))
    if governance:
        errors = V.task_errors(root, other, pattern)
        if closed:
            out += [Finding("outra task", "FAIL", tid, e,
                            f"restaurar a leitura do input de {tid}" if e.endswith(" unreadable")
                            else "regressão de leitura de registro fechado: corrigir o parser ou o validador")
                    for e in errors]
        elif errors:
            out.append(Finding("outra task", "INFO", tid, f"registro aberto com {len(errors)} falha(s) de validação",
                               f"etapa em andamento de {tid}; `close --task {tid}` mostra cada uma"))


def _commands(root: Path, runner) -> tuple[list[Finding], dict[str, int]]:
    """Uma execução de cada comando de `GOVERNANCE_COMMANDS`, com linha INFO de linha de comando e
    exit bruto, e o exit de cada um (para o recibo). Exit diferente de 0 é FAIL (D-14). Em
    `validate.py` e `check-ox.py`, cada `FAIL:` fora de registro de task é FAIL; a de registro de
    task é INFO com o registro de origem (diagnóstico; `close --task <ID>` julga o registro)."""
    out: list[Finding] = []
    codes: dict[str, int] = {}
    for spec in GOVERNANCE_COMMANDS:
        argv = [sys.executable, "-B", str(root / spec[0]), *(part.format(root=root) for part in spec[1:])]
        name = Path(spec[0]).name
        code, output = runner(argv, root)
        codes[name] = code
        out.append(Finding("estrutura", "INFO", name, f"exit {code}: {shlex.join(argv)}"))
        lines = output.splitlines()
        if name in ("validate.py", "check-ox.py"):
            fails = [line for line in lines if line.startswith("FAIL:")]
            for line in fails:
                m = TASK_LINE_RE.match(line)
                if m:
                    out.append(Finding("estrutura", "INFO", name, line.removeprefix("FAIL: "),
                                       f"diagnóstico de {m.group('tid')}; `close --task {m.group('tid')}` julga o registro"))
                else:
                    out.append(Finding("estrutura", "FAIL", name, line.removeprefix("FAIL: "),
                                       "corrigir a fonte indicada e repetir `close --declare --governance`"))
            if code != 0 and fails and all(TASK_LINE_RE.match(line) for line in fails):
                out.append(Finding("estrutura", "FAIL", name, f"exit {code}: só linhas de registros de task (INFO acima)",
                                   "corrigir cada registro indicado (`close --task <ID>` de cada um) e repetir "
                                   "`close --declare --governance`"))
            elif code != 0 and fails:
                out.append(Finding("estrutura", "FAIL", name, f"exit {code}: {len(fails)} linha(s) FAIL",
                                   "corrigir as fontes indicadas e repetir `close --declare --governance`"))
            elif code != 0:
                out.append(Finding("estrutura", "FAIL", name, f"exit {code} sem diagnóstico por linha",
                                   "rodar o check à mão e corrigir"))
        elif code != 0:
            failed = [line for line in lines if line.startswith(("Falha:", "Erro:"))]
            detail = "; ".join(failed[:20]) or " | ".join(lines[-5:])
            out.append(Finding("estrutura", "FAIL", name, f"exit {code}: {detail}",
                               "corrigir os testes indicados e repetir `close --declare --governance`"))
    return out, codes


def evaluate(root: Path, path: Path, *, text: str | None = None, governance: bool = False,
             runner=run_command, commands: bool = True) -> list[Finding]:
    """Achados do fechamento, em ordem de bloco.

    Sem `text`, lê o disco: se o `Estado` gravado não for `concluída`, julga o texto que
    `--declare` gravaria e acrescenta a falha do estado persistido. Com `text`, julga esse
    candidato (o `--declare` passa o texto já com `Estado: concluída`).
    """
    raw = text if text is not None else path.read_text(encoding="utf-8")
    tid = path.stem
    findings: list[Finding] = []
    persisted = T.parse(path, text=raw).meta.get("Estado", "")
    findings += [Finding("estrutura", "FAIL", "terminal", error, E.RESUME)
                 for error in E.errors(root, path, raw)]
    judged = raw
    if text is None and not persisted.startswith("concluída"):
        judged = candidate_text(raw) or raw
    pattern = V.term_pattern(V.forbidden_terms(root))
    task = T.parse(path, text=judged)
    findings += _structure(root, path, judged, pattern)
    if candidate_text(raw) is None:
        findings.append(Finding("estrutura", "FAIL", "registro", "sem linha '- Estado:' no cabeçalho ou "
                                "'- Estado final:' na etapa 9", "restaurar as linhas do template"))
    modern = bool(G.refs(G.layers(raw)[-1][1], "Base"))
    paths = governance_paths(task, active=modern)
    # A guarda vale para declarar (candidato ou registro ainda não `concluída`); a releitura de
    # registro já `concluída` confere o persistido sem repetir os checks da declaração.
    rereading = text is None and persisted.startswith("concluída")
    inventory_findings, observed_paths, _ = _inventory_findings(root, path, raw, rereading=rereading)
    findings += inventory_findings
    paths = sorted(set(paths) | set(observed_paths))
    if paths and not governance and not rereading:
        findings.append(Finding("estrutura", "FAIL", "governança", "seção 7 altera " + ", ".join(paths[:5])
                                + (" …" if len(paths) > 5 else ""),
                                f"declarar com `close --task {tid} --declare --governance`"))
    if paths and rereading:
        findings += _receipt(raw, tid)
    if governance and commands:
        findings += _commands(root, runner)[0]
    # Fase do diagnóstico pelo estado gravado no disco, não pelo candidato `concluída` julgado.
    disk = raw if text is None or not path.is_file() else path.read_text(encoding="utf-8")
    closed = T.parse(path, text=disk).meta.get("Estado", "").startswith(T.CLOSED_STATES)
    findings += _observation(root, task, tid, closed=closed)
    findings += _verdict(task)
    others = _other_tasks(root, path, governance, pattern)
    if text is None and not persisted.startswith("concluída"):
        blocked = any(f.level == "FAIL" for f in findings + others)
        findings.append(Finding("estrutura", "FAIL", "registro", f"estado persistido '{persisted or '—'}'",
                                "corrigir antes cada falha acima pela retomada dela e repetir "
                                f"`close --task {tid} --declare`; interrupção exige impedimento externo ou "
                                "autorização ausente por pendência, com condição, input atual e retomada "
                                "conforme o gate terminal (etapa 9)" if blocked
                                else f"rodar `close --task {tid} --declare`"))
    order = {b: i for i, b in enumerate(BLOCKS)}
    return sorted(findings, key=lambda f: order[f.block]) + others


def report(tid: str, findings: list[Finding], persisted: str, code: int) -> None:
    for f in findings:
        line = f"{f.block:<11} {f.level:<4} {f.target:<14} {f.message}"
        print(line + (f" → retomada: {f.resume}" if f.level != "OK" and f.resume else ""))

    def count(block: str, level: str = "FAIL") -> int:
        return sum(1 for f in findings if f.block == block and f.level == level)

    verdicts = [f for f in findings if f.block == "veredito"]
    print(f"fechamento {tid}: estrutura {count('estrutura')} falha(s); observação {count('observação')}; "
          f"veredito {sum(f.level == 'OK' for f in verdicts)}/{len(verdicts)} aceitos; outras tasks "
          f"{count('outra task', 'INFO')} aviso(s), {count('outra task')} falha(s); persistido: {persisted or '—'} "
          f"→ exit {code}")


def _disk_state(path: Path) -> str:
    """`Estado` gravado, para o resumo; registro ausente ou ilegível vira texto, não exceção."""
    try:
        return _checked(T.parse, path).meta.get("Estado", "")
    except ClosureError as exc:
        return f"ilegível ({type(exc.__cause__).__name__})"


def _failed(findings: list[Finding]) -> bool:
    return any(f.level == "FAIL" for f in findings)


def _undo(root: Path, path: Path, before: bytes, data: bytes, shown: list[Finding]) -> int:
    """Releitura reprovada: reverte se o disco ainda tem os bytes gravados; caso contrário,
    conflito sem reversão nem recriação (POL-05). Exit 1, ou 2 se a reversão falhar."""
    try:
        current = path.read_bytes()
    except OSError:
        current = None  # registro removido ou ilegível: não é o que foi gravado
    if current == data:
        try:
            _atomic_replace(path, before)
        except OSError as exc:
            print(f"erro ao reverter: {exc}; o disco ficou com 'Estado: concluída' não verificado",
                  file=sys.stderr)
            return 2
        note = Finding("estrutura", "FAIL", "registro", "releitura do disco falhou; declaração revertida",
                       "corrigir as falhas acima e repetir `close --declare`")
    else:
        note = Finding("estrutura", "FAIL", "registro", "conflito: registro alterado ou removido depois da "
                       "declaração; não revertido nem recriado (POL-05)", "conferir a versão atual e repetir `close`")
    report(path.stem, shown + [note], _disk_state(path), 1)
    return 1


def _prepare(root: Path, path: Path, text: str, governance: bool, runner):
    tid = path.stem
    try:
        terminal_errors = E.errors(root, path, text)
        if terminal_errors:
            findings = [Finding("estrutura", "FAIL", "terminal", error, E.RESUME) for error in terminal_errors]
            report(tid, findings, T.parse(path, text=text).meta.get("Estado", ""), 1)
            return 1
        if E.state(T.parse(path, text=text)):
            findings = [Finding("estrutura", "FAIL", "terminal",
                                "interrupção registrada não concede aceite; nada escrito", E.RESUME)]
            report(tid, findings, T.parse(path, text=text).meta.get("Estado", ""), 1)
            return 1
        candidate = candidate_text(text)
        revision = "r1"
        inventory_start = None
        try:
            revision, base, _ = G.current(root, tid, text)
            if base is not None:
                inventory_start = G.capture(root, tid, revision)
        except (OSError, ValueError, UnicodeDecodeError):
            pass  # evaluate devolve o diagnóstico do inventário junto das demais falhas
        persisted = T.parse(path, text=text).meta.get("Estado", "")
        if candidate is None:
            findings = [Finding("estrutura", "FAIL", "registro", "sem linha '- Estado:' no cabeçalho ou "
                                "'- Estado final:' na etapa 9; nada escrito", "restaurar as linhas do template")]
            report(tid, findings, persisted, 1)
            return 1
        # Checks da etapa 9 uma vez, antes de avaliar: o recibo entra no candidato só com os três exits 0.
        ran: list[Finding] = []
        if governance:
            ran, codes = _commands(root, runner)
            if not _failed(ran):
                candidate = with_receipt(candidate, codes, today())
        if inventory_start is not None:
            if G.capture(root, tid, revision) != inventory_start:
                ran.append(Finding("estrutura", "FAIL", "inventário", "árvore normativa mudou durante os checks; nada escrito",
                                   "reconciliar a mudança concorrente e repetir a declaração"))
        # Também com o registro já `concluída` (candidato igual ao texto): a guarda de governança vale.
        findings = ran + evaluate(root, path, text=candidate, governance=governance, runner=runner, commands=False)
        if inventory_start is not None and not _failed(findings):
            final_ref = G.save(root, inventory_start, "final")
            candidate = G.with_final(candidate, final_ref)
            print(f"snapshot final preservado: {final_ref[0]} (a gravação do registro confirma o vínculo)")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}; nada escrito", file=sys.stderr)
        return 2
    return candidate, inventory_start, revision, ran, findings, persisted


def declare(root: Path, path: Path, *, governance: bool = False, runner=run_command) -> int:
    tid = path.stem
    try:
        before = path.read_bytes()
        text = before.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}", file=sys.stderr)
        return 2
    try:
        prepared = _checked(_prepare, root, path, text, governance, runner)
    except ClosureError as exc:
        print(f"erro inesperado: {exc}; nada escrito", file=sys.stderr)
        return 2
    if isinstance(prepared, int):
        return prepared
    candidate, inventory_start, revision, ran, findings, persisted = prepared
    if _failed(findings):
        report(tid, findings + [Finding("estrutura", "INFO", "registro", "declaração recusada; nada escrito")],
               persisted, 1)
        return 1
    if path.read_bytes() != before:
        report(tid, [Finding("estrutura", "FAIL", "registro", "registro alterado durante o fechamento; nada escrito",
                             "reler o registro e repetir `close --declare`")], persisted, 1)
        return 1
    if inventory_start is not None:
        try:
            stable = G.capture(root, tid, revision) == inventory_start
        except (OSError, ValueError, UnicodeDecodeError) as exc:
            report(tid, [Finding("estrutura", "FAIL", "inventário", f"captura antes da gravação falhou: {exc}; nada escrito",
                                 "restabelecer uma leitura estável e repetir")], persisted, 1)
            return 1
        if not stable:
            report(tid, [Finding("estrutura", "FAIL", "inventário", "árvore normativa mudou antes da gravação; nada escrito",
                                 "reconciliar a mudança e repetir a declaração")], persisted, 1)
            return 1
    if candidate == text:
        report(tid, findings + [Finding("estrutura", "INFO", "registro", "registro já declarado; nada a gravar")],
               persisted, 0)
        return 0
    data = candidate.encode("utf-8")
    try:
        _atomic_replace(path, data)
    except OSError as exc:
        print(f"erro de escrita: {exc}; registro mantido como estava", file=sys.stderr)
        return 2
    try:
        recheck = evaluate(root, path, governance=governance, runner=runner, commands=False)
        if inventory_start is not None and G.capture(root, tid, revision) != inventory_start:
            recheck.append(Finding("estrutura", "FAIL", "inventário", "árvore normativa mudou durante a persistência",
                                   "reconciliar a mudança concorrente e repetir a declaração"))
    except BaseException as exc:
        recheck = [Finding("estrutura", "FAIL", "registro", f"releitura interrompida: {type(exc).__name__}: {exc}",
                           "corrigir a causa e repetir `close --declare`")]
        code = _undo(root, path, before, data, ran + recheck)
        if not isinstance(exc, Exception):
            raise
        return code
    if _failed(recheck):
        code = _undo(root, path, before, data, ran + recheck)
        return code
    report(tid, ran + recheck, "concluída", 0)
    return 0


def _check(root: Path, path: Path, *, governance: bool = False, runner=run_command) -> int:
    try:
        text = path.read_text(encoding="utf-8")
        findings = evaluate(root, path, text=None, governance=governance, runner=runner)
        persisted = T.parse(path, text=text).meta.get("Estado", "")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}", file=sys.stderr)
        return 2
    code = 1 if _failed(findings) else 0
    report(path.stem, findings, persisted, code)
    return code


def check(root: Path, path: Path, *, governance: bool = False, runner=run_command) -> int:
    try:
        return _checked(_check, root, path, governance=governance, runner=runner)
    except ClosureError as exc:
        print(f"erro inesperado: {exc}", file=sys.stderr)
        return 2


def main_close(root: Path, path: Path, *, mode: str = "check", governance: bool = False,
               runner=run_command) -> int:
    """Entrada de `sddtask.py close` (o caminho já foi validado por `sddtask.task_path`)."""
    if mode == "declare":
        return declare(root, path, governance=governance, runner=runner)
    return check(root, path, governance=governance, runner=runner)
