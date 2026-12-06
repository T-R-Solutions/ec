"""Ensaios descartáveis da contenção de caminhos da autoridade, sem privilégios."""
import base64
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('visual_review_mechanism', REPO / 'tools/governance/visual-review/mechanism.py')
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


class IntakeTests(unittest.TestCase):
    def test_supervisor_accepts_staged_package_with_documented_spool_layout(self):
        # Simula só a autoridade do host, nunca instala serviço/chave/adaptador.
        sys.path.insert(0, str(REPO / 'sdd/tools/tests'))
        from test_visual_gate import config, phases
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            spool = root / 'var/lib/ec-visual-review'
            spool.mkdir(parents=True)
            marker = spool / '.authority'
            marker.write_text('fixture')
            private = root / 'signer-fixture'
            private.write_text('not a key')
            private.chmod(0o600)
            launcher = root / 'launcher-fixture'
            launcher.write_text('not an adapter')
            package = root / 'package'
            (package / 'captures').mkdir(parents=True)
            capture = package / 'captures/screen.png'
            capture.write_bytes(b'fixture rendered bytes')
            material_hash = M.G.digest(capture.read_bytes())
            request = root / 'request.json'
            criteria = {'AC-01': 'b' * 64}
            request.write_text(json.dumps({'task': 'FIX-20261124', 'revision': 'r1', 'acs': ['AC-01'],
                                           'criteria': criteria, 'materials': {'capture.png': 'captures/screen.png'},
                                           'package': str(package)}))
            service = {'launcher': str(launcher), 'private_key': str(private), 'authority': 'fixture',
                       'launcher_sha256': M.G.digest(launcher.read_bytes()), 'spool_marker': str(marker)}
            trust = {'authorities': {'fixture': {'mechanism_sha256': 'a' * 64}}}
            service_reader = Mock()
            service_reader.read_bytes.return_value = M.G.canonical(service)
            trust_reader = Mock()
            trust_reader.read_bytes.return_value = M.G.canonical(trust)
            def protected(path):
                if path == M.SERVICE:
                    return service_reader
                if path == M.G.TRUST_STORE:
                    return trust_reader
                return path
            def process(command, **kwargs):
                if command == [str(launcher)]:
                    invocation = json.loads(kwargs['input'])
                    self.assertIn('/var/lib/ec-visual-review/session-', invocation['package'])
                    report = {'task': 'FIX-20261124', 'revision': 'r1', 'criteria': criteria,
                              'judgements': {'AC-01': 'APPROVED'}}
                    response = {'session_id': invocation['session_id'], 'configuration': config(), 'phases': phases(),
                                'materials': {'capture.png': material_hash},
                                'report_base64': base64.b64encode(M.G.canonical(report)).decode()}
                    return subprocess.CompletedProcess(command, 0, M.G.canonical(response), b'')
                return subprocess.CompletedProcess(command, 0, b'fixture-signature', b'')
            output = spool / 'new-review'
            with patch.object(M.G, 'protected_file', side_effect=protected), \
                    patch.object(M, 'mechanism_hash', return_value='a' * 64), \
                    patch.object(M.subprocess, 'run', side_effect=process):
                M.review(request, output)
            self.assertEqual(json.loads((output / 'configuration.json').read_text()), config())
            self.assertEqual({p.name for p in output.iterdir()},
                             {'configuration.json', 'qualification.json', 'report.json', 'receipt.json'})

    def test_parent_replaced_by_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package = root/'package'
            package.mkdir()
            captures = package/'captures'
            captures.mkdir()
            (captures/'image.png').write_bytes(b'allowed')
            outside = root/'outside'
            outside.mkdir()
            (outside/'image.png').write_bytes(b'forbidden')
            fd = M.open_directory(package)
            try:
                captures.rename(package/'old-captures')
                captures.symlink_to(outside, target_is_directory=True)
                with self.assertRaises(OSError):
                    M.read_package_file(fd, ('captures', 'image.png'))
            finally:
                os.close(fd)

    def test_fifo_is_rejected_without_blocking(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            os.mkfifo(root/'image.png')
            fd = M.open_directory(root)
            try:
                with self.assertRaisesRegex(M.G.GateError, 'não regular'):
                    M.read_package_file(fd, ('image.png',))
            finally:
                os.close(fd)

    def test_absolute_intake_rejects_symlink_ancestor(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/'real').mkdir()
            (root/'real/package').mkdir()
            (root/'alias').symlink_to(root/'real', target_is_directory=True)
            with self.assertRaises(OSError):
                M.open_directory(root/'alias/package')
