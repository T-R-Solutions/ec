#!/usr/bin/env python3
"""Gate de interrupção da camada ativa; referências atuais não autenticam a causa externa.

Compartilhado por validate, close (antes de construir o candidato) e begin-revision.
Não altera aceite nem controla o término do modelo fora desses comandos.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import re
from pathlib import Path

T = importlib.import_module("sddtask")
G = importlib.import_module("governance_inventory")
LEGACY_PATH = Path(__file__).with_name("terminal_legacy.json")
TERMINAL = ("incompleta", "bloqueada")
HEADER = ["Pendência", "Tipo", "Condição", "Inputs", "Retomada"]
TYPES = {"dependência externa", "autorização ausente"}
PENDING_RE = re.compile(r"(?:AC|P)-\d+")
RESUME = "retornar à análise (workflow, etapa 2) e continuar o trabalho autorizado corrigível"


def layer_bytes(revision: str, raw: str) -> bytes:
    """r1 exclui apenas metadados globais que begin-revision/close atualizam ao revisar."""
    if revision == "r1":
        rows = raw.splitlines(keepends=True)
        for number, row in T.unfenced(raw.splitlines()):
            if T.SECTION_RE.match(row):
                break
            if row.startswith(("- Revisão atual:", "- Estado:")):
                rows[number - 1] = ""
        raw = "".join(rows)
    return raw.encode("utf-8")


def legacy(tid: str, revision: str, raw: str) -> bool:
    records = json.loads(LEGACY_PATH.read_text(encoding="utf-8"))["records"]
    record = records.get(tid, {}).get(revision)
    data = layer_bytes(revision, raw)
    return bool(record and record == {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})


def active(task):
    return ((task.revisions[-1].rev, task.revisions[-1].stages.get(9, [])) if task.revisions
            else ("r1", task.sections.get(9, [])))


def _terminal(value: str) -> str:
    return next((token for token in TERMINAL if value.startswith(token)), "")


def state(task) -> str:
    """Reconhece o terminal no fechamento ou no cabeçalho, inclusive com descrição livre."""
    _, rows = active(task)
    finals = [row.partition(":")[2].strip() for _, row in rows if row.startswith("- Estado final:")]
    for value in finals:
        if _terminal(value):
            return _terminal(value)
    return _terminal(task.meta.get("Estado", ""))


def _filled(cell: str) -> bool:
    return bool(cell.strip() and cell.strip() not in {"—", "-", "nenhuma"}
                and not re.search(r"<[^>]*>", cell))


def _input_target(root, task, inp, inputs) -> Path | None:
    """Fonte interna conferível, fora do registro e dos artefatos locais."""
    target = T.byte_source(task, root, inp, inputs)
    if target is None or not T.contained(target, root) or target.resolve() == task.path.resolve():
        return None
    if target.resolve().is_relative_to((root / ".local").resolve()):
        return None
    return target


def _input_current(root, task, inp, inputs) -> bool:
    """Input conferível, da camada atual; derivado deve repetir e ter dependência atual."""
    if _input_target(root, task, inp, inputs) is None:
        return False
    spec = T.derived_spec(inp["source"])
    if spec is not None:
        data = T.derived_output(task, root, inp, inputs)
        dep = inputs.get(spec.dep, {})
        return (not data["status"] and bool(T.SHA_RE.fullmatch(inp["sha256"]))
                and inp["sha256"] == data["current"] and dep.get("sha256") == data["dep_current"]
                and dep.get("layer") == inp["layer"])
    return T._path_status(task, root, inp)[0] == "fresh"


def _accepted(row) -> bool:
    verdict = row.get("Estado", "").split("(")[0].strip()
    return verdict == "APPROVED" or (verdict == "NOT APPLICABLE" and _filled(row.get("Resultado observado", "")))


def _input_drift(root, task, inp, inputs) -> bool:
    """Arquivo direto alterado, ainda conferível; sua divergência permite só a retomada."""
    if T.derived_spec(inp["source"]) is not None or not T.SHA_RE.fullmatch(inp["sha256"]):
        return False
    target = _input_target(root, task, inp, inputs)
    return (target is not None and not any(part.is_symlink() for part in (target, *target.parents))
            and T._path_status(task, root, inp)[0] == "stale")


def _revision_drift(root, task, observations, evidence) -> set[str]:
    """Somente drift de arquivo direto de observação aceita com critério ainda atual.

    A dispensa é da exigência de impedimento para abrir revisão; não renova a evidência.
    Referências inválidas ou inconferíveis e derivados divergentes não a recebem.
    """
    inputs, _ = T.recorded_inputs(task)
    statuses = {(r["kind"], r["id"]): r["status"] for r in evidence}
    duplicates = {r["id"] for r in evidence if r["status"] == "duplicate"}
    revisable = set()
    for ac, row in observations.items():
        refs = set(T.INPUT_ID_RE.findall(row.get("Inputs", "")))
        if not _accepted(row) or statuses.get(("criterion", ac)) != "fresh" or duplicates & (refs | {ac}):
            continue
        changed = False
        for ref in refs:
            status = statuses.get(("input", ref))
            if status in T.CHECKED:
                continue
            inp = inputs.get(ref)
            if status != "stale" or not inp or not _input_drift(root, task, inp, inputs):
                break
            changed = True
        else:
            if changed:
                revisable.add(ac)
    return revisable


def revision_dependents(root, task) -> dict[str, list[str]]:
    """Inclui condições alteradas da tabela ativa no diagnóstico de reobservação."""
    deps = T.dependents(task, T.freshness(task, root))
    inputs, _ = T.recorded_inputs(task)
    _, rows = active(task)
    for table in T.parse_tables(rows):
        if table.header != HEADER:
            continue
        for row in table.rows:
            for ref in T.INPUT_ID_RE.findall(row["Inputs"]):
                inp = inputs.get(ref)
                if inp and _input_drift(root, task, inp, inputs):
                    hits = deps.setdefault(T.strip_code(row["Pendência"]), [])
                    if ref not in hits:
                        hits.append(ref)
    return deps


def errors(root: Path, path: Path, raw: str, *, purpose: str = "terminal") -> list[str]:
    """Gate estrito; a abertura dispensa só impedimento para drift qualificado de aceite."""
    task = T.parse(path, text=raw)
    terminal = state(task)
    if not terminal:
        _, rows = active(task)
        tables = [table for table in T.parse_tables(rows)
                  if table.header and table.header[0] == "Pendência" and table.rows]
        pending = [row.partition(":")[2].strip() for _, row in rows if row.startswith("- Pendências:")]
        listed = any(re.match(r"(?:AC|P)-\d+\b", value) for value in pending)
        if task.meta.get("Estado", "").startswith("concluída") and (tables or listed):
            return ["gate terminal: impedimentos ativos não concedem conclusão; " + RESUME]
        return []
    revision, rows = active(task)
    layer = G.layers(raw)[-1][1]
    if legacy(path.stem, revision, layer):
        return []
    prefix = "gate terminal: "
    problems = []

    def add(message):
        problems.append(prefix + message + "; " + RESUME)

    finals = [row.partition(":")[2].strip().split(" — ")[0] for _, row in rows
              if row.startswith("- Estado final:")]
    if len(finals) != 1 or _terminal(finals[0]) != terminal:
        add("Estado final terminal ausente, repetido ou incoerente na camada ativa")
    if not task.meta.get("Estado", "").startswith(terminal):
        add("Estado do cabeçalho difere do terminal da camada ativa")
    observations, _ = T.effective_observations(task)
    evidence = T.freshness(task, root, closed=False)
    deps = T.dependents(task, evidence)
    revisable = _revision_drift(root, task, observations, evidence) if purpose == "begin-revision" else set()
    required = set()
    for criterion in task.criteria:
        row = observations.get(criterion.id, {})
        if (criterion.pending or not _accepted(row) or (deps.get(criterion.id) and criterion.id not in revisable)
                or any(r["kind"] == "criterion" and r["id"] == criterion.id and r["status"] != "fresh"
                       for r in evidence)):
            required.add(criterion.id)
    # Inputs ausentes/não conferidos também são pendência mesmo com APPROVED registrado.
    for issue in T.evidence_problems(task, evidence, require_all=True):
        if issue["kind"] != "input":
            required.update(re.findall(r"AC-\d+", issue["id"]))
    declared = [row.partition(":")[2].strip() for _, row in rows if row.startswith("- Pendências:")]
    pending = declared[-1] if len(declared) == 1 else ""
    if not re.fullmatch(r"(?:AC|P)-\d+(?:\s*,\s*(?:AC|P)-\d+)*", pending):
        add("Pendências deve listar IDs AC-n/P-n separados por vírgula")
    else:
        declared_ids = set(PENDING_RE.findall(pending))
        for key in sorted(required - declared_ids):
            add(f"{key}: pendência obrigatória omitida de Pendências")
        for key in sorted(declared_ids):
            if key.startswith("AC-") and key not in {c.id for c in task.criteria}:
                add(f"{key}: critério inexistente; pendência adicional usa P-n")
        required.update(declared_ids)
    tables = [table for table in T.parse_tables(rows) if table.header and table.header[0] == "Pendência"]
    if len(tables) != 1 or tables[0].header != HEADER:
        add("exige tabela ativa Pendência | Tipo | Condição | Inputs | Retomada")
        return problems
    inputs, _ = T.recorded_inputs(task)
    current_layer = revision if task.revisions else "r0"
    covered = set()
    for row in tables[0].rows:
        key = T.strip_code(row.get("Pendência", ""))
        if not PENDING_RE.fullmatch(key) or key in covered or key not in required:
            add(f"pendência desconhecida, repetida ou fora de Pendências: {key or '—'}")
        covered.add(key)
        if row["Tipo"] not in TYPES:
            add(f"{key}: tipo deve ser dependência externa ou autorização ausente")
        for column in ("Condição", "Retomada"):
            if not _filled(row[column]):
                add(f"{key}: {column} ausente")
        refs = T.INPUT_ID_RE.findall(row["Inputs"])
        if not refs:
            add(f"{key}: exige input I-n atual e conferível da camada ativa")
        for ref in refs:
            inp = inputs.get(ref)
            if (not inp or inp["layer"] != current_layer
                    or not (_input_current(root, task, inp, inputs)
                            or (purpose == "begin-revision" and _input_drift(root, task, inp, inputs)))):
                add(f"{key}: input {ref} ausente, de outra camada ou sem evidência atual conferível")
    for key in sorted(required - covered):
        add(f"{key}: pendência obrigatória sem impedimento próprio; reprovação corrigível não é bloqueio")
    if not required:
        add("terminal sem pendência obrigatória identificada")
    return problems
