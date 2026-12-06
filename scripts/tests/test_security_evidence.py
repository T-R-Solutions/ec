"""Regressões de falso verde e triagem vinculada ao conteúdo das fontes."""

import copy
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools.quality.native_gates import bandit_review, gitleaks_review
from tools.quality.sarif_report import (
    build_occurrence_review,
    evaluate,
    review_occurrences,
    source_path,
)


def sarif_fixture():
    return {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "CodeQL",
                        "rules": [{"id": "security"}],
                        "notifications": [{"id": "rust/diagnostics/successfully-extracted-files"}],
                    }
                },
                "results": [],
                "artifacts": [{"location": {"uri": "src/lib.rs"}}],
                "invocations": [
                    {
                        "executionSuccessful": True,
                        "toolExecutionNotifications": [
                            {
                                "descriptor": {
                                    "id": "rust/diagnostics/successfully-extracted-files",
                                    "index": 0,
                                },
                                "level": "none",
                                "locations": [
                                    {
                                        "physicalLocation": {
                                            "artifactLocation": {"uri": "src/lib.rs"}
                                        }
                                    }
                                ],
                            }
                        ],
                    }
                ],
                "properties": {
                    "metricResults": [
                        {
                            "ruleId": "rust/summary/number-of-files-extracted-with-errors",
                            "value": 0,
                        },
                        {
                            "ruleId": "rust/summary/number-of-successfully-extracted-files",
                            "value": 1,
                        },
                    ]
                },
            }
        ],
    }


class CodeQLOccurrenceTests(unittest.TestCase):
    def setUp(self):
        self.project = dict(name="server", source="application/agents", language="rust",
                            suite="scripts/rules/codeql/rust.qls")
        self.report = sarif_fixture()
        self.sources = {
            "application/agents/src/lib.rs": {"sha256": "a" * 64},
            "application/agents/src/related.rs": {"sha256": "b" * 64},
            "application/agents/src/other.rs": {"sha256": "c" * 64},
        }
        self.execution = dict(tool="codeql", outcome="native", native_exit_code=0,
                              returncode=0, cleanup="removed", maintenance=False,
                              image="sha256:" + "d" * 64, version="1.0")
        run = self.report["runs"][0]
        run["invocations"][0]["toolExecutionNotifications"][0]["locations"] = [
            {"physicalLocation": {"artifactLocation": {"uri": path}}} for path in self.sources]
        run["properties"]["metricResults"][1]["value"] = len(self.sources)
        run["tool"]["driver"]["semanticVersion"] = "1.0"
        run["artifacts"].append({"location": {"uri": "src/related.rs", "index": 1}})
        run["tool"]["driver"]["rules"].append({"id": "other"})
        result = {
            "ruleId": "security", "ruleIndex": 0, "rule": {"id": "security", "index": 0},
            "message": {"text": "observed"}, "level": "warning",
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": "src/lib.rs", "index": 0},
                "region": {"startLine": 1, "startColumn": 2, "endLine": 3,
                           "endColumn": 4, "byteOffset": 5, "byteLength": 6,
                           "charOffset": 7, "charLength": 8},
                "contextRegion": {"startLine": 1, "endLine": 4}}}],
            "relatedLocations": [{"id": 1, "physicalLocation": {
                "artifactLocation": {"index": 1}, "region": {"startLine": 8}}}],
            "properties": {"proof": "present"}, "partialFingerprints": {"line": "observed"},
        }
        result["codeFlows"] = [{"threadFlows": [{"locations": [
            {"location": copy.deepcopy(result["relatedLocations"][0])}]}]}]
        result["stacks"] = [{"frames": [{"location": copy.deepcopy(result["locations"][0])}]}]
        run["results"] = [result]
        self.review = self.candidate()

    def candidate(self, **kwargs):
        return build_occurrence_review(
            self.report["runs"][0], self.report["runs"][0]["results"][0], self.project,
            self.sources, list(self.sources), "e" * 64, self.execution,
            disposition="context-reviewed", reason="Individual fixture analysis.", **kwargs)

    def classify(self, reviews=None):
        return review_occurrences(
            self.report, self.project, self.sources, list(self.sources), "e" * 64,
            self.execution, [self.review] if reviews is None else reviews)

    def test_exact_review_retains_raw_and_does_not_change_evaluate(self):
        before = json.dumps(self.report, sort_keys=True)
        outcome = self.classify()
        self.assertEqual((outcome["state"], outcome["native_finding_count"],
                          outcome["reviewed_count"], outcome["finding_count"]), ("passed", 1, 1, 0))
        self.assertEqual(evaluate(self.report)["state"], "findings")
        self.assertEqual(json.dumps(self.report, sort_keys=True), before)
        self.assertEqual(outcome["reviewed"][0]["identity"]["sources"], [
            {"path": p, "sha256": self.sources[p]["sha256"]}
            for p in sorted(self.sources) if not p.endswith("other.rs")])
        region = outcome["reviewed"][0]["semantic_result"]["locations"][0]["physicalLocation"]["region"]
        self.assertEqual(region["byteLength"], 6)

    def test_every_semantic_result_change_remains_pending(self):
        mutations = [
            lambda r: r.update(message={"text": "changed"}),
            lambda r: r.update(level="error"),
            lambda r: r["locations"].append(copy.deepcopy(r["relatedLocations"][0])),
            lambda r: r["relatedLocations"][0].update(message={"text": "changed"}),
            lambda r: r["codeFlows"][0]["threadFlows"][0]["locations"][0].update(state={"x": 1}),
            lambda r: r["stacks"][0]["frames"][0].update(module="changed"),
            lambda r: r["properties"].update(proof="changed"),
            lambda r: r["partialFingerprints"].update(line="changed"),
            lambda r: r["locations"][0]["physicalLocation"]["contextRegion"].update(endLine=6),
            lambda r: r.update(ruleId="other", ruleIndex=1, rule={"id": "other", "index": 1}),
        ]
        for field in self.report["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"]:
            mutations.append(lambda r, f=field: r["locations"][0]["physicalLocation"]["region"].update({f: 20}))
        original = copy.deepcopy(self.report)
        for mutate in mutations:
            self.report = copy.deepcopy(original)
            mutate(self.report["runs"][0]["results"][0])
            with self.subTest(mutation=mutate):
                self.assertEqual(self.classify()["finding_count"], 1)

    def test_only_referred_source_changes_invalidate_review(self):
        for path in self.sources:
            old = self.sources[path]["sha256"]
            self.sources[path]["sha256"] = "f" * 64
            with self.subTest(path=path):
                self.assertEqual(self.classify()["reviewed_count"], int(path.endswith("other.rs")))
            self.sources[path]["sha256"] = old
        self.report["runs"][0]["results"][0].pop("codeFlows")
        self.report["runs"][0]["results"][0].pop("relatedLocations")
        self.assertEqual(self.classify()["finding_count"], 1)

    def test_artifact_and_rule_indices_are_local_references(self):
        run = self.report["runs"][0]
        def swap_indices(value):
            if isinstance(value, list):
                for item in value:
                    swap_indices(item)
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "artifactLocation" and "index" in item:
                        item["index"] = 1 - item["index"]
                    else:
                        swap_indices(item)
        run["artifacts"].reverse()
        for index, item in enumerate(run["artifacts"]):
            item["location"]["index"] = index
        swap_indices(run["results"])
        run["tool"]["driver"]["rules"].reverse()
        run["results"][0]["ruleIndex"] = 1
        run["results"][0]["rule"]["index"] = 1
        self.assertEqual(self.classify()["reviewed_count"], 1)
        run["results"][0]["locations"][0]["physicalLocation"]["artifactLocation"]["index"] = 0
        self.assertEqual(self.classify()["reviewed_count"], 0)

    def test_unrecognized_external_or_unselected_locations_fail_closed(self):
        original = copy.deepcopy(self.report)
        mutations = [
            lambda r: r["relatedLocations"].append({"opaque": "unknown"}),
            lambda r: r.update(codeFlows={}),
            lambda r: r.update(stacks={}),
            lambda r: r.update(graphTraversals=[{"runGraphIndex": 0}]),
            lambda r: r["codeFlows"][0]["threadFlows"][0]["locations"].append({"index": 0}),
            lambda r: r["stacks"][0]["frames"].append({"address": "unknown"}),
        ]
        for uri in ("https://example.org/a", "../outside.rs", "file:///etc/a", "src/lib.rs?x=1"):
            mutations.append(lambda r, uri=uri: r["locations"][0]["physicalLocation"].update(
                artifactLocation={"uri": uri}))
        mutations += [
            lambda r: r["locations"][0]["physicalLocation"].update(artifactLocation={"uri": "src/lib.rs", "uriBaseId": "unknown"}),
            lambda r: r["locations"][0]["physicalLocation"].update(artifactLocation={"index": 99}),
            lambda r: r["locations"][0]["physicalLocation"].update(artifactLocation={"uri": "src/absent.rs"}),
        ]
        for mutate in mutations:
            self.report = copy.deepcopy(original)
            mutate(self.report["runs"][0]["results"][0])
            with self.subTest(mutation=mutate):
                self.assertEqual(self.classify()["reviewed_count"], 0)
        self.report = original
        self.sources["application/agents/src/related.rs"].clear()
        self.assertEqual(self.classify()["reviewed_count"], 0)

    def test_tool_suite_query_and_target_bindings_are_exact(self):
        run = self.report["runs"][0]
        run["tool"]["driver"]["rules"][0]["properties"] = {"precision": "changed"}
        self.assertEqual(self.classify()["reviewed_count"], 0)
        run["tool"]["driver"]["rules"][0].pop("properties")
        run["tool"]["extensions"] = [{"name": "queries", "semanticVersion": "1"}]
        self.assertEqual(self.classify()["reviewed_count"], 0)
        run["tool"].pop("extensions")
        self.execution["image"] = "sha256:" + "f" * 64
        self.assertEqual(self.classify()["reviewed_count"], 0)
        self.execution["image"] = "sha256:" + "d" * 64
        outcome = review_occurrences(self.report, self.project, self.sources, list(self.sources),
                                     "f" * 64, self.execution, [self.review])
        self.assertEqual(outcome["reviewed_count"], 0)
        run["tool"]["driver"].pop("semanticVersion")
        self.assertEqual(self.classify()["reviewed_count"], 0)

    def test_healthy_global_metrics_do_not_enter_occurrence_identity(self):
        run = self.report["runs"][0]
        run["properties"]["metricResults"][1]["value"] += 10
        run["properties"]["metricResults"].append({"ruleId": "rust/summary/loc", "value": 99999})
        self.assertEqual(self.classify()["reviewed_count"], 1)
        run["results"].append(dict(copy.deepcopy(run["results"][0]), message={"text": "New finding"}))
        outcome = self.classify()
        self.assertEqual((outcome["reviewed_count"], outcome["finding_count"]), (1, 1))
        run["properties"]["metricResults"][0]["value"] = 1
        with self.assertRaises(ValueError):
            self.classify()

    def test_uri_bases_and_root_relative_locations_resolve_to_selected_entity(self):
        run = self.report["runs"][0]
        location = run["results"][0]["locations"][0]["physicalLocation"]["artifactLocation"]
        location.update(uri="src/lib.rs", uriBaseId="%SRCROOT%")
        self.assertEqual(self.classify()["reviewed_count"], 1)
        run["originalUriBaseIds"] = {"ROOT": {"uri": "file:///project/"},
                                     "SOURCE": {"uri": self.project["source"] + "/", "uriBaseId": "ROOT"}}
        location["uriBaseId"] = "SOURCE"
        self.assertEqual(self.classify()["reviewed_count"], 1)
        run["originalUriBaseIds"]["SOURCE"]["uri"] = "elsewhere/"
        self.assertEqual(self.classify()["reviewed_count"], 0)
        location.clear()
        location.update(uri="file:///project/src/lib.rs")
        self.assertEqual(self.classify()["reviewed_count"], 0)

    def test_rule_index_disagreement_and_target_or_receipt_version_changes(self):
        run = self.report["runs"][0]
        run["results"][0]["rule"]["index"] = 1
        self.assertEqual(self.classify()["reviewed_count"], 0)
        run["results"][0]["rule"]["index"] = 0
        self.execution["version"] = "2"
        run["tool"]["driver"]["semanticVersion"] = "2"
        self.assertEqual(self.classify()["reviewed_count"], 0)
        self.execution["version"] = "1.0"
        run["tool"]["driver"]["semanticVersion"] = "1.0"
        project = dict(self.project, name="agent")
        with self.assertRaises(ValueError):
            review_occurrences(self.report, project, self.sources, list(self.sources),
                               "e" * 64, self.execution, [self.review])
        self.assertEqual(review_occurrences(self.report, project, self.sources, list(self.sources),
                                           "e" * 64, self.execution, [])["reviewed_count"], 0)

    def test_candidate_requires_healthy_extraction_and_explicit_reason_and_disposition(self):
        self.report["runs"][0]["invocations"][0]["executionSuccessful"] = False
        with self.assertRaises(ValueError):
            self.candidate()
        self.report["runs"][0]["invocations"][0]["executionSuccessful"] = True
        for disposition, reason in (("context-reviewed", ""), ("approved", "A reason")):
            with self.subTest(disposition=disposition), self.assertRaises(ValueError):
                build_occurrence_review(self.report["runs"][0], self.report["runs"][0]["results"][0],
                                        self.project, self.sources, list(self.sources), "e" * 64,
                                        self.execution, disposition=disposition, reason=reason)

    def test_extra_duplicate_remains_pending_and_unused_review_stays_auditable(self):
        run = self.report["runs"][0]
        run["results"].append(copy.deepcopy(run["results"][0]))
        outcome = self.classify()
        self.assertEqual((outcome["native_finding_count"], outcome["reviewed_count"],
                          outcome["finding_count"]), (2, 1, 1))
        with self.assertRaises(ValueError):
            self.classify([self.review, self.review])
        run["results"] = []
        self.sources.pop("application/agents/src/lib.rs")
        self.sources.pop("application/agents/src/related.rs")
        outcome = self.classify()
        self.assertEqual(outcome["state"], "passed")
        self.assertEqual((outcome["native_finding_count"], outcome["reviewed_count"],
                          outcome["finding_count"]), (0, 0, 0))
        self.assertEqual(outcome["unused_reviews"], [self.review])
        self.assertEqual(outcome["unused_review_count"], 1)

    def test_review_cannot_accept_operational_failure(self):
        original = copy.deepcopy(self.report)
        for change in ("suppression", "warning", "extraction", "version", "receipt", "failed"):
            self.report = copy.deepcopy(original)
            execution = copy.deepcopy(self.execution)
            run = self.report["runs"][0]
            if change == "suppression":
                run["results"][0]["suppressions"] = [{"kind": "external"}]
            if change == "warning":
                run["invocations"][0]["toolExecutionNotifications"][0]["level"] = "warning"
            if change == "extraction":
                run["invocations"][0]["toolExecutionNotifications"] = []
            if change == "version":
                run["tool"]["driver"]["semanticVersion"] = "2"
            if change == "receipt":
                self.execution = {}
            if change == "failed":
                self.execution["native_exit_code"] = 1
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.classify()
            self.execution = execution


class SarifEvidenceTests(unittest.TestCase):
    def test_root_project_preserves_paths_and_rejects_external_locations(self):
        self.assertEqual(source_path("file:///project/tools/task.py", "."), "tools/task.py")
        self.assertEqual(source_path("tools/task.py", "."), "tools/task.py")
        for location in (
            "file:///etc/passwd",
            "https://example.org/task.py",
            "/project/tools/%2e%2e/task.py",
            "../task.py",
        ):
            with self.subTest(location=location), self.assertRaises(ValueError):
                source_path(location, ".")

    def test_effective_notification_level_and_overrides(self):
        for change, passes in [
            ("explicit-note", True),
            ("omitted", False),
            ("inherited-warning", False),
            ("inherited-note", True),
            ("override-warning", False),
            ("override-index", False),
            ("invalid", False),
        ]:
            report = sarif_fixture()
            run = report["runs"][0]
            invocation = run["invocations"][0]
            notification = invocation["toolExecutionNotifications"][0]
            if change == "explicit-note":
                notification["level"] = "note"
            else:
                notification.pop("level")
            if change.startswith("inherited") or change in ("override-warning", "override-index"):
                run["tool"]["driver"]["notifications"][0]["defaultConfiguration"] = {
                    "level": "note" if change != "inherited-warning" else "warning"
                }
            if change in ("override-warning", "override-index"):
                invocation["notificationConfigurationOverrides"] = [
                    {
                        "descriptor": {"id": notification["descriptor"]["id"]},
                        "configuration": {"level": "warning"},
                    }
                ]
            if change == "override-index":
                notification["descriptor"].pop("index")
                invocation["notificationConfigurationOverrides"][0]["descriptor"] = {"index": 0}
            if change == "invalid":
                notification["level"] = "unexpected"
            with self.subTest(change=change):
                if passes:
                    self.assertEqual(evaluate(report)["state"], "passed")
                else:
                    with self.assertRaises(ValueError):
                        evaluate(report)

    def test_artifacts_cannot_replace_healthy_extraction_or_metrics(self):
        good = sarif_fixture()
        args = (["application/agents/src/lib.rs"], "application/agents", "rust")
        self.assertEqual(evaluate(good, *args)["state"], "passed")
        for mutation in (
            "artifacts-only",
            "extraction-errors",
            "insufficient",
            "missing-metrics",
            "low-quality",
            "low-quality-note",
            "low-quality-index",
        ):
            report = copy.deepcopy(good)
            run = report["runs"][0]
            if mutation == "artifacts-only":
                run["invocations"][0]["toolExecutionNotifications"] = []
            elif mutation == "extraction-errors":
                run["properties"]["metricResults"][0]["value"] = 1
            elif mutation == "insufficient":
                run["properties"]["metricResults"][1]["value"] = 0
            elif mutation == "missing-metrics":
                run.pop("properties")
            else:
                run["tool"]["driver"]["notifications"].append({
                    "id": "rust/diagnostic/database-quality"
                })
                run["invocations"][0]["toolExecutionNotifications"].append({
                    "descriptor": {"index": 1}
                    if mutation == "low-quality-index"
                    else {"id": "rust/diagnostic/database-quality"},
                    **(
                        {"level": "note"}
                        if mutation in ("low-quality-note", "low-quality-index")
                        else {}
                    ),
                })
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                evaluate(report, *args)


class BanditReviewTests(unittest.TestCase):
    def test_public_indicator_review_is_bound_to_content_and_never_applies_to_history(self):
        digest = hashlib.sha256(b"public indicator fixture").hexdigest()
        path = "rules/indicator.yar"
        finding = {"File": "/project/" + path, "RuleID": "generic-api-key", "StartLine": 7}
        sources = {path: {"sha256": digest}}
        reviews = {
            path: {
                "sha256": digest,
                "rules": [
                    {"id": "generic-api-key", "lines": [7], "reason": "Indicador público revisado."}
                ],
            }
        }
        report = [finding]
        self.assertEqual(gitleaks_review(report, sources, reviews)["reviewed_count"], 1)
        historical = gitleaks_review(report, sources, reviews, history=True)
        self.assertEqual(historical["reviewed_count"], 0)
        self.assertEqual(historical["finding_count"], 1)
        absent_identity = copy.deepcopy(reviews)
        absent_identity[path].pop("sha256")
        self.assertEqual(gitleaks_review(report, {}, absent_identity)["finding_count"], 1)
        for mutation in ("hash", "line", "rule", "new", "reason"):
            changed_report, changed_policy = copy.deepcopy(report), copy.deepcopy(reviews)
            if mutation == "hash":
                changed_policy[path]["sha256"] = "0" * 64
            elif mutation == "line":
                changed_report[0]["StartLine"] = 8
            elif mutation == "rule":
                changed_report[0]["RuleID"] = "github-pat"
            elif mutation == "new":
                changed_report.append(dict(finding, StartLine=8))
            else:
                changed_policy[path]["rules"][0]["reason"] = ""
            with self.subTest(mutation=mutation):
                self.assertEqual(
                    gitleaks_review(changed_report, sources, changed_policy)["finding_count"], 1
                )
        self.assertEqual(report, [finding])

    def test_review_is_bound_to_file_hash_rule_and_line(self):
        digest = hashlib.sha256(b"fixture source").hexdigest()
        finding = dict(filename="/project/tools/example.py", test_id="B603", line_number=7)
        sources = {"tools/example.py": {"sha256": digest}}
        reviews = {
            "tools/example.py": dict(
                sha256=digest,
                rules=[dict(id="B603", lines=[7], reason="Comando literal sobre fixture privada.")],
            )
        }
        report = {"results": [finding]}
        self.assertEqual(bandit_review(report, sources, reviews)["reviewed_count"], 1)
        self.assertEqual(report["results"], [finding])
        for mutation in ("hash", "line", "rule", "new", "reason"):
            data, policy = copy.deepcopy(report), copy.deepcopy(reviews)
            if mutation == "hash":
                policy["tools/example.py"]["sha256"] = "0" * 64
            elif mutation == "line":
                data["results"][0]["line_number"] = 8
            elif mutation == "rule":
                data["results"][0]["test_id"] = "B602"
            elif mutation == "new":
                data["results"].append(dict(finding, line_number=9))
            else:
                policy["tools/example.py"]["rules"][0]["reason"] = ""
            with self.subTest(mutation=mutation):
                result = bandit_review(data, sources, policy)
                self.assertEqual(result["state"], "findings")
                self.assertGreater(result["finding_count"], 0)


class DigestManifestReviewTests(unittest.TestCase):
    def test_explicit_digest_reviews_preserve_unreviewed_credentials(self):
        paths = ("evidence/artifact-sha256.json", "evidence/preservacao-base.json")
        reference_digest = hashlib.sha256(b"public reference bytes").hexdigest()
        manifests = [
            json.dumps({"inputs/tools/api_key.py": reference_digest}).encode(),
            json.dumps({"evidence/api_key.json": reference_digest}).encode(),
        ]
        sources = {
            path: {"sha256": hashlib.sha256(content).hexdigest()}
            for path, content in zip(paths, manifests, strict=True)
        }
        reviews = {
            path: dict(
                sha256=sources[path]["sha256"],
                rules=[dict(
                    id="generic-api-key",
                    lines=[1],
                    reason="SHA-256 conferido contra a referência da fixture.",
                )],
            )
            for path in paths
        }
        report = [
            dict(File="/project/" + path, RuleID="generic-api-key", StartLine=1)
            for path in paths
        ]
        # A identidade da credencial é sintética; o teste não abre o .env do checkout.
        sources[".env"] = {"sha256": hashlib.sha256(b"private fixture identity").hexdigest()}
        report.append(dict(File="/project/.env", RuleID="generic-api-key", StartLine=1))
        pending_credential = dict(source=".env", rule="generic-api-key", line=1)
        result = gitleaks_review(report, sources, reviews)
        self.assertEqual((result["native_finding_count"], result["reviewed_count"]), (3, 2))
        self.assertEqual(result["pending"], [pending_credential])
        for mutation in ("hash", "rule", "line", "new"):
            findings, identities = copy.deepcopy(report), copy.deepcopy(sources)
            if mutation == "hash":
                identities[paths[0]]["sha256"] = "0" * 64
            elif mutation == "rule":
                findings[0]["RuleID"] = "github-pat"
            elif mutation == "line":
                findings[0]["StartLine"] += 1
            else:
                findings.append(dict(findings[0], StartLine=2))
            with self.subTest(mutation=mutation):
                changed = gitleaks_review(findings, identities, reviews)
                self.assertEqual(changed["finding_count"], 2)
                self.assertIn(pending_credential, changed["pending"])
                self.assertEqual(changed["native_finding_count"], len(findings))
        historical = gitleaks_review(report, sources, reviews, history=True)
        self.assertEqual(historical["finding_count"], 3)


class RustExtractorDiagnosticsTests(unittest.TestCase):
    def test_child_failure_preserves_original_stderr_and_exit(self):
        from tools.quality.codeql_rust import execute

        with tempfile.TemporaryDirectory(prefix="ec rust diagnostic ") as temp:
            log = Path(temp) / "cargo.stderr.log"
            captured = io.BytesIO()
            with patch("sys.stderr", SimpleNamespace(buffer=captured)):
                code = execute(
                    sys.executable,
                    str(log),
                    [
                        "-c",
                        "import sys; sys.stderr.buffer.write(bytes([99,97,117,115,97,255,10])); sys.exit(7)",
                    ],
                )
            self.assertEqual(code, 7)
            self.assertEqual(captured.getvalue(), b"causa\xff\n")
            self.assertTrue(log.read_bytes().endswith(captured.getvalue()))
            self.assertIn(b"exit=7", log.read_bytes())
            self.assertEqual(log.stat().st_mode & 0o777, 0o600)

    def test_jobserver_descriptors_reach_the_real_child(self):
        from tools.quality.codeql_rust import execute

        reader, writer = os.pipe()
        try:
            os.write(writer, b"job")
            with tempfile.TemporaryDirectory(prefix="ec jobserver ") as temp:
                captured = io.BytesIO()
                with (
                    patch.dict(
                        os.environ,
                        CARGO_MAKEFLAGS=f"-j --jobserver-fds={reader},{writer} --jobserver-auth={reader},{writer}",
                    ),
                    patch("sys.stderr", SimpleNamespace(buffer=captured)),
                ):
                    result = execute(
                        sys.executable,
                        str(Path(temp) / "rustc.stderr.log"),
                        ["-c", f"import os; os.write(2, os.read({reader}, 3))"],
                    )
                self.assertEqual(result, 0)
                self.assertEqual(captured.getvalue(), b"job")
        finally:
            os.close(reader)
            os.close(writer)

    def test_failed_build_and_missing_runtime_evidence_are_rejected(self):
        from tools.quality.codeql_rust import validate_status

        with tempfile.TemporaryDirectory(prefix="ec rust status ") as temp:
            directory = Path(temp)
            for tool in ("cargo", "rustc"):
                (directory / f"agent-{tool}.stderr.status.jsonl").write_text(
                    json.dumps(
                        dict(
                            tool=tool,
                            operation="check" if tool == "cargo" else "compile",
                            critical=True,
                            returncode=0,
                        )
                    )
                    + "\n"
                )
            validate_status(directory, "agent", 1048576)
            record = dict(tool="cargo", operation="check", critical=True, returncode=101)
            (directory / "agent-cargo.stderr.status.jsonl").write_text(json.dumps(record) + "\n")
            with self.assertRaisesRegex(ValueError, "falha interna"):
                validate_status(directory, "agent", 1048576)
            (directory / "agent-cargo.stderr.status.jsonl").unlink()
            with self.assertRaisesRegex(ValueError, "ausente"):
                validate_status(directory, "agent", 1048576)
