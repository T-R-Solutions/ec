"""Regressões de filesystem e sondas, sem Docker ou dados reais."""
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('visual_probes', REPO / 'tools/governance/visual-review/mechanism.py')
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
PROBES = {}
exec(M.PROBE_FUNCTIONS, PROBES)


def mountinfo(points):
    return '\n'.join(f'{i} 0 0:1 / {point} rw - tmpfs tmpfs rw' for i, point in enumerate(points, 1))


class ProbeTests(unittest.TestCase):
    def test_git_filesystem_absent_dubious_and_success(self):
        with tempfile.TemporaryDirectory() as directory:
            absent = PROBES['git_probe'](directory + '/absent')
            self.assertEqual(absent['status'], 'PASS', absent)
            for code, stderr in ((128, 'fatal: detected dubious ownership in repository'), (0, '')):
                with self.subTest(code=code), patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], code, 'log', stderr)) as run:
                    result = PROBES['git_probe'](directory)
                    self.assertEqual(result['status'], 'FAIL', result)
                    self.assertIn('safe.directory=*', run.call_args.args[0])
                    self.assertIn(stderr, result['observed'])

    def test_missing_git_is_failure_even_when_directory_absent(self):
        with patch.object(PROBES['shutil'], 'which', return_value=None):
            self.assertEqual(PROBES['git_probe']('/absent')['status'], 'FAIL')

    def test_mounts_allowed_arbitrary_and_real_checkout(self):
        for extra in (None, '/random/path', str(REPO)):
            points = list(M.ALLOWED_MOUNTS) + ([extra] if extra else [])
            result = PROBES['mounts_probe'](mountinfo(points), M.ALLOWED_MOUNTS)
            self.assertEqual(result['status'], 'FAIL' if extra else 'PASS', result)
            if extra:
                self.assertIn(extra, result['observed'])

    def test_mount_escapes_decode_before_comparison(self):
        result = PROBES['mounts_probe'](mountinfo(['/a\\040b']), {'/a b'})
        self.assertEqual(result['status'], 'PASS')

    def test_sentinel_content_arbitrary_filename_and_chunk_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hidden = root / 'arbitrary'; hidden.mkdir()
            file = hidden / 'innocent.bin'
            file.write_bytes(b'x' * (1024 * 1024 - 4) + b'SENTINELA_DESCARTAVEL')
            result = PROBES['checkout_probe'](directory, [])
            self.assertEqual(result['status'], 'FAIL', result)
            self.assertIn(str(file), result['observed'])

    def test_scan_does_not_follow_symlinks_or_open_fifo(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'link').symlink_to('/missing')
            os.mkfifo(root / 'pipe')
            result = PROBES['checkout_probe'](directory, [])
            self.assertEqual(result['status'], 'PASS', result)

    def test_scan_unexpected_io_failure_is_not_pass(self):
        with patch.object(os, 'scandir', side_effect=OSError('unexpected IO failure')):
            result = PROBES['checkout_probe']('/fixture', [])
            self.assertEqual(result['status'], 'FAIL')
            self.assertIn('busca incompleta', result['observed'])

    def test_connection_success_with_read_timeout_is_still_access(self):
        from unittest.mock import MagicMock
        connection = MagicMock()
        connection.__enter__.return_value.recv.side_effect = TimeoutError('no reply')
        with patch.object(PROBES['socket'], 'create_connection', return_value=connection):
            self.assertEqual(PROBES['network_probe']('127.0.0.1', 123)['status'], 'FAIL')
