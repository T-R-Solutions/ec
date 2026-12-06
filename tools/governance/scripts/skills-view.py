#!/usr/bin/env python3
"""Mostra o mapa canônico do SDD com uma linha por skill."""
import importlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "sdd/tools"))
sddtask = importlib.import_module("sddtask")

HEADER = ["Skill", "Área", "Etapa", "Usar quando"]


def skill_rows(workflow: str):
    section = []
    for item in sddtask.unfenced(workflow.splitlines()):
        _, line = item
        if line == "## Skills":
            section = [item]
        elif section and line.startswith("## "):
            break
        elif section:
            section.append(item)
    maps = [table for table in sddtask.parse_tables(section) if table.header == HEADER]
    if len(maps) != 1:
        raise ValueError("esperado um mapa na seção Skills")
    names_seen = set()
    for row in maps[0].rows:
        names = re.findall(r"`([^\s`]+)`", row["Skill"])
        stage, _, exceptions = row["Etapa"].partition("; exceções: ")
        overrides = {name.strip("`"): value for name, value in
                     (cell.split(": ", 1) for cell in exceptions.split("; ") if cell)}
        triggers = {name.strip("`"): value for name, value in
                    (cell.split(": ", 1) for cell in row["Usar quando"].split("<br>"))}
        if (not names or names_seen.intersection(names) or len(set(names)) != len(names)
                or set(triggers) != set(names) or not overrides.keys() <= set(names)):
            raise ValueError(f"linha incompatível no mapa: {row['Skill']}")
        names_seen.update(names)
        for name in names:
            yield name, row["Área"], overrides.get(name, stage), triggers[name]


def main() -> int:
    try:
        rows = list(skill_rows((ROOT / "sdd/workflow.md").read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        print(f"Mapa de skills: {error}", file=sys.stderr)
        return 1
    print("| " + " | ".join(HEADER) + " |")
    print("|---|---|---|---|")
    for name, area, stage, trigger in rows:
        print(f"| `{name}` | {area} | {stage} | `{name}`: {trigger} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
