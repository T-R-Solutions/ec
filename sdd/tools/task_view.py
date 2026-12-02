"""Apresentação somente leitura do parser de tasks; não executa validação ou fechamento."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import sddtask as T


def origin(task: T.Task, line: int, active: str) -> dict:
    """A camada r0 interna do parser é o registro inicial (revisão r1)."""
    revision, kind = "r1", "initial"
    for layer in task.revisions:
        if layer.lineno <= line:
            revision, kind = layer.rev, "revision"
    return {"layer": kind, "revision": revision, "line": line,
            "inherited": revision != active}


def build_view(task: T.Task, root: Path) -> dict:
    """Compõe dados existentes, sem interpretar novamente o Markdown ou julgar o fechamento."""
    active = task.revisions[-1].rev if task.revisions else "r1"
    declared = task.meta.get("Revisão atual")
    observations, _ = T.effective_observations(task)
    rows = T.freshness(task, root)
    problems = T.evidence_problems(task, rows, require_all=True)
    deps = T.dependents(task, rows)
    layers = [{"revision": "r1", "kind": "initial", "line": 1,
               "stages": sorted(task.sections)}]
    layers += [{"revision": r.rev, "kind": "revision", "line": r.lineno,
                "stages": sorted(r.stages)} for r in task.revisions]
    criteria, questions, unobserved, without_accepted = [], [], [], []
    for criterion in task.criteria:
        raw = observations.get(criterion.id)
        observation = None
        state = "UNVERIFIED"
        if raw is not None:
            state = raw.get("Estado", "").split("(")[0].strip()
            observation = {key: value for key, value in raw.items() if not key.startswith("_")}
            observation["origin"] = origin(task, int(raw["_line"]), active)
        else:
            unobserved.append(criterion.id)
        if state not in ("APPROVED", "NOT APPLICABLE"):
            without_accepted.append(criterion.id)
        if criterion.pending:
            questions.append({"criterion": criterion.id, "question": criterion.pending})
        criteria.append({"id": criterion.id, "text": criterion.line, "sha256": criterion.sha256,
                         "line": criterion.lineno, "origin": origin(task, criterion.lineno, active),
                         "method": criterion.method, "expected": criterion.expected,
                         "pending_question": criterion.pending, "recorded_state": state,
                         "observation": observation,
                         "freshness": [r for r in rows if r["kind"] == "criterion" and r["id"] == criterion.id],
                         "needs_reobservation": criterion.id in deps or any(
                             p["id"] == criterion.id for p in problems)})
    # A última seção 9 explícita é o registro de fechamento disponível; sua origem é visível
    # quando a revisão ativa não o substituiu. Cercas e comentários já foram removidos no parser.
    closure_lines = task.sections.get(9, [])
    closure_line = 1
    has_closure = 9 in task.sections
    for revision in task.revisions:
        if 9 in revision.stages:
            closure_lines = revision.stages[9]
            closure_line, has_closure = revision.lineno, True
    closure = {"origin": origin(task, closure_lines[0][0] if closure_lines else closure_line, active) if has_closure else None,
               "lines": [line for _, line in closure_lines]}
    return {"schema_version": 1,
            "task": {"id": task.id, "title": task.title, "path": str(task.path.relative_to(root)),
                     "route": task.meta.get("Rota"), "recorded_state": task.meta.get("Estado"),
                     "declared_revision": declared, "observed_revision": active,
                     "revision_matches": declared == active if declared is not None else None},
            "layers": layers, "criteria": criteria, "freshness": rows,
            "pending": {"questions": questions, "unobserved": unobserved,
                        "without_accepted_state": without_accepted, "dependents": deps,
                        "evidence_problems": problems}, "closure": closure}


def human_text(view: dict) -> str:
    task = view["task"]
    lines = [f"{task['id']} — {task['title'] or 'sem título'}",
             f"Rota: {task['route'] or 'não declarada'}",
             f"Estado registrado: {task['recorded_state'] or 'não declarado'}",
             f"Revisão declarada: {task['declared_revision'] or 'não declarada'}; "
             f"camada observada: {task['observed_revision']}"]
    if task["revision_matches"] is False:
        lines.append("Divergência entre revisão declarada e camada observada.")
    lines.append("Critérios e observações vigentes:")
    for criterion in view["criteria"]:
        lines.append(f"  {criterion['text']}")
        observation = criterion["observation"]
        if observation is None:
            lines.append(f"    UNVERIFIED — sem observação; critério: {source_text(criterion['origin'])}")
        else:
            lines.append(f"    {criterion['recorded_state']}; critério: {source_text(criterion['origin'])}; "
                         f"observação: {source_text(observation['origin'])}")
            lines.append(f"    método: {observation.get('Método executado', '—')}; "
                         f"inputs: {observation.get('Inputs', '—')}; "
                         f"resultado: {observation.get('Resultado observado', '—')}")
        if criterion["needs_reobservation"]:
            lines.append("    requer observação atual")
    if not view["criteria"]:
        lines.append("  nenhum critério encontrado")
    lines.append("Frescor (independente do estado): " + "; ".join(
        f"{name} {count}" for name, count in T.evidence_classes(view["freshness"])))
    pending = view["pending"]
    lines += ["Pendências:",
              "  perguntas: " + (", ".join(f"{q['criterion']} → {q['question']}" for q in pending["questions"]) or "nenhuma"),
              "  sem observação: " + (", ".join(pending["unobserved"]) or "nenhum"),
              "  estado fora de APPROVED/NOT APPLICABLE: " + (", ".join(pending["without_accepted_state"]) or "nenhum")]
    for ac, hits in pending["dependents"].items():
        lines.append(f"  reobservar {ac} ← {', '.join(hits)}")
    for problem in pending["evidence_problems"]:
        lines.append(f"  {problem['kind']} {problem['id']}: {problem['status']} — {problem['diagnosis']}")
    closure = view["closure"]
    lines.append("Pendências da última seção 9: " + (source_text(closure["origin"]) if closure["origin"] else "ausente"))
    in_pending = False
    pending_lines = []
    for line in closure["lines"]:
        if field := T.META_RE.match(line):
            in_pending = field.group("key") == "Pendências"
        if in_pending and line.strip():
            pending_lines.append(line)
    lines += [f"  {line}" for line in pending_lines]
    if closure["origin"] and not pending_lines:
        lines.append("  campo Pendências não registrado")
    lines.append("Leitura concluída; esta visão não concede aceite nem executa checks.")
    # Não emitir controles de terminal vindos do registro. JSON já os escapa pela serialização.
    return "\n".join("".join(ch if ch.isprintable() else f"\\x{ord(ch):02x}" for ch in line) for line in lines)


def source_text(source: dict) -> str:
    return (f"{source['revision']} ({'inicial' if source['layer'] == 'initial' else 'revisão'}), "
            f"linha {source['line']}" + (", herdada" if source["inherited"] else ""))


def main_view(root: Path, path: Path, *, as_json: bool = False) -> int:
    try:
        task = T.parse(path)
        if not task.id:
            raise ValueError("registro sem cabeçalho de task")
        view = build_view(task, root)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"erro de leitura da task: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(view, ensure_ascii=False, indent=2) if as_json else human_text(view))
    return 0
