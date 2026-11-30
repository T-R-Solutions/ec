#!/usr/bin/env python3
"""Oráculo do catálogo de skills: extrai e compara nomes, etapas efetivas, gatilhos e frontmatter.

Leitura independente (só stdlib; não importa check-ox.py nem sddtask.py).

Uso (da raiz do Ec):
  catalogo.py extrair <raiz>
      JSON em stdout: {"workflow": {nome: {area, etapas[], gatilho}},
                       "skills": {dir: {name, description, sha256}}}
  catalogo.py comparar <antes.json> <raiz> [<gatilhos-alterados.json>]
      uma diferença por linha; exit 0 sem diferenças, 1 com diferenças.
      <gatilhos-alterados.json> é {nome: justificativa não vazia} dos gatilhos alterados.
  catalogo.py cruzar <catalogo-antigo.json> <antes.json>
      confere etapas (expandidas) e gatilhos contra um catálogo no formato
      {nome: {"etapas": "4, 7", "gatilho": "..."}} (ex.: SKILLS-CATALOGO-20261127); exit 0/1.

Exit 2: uso inválido ou mapa ilegível.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ETAPAS_VALIDAS = {str(n) for n in range(1, 10)} | {"fora do fluxo"}


def section(text, heading="## Skills"):
    out, inside, fence = [], False, False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith("## "):
            inside = line.strip() == heading
            continue
        if inside and not fence:
            out.append(line)
    return out


def stages(cell):
    out = set()
    for part in cell.split(","):
        part = part.strip()
        if part == "fora do fluxo":
            out.add(part)
            continue
        m = re.fullmatch(r"(\d)\s*[–-]\s*(\d)", part)
        if m:
            out |= {str(n) for n in range(int(m[1]), int(m[2]) + 1)}
        elif re.fullmatch(r"\d", part):
            out.add(part)
        else:
            raise ValueError(f"etapa ilegível: {part!r}")
    return sorted(out)


def workflow_map(root):
    rows, cols = {}, None
    for line in section((root / "sdd/workflow.md").read_text(encoding="utf-8")):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Skill":
            cols = cells
            continue
        if cols is None or all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        if len(cells) != len(cols):
            raise ValueError(f"linha com {len(cells)} colunas (esperado {len(cols)}): {line!r}")
        row = dict(zip(cols, cells))
        names = []
        for cell in row["Skill"].split("<br>"):
            m = re.fullmatch(r"`([^`]+)`", cell.strip())
            if not m:
                raise ValueError(f"nome de skill ilegível: {cell!r}")
            names.append(m[1])
        base, *exc = row["Etapa"].split("; exceções:")
        st = {n: stages(base) for n in names}
        for item in (exc[0].split(";") if exc else []):
            m = re.fullmatch(r"\s*`([^`]+)`: (.+?)\s*", item)
            if not m or m[1] not in names:
                raise ValueError(f"exceção inválida: {item!r}")
            st[m[1]] = stages(m[2])
        trig = {}
        for item in row["Usar quando"].split("<br>"):
            # Texto vazio é aceito aqui para que `comparar` o aponte como "gatilho vazio".
            m = re.fullmatch(r"`([^`]+)`:(?: (.*))?", item.strip())
            if not m or m[1] not in names or m[1] in trig:
                raise ValueError(f"gatilho inválido: {item!r}")
            trig[m[1]] = (m[2] or "").strip()
        for n in names:
            if n in rows:
                raise ValueError(f"skill duplicada no mapa: {n}")
            rows[n] = {"area": row.get("Área", ""), "etapas": st[n], "gatilho": trig.get(n, "")}
    if cols is None:
        raise ValueError("tabela do mapa não encontrada em ## Skills")
    return rows


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError(f"{path}: sem frontmatter")
    data = {}
    for line in m[1].splitlines():
        k = re.match(r"([a-z-]+):\s?(.*)$", line)
        if not k:
            raise ValueError(f"{path}: linha de frontmatter não suportada: {line!r}")
        data[k[1]] = k[2].strip()
    return data


def extract(root):
    skills = {}
    for p in sorted((root / ".codex/skills").glob("*/SKILL.md")):
        fm = frontmatter(p)
        skills[p.parent.name] = {
            "name": fm.get("name", ""),
            "description": fm.get("description", ""),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }
    return {"workflow": workflow_map(root), "skills": skills}


def compare(before, after, allowed):
    diffs = []
    wb, wa, sb, sa = before["workflow"], after["workflow"], before["skills"], after["skills"]
    for label, x, y in (("mapa", wb, wa), ("diretórios", sb, sa)):
        for n in sorted(set(x) ^ set(y)):
            diffs.append(f"{label}: nome {'removido' if n in x else 'adicionado'}: {n}")
    if set(wa) != set(sa):
        diffs.append(f"mapa x diretórios: {sorted(set(wa) ^ set(sa))}")
    for n in sorted(wa):
        bad = sorted(set(wa[n]["etapas"]) - ETAPAS_VALIDAS)
        if bad or not wa[n]["etapas"]:
            diffs.append(f"etapa inválida: {n}: {wa[n]['etapas']}")
        if not wa[n]["gatilho"]:
            diffs.append(f"gatilho vazio: {n}")
    for n in sorted(set(wb) & set(wa)):
        if wb[n]["etapas"] != wa[n]["etapas"]:
            diffs.append(f"etapas: {n}: {wb[n]['etapas']} -> {wa[n]['etapas']}")
        changed = wb[n]["gatilho"] != wa[n]["gatilho"]
        if changed and n not in allowed:
            diffs.append(f"gatilho alterado sem justificativa: {n}")
        if not changed and n in allowed:
            diffs.append(f"justificativa sem alteração: {n}")
    for n in sorted(allowed):
        if not str(allowed[n]).strip():
            diffs.append(f"justificativa vazia: {n}")
        if n not in wa:
            diffs.append(f"justificativa para skill fora do mapa: {n}")
    for n in sorted(sa):
        if sa[n]["name"] != n:
            diffs.append(f"frontmatter: name {sa[n]['name']!r} != diretório {n}")
        if not sa[n]["description"]:
            diffs.append(f"frontmatter: description vazia: {n}")
        elif n in sb and sb[n]["description"] != sa[n]["description"]:
            diffs.append(f"frontmatter: description alterada: {n}")
    return diffs


def cross(old, before):
    diffs, wf = [], before["workflow"]
    for n in sorted(set(old) ^ set(wf)):
        diffs.append(f"nome só em {'catálogo antigo' if n in old else 'antes.json'}: {n}")
    for n in sorted(set(old) & set(wf)):
        if stages(old[n]["etapas"]) != wf[n]["etapas"]:
            diffs.append(f"etapas: {n}: {old[n]['etapas']!r} x {wf[n]['etapas']}")
        if old[n].get("gatilho") != wf[n]["gatilho"]:
            diffs.append(f"gatilho: {n}: {old[n].get('gatilho')!r} x {wf[n]['gatilho']!r}")
    return diffs


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv):
    try:
        if len(argv) == 3 and argv[1] == "extrair":
            print(json.dumps(extract(Path(argv[2])), ensure_ascii=False, indent=1, sort_keys=True))
            return 0
        if len(argv) in (4, 5) and argv[1] == "comparar":
            before = load(argv[2])
            allowed = load(argv[4]) if len(argv) == 5 else {}
            diffs = compare(before, extract(Path(argv[3])), allowed)
            print("\n".join(diffs) or "0 diferenças")
            print(f"skills no mapa antes: {len(before['workflow'])}; justificativas: {len(allowed)}")
            return int(bool(diffs))
        if len(argv) == 4 and argv[1] == "cruzar":
            diffs = cross(load(argv[2]), load(argv[3]))
            print("\n".join(diffs) or "0 diferenças")
            print(f"skills comparadas: {len(load(argv[2]))}")
            return int(bool(diffs))
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
