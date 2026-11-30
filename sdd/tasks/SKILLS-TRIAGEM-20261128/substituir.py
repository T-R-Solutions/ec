#!/usr/bin/env python3
"""Aplica pares exatos antigo -> novo em .codex/skills/ e falha se alguma contagem divergir.

Uso (da raiz do Ec):
  python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/substituir.py . --inventario <inventario-antes.txt> [--dry-run]

Antes de gravar qualquer arquivo, confere:
  - cada par casa exatamente uma vez em exatamente N arquivos (N fixo por par);
  - o conjunto de arquivos a alterar é igual ao conjunto de arquivos com linha CORRIGIR-*
    no inventário de antes;
  - cada substituição preserva o número de linhas do arquivo (as linhas MANTER-* não mudam
    de número).
Qualquer divergência: nada é gravado e o exit é 1. Rodar de novo após aplicar também sai 1
(os textos antigos já não existem). Só stdlib.
"""
import re
import sys
from pathlib import Path

PT_OLD = ("Aplique apenas os passos pertinentes, usando o registro existente do projeto.\n"
          "A skill funciona sem SDD; consulte auxiliares disponíveis somente para questões\n"
          "distintas ainda não resolvidas. O método não amplia a autorização da tarefa.")
PT_NEW = ("Aplique apenas os passos pertinentes, dentro do fluxo e do registro que o projeto exige\n"
          "para a tarefa; o método opera nesse fluxo sem substituí-lo. Consulte auxiliares disponíveis\n"
          "somente para questões distintas ainda não resolvidas. O método não amplia a autorização da tarefa.")
GOVERN = "the project's workflow and records still govern the task"

PAIRS = [  # (glob relativo a .codex/skills, antigo, novo, arquivos esperados)
    ("*/SKILL.md", PT_OLD, PT_NEW, 40),
    ("observability-and-diagnostics/SKILL.md",
     "This skill works alone and requires no SDD or research ledger at runtime.",
     f"This skill needs no research ledger at runtime; {GOVERN}.", 1),
    ("readme-lifecycle-engineering/SKILL.md",
     "The skill is self-contained and works without SDD or other skills. Use an existing\n"
     "repository workflow;",
     "The skill is self-contained and needs no other skill. Apply it within the\n"
     "repository's existing workflow and records;", 1),
    ("database-engineering/SKILL.md",
     "No other skill or SDD is required.",
     f"No other skill is required; {GOVERN}.", 1),
    ("software-evolution/SKILL.md",
     "No other skill or SDD is needed to perform this workflow.",
     f"No other skill is needed to perform this method; {GOVERN}.", 1),
    ("software-delivery/SKILL.md",
     "this folder works independently without any skill or SDD.",
     f"this folder needs no other skill, and {GOVERN}.", 1),
    ("ai-engineering/SKILL.md",
     "This folder supplies the complete workflow.",
     f"This folder supplies the complete method; {GOVERN}.", 1),
    ("*/references/*.md",
     "Use the destination's existing requirements and evidence format; named workflow documents are "
     "examples, not prerequisites. Optional SDD mapping is configured outside this skill.",
     "Use the destination's existing workflow, requirements and evidence format; workflow documents "
     "named here are examples, and the destination's own workflow governs the task.", 60),
    ("*/references/evidence-and-reporting.md",
     "Use the consumer's existing acceptance and evidence records. No SDD installation,\n"
     "feature directory, particular filenames or Git repository is required. An optional\n"
     "external bridge can map this method to the consumer's SDD when selected.",
     "Use the consumer's existing workflow, acceptance and evidence records. The method\n"
     "assumes no particular feature directory, filenames or Git repository, and the consumer's\n"
     "workflow governs how its results are recorded.", 3),
    ("cicd-release-and-deployment/references/implementation-details.md",
     "The project workflow bridge is optional.",
     "The project's workflow governs how these results are recorded.", 1),
]


def corrigir_files(inventory_text):
    files = set()
    for line in inventory_text.splitlines():
        m = re.match(r"CORRIGIR-[A-Z-]+\t(\.codex/skills/[^:]+):\d+:", line)
        if m:
            files.add(m[1])
    return files


def plan(root):
    base, errors, changes = root / ".codex/skills", [], {}
    for glob, old, new, expected in PAIRS:
        if old.count("\n") != new.count("\n"):
            errors.append(f"{glob}: par muda o número de linhas")
            continue
        candidates = sorted(base.glob(glob))
        counts = {p: (changes.get(p) or p.read_text(encoding="utf-8")).count(old) for p in candidates}
        hits = [p for p, c in counts.items() if c == 1]
        multi = [p.relative_to(root).as_posix() for p, c in counts.items() if c > 1]
        if len(hits) != expected or multi:
            errors.append(f"{glob}: {len(hits)} arquivos (esperado {expected}); múltiplos: {multi}")
            continue
        for p in hits:
            changes[p] = (changes.get(p) or p.read_text(encoding="utf-8")).replace(old, new)
        print(f"{glob}\t{len(hits)}")
    return changes, errors


def main(argv):
    args = argv[1:]
    dry = "--dry-run" in args
    args = [a for a in args if a != "--dry-run"]
    if len(args) != 3 or args[1] != "--inventario":
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(args[0])
    changes, errors = plan(root)
    expected_files = corrigir_files(Path(args[2]).read_text(encoding="utf-8"))
    changed_files = {p.relative_to(root).as_posix() for p in changes}
    for f in sorted(expected_files - changed_files):
        errors.append(f"arquivo CORRIGIR do inventário sem substituição: {f}")
    for f in sorted(changed_files - expected_files):
        errors.append(f"arquivo alterado fora das linhas CORRIGIR do inventário: {f}")
    if errors:
        print("\n".join(errors))
        print("nada gravado")
        return 1
    for p in sorted(changes):
        if not dry:
            p.write_text(changes[p], encoding="utf-8")
    print(f"{'simulado' if dry else 'gravado'}: {len(changes)} arquivos")
    for f in sorted(changed_files):
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
