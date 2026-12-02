"""Oráculos focados: base de bytes, links locais e sensibilidade de normalização."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[4]
baseline = json.loads((ROOT / "sdd/tasks/COESAO-SDD-20261201/base-r1.json").read_text())
old = subprocess.check_output(["git", "show", "HEAD:sdd/workflow.md"], cwd=ROOT)
assert hashlib.sha256(old).hexdigest() == baseline["entries"]["sdd/workflow.md"]["sha256"]
new = (ROOT / "sdd/workflow.md").read_bytes()
assert len(new) < len(old)
print(f"PASS workflow contra base r1: {len(old)} -> {len(new)} bytes; redução {len(old)-len(new)} ({100*(len(old)-len(new))/len(old):.1f}%).", flush=True)

paths = [ROOT / p for p in ["AGENTS.md", "sdd/constitution.md", "sdd/workflow.md",
         "sdd/specs/README.md", "sdd/specs/fechamento-por-inventario.md",
         "sdd/specs/visao-de-retomada.md", "docs/decisions/ADR-007-coesao-fluxo-sdd.md",
         "tools/governance/visual-review/README.md"]]
paths += sorted((ROOT / "sdd/procedures").glob("*.md"))
paths += [ROOT / p for p in subprocess.check_output(["git", "diff", "--name-only", "--", ".codex/skills"], cwd=ROOT, text=True).splitlines()]
count = 0
for path in paths:
    text = re.sub(r"(?ms)^```.*?^```[^\n]*$", "", path.read_text())
    text = re.sub(r"`[^`]*`", "", text)
    for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        url = urlsplit(link.strip("<>"))
        if url.scheme or url.netloc:
            continue
        target = path.parent / unquote(url.path) if url.path else path
        assert target.exists(), (path, link)
        if url.fragment and target.suffix == ".md":
            anchors = set()
            for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", target.read_text()):
                heading = re.sub(r"[^\w\s-]", "", heading.lower()).replace(" ", "-")
                anchors.add(heading)
            assert unquote(url.fragment) in anchors, (path, link)
        count += 1
print(f"PASS {count} links locais nos {len(paths)} documentos/métodos alterados: destinos e âncoras presentes.", flush=True)

path = ROOT / "tools/governance/tests/test_rule_text_repetition.py"
spec = importlib.util.spec_from_file_location("independent_repetition", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
# Mutação só em memória: suprime o normalizador padrão. O teste novo tem de falhar.
module.repeated.__defaults__ = (lambda text: text,)
suite = unittest.TestSuite([module.RepetitionFixtures("test_normalization_accepts_repeated_inline_references")])
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert len(result.failures) == 1 and len(result.errors) == 0 and result.testsRun == 1
print("PASS sensibilidade: contraprova independente desabilita normalização em memória; teste novo falha por asserção como esperado.", flush=True)
