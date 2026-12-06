#!/usr/bin/env python3
"""Leitura do registro de task do SDD do Ox (formato de sdd/templates/task.md).

Módulo único de parsing, usado pelo validador (sdd/tools/validate.py) e por
ferramentas de revisão. Python 3.11+ stdlib. Somente leitura, exceto `new`, que cria um
registro que ainda não existe, `evidence --write`, que regrava apenas as células SHA-256 da
evidência vigente, `elevate`, que acrescenta as seções da rota Completa, e `close --declare`, que
grava o estado `concluída` (lógica em sdd/tools/closure.py).

Uso, da raiz do Ox:
  python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"
  python3 sdd/tools/sddtask.py elevate --task <ID> --reason "<motivo>"  # Local aberta → Completa
  python3 sdd/tools/sddtask.py close --task <ID> --declare [--governance]  # grava `concluída` se aceito
  python3 sdd/tools/sddtask.py close --task <ID> [--governance]  # relê o registro gravado
  python3 sdd/tools/sddtask.py evidence --task <ID>           # mostra o estado dos hashes
  python3 sdd/tools/sddtask.py evidence --task <ID> --write   # grava os hashes atuais
  python3 sdd/tools/sddtask.py evidence --task <ID> --check   # exit 1 se algum não estiver atual
  python3 sdd/tools/sddtask.py view --task <ID> [--json]      # visão de retomada, somente leitura

Regras de leitura (sdd/workflow.md):
- Linhas dentro de blocos cercados (``` ou ~~~) e de comentários HTML iniciados no
  começo da linha (`<!-- … -->`) nunca são estrutura.
- Seções `## 1.`…`## 9.`; revisões `## Revisão rN — data` acrescentadas ao final,
  com subseções `### <n>. <nome>` das etapas afetadas.
- Critérios, mapa AC → REQ e tabelas das etapas 4 e 5 (`Task.table`): a seção original e o
  `### 1.`/`### 3.`/`### 4.`/`### 5.` de cada revisão; por ID vale a revisão mais recente.
- Evidência vigente: tabelas da seção 8 e de cada `### 8.` de revisão, fora de
  subseções cujo título contém "obsolet". Por AC vale a observação da revisão mais
  recente. IDs de input (`I-n`) são únicos no registro inteiro; só os citados por uma
  observação vigente são verificados.

Formas da célula `Caminho ou saída` e diagnóstico de `evidence` (sdd/workflow.md, etapa 8):
- `caminho` entre crases ou link: conferido por bytes (`fresh` → "bytes conferidos").
- derivado `<extrator>:<argumento>` de I-n: saída derivada de um input I-n por caminho; a
  ferramenta repete a extração (lista fechada `EXTRACTORS`: `linhas`, `secao`, `json`; funções
  puras sobre bytes, sem processo) e compara com o sha256 registrado (`repeated` → "repetição
  conferida"). Mudança da dependência fora do trecho mantém a derivada conferida, com nota.
- qualquer outra forma: digest sem conferência automática (`unverifiable`); nunca conta como
  input conferido.
Input `stale`/`missing` de task fechada recebe `phase="pós-fechamento"` e o diagnóstico
"alterado após o fechamento (…)". `dependents` dá os ACs vigentes a reobservar.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib
import json
import os
import re
import stat
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SECTION_RE = re.compile(r"^## (?P<num>[1-9])\. (?P<name>.+?)\s*$")
REVISION_RE = re.compile(r"^## Revisão (?P<rev>r\d+)\b.*$")
REV_STAGE_RE = re.compile(r"^### (?P<num>[1-9])\. (?P<name>.+?)\s*$")
DIVISION_RE = re.compile(r"^### (?P<num>[1-5]) - (?P<name>.+?)\s*$")
HEADING_RE = re.compile(r"^(?P<hashes>#{1,6}) ")
FENCE_RE = re.compile(r"^\s{0,3}(?P<fence>`{3,}|~{3,})")
META_RE = re.compile(r"^- (?P<key>[^:]+): (?P<value>.*)$")
AC_LINE_RE = re.compile(r"^- (?P<id>AC-\d+): (?P<body>.+)$")
AC_REQ_RE = re.compile(r"^- (?P<ac>AC-\d+) → (?P<req>REQ-\d+)\b")
REQ_RE = re.compile(r"^- (?P<id>REQ-\d+): (?P<text>.+)$")
PENDING_RE = re.compile(r"\bPENDENTE: (?P<q>Q-\d+)\b")
AC_ID_RE = re.compile(r"^AC-\d+$")
INPUT_ID_RE = re.compile(r"\bI-\d+\b")
CRITERION_HEADERS = ("Critério (SHA-256)", "Critério (sha256 da linha)")

DIVISIONS = {1: "Objetivos", 2: "Requisitos", 3: "Restrições", 4: "Critérios de Aceitação", 5: "Entrega"}
STATES = {"APPROVED", "REJECTED", "UNVERIFIED", "INCONCLUSIVE", "NOT APPLICABLE"}
DECIDED = {"APPROVED", "REJECTED"}
# Estados de task fechada (workflow, etapa 9): definição única, usada por validate.py e closure.py.
CLOSED_STATES = ("concluída", "incompleta", "bloqueada")
POST_CLOSE = "pós-fechamento"
# Saída derivada: um extrator da lista fechada sobre um único input I-n por caminho (POL-10:
# o registro escolhe função e argumento, nunca comando).
DERIVED_RE = re.compile(r"^\s*derivado\s+`(?P<ex>[a-z]+):(?P<arg>[^`]*)`\s+de\s+`?(?P<dep>I-\d+)`?\s*$")
MAX_DERIVED_SOURCE = 8 * 1024 * 1024  # bytes da dependência, checados por stat antes de ler
CHECKED = {"fresh", "repeated"}  # status de input conferido (bytes ou repetição)

Lines = list[tuple[int, str]]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_line(line: str) -> str:
    """SHA-256 do critério: a linha do AC em UTF-8, sem o newline final."""
    return sha256_bytes(line.rstrip("\n").encode("utf-8"))


def strip_code(cell: str) -> str:
    return cell.strip().strip("`").strip()


def unfenced(lines: list[str]) -> list[tuple[int, str]]:
    """(número da linha, texto) das linhas fora de blocos cercados e de comentários HTML
    que ocupam linhas inteiras; as linhas delimitadoras também são omitidas."""
    out, fence, comment = [], None, False
    for n, line in enumerate(lines, 1):
        if comment:
            comment = "-->" not in line
            continue
        if fence is None and line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        m = FENCE_RE.match(line)
        if fence is None and m:
            fence = m.group("fence")
            continue
        if fence is not None:
            if m and m.group("fence")[0] == fence[0] and len(m.group("fence")) >= len(fence) \
                    and not line.strip()[len(m.group("fence")):].strip():
                fence = None
            continue
        out.append((n, line))
    return out


@dataclass
class Criterion:
    id: str
    line: str
    lineno: int
    sha256: str
    method: str | None
    expected: str | None
    pending: str | None


@dataclass
class Table:
    header: list[str]
    rows: list[dict[str, str]]
    lineno: int
    row_linenos: list[int]
    duplicates: list[str] = field(default_factory=list)  # IDs repetidos numa mesma camada (Task.table)


@dataclass
class Revision:
    rev: str
    lineno: int
    stages: dict[int, Lines]


@dataclass
class Task:
    path: Path
    id: str | None
    title: str | None
    meta: dict[str, str]
    sections: dict[int, Lines]
    revisions: list[Revision]
    divisions: dict[int, Lines]
    criteria: list[Criterion] = field(default_factory=list)
    reqs: dict[str, str] = field(default_factory=dict)
    ac_req: dict[str, list[str]] = field(default_factory=dict)
    issues: list[dict[str, str]] = field(default_factory=list)

    def section_text(self, num: int) -> str:
        parts = [line for _, line in self.sections.get(num, [])]
        for r in self.revisions:
            parts += [line for _, line in r.stages.get(num, [])]
        return "\n".join(parts)

    def tables(self, num: int) -> list[Table]:
        return parse_tables(self.sections.get(num, []))

    def stage_layers(self, num: int) -> list[Lines]:
        """Linhas da etapa `num`: a seção original e o `### num.` de cada revisão, em ordem."""
        return [self.sections.get(num, [])] + [r.stages[num] for r in self.revisions if num in r.stages]

    def stage_tables(self, num: int) -> list[Table]:
        """Todas as tabelas da etapa `num`, em todas as camadas."""
        return [t for lines in self.stage_layers(num) for t in parse_tables(lines)]

    def table(self, num: int, first_header: str) -> Table | None:
        """Tabela da etapa `num` cujo primeiro cabeçalho é `first_header`, com as revisões aplicadas.

        Camadas: a seção original e o `### num.` de cada revisão, em ordem; numa camada, todas
        as tabelas com esse cabeçalho contam. A linha de uma revisão substitui, na mesma posição,
        a de camada anterior com o mesmo ID (primeira coluna); ID novo é acrescentado. ID repetido
        na mesma camada mantém as duas linhas e entra em `duplicates`, para o validador reprovar.
        Colunas novas de uma revisão entram no cabeçalho.
        """
        merged: Table | None = None
        index: dict[str, int] = {}
        for lines in self.stage_layers(num):
            in_layer: set[str] = set()
            for t in parse_tables(lines):
                if not t.header or t.header[0] != first_header:
                    continue
                if merged is None:
                    merged = Table(list(t.header), [], t.lineno, [])
                else:
                    merged.header += [h for h in t.header if h not in merged.header]
                for row, n in zip(t.rows, t.row_linenos, strict=True):
                    key = strip_code(row.get(first_header, ""))
                    if key in in_layer:
                        merged.duplicates.append(key)
                    if key in index and key not in in_layer:
                        merged.rows[index[key]], merged.row_linenos[index[key]] = row, n
                    else:
                        index.setdefault(key, len(merged.rows))
                        merged.rows.append(row)
                        merged.row_linenos.append(n)
                    in_layer.add(key)
        return merged

    def evidence_layers(self) -> list[tuple[str, Lines]]:
        """Linhas vigentes da seção 8 e de cada `### 8.` de revisão, em ordem."""
        layers = [("r0", current_lines(self.sections.get(8, [])))]
        for r in self.revisions:
            if 8 in r.stages:
                layers.append((r.rev, current_lines(r.stages[8])))
        return layers


def current_lines(lines: Lines) -> Lines:
    """Remove subseções cujo título contém "obsolet" (até o próximo título de nível igual ou maior)."""
    out: Lines = []
    skip_level: int | None = None
    for n, line in lines:
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group("hashes"))
            if skip_level is not None and level <= skip_level:
                skip_level = None
            if skip_level is None and "obsolet" in line.lower():
                skip_level = level
                continue
        if skip_level is None:
            out.append((n, line))
    return out


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells, cur, tick, prev = [], "", False, ""
    for ch in body:
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick and prev != "\\":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        prev = ch
    cells.append(cur.strip())
    return cells


def parse_tables(lines: Lines) -> list[Table]:
    tables: list[Table] = []
    i = 0
    while i < len(lines):
        n, line = lines[i]
        nxt = lines[i + 1][1] if i + 1 < len(lines) else ""
        consecutive = i + 1 < len(lines) and lines[i + 1][0] == n + 1
        if line.lstrip().startswith("|") and consecutive and re.match(r"^\s*\|[\s:|-]+\|\s*$", nxt):
            header = split_row(line)
            rows, nums, j = [], [], i + 2
            while j < len(lines) and lines[j][1].lstrip().startswith("|") and lines[j][0] == lines[j - 1][0] + 1:
                cells = split_row(lines[j][1])
                rows.append({h: (cells[k] if k < len(cells) else "") for k, h in enumerate(header)})
                nums.append(lines[j][0])
                j += 1
            tables.append(Table(header, rows, n, nums))
            i = j
        else:
            i += 1
    return tables


def parse_criterion(line: str, lineno: int) -> Criterion | None:
    m = AC_LINE_RE.match(line)
    if not m:
        return None
    parts = [p.strip() for p in m.group("body").split(" | ")]
    method = next((p.split(":", 1)[1].strip() for p in parts if p.startswith("método:")), None)
    expected = next((p.split(":", 1)[1].strip() for p in parts if p.startswith("esperado:")), None)
    pend = PENDING_RE.search(m.group("body"))
    return Criterion(m.group("id"), line, lineno, sha256_line(line), method or None,
                     expected or None, pend.group("q") if pend else None)


def parse(path: Path, text: str | None = None) -> Task:
    """Lê o registro do disco ou, com `text`, um texto candidato atribuído a `path` (sem gravar)."""
    raw_lines = (text if text is not None else path.read_text(encoding="utf-8")).splitlines()
    tid = title = None
    if raw_lines and raw_lines[0].startswith("# "):
        tid, _, title = raw_lines[0][2:].partition(" — ")
        tid, title = tid.strip() or None, title.strip() or None
    meta: dict[str, str] = {}
    sections: dict[int, Lines] = {}
    revisions: list[Revision] = []
    current: int | None = None
    rev: Revision | None = None
    rev_stage: int | None = None
    for n, line in unfenced(raw_lines):
        if m := REVISION_RE.match(line):
            rev = Revision(m.group("rev"), n, {})
            revisions.append(rev)
            current = rev_stage = None
            continue
        if rev is None and (m := SECTION_RE.match(line)):
            current = int(m.group("num"))
            sections.setdefault(current, [])
            continue
        if rev is not None:
            if m := REV_STAGE_RE.match(line):
                rev_stage = int(m.group("num"))
                rev.stages.setdefault(rev_stage, [])
            elif rev_stage is not None:
                rev.stages[rev_stage].append((n, line))
            continue
        if current is None:
            if not sections and (mm := META_RE.match(line)):
                meta[mm.group("key").strip()] = mm.group("value").strip()
            continue
        sections[current].append((n, line))

    divisions: dict[int, Lines] = {}
    cur_div: int | None = None
    for n, line in sections.get(1, []):
        if m := DIVISION_RE.match(line):
            cur_div = int(m.group("num"))
            divisions.setdefault(cur_div, [])
        elif cur_div is not None:
            divisions[cur_div].append((n, line))

    task = Task(path, tid, title, meta, sections, revisions, divisions)
    # Camadas: o texto original e, em ordem, o `### 1.`/`### 3.` de cada revisão.
    # Por ID vale a camada mais recente; ID repetido na mesma camada é problema.
    crit_layers = [divisions.get(4, [])] + [r.stages.get(1, []) for r in revisions]
    by_id: dict[str, Criterion] = {}
    for layer in crit_layers:
        seen: set[str] = set()
        for n, line in layer:
            if c := parse_criterion(line, n):
                if c.id in seen:
                    task.issues.append({"kind": "duplicate-criterion", "id": c.id, "line": str(n)})
                    continue
                seen.add(c.id)
                by_id[c.id] = c
    task.criteria = list(by_id.values())
    for layer in [sections.get(3, [])] + [r.stages.get(3, []) for r in revisions]:
        layer_map: dict[str, list[str]] = {}
        for _, line in layer:
            if m := REQ_RE.match(line):
                task.reqs[m.group("id")] = m.group("text")
            elif m := AC_REQ_RE.match(line):
                layer_map.setdefault(m.group("ac"), []).append(m.group("req"))
        task.ac_req |= layer_map
    return task


def recorded_inputs(task: Task) -> tuple[dict[str, dict[str, str]], list[dict[str, str]]]:
    """Inputs de todas as camadas vigentes e os IDs repetidos (o primeiro vale)."""
    out: dict[str, dict[str, str]] = {}
    issues: list[dict[str, str]] = []
    for layer, lines in task.evidence_layers():
        for t in parse_tables(lines):
            if not t.header or t.header[0] != "Input":
                continue
            for row, n in zip(t.rows, t.row_linenos, strict=True):
                iid = strip_code(row.get("Input", ""))
                if iid in out:
                    issues.append({"kind": "duplicate-input", "id": iid, "line": str(n)})
                    continue
                out[iid] = {"source": row.get("Caminho ou saída", ""), "role": row.get("Papel", "").strip(),
                            "sha256": strip_code(row.get("SHA-256", "")), "layer": layer, "line": str(n),
                            "column": str(t.header.index("SHA-256")) if "SHA-256" in t.header else ""}
    return out, issues


def effective_observations(task: Task) -> tuple[dict[str, dict[str, str]], list[dict[str, str]]]:
    """Observação vigente por AC (a da camada mais recente) e ACs repetidos na mesma camada."""
    out: dict[str, dict[str, str]] = {}
    issues: list[dict[str, str]] = []
    for layer, lines in task.evidence_layers():
        in_layer: set[str] = set()
        for t in parse_tables(lines):
            if not t.header or t.header[0] != "AC":
                continue
            for row, n in zip(t.rows, t.row_linenos, strict=True):
                ac = strip_code(row.get("AC", ""))
                if not AC_ID_RE.match(ac):
                    continue  # linhas de faixa (AC-08 a AC-11, unidos por travessão) não decidem critério
                if ac in in_layer:
                    issues.append({"kind": "duplicate-observation", "id": ac, "line": str(n)})
                    continue
                in_layer.add(ac)
                out[ac] = dict(row) | {"_layer": layer, "_line": str(n)}
    return out, issues


def single_path(cell: str, task_dir: Path, root: Path) -> Path | None:
    """Arquivo citado pela célula: `caminho` (relativo à raiz) ou [texto](link)
    (relativo ao registro da task). Outras formas não são verificáveis por bytes."""
    m = re.fullmatch(r"\s*`([^`\s]+)`\s*", cell)
    if m:
        return root / m.group(1)
    m = re.match(r"\s*\[[^\]]+\]\(([^)#\s]+)", cell)
    return task_dir / m.group(1) if m else None


def contained(target: Path, root: Path) -> bool:
    """O input precisa estar dentro do repositório (caminho absoluto ou `..` não vale)."""
    try:
        return target.resolve().is_relative_to(root.resolve())
    except (OSError, RuntimeError):
        return False


class ExtractionError(Exception):
    """Trecho ausente, ambíguo ou ilegível nos bytes atuais da dependência (status `stale`)."""


@dataclass(frozen=True)
class DerivedSpec:
    extractor: str
    arg: str
    dep: str
    error: str = ""  # declaração inválida (status `malformed`); vazio quando válida


LINES_ARG_RE = re.compile(r"^(?P<a>[1-9]\d{0,6})-(?P<b>[1-9]\d{0,6})$")
ATX_RE = re.compile(r"^ {0,3}(?P<hashes>#{1,6})(?:[ \t]+(?P<text>.*?))?[ \t]*$")
JSON_INDEX_RE = re.compile(r"^(?:0|[1-9]\d*)$")


def _check_lines(arg: str) -> str:
    m = LINES_ARG_RE.match(arg)
    return "" if m and int(m.group("a")) <= int(m.group("b")) else "faixa de 'linhas:' inválida (a-b, com 1 ≤ a ≤ b)"


def _check_section(arg: str) -> str:
    return "" if arg and arg == arg.strip() else "título de 'secao:' vazio ou com espaço nas pontas"


def _check_json(arg: str) -> str:
    if arg and not arg.startswith("/"):
        return "ponteiro de 'json:' vazio ou iniciado por '/' (RFC 6901)"
    return "escape '~' inválido no ponteiro (RFC 6901)" if re.search(r"~(?![01])", arg) else ""


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ExtractionError(f"dependência não é UTF-8 ({exc.reason})") from None


def _physical_lines(text: str) -> list[str]:
    """Linhas físicas com os finais de linha, divididas só em "\\n", como editor e Git.

    "\\r\\n" fica inteiro no fim da linha (o "\\r" vai junto, como em `rstrip("\\r\\n")` no resto do
    arquivo) e "\\r" isolado, \\f, \\v, \\x1c-\\x1e, \\x85, U+2028 e U+2029 são conteúdo da linha, não
    quebra (`str.splitlines` quebraria). Fonte única de `linhas:` e `secao:`."""
    lines = [line + "\n" for line in text.split("\n")]
    lines[-1] = lines[-1][:-1]
    if not lines[-1]:
        lines.pop()
    return lines


def _extract_lines(data: bytes, arg: str) -> bytes:
    """Linhas a..b (1-based, inclusivas, com os finais de linha), em linhas físicas
    (`_physical_lines`)."""
    a, b = (int(x) for x in arg.split("-"))
    lines = _physical_lines(_decode(data))
    if b > len(lines):
        raise ExtractionError(f"trecho ausente: linhas {a}-{b} além do fim ({len(lines)} linhas)")
    return "".join(lines[a - 1:b]).encode("utf-8")


def _atx(line: str) -> tuple[int, str] | None:
    m = ATX_RE.match(line)
    if not m:
        return None
    return len(m.group("hashes")), re.sub(r"(?:^|[ \t]+)#+$", "", m.group("text") or "").strip()


def _extract_section(data: bytes, arg: str) -> bytes:
    """Do cabeçalho ATX de título exato `arg` até o próximo de nível menor ou igual; cabeçalhos
    em bloco cercado ou comentário HTML não contam (mesma regra de `unfenced`). Título só no início
    de linha física (`_physical_lines`, a mesma divisão de `linhas:`)."""
    lines = _physical_lines(_decode(data))
    heads = [(n, h[0], h[1]) for n, line in unfenced([raw.rstrip("\r\n") for raw in lines]) if (h := _atx(line))]
    found = [(n, level) for n, level, text in heads if text == arg]
    if not found:
        raise ExtractionError(f"trecho ausente: seção '{arg}'")
    if len(found) > 1:
        raise ExtractionError(f"trecho ambíguo: seção '{arg}' {len(found)} vezes")
    start, level = found[0]
    end = next((n for n, lv, _ in heads if n > start and lv <= level), len(lines) + 1)
    return "".join(lines[start - 1:end - 1]).encode("utf-8")


def _extract_json(data: bytes, arg: str) -> bytes:
    """Valor do ponteiro RFC 6901 em JSON canônico (chaves ordenadas, sem espaços, UTF-8)."""
    try:
        value = json.loads(_decode(data))
        if arg:
            for token in arg[1:].split("/"):
                key = token.replace("~1", "/").replace("~0", "~")
                if isinstance(value, dict) and key in value:
                    value = value[key]
                elif isinstance(value, list) and JSON_INDEX_RE.match(key) and int(key) < len(value):
                    value = value[int(key)]
                else:
                    raise ExtractionError(f"trecho ausente: ponteiro '{arg}'")
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    except (ValueError, RecursionError) as exc:
        raise ExtractionError(f"dependência não é JSON legível ({type(exc).__name__})") from None


# Lista fechada: nome → (validação do argumento, extração pura sobre bytes). Nenhuma entrada
# executa processo, interpreta código ou compila regex vinda do registro.
EXTRACTORS = {"linhas": (_check_lines, _extract_lines), "secao": (_check_section, _extract_section),
              "json": (_check_json, _extract_json)}


def derived_spec(cell: str) -> DerivedSpec | None:
    """Declaração ``derivado `<extrator>:<argumento>` de I-n`` da célula; None se a célula não
    começa por ``derivado ` ``. Declaração inválida volta com `error` preenchido."""
    if not re.match(r"^\s*derivado\s+`", cell):
        return None
    m = DERIVED_RE.match(cell)
    if not m:
        return DerivedSpec("", "", "", "sintaxe: derivado `<extrator>:<argumento>` de I-n")
    ex, arg, dep = m.group("ex"), m.group("arg"), m.group("dep")
    if ex not in EXTRACTORS:
        return DerivedSpec(ex, arg, dep, f"extrator '{ex}' fora da lista ({', '.join(sorted(EXTRACTORS))})")
    return DerivedSpec(ex, arg, dep, EXTRACTORS[ex][0](arg))


def byte_source(task: Task, root: Path, inp: dict[str, str], inputs: dict[str, dict[str, str]] | None = None) -> Path | None:
    """Arquivo cujos bytes sustentam o input: o caminho da célula ou, para derivada, o da dependência."""
    spec = derived_spec(inp["source"])
    if spec is None:
        return single_path(inp["source"], task.path.parent, root)
    if spec.error or inputs is None or spec.dep not in inputs or derived_spec(inputs[spec.dep]["source"]) is not None:
        return None
    return single_path(inputs[spec.dep]["source"], task.path.parent, root)


def derived_output(task: Task, root: Path, inp: dict[str, str], inputs: dict[str, dict[str, str]]) -> dict[str, str]:
    """Repete a extração de uma derivada sobre os bytes atuais da dependência.

    Devolve `status` (vazio quando a extração foi feita), `current` (sha256 da saída),
    `diagnosis`, `dep` e `dep_current` (sha256 dos bytes da dependência). Nada é executado.
    """
    spec = derived_spec(inp["source"])
    out = {"status": "", "current": "", "diagnosis": "", "dep": spec.dep if spec else "", "dep_current": ""}

    def fail(status: str, diagnosis: str) -> dict[str, str]:
        return out | {"status": status, "diagnosis": diagnosis}

    if spec is None or spec.error:
        return fail("malformed", f"declaração derivada inválida: {spec.error if spec else 'ausente'}")
    dep = inputs.get(spec.dep)
    if dep is None:
        return fail("malformed", f"dependência {spec.dep} inexistente")
    if derived_spec(dep["source"]) is not None:
        return fail("malformed", f"dependência {spec.dep} é derivada (derivado de derivado)")
    target = single_path(dep["source"], task.path.parent, root)
    if target is None:
        return fail("malformed", f"dependência {spec.dep} sem caminho único")
    if not contained(target, root):
        return fail("escaping", f"dependência {spec.dep} fora da raiz")
    try:
        if not target.is_file() or target.is_symlink():
            return fail("missing", f"dependência {spec.dep} ausente ou symlink")
        if target.resolve() == task.path.resolve():
            return fail("malformed", "o próprio registro não é dependência")
        if target.stat().st_size > MAX_DERIVED_SOURCE:
            return fail("malformed", f"dependência {spec.dep} acima de {MAX_DERIVED_SOURCE} bytes")
        data = target.read_bytes()
    except OSError as exc:  # permissão, E/S: diagnóstico com o erro, não exceção (D-16)
        return fail("unreadable", f"dependência {spec.dep} ilegível: {type(exc).__name__}: {exc}")
    out["dep_current"] = sha256_bytes(data)
    try:
        excerpt = EXTRACTORS[spec.extractor][1](data, spec.arg)
    except ExtractionError as exc:
        return fail("stale", str(exc))
    out["current"] = sha256_bytes(excerpt)
    return out


INPUT_DIAGNOSES = {"fresh": "bytes conferidos", "stale": "bytes divergentes", "missing": "arquivo ausente ou symlink",
                   "escaping": "fora da raiz", "malformed": "hash ausente ou malformado",
                   "unverifiable": "digest sem conferência automática", "unreadable": "leitura falhou",
                   "unreferenced": "sem observação vigente (histórico)"}
CRITERION_DIAGNOSES = {"fresh": "critério atual", "stale": "critério alterado", "malformed": "hash ausente ou malformado",
                       "unknown-criterion": "AC sem critério"}


def _path_status(task: Task, root: Path, inp: dict[str, str]) -> tuple[str, str, str]:
    """(status, sha256 atual, erro de leitura) de um input conferido por bytes ou de um digest sem
    caminho. Falha de leitura (OSError) é status `unreadable` com o erro, não exceção (D-16)."""
    rec = inp["sha256"]
    target = single_path(inp["source"], task.path.parent, root)
    if target is None:
        return ("unverifiable" if SHA_RE.match(rec) else "malformed"), "", ""
    if not contained(target, root):
        return "escaping", "", ""
    try:
        if not target.is_file() or target.is_symlink():
            return "missing", "", ""
        cur = sha256_bytes(target.read_bytes())
    except OSError as exc:
        return "unreadable", "", f"{type(exc).__name__}: {exc}"
    return ("malformed" if not SHA_RE.match(rec) else ("fresh" if rec == cur else "stale")), cur, ""


def freshness(task: Task, root: Path, closed: bool | None = None) -> list[dict[str, str]]:
    """Compara a evidência vigente com os bytes atuais.

    Uma linha por verificação: kind (criterion|input|reference), id, recorded, current, status,
    diagnosis e phase. Status: fresh, repeated (derivada conferida por repetição), stale, malformed,
    unverifiable (digest sem conferência automática), missing, escaping, unreadable (leitura do
    arquivo falhou; o erro vai no diagnóstico, sem exceção), unknown-criterion,
    no-inputs, dependency-changed (dependência citada só por derivada, com bytes alterados; vale a
    repetição) e unreferenced (input que nenhuma observação vigente cita; não é verificado nem
    conta como problema). Em task fechada, `stale` e `missing` têm phase `pós-fechamento`;
    `closed` substitui o estado lido do registro (o `close` julga um candidato `concluída`, mas o
    estado persistido é que diz se houve fechamento).
    """
    results: list[dict[str, str]] = []
    if closed is None:
        closed = task.meta.get("Estado", "").startswith(CLOSED_STATES)
    by_id = {c.id: c for c in task.criteria}
    inputs, input_issues = recorded_inputs(task)
    observations, obs_issues = effective_observations(task)

    def add(row: dict[str, str], diagnosis: str) -> None:
        phase = ""
        if closed and row["kind"] in ("input", "criterion") and row["status"] in ("stale", "missing"):
            phase, diagnosis = POST_CLOSE, f"alterado após o fechamento ({diagnosis})"
        results.append(row | {"diagnosis": diagnosis, "phase": phase})

    for ac, row in observations.items():
        state = row.get("Estado", "").split("(")[0].strip()
        rec = next((strip_code(row[h]) for h in CRITERION_HEADERS if h in row), "")
        if ac not in by_id:
            add({"kind": "criterion", "id": ac, "recorded": rec, "current": "", "status": "unknown-criterion",
                 "state": state, "layer": row["_layer"]}, CRITERION_DIAGNOSES["unknown-criterion"])
            continue
        cur = by_id[ac].sha256
        status = "malformed" if not SHA_RE.match(rec) else ("fresh" if rec == cur else "stale")
        add({"kind": "criterion", "id": ac, "recorded": rec, "current": cur, "status": status,
             "state": state, "layer": row["_layer"]}, CRITERION_DIAGNOSES[status])
        refs = INPUT_ID_RE.findall(row.get("Inputs", ""))
        if state in DECIDED and not refs:
            add({"kind": "reference", "id": ac, "recorded": row.get("Inputs", ""), "current": "",
                 "status": "no-inputs", "state": state, "layer": row["_layer"]}, "AC decidido sem inputs")
        for ref in refs:
            if ref not in inputs:
                add({"kind": "reference", "id": f"{ac}→{ref}", "recorded": "", "current": "",
                     "status": "missing", "state": state, "layer": row["_layer"]}, "input citado inexistente")
    referenced = {ref for row in observations.values() for ref in INPUT_ID_RE.findall(row.get("Inputs", ""))}
    via: dict[str, list[str]] = {}  # dependência → derivadas referenciadas que a usam
    for iid in sorted(referenced & inputs.keys()):
        spec = derived_spec(inputs[iid]["source"])
        if spec is not None and not spec.error:
            via.setdefault(spec.dep, []).append(iid)
    for iid, inp in inputs.items():
        rec = inp["sha256"]
        base = {"kind": "input", "id": iid, "recorded": rec, "layer": inp["layer"]}
        if iid not in referenced and iid not in via:
            # Só a observação vigente sustenta estado; input sem referência vigente é histórico.
            add(base | {"current": "", "status": "unreferenced"}, INPUT_DIAGNOSES["unreferenced"])
            continue
        if iid in referenced and derived_spec(inp["source"]) is not None:
            d = derived_output(task, root, inp, inputs)
            if d["status"]:
                status, diagnosis = d["status"], d["diagnosis"]
            elif not SHA_RE.match(rec):
                status, diagnosis = "malformed", "hash ausente ou malformado"
            elif rec == d["current"]:
                status, diagnosis = "repeated", "repetição conferida"
                dep_rec = inputs[d["dep"]]["sha256"]
                if SHA_RE.match(dep_rec) and dep_rec != d["dep_current"]:
                    diagnosis += "; dependência alterada fora do trecho"
            else:
                status, diagnosis = "stale", "repetição divergente"
            add(base | {"current": d["current"], "status": status, "dep": d["dep"]}, diagnosis)
            continue
        status, cur, error = _path_status(task, root, inp)
        diagnosis = f"{INPUT_DIAGNOSES[status]}: {error}" if error else INPUT_DIAGNOSES[status]
        if status == "malformed" and single_path(inp["source"], task.path.parent, root) is None:
            diagnosis = "digest sem SHA-256 completo"
        if iid not in referenced and status == "stale":
            # Citada só por derivada: a repetição da extração decide a derivada.
            status, diagnosis = "dependency-changed", f"dependência alterada; vale a repetição de {', '.join(via[iid])}"
        add(base | {"current": cur, "status": status}, diagnosis)
    for issue in task.issues + input_issues + obs_issues:
        add({"kind": issue["kind"], "id": issue["id"], "recorded": "", "current": "",
             "status": "duplicate", "layer": "", "line": issue["line"]}, "ID repetido")
    return results


def evidence_problems(task: Task, rows: list[dict[str, str]], require_all: bool = False) -> list[dict[str, str]]:
    """Problemas de `evidence --check` e do `close` (fonte única).

    Linhas com status em PROBLEM_STATUSES; com `require_all`, também `unobserved` (critério da
    seção 1 sem observação vigente atual) e `no-checked-input` (AC APPROVED ou REJECTED cujos
    inputs citados existem, nenhum está `fresh` ou `repeated` e nenhum já é problema: digest
    sozinho não decide AC).
    """
    problems = [r for r in rows if r["status"] in PROBLEM_STATUSES]
    if not require_all:
        return problems
    fresh = {r["id"] for r in rows if r["kind"] == "criterion" and r["status"] == "fresh"}
    problems += [{"kind": "criterion", "id": c.id, "recorded": "", "current": c.sha256, "status": "unobserved",
                  "diagnosis": "sem observação vigente atual", "phase": ""}
                 for c in task.criteria if c.id not in fresh]
    status = {r["id"]: r["status"] for r in rows if r["kind"] == "input"}
    observations, _ = effective_observations(task)
    for ac, row in observations.items():
        if row.get("Estado", "").split("(")[0].strip() not in DECIDED:
            continue
        refs = [ref for ref in INPUT_ID_RE.findall(row.get("Inputs", "")) if ref in status]
        if refs and not any(status[ref] in CHECKED or status[ref] in PROBLEM_STATUSES for ref in refs):
            problems.append({"kind": "reference", "id": ac, "recorded": ", ".join(refs), "current": "",
                             "status": "no-checked-input", "phase": "",
                             "diagnosis": "AC decidido sem input conferido por bytes ou por repetição"})
    return problems


def dependents(task: Task, rows: list[dict[str, str]]) -> dict[str, list[str]]:
    """AC vigente → verificações divergentes que o sustentam (critério, input citado, dependência de
    derivada citada ou referência a input inexistente), em ordem de ID; só ACs com divergência."""
    bad = {(r["kind"], r["id"]) for r in evidence_problems(task, rows, require_all=False)}
    inputs, _ = recorded_inputs(task)
    observations, _ = effective_observations(task)
    out: dict[str, list[str]] = {}
    for ac in sorted(observations, key=lambda a: int(a.split("-")[1])):
        hits: list[str] = []
        if ("criterion", ac) in bad:
            hits.append(ac)
        if ("reference", ac) in bad:
            hits.append(f"{ac} sem inputs")
        for ref in INPUT_ID_RE.findall(observations[ac].get("Inputs", "")):
            if ("reference", f"{ac}→{ref}") in bad:
                hits.append(f"{ac}→{ref}")
                continue
            if ("input", ref) in bad and ref not in hits:
                hits.append(ref)
            spec = derived_spec(inputs[ref]["source"]) if ref in inputs else None
            # A repetição decide a derivada: a dependência só entra como causa de derivada divergente.
            if (spec and not spec.error and ("input", ref) in bad and ("input", spec.dep) in bad
                    and spec.dep not in hits):
                hits.append(spec.dep)
        if hits:
            out[ac] = hits
    return out


def evidence_classes(rows: list[dict[str, str]]) -> list[tuple[str, int]]:
    """Contagem por classe de diagnóstico das linhas de input (e de critério, no pós-fechamento)."""
    inputs = [r for r in rows if r["kind"] == "input"]
    return [("bytes conferidos", sum(r["status"] == "fresh" for r in inputs)),
            ("repetição conferida", sum(r["status"] == "repeated" for r in inputs)),
            ("digest sem conferência", sum(r["status"] == "unverifiable" for r in inputs)),
            ("após o fechamento", sum(r.get("phase") == POST_CLOSE for r in rows)),
            ("divergentes", sum(r["status"] in ("stale", "missing") and r.get("phase") != POST_CLOSE
                                for r in rows if r["kind"] in ("input", "criterion")))]


PROBLEM_STATUSES = {"stale", "malformed", "missing", "unknown-criterion", "no-inputs", "duplicate", "escaping",
                    "unreadable"}
TASK_ID_RE = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{8}(?:-\d+)?$")


def find_tasks(root: Path) -> list[Path]:
    base = root / "sdd" / "tasks"
    if not base.is_dir():
        return []
    return sorted(p for p in base.glob("*.md")
                  if p.is_file() and not p.is_symlink() and not p.name.endswith(".review.md")
                  and p.name != "README.md")


PLACEHOLDER_RE = re.compile(r"^(?:|—|-|<[^<>]*>)$")
INPUT_ROW_RE = re.compile(r"^\|\s*`?I-(?P<n>\d+)`?\s*\|")
# Data do ID: o grupo de 8 dígitos seguido só do sufixo de repetição (`-2`, `-3`, ...).
ID_DATE_RE = re.compile(r"-(?P<date>\d{8})(?:-(?:[2-9]|[1-9]\d{1,2}))?$")
LOCAL_NA = "NOT APPLICABLE — rota Local"  # corpo das seções 3, 5 e 6 dos registros Local anteriores
# Rota Local (sdd/workflow.md, Rotas): etapas 3, 5 e 6 inferidas da rota, sem seção no registro.
# O contexto do validador permanece nas novas tasks de ambas as rotas. Registros anteriores
# com as seções em LOCAL_NA continuam válidos. LOCAL_NA_SECTIONS mantém compatibilidade.
LOCAL_OMITTED_SECTIONS = (3, 5, 6)
LOCAL_NA_SECTIONS = LOCAL_OMITTED_SECTIONS
VALIDATOR_CONTEXT_PREFIX = "Contexto do validador:"


def next_input_id(path: Path) -> str:
    """Próximo `I-n` livre: IDs de input são únicos no registro inteiro, inclusive nos obsoletos."""
    used = [int(m.group("n")) for _, line in unfenced(path.read_text(encoding="utf-8").splitlines())
            if (m := INPUT_ROW_RE.match(line.strip()))]
    return f"I-{max(used, default=0) + 1:02d}"


def _skills_block(body: list[str]) -> list[str]:
    """Linha "Skills lidas" da seção 4 do template e a tabela que a segue."""
    start = next((i for i, line in enumerate(body) if line.startswith("Skills lidas")), None)
    if start is None:
        raise ValueError("template sem 'Skills lidas' na seção 4")
    end = start + 1
    while end < len(body) and (not body[end].strip() or body[end].lstrip().startswith("|")):
        end += 1
    block = body[start:end]
    while block and not block[-1].strip():
        block.pop()
    return block


def new_record(template: str, tid: str, route: str, title: str, opened: str) -> str:
    """Registro inicial a partir do template (sdd/workflow.md, Identificação e revisões).

    Preenche ID, título, data de abertura, rota e estado `aberta` e remove comentários HTML de
    linha inteira. Na rota Local, as seções 3, 5 e 6 são omitidas e a seção 4 fica só com a
    tabela Skills lidas (sdd/workflow.md, Rotas).
    """
    out: list[str] = []
    comment = False
    for line in template.splitlines():
        if comment or line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        if line.strip() or (out and out[-1].strip()):
            out.append(line)  # a linha do comentário removido não deixa duas linhas em branco
    for i, line in enumerate(out):
        if SECTION_RE.match(line):
            break
        if i == 0 and line.startswith("# "):
            out[i] = f"# {tid} — {title}"
        elif m := META_RE.match(line):
            key, value = m.group("key").strip(), m.group("value")
            if key == "Data de abertura":
                out[i] = f"- {key}: {opened}"
            elif key == "Estado":
                out[i] = f"- {key}: aberta"
            elif key == "Rota":
                reason = value.partition(" — ")[2] or "<motivo em uma linha>"
                out[i] = f"- {key}: {route} — {reason}"
    if route == "Local":
        heads = [(i, int(m.group("num"))) for i, line in enumerate(out) if (m := SECTION_RE.match(line))]
        result = out[:heads[0][0]] if heads else out
        for k, (i, num) in enumerate(heads):
            end = heads[k + 1][0] if k + 1 < len(heads) else len(out)
            body = out[i + 1:end]
            if num in LOCAL_OMITTED_SECTIONS:
                continue
            if num == 4:
                body = ["", *_skills_block(body), ""]
            for line in [out[i], *body]:
                if line.strip() or (result and result[-1].strip()):
                    result.append(line)  # linha omitida não deixa duas linhas em branco
        out = result
    return "\n".join(out).rstrip("\n") + "\n"


def create(root: Path, tid: str, route: str, title: str) -> int:
    """`new`: cria sdd/tasks/<ID>.md; nunca sobrescreve (POL-05). Exit 0 criado, 2 recusado."""
    m = ID_DATE_RE.search(tid)
    if not TASK_ID_RE.fullmatch(tid) or not m:
        print(f"ID de task inválido: {tid}", file=sys.stderr)
        return 2
    raw = m.group("date")
    try:
        opened = date.fromisoformat(f"{raw[:4]}-{raw[4:6]}-{raw[6:]}").isoformat()
    except ValueError:
        print(f"data inválida no ID: {tid}", file=sys.stderr)
        return 2
    title = title.strip()
    if not title or title.splitlines() != [title]:
        print("título vazio ou com quebra de linha", file=sys.stderr)
        return 2
    tasks = root / "sdd" / "tasks"
    if tasks.is_symlink() or not tasks.is_dir() or not contained(tasks, root):
        print("sdd/tasks/ ausente, symlink ou fora da raiz", file=sys.stderr)
        return 2
    path = tasks / f"{tid}.md"
    manifest = None
    try:
        text = new_record((root / "sdd" / "templates" / "task.md").read_text(encoding="utf-8"),
                          tid, route, title, opened)
        text.encode("utf-8")  # valida título/template antes de criar artefatos
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
        inventory = _tool_module("governance_inventory")
        snapshot = inventory.capture(root, tid, "r1")
        manifest = inventory.save(root, snapshot, "base")
        text = text.replace("- Estado: aberta\n", "- Estado: aberta\n" + inventory.line("Base", manifest) + "\n", 1)
        with path.open("xb") as fh:
            fh.write(text.encode("utf-8"))
    except FileExistsError:
        print(f"registro ou base já existe: sdd/tasks/{tid} (não sobrescrito)", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        if manifest:
            print(f"base preservada sem registro confirmado: {manifest[0]}; conferir antes de retomar", file=sys.stderr)
        return 2
    print(f"criado: sdd/tasks/{tid}.md (rota {route})")
    return 0


def begin_revision(root: Path, path: Path, reason: str) -> int:
    """Captura base antes de acrescentar revisão, preservando todos os bytes anteriores."""
    inventory = _tool_module("governance_inventory")
    manifest = None
    try:
        before = path.read_bytes()
        raw = before.decode("utf-8")
        if not reason.strip() or len(reason.splitlines()) != 1:
            raise ValueError("motivo vazio ou com quebra de linha")
        task = parse(path, text=raw)
        latest = task.revisions[-1].stages.get(9, []) if task.revisions else task.sections.get(9, [])
        finals = [row.partition(": ")[2] for _, row in latest if row.startswith("- Estado final:")]
        closed = task.meta.get("Estado", "").startswith(CLOSED_STATES)
        legacy_closed = closed and bool(latest) and inventory.legacy(raw, path.stem)
        if not closed or (not legacy_closed and (not finals or not finals[-1].startswith(CLOSED_STATES))):
            raise ValueError("revisão ativa ainda não fechada; conservar a base atual e continuar nela")
        terminal_gate = _tool_module("terminal_gate")
        terminal_errors = terminal_gate.errors(root, path, raw, purpose="begin-revision")
        if terminal_errors:
            raise ValueError("; ".join(terminal_errors))
        reobserve = terminal_gate.revision_dependents(root, task)
        number = max([1, *(int(r.rev[1:]) for r in task.revisions)]) + 1
        revision = f"r{number}"
        snapshot = inventory.capture(root, path.stem, revision)
        manifest = inventory.save(root, snapshot, "base")
        suffix = (f"\n## Revisão {revision} — {datetime.now().astimezone().date().isoformat()}\n\nMotivo: {reason.strip()}\n\n"
                  + inventory.line("Base", manifest) + "\n")
        rows = raw.splitlines(keepends=True)
        header_revision = None
        header_state = None
        for number, row in unfenced(raw.splitlines()):
            if SECTION_RE.match(row) or REVISION_RE.match(row):
                break
            if row.startswith("- Revisão atual:"):
                header_revision = number - 1
            if row.startswith("- Estado:"):
                header_state = number - 1
                old = rows[header_state]
                rows[header_state] = "- Estado: aberta" + old[len(old.rstrip("\r\n")):]
        if header_revision is not None:
            old = rows[header_revision]
            rows[header_revision] = f"- Revisão atual: {revision}" + old[len(old.rstrip("\r\n")):]
        elif header_state is not None:
            rows.insert(header_state, f"- Revisão atual: {revision}\n")
        else:
            raise ValueError("cabeçalho sem Estado para registrar a revisão atual")
        if path.read_bytes() != before:
            raise ValueError("registro alterado durante abertura da revisão")
        atomic_replace(path, ("".join(rows) + suffix).encode("utf-8"), "revision")
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        if manifest:
            print(f"base preservada: {manifest[0]}; conferir revisão antes de retomar", file=sys.stderr)
        return 2
    print(f"revisão {revision} aberta: {path.relative_to(root)}")
    for ac, hits in reobserve.items():
        print(f"retomada  {ac} ← {', '.join(hits)}")
    print(f"ACs a reobservar: {', '.join(ac for ac in reobserve if AC_ID_RE.fullmatch(ac)) or 'nenhum'}")
    return 0


def _replace_cell(lines: list[str], lineno: int, column: int, value: str) -> bool:
    """Preenche a célula `column` da linha `lineno` (1-based) só se ela está vazia ou é um
    marcador de template (`<…>`, `—`).

    Qualquer outro conteúdo, inclusive um hash registrado em qualquer forma, nunca é
    sobrescrito: hash que diverge dos bytes atuais indica observação desatualizada, que precisa
    ser refeita (sdd/workflow.md, Evidência e retomada), não renovada. Linha com crase
    desbalanceada não é reescrita.
    """
    raw = lines[lineno - 1]
    body = raw.rstrip("\r\n")
    cells = split_row(body)
    if body.count("`") % 2 or column >= len(cells) or not PLACEHOLDER_RE.match(strip_code(cells[column])):
        return False
    cells[column] = value
    lines[lineno - 1] = "| " + " | ".join(cells) + " |" + raw[len(body):]
    return True


def write_hashes(task: Task, root: Path, warnings: list[str] | None = None) -> int:
    """Preenche os sha256 ainda ausentes da evidência vigente; devolve o número de células preenchidas.

    Critério: sha256 da linha do AC. Input: sha256 dos bytes do arquivo citado, só para inputs
    referenciados por observação vigente, com caminho verificável dentro do repositório. Derivada:
    sha256 da saída da extração repetida sobre a dependência, que também é preenchida se vazia;
    se o sha256 registrado da dependência difere dos bytes atuais, nada é preenchido e um aviso
    entra em `warnings`. Observações obsoletas, inputs não referenciados e hashes já registrados
    não são tocados. Parser e candidato usam o mesmo snapshot UTF-8, preservando finais de
    linha; a troca atômica recusa divergência detectável dessa base antes de substituir.
    """
    warn = warnings if warnings is not None else []
    snapshot = task.path.read_bytes()
    text = snapshot.decode("utf-8")
    task = parse(task.path, text=text)  # índices e candidato vêm dos mesmos bytes observados
    lines = text.splitlines(keepends=True)
    by_id = {c.id: c for c in task.criteria}
    observations, _ = effective_observations(task)
    inputs, _ = recorded_inputs(task)
    headers = {n: t.header for _, layer in task.evidence_layers()
               for t in parse_tables(layer) for n in t.row_linenos}
    changed = 0
    for ac, row in observations.items():
        header = headers.get(int(row["_line"]), [])
        column = next((header.index(h) for h in CRITERION_HEADERS if h in header), None)
        if ac in by_id and column is not None:
            changed += _replace_cell(lines, int(row["_line"]), column, f"`{by_id[ac].sha256}`")
    referenced = {ref for row in observations.values() for ref in INPUT_ID_RE.findall(row.get("Inputs", ""))}
    for iid, inp in inputs.items():
        if iid not in referenced or not inp["column"]:
            continue
        if derived_spec(inp["source"]) is not None:
            d = derived_output(task, root, inp, inputs)
            if d["status"]:
                if PLACEHOLDER_RE.match(inp["sha256"]):
                    warn.append(f"{iid} não preenchido: {d['diagnosis']}")
                continue
            dep = inputs[d["dep"]]
            if dep["sha256"] != d["dep_current"] and not PLACEHOLDER_RE.match(dep["sha256"]):
                if PLACEHOLDER_RE.match(inp["sha256"]):
                    warn.append(f"{iid} não preenchido: sha256 registrado de {d['dep']} difere dos bytes atuais; "
                                f"reobservar com novos I-n")
                continue
            if dep["column"]:
                changed += _replace_cell(lines, int(dep["line"]), int(dep["column"]), f"`{d['dep_current']}`")
            changed += _replace_cell(lines, int(inp["line"]), int(inp["column"]), f"`{d['current']}`")
            continue
        target = single_path(inp["source"], task.path.parent, root)
        if target is None or not contained(target, root) or not target.is_file() or target.is_symlink():
            continue
        if target.resolve() == task.path.resolve():
            continue  # o próprio registro não é input (sdd/workflow.md, etapa 8)
        digest = sha256_bytes(target.read_bytes())
        changed += _replace_cell(lines, int(inp["line"]), int(inp["column"]), f"`{digest}`")
    if changed:
        atomic_replace(task.path, "".join(lines).encode("utf-8"), "hashes", expected=snapshot)
    return changed


def _tool_module(name: str):
    """Importa um módulo irmão de sdd/tools (visual_gate, closure) também sob `python3 -I`,
    que não põe o diretório do script em sys.path."""
    tools = str(Path(__file__).resolve().parent)
    if tools not in sys.path:
        sys.path.insert(0, tools)
    return importlib.import_module(name)


def task_path(root: Path, tid: str) -> Path | None:
    """sdd/tasks/<ID>.md regular, não symlink, dentro da raiz; diagnóstico no stderr e None se não."""
    if not TASK_ID_RE.fullmatch(tid):
        print(f"ID de task inválido: {tid}", file=sys.stderr)
        return None
    tasks = root / "sdd" / "tasks"
    path = tasks / f"{tid}.md"
    if tasks.is_symlink() or not path.is_file() or path.is_symlink() or not contained(path, root):
        print(f"task inexistente: sdd/tasks/{tid}.md", file=sys.stderr)
        return None
    return path


class WriteConflictError(RuntimeError):
    """O destino deixou de corresponder aos bytes usados para preparar a escrita."""


def atomic_replace(path: Path, data: bytes, tag: str, *, expected: bytes | None = None) -> None:
    """Troca atômica de um arquivo: temporário oculto no mesmo diretório (nome sem `.md`, fora de
    find_tasks), com o modo de permissão do arquivo substituído, fsync e os.replace. Com falha,
    remove o temporário e propaga; o original fica intacto. Com `expected`, compara os bytes
    imediatamente antes da troca e recusa conflito detectável. A comparação não é CAS contra
    um escritor não cooperante na janela final até `os.replace`. Não faz transação global nem
    garante durabilidade do diretório após queda do host."""
    tmp = path.with_name(f".{path.name}.{tag}-{os.getpid()}")
    try:
        mode = stat.S_IMODE(os.stat(path).st_mode)
    except FileNotFoundError:
        mode = None  # arquivo novo: modo padrão do temporário (umask)
    created = False
    try:
        with tmp.open("xb") as fh:
            created = True
            if mode is not None:
                os.fchmod(fh.fileno(), mode)  # antes da troca: o nome nunca aponta para o modo errado
            if fh.write(data) != len(data):
                raise OSError("escrita incompleta do temporário")
            fh.flush()
            os.fsync(fh.fileno())
        if expected is not None:
            try:
                current = path.read_bytes()
            except OSError as exc:
                raise WriteConflictError(f"{path}: destino ausente ou ilegível antes da troca: {exc}") from exc
            if current != expected:
                raise WriteConflictError(f"{path}: bytes alterados antes da troca; edição concorrente preservada")
        os.replace(tmp, path)
    except BaseException:
        if created:
            with contextlib.suppress(OSError):
                tmp.unlink()
        raise


def _template_sections(text: str) -> dict[int, list[str]]:
    """Corpo (linhas após o cabeçalho, sem as brancas finais) de cada `## n.` de um registro gerado."""
    lines = text.splitlines()
    heads = [(i, int(m.group("num"))) for i, line in enumerate(lines) if (m := SECTION_RE.match(line))]
    out = {}
    for k, (i, num) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = lines[i + 1:end]
        while body and not body[-1].strip():
            body.pop()
        out[num] = [lines[i], *body]
    return out


def elevate(root: Path, path: Path, reason: str) -> int:
    """`elevate`: Local aberta → Completa (sdd/workflow.md, Rotas). Insere as seções 3, 5 e 6, na
    seção 4 a tabela de decisões e a linha ADR e na seção 8 a linha do contexto do validador, do
    template, quando faltam; troca a linha `Rota` e nenhuma outra linha muda.
    Exit 0 elevado, 1 conflito de escrita, 2 recusado (nada escrito)."""
    reason = reason.strip()
    if not reason or reason.splitlines() != [reason]:
        print("motivo vazio ou com quebra de linha", file=sys.stderr)
        return 2
    try:
        before = path.read_bytes()
        text = before.decode("utf-8")
        template = (root / "sdd" / "templates" / "task.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}", file=sys.stderr)
        return 2
    task = parse(path, text=text)
    if not task.meta.get("Rota", "").startswith("Local") or not task.meta.get("Estado", "").startswith("aberta"):
        print(f"elevação só de registro Local aberto (rota '{task.meta.get('Rota', '')}', estado "
              f"'{task.meta.get('Estado', '')}'); registro fechado segue Evidência e retomada (sdd/workflow.md)",
              file=sys.stderr)
        return 2
    try:
        full = _template_sections(new_record(template, task.id or path.stem, "Completa", task.title or "",
                                             task.meta.get("Data de abertura", "")))
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    lines = text.splitlines(keepends=True)
    eol = "\n"
    structural = {n for n, _ in unfenced([line.rstrip("\r\n") for line in lines])}
    first_rev = next((i for i, line in enumerate(lines)
                      if i + 1 in structural and REVISION_RE.match(line.rstrip("\r\n"))), len(lines))
    heads = {int(m.group("num")): i for i, line in enumerate(lines[:first_rev])
             if i + 1 in structural and (m := SECTION_RE.match(line.rstrip("\r\n")))}
    inserts: dict[int, list[str]] = {}  # índice da linha antes da qual inserir → linhas
    replaces: dict[int, str] = {}
    removed: set[int] = set()
    for i, line in enumerate(lines[:min(heads.values(), default=first_rev)]):
        if line.startswith("- Rota:"):
            replaces[i] = f"- Rota: Completa — {reason}{eol}"
    if 4 in heads:  # antes das seções 5 e 6: a linha ADR fica dentro da seção 4
        later = sorted(i for n, i in heads.items() if n > 4)
        end = later[0] if later else first_rev
        section4 = lines[heads[4] + 1:end]
        plan = full[4][1:]
        if not any(line.startswith("| Decisão |") for line in section4):
            start = next(i for i, line in enumerate(plan) if line.startswith("| Decisão |"))
            stop = start
            while stop < len(plan) and plan[stop].startswith("|"):
                stop += 1
            skills_at = next((heads[4] + 1 + i for i, line in enumerate(section4)
                              if line.startswith("Skills lidas")), heads[4] + 1)
            inserts.setdefault(skills_at, []).extend([*(f"{line}{eol}" for line in plan[start:stop]), eol])
        if not any(line.startswith("ADR:") for line in section4):
            adr = next(line for line in plan if line.startswith("ADR:"))
            last = max((heads[4] + 1 + i for i, line in enumerate(section4) if line.strip()), default=heads[4])
            inserts.setdefault(last + 1, []).extend([eol, f"{adr}{eol}"])
    if 8 in heads:  # compatibilidade com Locais antigas sem contexto do validador
        later = sorted(i for n, i in heads.items() if n > 8)
        end = later[0] if later else first_rev
        section8 = lines[heads[8] + 1:end]
        context = next((line for line in full[8] if line.startswith(VALIDATOR_CONTEXT_PREFIX)), None)
        if context and not any(line.startswith(VALIDATOR_CONTEXT_PREFIX) for line in section8):
            last = max((heads[8] + 1 + i for i, line in enumerate(section8) if line.strip()), default=heads[8])
            inserts.setdefault(last + 1, []).extend([eol, f"{context}{eol}"])
    for num in (3, 5, 6):
        block = [f"{line}{eol}" for line in full[num]]
        if num in heads:
            later = sorted(i for n, i in heads.items() if n > num)
            end = later[0] if later else first_rev
            body = [line.strip() for line in lines[heads[num] + 1:end] if line.strip()]
            if body == [LOCAL_NA]:
                removed.update(range(heads[num], end))
                inserts.setdefault(heads[num], []).extend([*block, eol])
            continue
        later = sorted(i for n, i in heads.items() if n > num)
        at = later[0] if later else first_rev
        inserts.setdefault(at, []).extend([*block, eol])
    out: list[str] = []
    for i, line in enumerate(lines):
        out += inserts.get(i, [])
        if i in removed:
            continue
        out.append(replaces.get(i, line))
    out += inserts.get(len(lines), [])
    data = "".join(out).encode("utf-8")
    if path.read_bytes() != before:
        print("conflito: registro alterado durante a elevação; nada escrito", file=sys.stderr)
        return 1
    try:
        atomic_replace(path, data, "elevating")
    except OSError as exc:
        print(f"erro de escrita: {exc}", file=sys.stderr)
        return 2
    print(f"elevado: sdd/tasks/{path.name} (rota Completa). Preencher as seções 3\u20136 e rodar "
          f"`validate.py --root . --task {path.stem} --matrix` (etapa 6).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    nw = sub.add_parser("new", help="cria sdd/tasks/<ID>.md a partir do template")
    nw.add_argument("--root", default=".", type=Path)
    nw.add_argument("--task", required=True, help="ID da task")
    nw.add_argument("--route", required=True, choices=("Local", "Completa"))
    nw.add_argument("--title", required=True, help="título curto, uma linha")
    ev = sub.add_parser("evidence", help="estado e gravação dos hashes da seção 8")
    ev.add_argument("--root", default=".", type=Path)
    ev.add_argument("--task", required=True, help="ID da task")
    mode = ev.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="preenche os hashes ainda ausentes")
    mode.add_argument("--check", action="store_true", help="mostra só problemas; exit 1 se houver")
    ev.add_argument("--require-all", action="store_true",
                    help="exige observação vigente com critério atual para cada AC da seção 1")
    cl = sub.add_parser("close", help="fechamento da task: estrutura, observação atual e veredito por AC")
    cl.add_argument("--root", default=".", type=Path)
    cl.add_argument("--task", required=True, help="ID da task")
    close_mode = cl.add_mutually_exclusive_group()
    close_mode.add_argument("--check", action="store_true",
                            help="padrão: só lê o registro gravado; exit 0 só com 'Estado: concluída' aceito")
    close_mode.add_argument("--declare", action="store_true",
                            help="avalia o registro como concluído e só então grava 'Estado: concluída'")
    cl.add_argument("--governance", action="store_true",
                    help="task que mudou governança: roda os checks da etapa 9 e valida as outras tasks")
    el = sub.add_parser("elevate", help="eleva um registro Local aberto para a rota Completa")
    el.add_argument("--root", default=".", type=Path)
    el.add_argument("--task", required=True, help="ID da task")
    el.add_argument("--reason", required=True, help="motivo da reclassificação, uma linha")
    br = sub.add_parser("begin-revision", help="captura base normativa antes de acrescentar revisão")
    br.add_argument("--root", default=".", type=Path)
    br.add_argument("--task", required=True, help="ID da task")
    br.add_argument("--reason", required=True, help="motivo em uma linha")
    vw = sub.add_parser("view", help="visão de retomada somente leitura; pendências não alteram o exit 0",
                        description="Lê critérios, observações vigentes, frescor e pendências sem executar checks "
                                    "nem gravar. Exit 0: leitura concluída; exit 2: uso ou erro de leitura.")
    vw.add_argument("--root", default=".", type=Path)
    vw.add_argument("--task", required=True, help="ID da task")
    vw.add_argument("--json", action="store_true", help="JSON UTF-8 com schema_version=1 no stdout")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if args.command == "new":
        return create(root, args.task, args.route, args.title)
    path = task_path(root, args.task)
    if path is None:
        return 2
    if args.command == "view":
        # A consulta também não deve criar caches Python ao carregar a apresentação.
        sys.dont_write_bytecode = True
        return _tool_module("task_view").main_view(root, path, as_json=args.json)
    if args.command == "begin-revision":
        return begin_revision(root, path, args.reason)
    if args.command == "close":
        closure = _tool_module("closure")
        return closure.main_close(root, path, mode="declare" if args.declare else "check",
                                  governance=args.governance)
    if args.command == "elevate":
        return elevate(root, path, args.reason)
    warnings: list[str] = []
    if args.write:
        try:
            changed = write_hashes(parse(path), root, warnings)
        except WriteConflictError as exc:
            print(f"conflito de escrita de hashes: {exc}", file=sys.stderr)
            return 1
        except (OSError, UnicodeDecodeError) as exc:
            print(f"erro ao gravar hashes: {exc}", file=sys.stderr)
            return 2
        print(f"{changed} célula(s) SHA-256 preenchida(s).")
    try:
        task = parse(path)
        rows = freshness(task, root)
        free = next_input_id(path)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}", file=sys.stderr)
        return 2
    for warning in warnings:
        print(f"aviso: {warning}", file=sys.stderr)
    problems = evidence_problems(task, rows, require_all=args.require_all)
    visual_gate = _tool_module("visual_gate")
    visual_problems = visual_gate.task_errors(task, root)
    for problem in visual_problems:
        print(f"gate visual: {problem}")
    for r in (problems if args.check else rows):
        print(f"{r['status']:<18} {r['kind']:<10} {r['id']:<12} registrado={r['recorded'][:12] or '—'} "
              f"atual={r['current'][:12] or '—'} — {r.get('diagnosis', '')}")
    diagnosis = {(r["kind"], r["id"]): r.get("diagnosis", "") for r in rows}
    deps = dependents(task, rows)
    for ac, hits in deps.items():
        for hit in hits:
            key = (("criterion", ac) if hit == ac else ("reference", ac) if hit.endswith(" sem inputs")
                   else ("reference", hit) if "→" in hit else ("input", hit))
            print(f"retomada  {ac} ← {'critério' if hit == ac else hit} ({diagnosis.get(key, '')})")
    print(f"ACs a reobservar: {', '.join(deps) or 'nenhum'}")
    print("classes: " + "; ".join(f"{name} {n}" for name, n in evidence_classes(rows)))
    print(f"próximo input livre: {free}")
    print(f"{len(problems) + len(visual_problems)} problema(s) em {len(rows)} verificação(ões).")
    return 1 if problems or visual_problems else 0


if __name__ == "__main__":
    sys.exit(main())
