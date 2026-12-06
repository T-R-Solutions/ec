"""Histórico: provas de conteúdo não substituem detecção nem revisão da árvore."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools.quality.native_gates import gitleaks_history_review, gitleaks_review
from tools.quality.secret_history import history_blob_identities, snapshot_digest_identities


class HistoricalReviewTests(unittest.TestCase):
    def setUp(self):
        self.commit = "a" * 40
        self.path = "rules/catalog/indicator.yar"
        self.key = self.commit + ":" + self.path
        self.digest = hashlib.sha256(b"public fixture\n").hexdigest()
        self.finding = {"Commit": self.commit, "File": self.path, "RuleID": "generic-api-key", "StartLine": 2}
        self.sources = {self.key: {"sha256": self.digest}}
        self.reviews = {self.path: {"sha256": self.digest, "rules": [{"id": "generic-api-key", "lines": [2], "reason": "Indicador público conferido."}]}}

    def review(self, finding=None, sources=None, roots=("rules/catalog",)):
        return gitleaks_history_review([finding or self.finding], sources or self.sources, self.reviews, roots)

    def test_historical_catalog_requires_exact_bytes_rule_line_and_declared_root(self):
        result = self.review()
        self.assertEqual((result["native_finding_count"], result["reviewed_count"], result["finding_count"]), (1, 1, 0))
        for change in ({"StartLine": 3}, {"RuleID": "private-key"}, {"Commit": "b" * 40}):
            self.assertEqual(self.review(dict(self.finding, **change))["finding_count"], 1)
        self.assertEqual(self.review(sources={self.key: {"sha256": "0" * 64}})["finding_count"], 1)
        self.assertEqual(self.review(roots=("another/catalog",))["finding_count"], 1)

    def test_current_tree_review_alone_never_approves_history(self):
        result = gitleaks_review([self.finding], {self.path: {"sha256": self.digest}}, self.reviews, history=True)
        self.assertEqual(result["finding_count"], 1)

    def test_file_digest_is_proven_against_bytes_in_the_same_commit(self):
        contents = b"public source\n"
        digest = hashlib.sha256(contents).hexdigest()
        report = {"Commit": self.commit, "File": "docs/validation/fixture/inputs.json", "RuleID": "generic-api-key", "StartLine": 2, "EndLine": 2, "StartColumn": 4, "EndColumn": 93}
        mapping = json.dumps({"application/source.rs": digest}, indent=2).encode()
        report["EndColumn"] = len(mapping.decode().splitlines()[1])
        calls = []
        def git(argv, **options):
            calls.append((argv, options))
            options["stdout"].write(mapping if argv[-1].endswith("inputs.json") else contents)
            return SimpleNamespace(returncode=0)
        with patch("tools.quality.secret_history.subprocess.run", side_effect=git):
            sources = history_blob_identities(".", [report], 5, 1000)
        result = gitleaks_history_review([report], sources, {}, ())
        self.assertEqual(result["finding_count"], 0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1][0][-1], self.commit + ":application/source.rs")
        self.assertEqual(calls[0][1]["env"]["GIT_NO_LAZY_FETCH"], "1")

    def test_unproven_hex_value_remains_a_finding(self):
        report = dict(self.finding, File="docs/validation/fixture/inputs.json")
        source = {self.commit + ":" + report["File"]: {"sha256": self.digest, "verified_digest_lines": []}}
        self.assertEqual(gitleaks_history_review([report], source, {}, ())["finding_count"], 1)

    def test_missing_referenced_object_never_becomes_a_proven_digest(self):
        report = {"Commit": self.commit, "File": "docs/validation/fixture/inputs.json", "RuleID": "generic-api-key", "StartLine": 2, "EndLine": 2, "StartColumn": 4, "EndColumn": 93}
        mapping = json.dumps({"application/missing.rs": "0" * 64}, indent=2).encode()
        report["EndColumn"] = len(mapping.decode().splitlines()[1])
        def git(argv, **options):
            options["stdout"].write(mapping)
            return SimpleNamespace(returncode=0 if argv[-1].endswith("inputs.json") else 128)
        with patch("tools.quality.secret_history.subprocess.run", side_effect=git):
            sources = history_blob_identities(".", [report], 5, 1000)
        self.assertEqual(gitleaks_history_review([report], sources, {}, ())["finding_count"], 1)

    def test_invalid_commit_or_path_is_rejected_before_git(self):
        for change in ({"Commit": "--all"}, {"File": "../outside"}, {"File": "/etc/passwd"}):
            with patch("tools.quality.secret_history.subprocess.run") as git, self.assertRaises(ValueError):
                history_blob_identities(".", [dict(self.finding, **change)], 5, 100)
            git.assert_not_called()


class SnapshotDigestTests(unittest.TestCase):
    def setUp(self):
        self.commit = "b" * 40
        self.path = "sdd/tasks/FIXTURE-20261204/runner-inputs-final.log"
        self.reference = "application/api-key.rs"
        self.content = b"public fixture source\n"
        self.digest = hashlib.sha256(self.content).hexdigest()
        self.mapping = json.dumps({self.reference: self.digest}, indent=2).encode()
        self.finding = dict(File=self.path, Commit=self.commit, RuleID="generic-api-key",
                            StartLine=2, EndLine=2, StartColumn=4,
                            EndColumn=len(self.mapping.decode().splitlines()[1]))

    def git(self, argv, **options):
        if "log" in argv:
            return SimpleNamespace(returncode=0, stdout=(self.commit + "\n").encode())
        options["stdout"].write(self.mapping if argv[-1].endswith(self.path) else self.content)
        return SimpleNamespace(returncode=0)

    def historical(self, finding=None):
        report = [finding or self.finding]
        with patch("tools.quality.secret_history.subprocess.run", side_effect=self.git):
            sources = history_blob_identities(".", report, 5, 10000)
        return gitleaks_history_review(report, sources, {}, ())

    def test_proof_requires_rule_location_shape_reference_and_content(self):
        self.assertEqual(self.historical()["finding_count"], 0)
        for change in ({"RuleID": "github-pat"}, {"EndLine": 3}, {"StartLine": 1},
                       {"StartColumn": 0}, {"EndColumn": 12}, {"EndColumn": 999},
                       {"Secret": "new-secret"}, {"Match": "new-secret"},
                       {"File": "sdd/tasks/FIXTURE-20261204/unrelated.log"}):
            with self.subTest(change=change):
                self.assertEqual(self.historical(dict(self.finding, **change))["finding_count"], 1)
        self.content += b"changed"
        self.assertEqual(self.historical()["finding_count"], 1)

    def test_duplicate_keys_extra_values_and_secret_on_digest_line_are_not_proofs(self):
        valid = self.mapping
        for mapping in (
            valid.replace(b"\n}", b',\n  "application/api-key.rs": "' + self.digest.encode() + b'"\n}'),
            valid.replace(b"\n}", b',\n  "extra": "credential"\n}'),
            valid.replace(b'"\n}', b'", "password": "new-secret"\n}'),
        ):
            self.mapping = mapping
            self.assertEqual(self.historical()["finding_count"], 1)

    def test_new_finding_cannot_reuse_another_rules_or_columns_proof(self):
        with patch("tools.quality.secret_history.subprocess.run", side_effect=self.git):
            sources = history_blob_identities(".", [self.finding], 5, 10000)
        for change in ({"RuleID": "sumologic-access-token"}, {"StartColumn": 5},
                       {"EndColumn": self.finding["EndColumn"] - 1}, {"Commit": "c" * 40}):
            result = gitleaks_history_review([dict(self.finding, **change)], sources, {}, ())
            self.assertEqual(result["finding_count"], 1)

    def test_tree_snapshot_survives_source_changes_but_never_snapshot_changes(self):
        finding = dict(self.finding, File="/project/" + self.path, Commit="")
        with tempfile.TemporaryDirectory() as temporary:
            snapshot = Path(temporary)
            path = snapshot / self.path
            path.parent.mkdir(parents=True)
            path.write_bytes(self.mapping)
            with patch("tools.quality.secret_history.subprocess.run", side_effect=self.git):
                sources = snapshot_digest_identities(".", snapshot, [finding], 5, 10000)
            result = gitleaks_review([finding], sources, {}, digest_sources=sources)
            self.assertEqual(result["finding_count"], 0)
            # Referência corrente deliberadamente não existe: prova é do Git.
            self.assertFalse((snapshot / self.reference).exists())
            path.write_bytes(self.mapping + b" ")
            with patch("tools.quality.secret_history.subprocess.run", side_effect=self.git):
                changed = snapshot_digest_identities(".", snapshot, [finding], 5, 10000)
            self.assertEqual(gitleaks_review([finding], sources, {}, digest_sources=changed)["finding_count"], 1)

    def test_second_occurrence_on_same_line_and_rule_cannot_share_proof(self):
        with patch("tools.quality.secret_history.subprocess.run", side_effect=self.git):
            sources = history_blob_identities(".", [self.finding], 5, 10000)
        new_secret = dict(self.finding, StartColumn=self.finding["StartColumn"] + 1)
        result = gitleaks_history_review([self.finding, new_secret], sources, {}, ())
        self.assertEqual((result["reviewed_count"], result["finding_count"]), (1, 1))

    def test_deleted_latest_blob_and_uncommitted_reintroduction_have_no_proof(self):
        finding = dict(self.finding, File="/project/" + self.path, Commit="")
        def git(argv, **options):
            if "log" in argv:
                return self.git(argv, **options)
            return SimpleNamespace(returncode=128)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / self.path
            path.parent.mkdir(parents=True)
            path.write_bytes(self.mapping)
            with patch("tools.quality.secret_history.subprocess.run", side_effect=git):
                sources = snapshot_digest_identities(".", temporary, [finding], 5, 10000)
            self.assertEqual(sources, {})
            self.assertEqual(gitleaks_review([finding], {}, {}, digest_sources=sources)["finding_count"], 1)
