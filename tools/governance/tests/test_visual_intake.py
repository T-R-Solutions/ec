"""Ensaios descartáveis da contenção de caminhos da autoridade, sem privilégios."""
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('visual_review_mechanism', REPO / 'tools/governance/visual-review/mechanism.py')
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


class IntakeTests(unittest.TestCase):
    def test_parent_replaced_by_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); package = root/'package'; package.mkdir()
            captures = package/'captures'; captures.mkdir()
            (captures/'image.png').write_bytes(b'allowed')
            outside = root/'outside'; outside.mkdir(); (outside/'image.png').write_bytes(b'forbidden')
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
            root = Path(temp); os.mkfifo(root/'image.png')
            fd = M.open_directory(root)
            try:
                with self.assertRaisesRegex(M.G.GateError, 'não regular'):
                    M.read_package_file(fd, ('image.png',))
            finally:
                os.close(fd)

    def test_absolute_intake_rejects_symlink_ancestor(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root/'real').mkdir(); (root/'real/package').mkdir()
            (root/'alias').symlink_to(root/'real', target_is_directory=True)
            with self.assertRaises(OSError):
                M.open_directory(root/'alias/package')
