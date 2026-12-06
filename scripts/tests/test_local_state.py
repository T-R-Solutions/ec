"""Retenção por datas; casos escritos, executados somente pela suíte autorizada."""

import errno
import importlib.util
import json
import os
import shutil
import tempfile
import unittest.mock
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "local_state", Path(__file__).parents[1] / "local-state.py"
)
STATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STATE)


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def day(self, date):
        day = STATE.prepare_logs(self.root, date)
        (day / "tool.log").write_bytes(b"raw\x00\xff")
        return day

    def test_third_date_expires_only_oldest_and_same_day_preserves_bytes(self):
        first = self.day("2026-11-09")
        second = self.day("2026-11-10")
        STATE.prepare_logs(self.root, "2026-11-10")
        self.assertEqual((second / "tool.log").read_bytes(), b"raw\x00\xff")
        self.day("2026-11-11")
        self.assertFalse(first.exists())
        self.assertEqual(
            sorted(p.name for p in second.parent.iterdir()), ["2026-11-10", "2026-11-11"]
        )
        self.assertEqual((second / "tool.log").read_bytes(), b"raw\x00\xff")

    def test_clock_rollback_does_not_delete(self):
        day = self.day("2026-11-11")
        with self.assertRaises(ValueError):
            STATE.prepare_logs(self.root, "2026-11-10")
        self.assertTrue((day / "tool.log").exists())

    def test_symlink_date_and_unexpected_content_fail_before_deletion(self):
        old = self.day("2026-11-09")
        outside = self.root / "outside"
        outside.mkdir()
        (old.parent / "2026-11-10").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            STATE.prepare_logs(self.root, "2026-11-11")
        self.assertTrue((old / "tool.log").exists())
        (old.parent / "2026-11-10").unlink()
        (old / "backup.zip").write_bytes(b"not a log")
        with self.assertRaises(ValueError):
            STATE.prepare_logs(self.root, "2026-11-11")
        self.assertTrue((old / "backup.zip").exists())

    def test_finish_discards_artifacts_and_preserves_tool_logs(self):
        with unittest.mock.patch.object(STATE.secrets, "token_hex", return_value="example"):
            workspace = STATE.create_workspace(self.root)
        task = workspace / "00-scripts-ruff"
        step = task / "00-ruff"
        step.mkdir(parents=True)
        (step / "stdout.log").write_bytes(b"raw\x00\xff")
        (step / "native.json.log").write_text('{"results":[{"test_id":"B101","line_number":8}]}')
        (step / "artifact.zip").write_bytes(b"discard")
        (task / "codeql-server-dependencies.json").write_text(
            '{"registry/source":{"sha256":"fixture"}}'
        )
        (task / "codeql-server-storage.log").write_bytes(b'{"cleanup":"removed"}\n')
        codeql = task / "codeql"
        codeql.mkdir()
        (codeql / "server-cargo.stderr.log").write_bytes(b"cargo stderr\x00\xff")
        status = b'{"returncode":101,"critical":true}\n'
        (codeql / "server-cargo.stderr.status.jsonl").write_bytes(status)
        (workspace / "results.json").write_text('{"complete":false}')
        integration = workspace / "01-integration-publication_http"
        integration.mkdir()
        (integration / "result.json").write_text('{"state":"error","returncode":17}')
        log_dir = STATE.prepare_logs(self.root)
        STATE.finish(self.root, workspace, log_dir, 2)
        self.assertFalse(workspace.exists())
        self.assertEqual(
            (log_dir / "run-example-00-scripts-ruff-00-ruff.stdout.log").read_bytes(),
            b"raw\x00\xff",
        )
        self.assertIn(
            "B101", (log_dir / "run-example-00-scripts-ruff-00-ruff.native.json.log").read_text()
        )
        self.assertTrue(
            (log_dir / "run-example-00-scripts-ruff.codeql-server-dependencies.log").is_file()
        )
        self.assertEqual(
            (log_dir / "run-example-00-scripts-ruff.server-cargo.stderr.log").read_bytes(),
            b"cargo stderr\x00\xff",
        )
        self.assertEqual(
            (
                log_dir / "run-example-00-scripts-ruff.server-cargo.stderr.status.jsonl.log"
            ).read_bytes(),
            status,
        )
        STATE.prepare_logs(self.root)
        self.assertEqual(
            (log_dir / "run-example-01-integration-publication_http.result.log").read_text(),
            '{"state":"error","returncode":17}',
        )
        self.assertEqual(
            (log_dir / "run-example-00-scripts-ruff.codeql-server-storage.log").read_bytes(),
            b'{"cleanup":"removed"}\n',
        )
        self.assertTrue(all(p.suffix == ".log" and p.is_file() for p in log_dir.iterdir()))
        self.assertEqual((log_dir / "run-example-automate.exit.log").stat().st_mode & 0o777, 0o600)

    def test_finish_rejects_external_workspace(self):
        parent = STATE.runtime_directory(self.root)
        self.addCleanup(shutil.rmtree, parent)
        external = self.root / "run-example"
        external.mkdir()
        with self.assertRaises(ValueError):
            STATE.finish(self.root, external, STATE.prepare_logs(self.root), 0)
        self.assertTrue(external.exists())

    def test_lock_descriptor_required(self):
        parent = STATE.runtime_directory(self.root)
        self.addCleanup(shutil.rmtree, parent)
        with self.assertRaises(ValueError):
            STATE.require_lock(self.root, None)
        with (parent / "workspace.lock").open("r+") as stream:
            STATE.require_lock(self.root, stream.fileno())
        self.assertEqual(os.stat(parent).st_mode & 0o777, 0o700)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.log_dir = STATE.prepare_logs(self.root)

    def workspace(self, complete=True):
        workspace = STATE.create_workspace(self.root)
        (workspace / "results.json").write_text(json.dumps({
            "complete": complete, "exit_code": 0, "results": [], "changed_inputs": ["fixture"]
        }))
        (workspace / "inputs.json").write_text('{"README.md":"hash"}')
        (workspace / "inputs-after.json").write_text('{"README.md":"hash"}')
        (workspace / "artifact.bin").write_bytes(b"preserve")
        return workspace

    def aggregate(self, workspace):
        return self.log_dir / f"{workspace.name}-automate.results.log"

    def test_workspace_uses_private_project_storage_and_accepts_existing_cache_modes(self):
        cache = self.root / ".cache/ec"
        cache.mkdir(parents=True, mode=0o755)
        cache.chmod(0o755)
        workspace = self.workspace()
        self.assertEqual(workspace.parent, cache / "automation-runtime")
        self.assertEqual(workspace.stat().st_mode & 0o777, 0o700)
        self.assertEqual(workspace.parent.stat().st_mode & 0o777, 0o700)
        marker = workspace / ".automation-workspace.json"
        self.assertEqual(marker.stat().st_mode & 0o777, 0o600)
        binding = json.loads(marker.read_text())
        self.assertEqual(binding["inode"], workspace.stat().st_ino)
        self.assertEqual(binding["root"], str(self.root))
        self.assertEqual(cache.stat().st_mode & 0o777, 0o755)

    def test_success_and_task_failure_remove_only_owned_workspace(self):
        for code in (0, 1, 2, 3):
            with self.subTest(exit_code=code):
                workspace = self.workspace()
                other = STATE.create_workspace(self.root)
                STATE.finish(self.root, workspace, self.log_dir, code)
                self.assertFalse(workspace.exists())
                self.assertTrue(other.exists())
                result = json.loads(self.aggregate(workspace).read_text())
                self.assertEqual(result["complete"], code == 0)
                self.assertEqual(result["exit_code"], code)
                self.assertEqual(result["changed_inputs"], ["fixture"])

    def test_invalid_cache_symlink_owner_or_runtime_mode_is_rejected(self):
        outside = self.root / "outside"
        outside.mkdir()
        cache = self.root / ".cache"
        cache.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(OSError):
            STATE.create_workspace(self.root)
        self.assertEqual(list(outside.iterdir()), [])
        cache.unlink()
        STATE.automation_directory(self.root).chmod(0o755)
        with self.assertRaises(ValueError):
            STATE.create_workspace(self.root)
        (cache / "ec/automation-runtime").chmod(0o700)
        original = STATE.os.fstat
        def foreign_cache(fd):
            info = original(fd)
            if info.st_ino == cache.stat().st_ino:
                values = list(info)
                values[4] = os.getuid() + 1
                return os.stat_result(values)
            return info
        with unittest.mock.patch.object(STATE.os, "fstat", side_effect=foreign_cache):
            with self.assertRaises(ValueError):
                STATE.create_workspace(self.root)

    def test_finish_rejects_symlink_mode_binding_and_replaced_inode_without_removal(self):
        for mutation in ("symlink", "mode", "binding", "inode", "marker-symlink", "marker-fifo", "marker-mode", "owner"):
            with self.subTest(mutation=mutation):
                workspace = self.workspace()
                marker = workspace / ".automation-workspace.json"
                if mutation == "symlink":
                    saved = workspace.with_name(workspace.name + "saved")
                    workspace.rename(saved)
                    workspace.symlink_to(saved, target_is_directory=True)
                elif mutation == "mode":
                    workspace.chmod(0o755)
                elif mutation == "binding":
                    data = json.loads(marker.read_text())
                    data["root"] = str(self.root / "different")
                    marker.write_text(json.dumps(data))
                elif mutation == "inode":
                    saved = workspace.with_name(workspace.name + "saved")
                    workspace.rename(saved)
                    shutil.copytree(saved, workspace)
                elif mutation == "marker-symlink":
                    marker.rename(workspace / "saved-marker")
                    marker.symlink_to(workspace / "saved-marker")
                elif mutation == "marker-fifo":
                    marker.unlink()
                    os.mkfifo(marker)
                elif mutation == "marker-mode":
                    marker.chmod(0o644)
                context = unittest.mock.patch.object(STATE.os, "getuid", return_value=os.getuid() + 1) if mutation == "owner" else unittest.mock.patch.object(STATE.os, "getuid", return_value=os.getuid())
                with context, self.assertRaises((OSError, ValueError)):
                    STATE.finish(self.root, workspace, self.log_dir, 0)
                self.assertTrue(workspace.exists())
                self.assertTrue((workspace / "artifact.bin").exists())
                self.assertFalse(self.aggregate(workspace).exists())

    def test_export_edquot_after_partial_exports_preserves_run_and_never_publishes_success(self):
        for fail_at in (2, 3, 4):
            with self.subTest(fail_at=fail_at):
                workspace = self.workspace()
                write = STATE.write_bytes
                calls = 0
                def quota(*args, fail_at=fail_at, write=write):
                    nonlocal calls
                    calls += 1
                    if calls == fail_at:
                        # Simular inclusive dados completos antes de close falhar.
                        write(*args)
                        raise OSError(errno.EDQUOT, "quota fixture")
                    return write(*args)
                with unittest.mock.patch.object(STATE, "write_bytes", side_effect=quota):
                    with self.assertRaises(OSError):
                        STATE.finish(self.root, workspace, self.log_dir, 0)
                self.assertTrue((workspace / "artifact.bin").exists())
                self.assertTrue((workspace / "results.json").exists())
                aggregate = self.aggregate(workspace)
                if aggregate.exists() and aggregate.stat().st_size:
                    self.assertFalse(json.loads(aggregate.read_text())["complete"])
                receipt = self.log_dir / f"{workspace.name}-automate.exit.log"
                if receipt.exists() and receipt.stat().st_size:
                    self.assertEqual(json.loads(receipt.read_text())["exit_code"], 2)
                    self.assertEqual(json.loads(receipt.read_text())["intermediate_artifacts"], "remaining")

    def test_repeated_quota_failure_cannot_leave_approved_final_receipts(self):
        workspace = self.workspace()
        write = STATE.write_bytes
        calls = 0
        def quota(stream, data):
            nonlocal calls
            calls += 1
            if calls >= 3:
                # Primeira falha após agregado completo; diagnóstico também falha.
                if calls == 3:
                    write(stream, data)
                raise OSError(errno.EDQUOT, "persistent quota fixture")
            return write(stream, data)
        with unittest.mock.patch.object(STATE, "write_bytes", side_effect=quota):
            with self.assertRaises(OSError):
                STATE.finish(self.root, workspace, self.log_dir, 0)
        self.assertTrue((workspace / "artifact.bin").exists())
        self.assertEqual(self.aggregate(workspace).read_bytes(), b"")
        receipt = self.log_dir / f"{workspace.name}-automate.exit.log"
        self.assertEqual(receipt.read_bytes(), b"")

    def test_creation_marker_failure_preserves_diagnostic_directory(self):
        with unittest.mock.patch.object(STATE, "write_log", side_effect=OSError(errno.EDQUOT, "marker quota")):
            with self.assertRaises(OSError):
                STATE.create_workspace(self.root)
        runs = list(STATE.automation_directory(self.root).iterdir())
        self.assertEqual(len(runs), 1)
        self.assertTrue(runs[0].is_dir())
        with self.assertRaises(OSError):
            STATE.finish(self.root, runs[0], self.log_dir, 0)
        self.assertTrue(runs[0].exists())

    def test_cleanup_failure_publishes_conservative_aggregate_and_preserves_workspace(self):
        workspace = self.workspace()
        with unittest.mock.patch.object(STATE.shutil, "rmtree", side_effect=OSError("cleanup fixture")):
            with self.assertRaises(OSError):
                STATE.finish(self.root, workspace, self.log_dir, 0)
        self.assertTrue((workspace / "artifact.bin").exists())
        result = json.loads(self.aggregate(workspace).read_text())
        self.assertFalse(result["complete"])
        self.assertEqual(result["exit_code"], 2)

    def test_inode_replacement_during_export_is_preserved(self):
        workspace = self.workspace()
        saved = workspace.with_name(workspace.name + "saved")
        write = STATE.write_log
        swapped = False
        def swap(*args):
            nonlocal swapped
            if not swapped:
                workspace.rename(saved)
                shutil.copytree(saved, workspace)
                swapped = True
            return write(*args)
        with unittest.mock.patch.object(STATE, "write_log", side_effect=swap):
            with self.assertRaises(ValueError):
                STATE.finish(self.root, workspace, self.log_dir, 0)
        self.assertTrue((workspace / "artifact.bin").exists())
        self.assertTrue((saved / "artifact.bin").exists())
        self.assertFalse(json.loads(self.aggregate(workspace).read_text())["complete"])
