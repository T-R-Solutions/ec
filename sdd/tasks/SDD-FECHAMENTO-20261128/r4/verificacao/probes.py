#!/usr/bin/env python3
"""Oráculos independentes dos asserts entregues; apenas fixtures reutilizam builders da suíte."""
import contextlib
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
sys.path[:0] = [str(ROOT / 'sdd/tools'), str(ROOT / 'sdd/tools/tests')]
import sddtask as T
import closure as C
import test_closure as TC

observations = []
def emit(name, **data):
    observations.append({'probe': name, **data})
def digest(data):
    return hashlib.sha256(data).hexdigest()

AC = '- AC-01: retorna dois | método: leitura | esperado: dois'
def minimal(root, ending='\n'):
    p = root / 'sdd/tasks/FIX-20261124.md'
    p.parent.mkdir(parents=True)
    (root / 'source.txt').write_bytes(b'payload\n')
    raw = f'''# FIX-20261124 — Teste independente
- Estado: aberta
- Impacto de layout: não — fixture de bytes sem tela
- ACs visuais: nenhum

## 1. Prompt
### 4 - Critérios de Aceitação
{AC}
## 8. Validação
| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `source.txt` | material | `<64 hex>` |
| I-02 | `source.txt` | oráculo | `hash antigo preservado` |
| I-03 | `source.txt` | material | `<não referenciado>` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `<64 hex>` | leitura | I-01, I-02 | dois | APPROVED |
'''.replace('\n', ending).encode()
    p.write_bytes(raw)
    return p, raw

def hashes():
    for ending in ('\n', '\r\n'):
        for mode in (0o600, 0o640, 0o444, 0o755):
            with tempfile.TemporaryDirectory(prefix='f2-hashes-') as td:
                root = Path(td); p, before = minimal(root, ending); p.chmod(mode)
                changes = T.write_hashes(T.parse(p), root)
                expected = before.replace(b'| material | `<64 hex>` |', f'| material | `{digest(b"payload" + bytes([10]))}` |'.encode()).replace(b'| AC-01 | `<64 hex>` |', f'| AC-01 | `{digest(AC.encode())}` |'.encode())
                assert changes == 2 and p.read_bytes() == expected
                assert stat.S_IMODE(p.stat().st_mode) == mode
                assert not list(p.parent.glob('.*hashes-*'))
                emit('hashes sucesso', ending=repr(ending), mode=oct(mode), cells=changes, exact_bytes=True)
    for failure in ('partial', 'write-error', 'fsync', 'replace', 'interrupt', 'concurrent', 'removed'):
        with tempfile.TemporaryDirectory(prefix='f2-failure-') as td:
            root = Path(td); p, before = minimal(root, '\r\n'); p.chmod(0o640)
            original_open = Path.open
            original_fsync = os.fsync
            concurrent = before + b'\r\nEdicao concorrente\r\n'
            class Partial:
                def __init__(self, f): self.f = f
                def __enter__(self): self.f.__enter__(); return self
                def __exit__(self, *args): return self.f.__exit__(*args)
                def __getattr__(self, name): return getattr(self.f, name)
                def write(self, data):
                    self.f.write(data[:len(data)//2])
                    if failure == 'write-error': raise OSError('probe partial write raised')
                    return len(data)//2
            def opened(path, *args, **kw):
                f = original_open(path, *args, **kw)
                return Partial(f) if '.hashes-' in path.name and args and args[0] == 'xb' else f
            def fsync(fd):
                if failure == 'fsync': raise OSError('probe fsync failure')
                if failure == 'interrupt': raise KeyboardInterrupt('probe interruption')
                original_fsync(fd)
                if failure == 'concurrent': p.write_bytes(concurrent)
                if failure == 'removed': p.unlink()
            with contextlib.ExitStack() as stack:
                stack.enter_context(patch.object(T.os, 'fsync', fsync))
                if failure in ('partial', 'write-error'): stack.enter_context(patch.object(Path, 'open', opened))
                if failure == 'replace': stack.enter_context(patch.object(T.os, 'replace', side_effect=OSError('probe replace failure')))
                caught = None
                try: T.write_hashes(T.parse(p), root)
                except BaseException as exc: caught = type(exc).__name__
                assert caught is not None, failure
            if failure == 'removed': assert not p.exists()
            else:
                assert p.read_bytes() == (concurrent if failure == 'concurrent' else before), failure
                assert stat.S_IMODE(p.stat().st_mode) == 0o640
            assert not list(p.parent.glob('.*hashes-*'))
            emit('hashes falha', failure=failure, caught=caught, original_or_concurrent_preserved=True, no_temp=True)
    with tempfile.TemporaryDirectory(prefix='f2-cli-') as td:
        root = Path(td); p, before = minimal(root)
        # Retira o hash inválido intencional: CLI de sucesso deve retornar zero.
        p.write_bytes(before.replace(b'`hash antigo preservado`', f'`{digest(b"payload" + bytes([10]))}`'.encode()))
        command = [sys.executable, '-B', str(ROOT / 'sdd/tools/sddtask.py'), 'evidence', '--root', str(root), '--task', 'FIX-20261124', '--write']
        result = subprocess.run(command, text=True, capture_output=True)
        assert result.returncode == 0, result.stdout + result.stderr
        emit('CLI real sucesso', command=command, exit=result.returncode, output=result.stdout + result.stderr)
        p.write_bytes(before)
        for kind in ('oserror', 'conflict'):
            out = io.StringIO()
            exception = OSError('probe CLI replace') if kind == 'oserror' else T.WriteConflictError('probe CLI concurrent')
            with patch.object(T, 'atomic_replace', side_effect=exception), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = T.main(['evidence', '--root', str(root), '--task', 'FIX-20261124', '--write'])
            assert code == (2 if kind == 'oserror' else 1), out.getvalue()
            assert 'Traceback' not in out.getvalue() and p.read_bytes() == before
            emit('CLI erro injetado', kind=kind, exit=code, output=out.getvalue())

def governance():
    f = TC.GovernanceOnceTests(); f.setUp()
    try:
        before = f.governance_record(); calls = []
        def runner(argv, cwd):
            calls.append(Path(argv[2]).name)
            assert cwd == f.root
            return 0, 'PROBE\n'
        code, out = f.close('--declare', runner=runner)
        assert code == 1 and calls == [] and f.path.read_bytes() == before
        emit('governança sem flag', exit=code, calls=list(calls), output=out)
        code, out = f.close('--declare', '--governance', runner=runner)
        assert code == 0 and Counter(calls) == Counter({'validate.py':1,'check-ox.py':1,'run-tests.py':1}), out
        emit('governança declaração fixture', exit=code, calls=list(calls), output=out)
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('subprocesso na releitura')):
            code, out = f.cli('close', '--task', TC.ID)
        assert code == 0 and len(calls) == 3
        emit('governança releitura fixture', exit=code, subprocessos=0, output=out)
    finally: f.tearDown()

def verdicts():
    second = TC.approved(TC.TV.AC2)
    variants = [('APPROVED', second, 0),
                ('NOT APPLICABLE justificado', second.replace('I-01, I-02', '—').replace('exit 0', 'fora do escopo por decisão').replace('APPROVED','NOT APPLICABLE'), 0),
                ('NOT APPLICABLE sem motivo', second.replace('I-01, I-02', '—').replace('exit 0','—').replace('APPROVED','NOT APPLICABLE'),1),
                ('observação ausente','',1)]
    variants += [(state, second.replace('APPROVED',state),1) for state in ('UNVERIFIED','REJECTED','INCONCLUSIVE')]
    for name, observation, expected in variants + [('input stale', second, 1), ('critério pendente', second, 1), ('layout sem prova', second, 1)]:
        f = TC.Base(); f.setUp()
        try:
            text = f.record(obs2=observation)
            if name == 'critério pendente': text = text.replace(TC.TV.AC2, '- AC-02: g rejeita vazio | PENDENTE: Q-1')
            if name == 'layout sem prova': text = text.replace('- Impacto de layout: não — fixture de lógica sem superfície renderizada', '- Impacto de layout: sim — tela\n- ACs visuais: AC-02')
            before = f.write(text)
            if name == 'input stale': (f.root/'src/f.py').write_text('f = 3\n')
            code, out = f.close('--declare')
            assert code == expected, (name, out)
            if expected:
                assert 'FAIL' in out and ('AC-02' in out or 'AC-01' in out)
                assert f.path.read_bytes() == before
            else:
                assert '- Estado: concluída' in f.path.read_text()
                assert f.close()[0] == 0
            emit('partição fechamento', case=name, exit=code, output=out, failure_preserves_bytes=bool(expected))
        finally: f.tearDown()

if __name__ == '__main__':
    try:
        hashes(); governance(); verdicts()
    finally:
        print(json.dumps(observations, ensure_ascii=False, indent=2))
