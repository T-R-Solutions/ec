#!/usr/bin/env python3
"""Releitura somente leitura com criação de subprocessos interditada pelo verificador."""
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "sdd/tools"))
import sddtask as T

results = {}
for tid in ("GOV-CONTRATO-20261128", "SKILLS-TRIAGEM-20261128", "SDD-EVIDENCIA-20261128"):
    output = io.StringIO()
    calls = []
    def forbidden(*args, **kwargs):
        calls.append(str(args))
        raise AssertionError("subprocesso proibido na releitura")
    with patch.object(subprocess, "Popen", forbidden), contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        code = T.main(["close", "--root", str(root), "--task", tid])
    results[tid] = {"exit": code, "subprocessos": len(calls), "output": output.getvalue()}
print(json.dumps(results, ensure_ascii=False, indent=2))
