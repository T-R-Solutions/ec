#!/usr/bin/env python3
"""Compara diagnósticos de evidence por task com a captura de entrada r4; somente leitura."""
import contextlib
import difflib
import io
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
sys.path.insert(0, str(ROOT / 'sdd/tools'))
import sddtask as T
import validate as V

base = json.loads((ROOT / 'sdd/tasks/SDD-FECHAMENTO-20261128/r4/evidencias-entrada.json').read_text())
result = {}
pattern = V.term_pattern(V.forbidden_terms(ROOT))
for tid, previous in base.items():
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = T.main(['evidence', '--root', str(ROOT), '--task', tid, '--check'])
    current = out.getvalue()
    task = T.parse(ROOT / f'sdd/tasks/{tid}.md')
    inputs, _ = T.recorded_inputs(task)
    normalize = lambda text: re.sub(r'(registrado|atual)=[0-9a-f]+', r'\1=DIGEST', text)
    changed_lines = [line for line in current.splitlines() if line.startswith(('stale','missing','malformed','pending','retomada'))]
    ids = set(re.findall(r'I-\d+', '\n'.join(changed_lines)))
    result[tid] = {'before_exit': previous['exit'], 'exit': code, 'same_output':current==previous['output'],
                   'same_diagnosis_ignoring_digest':normalize(current)==normalize(previous['output']),
                   'diff':list(difflib.unified_diff(previous['output'].splitlines(), current.splitlines(), fromfile='entrada-r4',tofile='atual')),
                   'input_sources':{iid:inputs[iid]['source'] for iid in sorted(ids) if iid in inputs},
                   'task_errors':V.task_errors(ROOT, task.path, pattern), 'output':current}
print(json.dumps(result, ensure_ascii=False, indent=2))
