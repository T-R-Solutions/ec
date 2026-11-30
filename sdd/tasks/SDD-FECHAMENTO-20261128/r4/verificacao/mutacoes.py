#!/usr/bin/env python3
"""Contraprovas isoladas: alterações deliberadas só em TemporaryDirectory."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
rows = []
def execute(root, name, args, expected):
    proc = subprocess.run([sys.executable, '-B', *args], cwd=root, capture_output=True, text=True)
    rows.append({'case':name,'command':[sys.executable,'-B',*args], 'exit':proc.returncode,
                 'expected':expected, 'output':proc.stdout+proc.stderr})
    assert (proc.returncode == 0) == (expected == 0), rows[-1]

with tempfile.TemporaryDirectory(prefix='f2-mutations-') as td:
    root = Path(td)
    shutil.copytree(ROOT / 'sdd/tools', root / 'sdd/tools')
    shutil.copytree(ROOT / 'sdd/templates', root / 'sdd/templates')
    shutil.copyfile(ROOT / 'sdd/workflow.md', root / 'sdd/workflow.md')
    test = root / 'sdd/tools/tests/test_closure.py'
    original = test.read_text()
    cmd = ['-m','unittest','discover','-s','sdd/tools/tests','-p','test_closure.py','-k','placeholder_inventory','-v']
    execute(root, 'C1 original inventory', cmd, 0)
    start = original.index('    def assert_local_placeholders(')
    end = original.index('    def test_placeholder_inventory_', start)
    test.write_text(original[:start] + '    def assert_local_placeholders(self, text):\n        self.assertLessEqual(len(PLACEHOLDER_RE.findall(text)), 23)\n\n' + original[end:])
    execute(root, 'C1 count-only oracle rejected by same-count counterproof', cmd, 1)
    test.write_text(original)
    template = root / 'sdd/templates/task.md'
    before = template.read_text()
    for old, new in (('<motivo em uma linha>','<marcador trocado>'),('<…>','<condição>')):
        after = before.replace(old,new,1)
        assert len(re.findall(r'<(?!!--)[^<>\n]+>', before)) == len(re.findall(r'<(?!!--)[^<>\n]+>', after))
        template.write_text(after)
        execute(root, 'C1 equal-count substitution ' + old + ' => ' + new, cmd, 1)
    template.write_text(before)
    execute(root, 'C1 restored inventory', cmd, 0)
    subject = root / 'sdd/tools/sddtask.py'; source = subject.read_text()
    line = 'atomic_replace(task.path, "".join(lines).encode("utf-8"), "hashes", expected=snapshot)'
    assert source.count(line) == 1
    subject.write_text(source.replace(line, 'task.path.write_text("".join(lines), encoding="utf-8")'))
    probe = str(ROOT / 'sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/probes.py')
    execute(root, 'C2 direct writing detected by independent success/mode oracle (0444)', [probe,str(root)], 1)
    subject.write_text(source.replace(line,line.replace('expected=snapshot','expected=None')))
    execute(root, 'C2 missing precondition detected by independent concurrent-edit oracle', [probe,str(root)], 1)
    subject.write_text(source.replace('                os.fchmod(fh.fileno(), mode)', '                pass  # mutation: defer permission mode').replace('        os.replace(tmp, path)','        os.replace(tmp, path)\n        if mode is not None:\n            os.chmod(path, mode)'))
    execute(root, 'AC14 mode applied too late detected at swap', ['-m','unittest','discover','-s','sdd/tools/tests','-p','test_closure.py','-k','mode_at_replace_instant','-v'],1)
    subject.write_text(source)
    execute(root, 'C2 restored independent probes', [probe,str(root)], 0)

print(json.dumps(rows,ensure_ascii=False,indent=2))
