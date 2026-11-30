#!/usr/bin/env python3
"""Inventário classificado das formulações de .codex/skills/ que sugerem dispensa do SDD.

Uso (da raiz do Ec):
  python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/inventario.py .
      imprime cabeçalho (padrão, digest da árvore), uma linha por ocorrência
      ("CLASSE<TAB>arquivo:linha:texto"), contagens e motivos.
      Sai com 1 se alguma linha ficar NAO-CLASSIFICADO.
  python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/inventario.py . --comparar <inventario-antes.txt>
      além do inventário, compara com a base: sai com 1 se restar linha CORRIGIR-*,
      se houver NAO-CLASSIFICADO ou se o conjunto de linhas MANTER-* diferir da base.

Classes CORRIGIR-* sugerem dispensa do fluxo e são corrigidas; MANTER-* têm motivo registrado.
Busca com `re` do Python (não depende do grep do host), linha a linha, IGNORECASE, em todos os
arquivos UTF-8 de .codex/skills/. Só stdlib.
"""
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

COMANDO = "python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/inventario.py ."

PATTERN = (
    r"sem SDD|fora do SDD|dispens|sem registro|sem task|não precisa|\bskip"
    r"|without (the |any )?(skill or )?SDD|\bno SDD\b|requires no SDD|or SDD is (required|needed)"
    r"|optional SDD|SDD when selected|not prerequisites|supplies the complete workflow"
    r"|optional bridge|bridge is optional"
)

# (classe, regex sobre "arquivo:linha:texto", motivo). A primeira regra que casa decide.
# As regras MANTER-* genéricas excluem linhas que citam SDD, para que uma dispensa nova
# escrita com "skip" ou "not prerequisites" caia em NAO-CLASSIFICADO em vez de passar.
RULES = [
    ("CORRIGIR-PT-SKILL",
     r"SKILL\.md:\d+:.*funciona sem SDD",
     "parágrafo padrão: 'funciona sem SDD' lido como dispensa do fluxo"),
    ("CORRIGIR-EN-SKILL",
     r"SKILL\.md:\d+:.*(requires no SDD|without SDD|or SDD is (required|needed)"
     r"|without any skill or SDD|supplies the complete workflow)",
     "variante inglesa: SDD apresentado como dispensável ou método como fluxo completo"),
    ("CORRIGIR-REF-BANNER",
     r"references/.*:\d+:> Use the destination's existing requirements.*Optional SDD mapping",
     "banner: 'Optional SDD mapping' e 'not prerequisites' sugerem SDD opcional"),
    ("CORRIGIR-REF-EVIDENCE",
     r"evidence-and-reporting\.md:\d+:.*(No SDD installation|SDD when selected)",
     "'No SDD installation ... required' / 'optional bridge ... SDD when selected'"),
    ("CORRIGIR-REF-PONTE",
     r"references/.*:\d+:.*project workflow bridge is optional",
     "instrução de passo: 'the project workflow bridge is optional' apresenta o mapeamento "
     "ao fluxo do projeto como opcional (mesmo sentido do banner)"),
    ("MANTER-PROVENIENCIA",
     r"(sources-and-decisions|recovery-and-ux-oracles)\.md:\d+:.*"
     r"(optional SDD bridge|optional bridge)",
     "registro histórico do pacote de origem (fonte, decisão ou oráculo do validador original); "
     "não instrui o uso nem declara o fluxo opcional"),
    ("MANTER-SDD-EXIGIDO",
     r"sources-and-decisions\.md:\d+:.*skip-on-error.*unsafe without SDD review",
     "a frase exige revisão do SDD antes de copiar a semântica externa; afirma o fluxo, "
     "não o dispensa"),
    ("MANTER-DESC-FRONTEIRA",
     r"(?i)^(?!.*SDD).*SKILL\.md:3:description:.*\bskip\b",
     "fronteira técnica com skill vizinha no gatilho (description)"),
    ("MANTER-INDISPENSAVEL",
     r"(?i)^(?!.*SDD).*indispens",
     "'indispensável' não trata de dispensa"),
    ("MANTER-SKILL-VIZINHA",
     r"(?i)^(?!.*SDD).*not prerequisites",
     "outras skills/plataformas não são pré-requisito; não trata do SDD"),
    ("MANTER-TECNICO",
     r"(?i)^(?!.*SDD).*\bskip",
     "skip técnico: status de teste, SKIP LOCKED, skip link, skipLibCheck, sequência pulada"),
]


def classify(line):
    for cls, rx, _why in RULES:
        if re.search(rx, line):
            return cls
    return "NAO-CLASSIFICADO"


def tree_digest(root):
    """sha256 sobre (caminho relativo, sha256 dos bytes) de todos os arquivos de .codex/skills/."""
    h, n = hashlib.sha256(), 0
    base = root / ".codex/skills"
    for path in sorted(p for p in base.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        h.update(f"{rel}\0{hashlib.sha256(path.read_bytes()).hexdigest()}\n".encode())
        n += 1
    return h.hexdigest(), n


def scan(root):
    rx, hits = re.compile(PATTERN, re.I), []
    for path in sorted(p for p in (root / ".codex/skills").rglob("*") if p.is_file()):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(root).as_posix()
        for n, line in enumerate(text.splitlines(), 1):
            if rx.search(line):
                hits.append((rel, n, f"{rel}:{n}:{line}"))
    return [h[2] for h in sorted(hits)]


def inventory(root):
    rows = [(classify(line), line) for line in scan(root)]
    digest, nfiles = tree_digest(root)
    out = [
        f"# Comando (da raiz do Ec): {COMANDO}",
        "# Padrão (re, IGNORECASE, por linha, arquivos UTF-8 de .codex/skills/): " + PATTERN,
        f"# Árvore .codex/skills: {nfiles} arquivos; digest sha256(caminho, sha256 dos bytes): {digest}",
        f"# linhas: {len(rows)}",
    ]
    counts, files = Counter(), {}
    for cls, line in rows:
        counts[cls] += 1
        files.setdefault(cls, set()).add(line.split(":", 1)[0])
        out.append(f"{cls}\t{line}")
    out.append("")
    out.append("# Contagens por classe (classe | linhas | arquivos)")
    for cls in sorted(counts):
        out.append(f"{cls}\t{counts[cls]}\t{len(files[cls])}")
    out.append("# Motivos:")
    for cls, _rx, why in RULES:
        out.append(f"{cls}\t{why}")
    return rows, out


def parse_inventory(text):
    rows = []
    for line in text.splitlines():
        # Só linhas de ocorrência; contagens e motivos também começam pela classe.
        m = re.match(r"((?:CORRIGIR|MANTER)-[A-Z-]+|NAO-CLASSIFICADO)\t(\.codex/skills/.+)$", line)
        if m:
            rows.append((m[1], m[2]))
    return rows


def main(argv):
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != "--comparar"):
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(argv[1])
    rows, out = inventory(root)
    print("\n".join(out))
    problems = [f"NAO-CLASSIFICADO: {line}" for cls, line in rows if cls == "NAO-CLASSIFICADO"]
    if len(argv) == 4:
        before = parse_inventory(Path(argv[3]).read_text(encoding="utf-8"))
        problems += [f"CORRIGIR restante: {cls}\t{line}" for cls, line in rows
                     if cls.startswith("CORRIGIR-")]
        keep_before = {(c, l) for c, l in before if c.startswith("MANTER-")}
        keep_after = {(c, l) for c, l in rows if c.startswith("MANTER-")}
        problems += [f"MANTER ausente depois: {c}\t{l}" for c, l in sorted(keep_before - keep_after)]
        problems += [f"MANTER novo depois: {c}\t{l}" for c, l in sorted(keep_after - keep_before)]
        print(f"# Comparação com {argv[3]}: MANTER antes {len(keep_before)}, depois {len(keep_after)}")
    if problems:
        print("# PROBLEMAS:", file=sys.stderr)
        print("\n".join(problems), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
