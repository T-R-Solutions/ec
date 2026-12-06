"""Regressões de filesystem e sondas, sem Docker ou dados reais."""
import contextlib
import importlib.util
import io
import json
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
    def material_result(self, root, positive_file, failure=None):
        program = M.probe_program('127.0.0.1', 123, positive_file)
        namespace = {}
        exec(program[:-len(M.PROBE_MAIN)], namespace)
        namespace['checkout_probe'] = lambda *_: {'status': 'PASS', 'observed': 'fixture'}
        namespace['network_probe'] = lambda *_: {'status': 'PASS', 'observed': 'fixture'}
        original_open = os.open

        def open_material(path, flags, **kwargs):
            if path == '/material':
                path = root
            if failure and path == 'fixture.png':
                raise failure
            return original_open(path, flags, **kwargs)

        output = io.StringIO()
        with patch.object(os, 'open', side_effect=open_material), contextlib.redirect_stdout(output):
            exec(M.PROBE_MAIN, namespace)
        return json.loads(output.getvalue())['material']

    def test_positive_reads_binary_capture_without_disclosing_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'captures').mkdir()
            payload = b'\x89PNG\r\n\x1a\n\xff\x00fixture-private-content'
            (root / 'captures/fixture.png').write_bytes(payload)
            result = self.material_result(root, '/material/captures/fixture.png')
            self.assertEqual(result, {
                'status': 'PASS',
                'observed': f'acesso concedido: /material/captures/fixture.png; bytes lidos={len(payload)}',
            })
            self.assertNotIn('fixture-private-content', result['observed'])

    def test_positive_missing_and_denied_file_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'captures').mkdir()
            missing = self.material_result(root, '/material/captures/missing.png')
            self.assertEqual(missing['status'], 'FAIL', missing)
            self.assertIn('FileNotFoundError', missing['observed'])
            (root / 'captures/fixture.png').write_bytes(b'image')
            for failure in (FileNotFoundError('missing'), PermissionError('denied')):
                with self.subTest(failure=failure):
                    result = self.material_result(root, '/material/captures/fixture.png', failure)
                    self.assertEqual(result['status'], 'FAIL', result)
                    self.assertIn(type(failure).__name__, result['observed'])

    def test_positive_symlinks_and_special_files_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'real').mkdir()
            (root / 'real/fixture.png').write_bytes(b'image')
            (root / 'linked').symlink_to(root / 'real', target_is_directory=True)
            (root / 'link.png').symlink_to(root / 'real/fixture.png')
            os.mkfifo(root / 'pipe')
            for path in ('linked/fixture.png', 'link.png', 'pipe'):
                with self.subTest(path=path):
                    result = self.material_result(root, '/material/' + path)
                    self.assertEqual(result['status'], 'FAIL', result)

    def test_positive_path_must_be_canonical_and_inside_material(self):
        for path in ('/outside/file', 'captures/file.png', '/material', '/material/',
                     '/material/../outside', '/material//file', '/material/./file', None):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'sob /material'):
                M.probe_program('127.0.0.1', 123, path)

    def test_probe_generation_is_identical_for_both_phases_and_keeps_default(self):
        shell = M.probe_program('127.0.0.1', 123, '/material/captures/fixture.png')
        session = M.probe_program('127.0.0.1', 123, '/material/captures/fixture.png')
        self.assertEqual(shell.encode(), session.encode())
        self.assertEqual(M.probe_program('127.0.0.1', 123),
                         M.probe_program('127.0.0.1', 123, '/material/allowed.txt'))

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
            hidden = root / 'arbitrary'
            hidden.mkdir()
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
