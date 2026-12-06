"""Validação SARIF compartilhada: execução, severidade efetiva e extração real."""

import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit


def require(condition, message):
    if not condition:
        raise ValueError(message)


def notification_descriptor(notification, driver):
    reference = notification.get("descriptor", {})
    descriptors = driver.get("notifications", [])
    descriptor = None
    if "index" in reference:
        index = reference["index"]
        require(
            type(index) is int and 0 <= index < len(descriptors), "índice de notificação inválido"
        )
        descriptor = descriptors[index]
        require(
            "id" not in reference or reference["id"] == descriptor["id"], "descritor divergente"
        )
    elif "id" in reference:
        matches = [item for item in descriptors if item.get("id") == reference["id"]]
        require(len(matches) == 1, "descritor de notificação ausente ou ambíguo")
        descriptor = matches[0]
    return descriptor


def notification_level(notification, driver, invocation):
    descriptors = driver.get("notifications", [])
    descriptor = notification_descriptor(notification, driver)
    level = notification.get("level")
    if level is None:
        level = (descriptor or {}).get("defaultConfiguration", {}).get("level", "warning")
        for override in invocation.get("notificationConfigurationOverrides", []):
            ref = override.get("descriptor", {})
            if descriptor and (
                ref.get("id") == descriptor["id"]
                or ("index" in ref and ref["index"] == descriptors.index(descriptor))
            ):
                level = override.get("configuration", {}).get("level", level)
    require(level in ("none", "note", "warning", "error"), "severidade SARIF inválida")
    return level


def source_path(value, source):
    uri = urlsplit(value)
    require(not uri.netloc and uri.scheme in ("", "file"), "URI SARIF externa")
    path = unquote(uri.path).removeprefix("/project/")
    require(
        path and not PurePosixPath(path).is_absolute() and ".." not in PurePosixPath(path).parts,
        "caminho SARIF fora das fontes",
    )
    path = PurePosixPath(path).as_posix()
    return path if source == "." or path.startswith(source + "/") else source + "/" + path


def evaluate(report, targets=None, source=None, language=None):
    require(report.get("version") == "2.1.0" and report.get("runs"), "SARIF vazio ou inválido")
    count = 0
    healthy = set()
    metrics = {}
    for run in report["runs"]:
        driver = run["tool"]["driver"]
        require(driver.get("name") and driver.get("rules"), "consultas SARIF ausentes")
        require(isinstance(run.get("results"), list) and run.get("invocations"), "SARIF parcial")
        for result in run["results"]:
            require(
                result.get("ruleId") and not result.get("suppressions"),
                "achado SARIF suprimido ou inválido",
            )
        count += len(run["results"])
        for invocation in run["invocations"]:
            require(invocation.get("executionSuccessful") is True, "execução SARIF incompleta")
            for key in ("toolExecutionNotifications", "toolConfigurationNotifications"):
                for notification in invocation.get(key, []):
                    level = notification_level(notification, driver, invocation)
                    identifier = (notification_descriptor(notification, driver) or {}).get("id", "")
                    require(
                        not identifier.endswith((
                            "/extraction-errors",
                            "/extraction-warnings",
                            "/database-quality",
                        )),
                        "extração CodeQL degradada: " + identifier,
                    )
                    require(
                        level not in ("warning", "error"),
                        "diagnóstico SARIF: " + notification.get("descriptor", {}).get("id", level),
                    )
                    if targets is not None and identifier.endswith("/successfully-extracted-files"):
                        for location in notification.get("locations", []):
                            healthy.add(
                                source_path(
                                    location["physicalLocation"]["artifactLocation"]["uri"], source
                                )
                            )
        for metric in run.get("properties", {}).get("metricResults", []):
            key = metric.get("ruleId", metric.get("rule", {}).get("id"))
            if key in (
                "rust/summary/number-of-files-extracted-with-errors",
                "rust/summary/number-of-successfully-extracted-files",
            ):
                require(
                    key not in metrics and type(metric.get("value")) is int, "métrica Rust inválida"
                )
                metrics[key] = metric["value"]
    if targets is not None:
        require(set(targets) <= healthy, "CodeQL omitiu extração saudável de fontes")
        if language == "rust":
            require(
                metrics.get("rust/summary/number-of-files-extracted-with-errors") == 0,
                "CodeQL Rust contém falhas de extração ou métrica ausente",
            )
            require(
                metrics.get("rust/summary/number-of-successfully-extracted-files", 0)
                >= len(targets),
                "CodeQL Rust com extração insuficiente",
            )
    return {"state": "findings" if count else "passed", "finding_count": count}


def canonical_sha256(value):
    return hashlib.sha256(json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")).hexdigest()


def _review_execution(run, execution):
    require(
        execution.get("tool") == "codeql" and execution.get("outcome") == "native"
        and execution.get("native_exit_code") == 0 and execution.get("returncode") == 0
        and execution.get("cleanup") == "removed" and not execution.get("maintenance")
        and isinstance(execution.get("image"), str)
        and re.fullmatch(r"sha256:[0-9a-f]{64}", execution["image"])
        and isinstance(execution.get("version"), str) and execution["version"].strip(),
        "recibo CodeQL validado ausente ou inválido",
    )
    driver = run["tool"]["driver"]
    require(driver.get("name") == "CodeQL", "ferramenta SARIF/recibo divergente")
    for key in ("semanticVersion", "version"):
        require(key not in driver or driver[key] == execution["version"],
                "versão SARIF/recibo CodeQL divergente")


def occurrence_identity(run, result, project, sources, targets, suite_sha256, execution):
    """Resolve referências locais sem alterar o SARIF; falha fechada para locais opacos."""
    _review_execution(run, execution)
    source = project["source"]
    selected = set(targets)
    referred = set()
    bases = run.get("originalUriBaseIds", {})
    require(isinstance(bases, dict), "bases SARIF inválidas")

    def resolved_uri(location, trail=()):
        require(isinstance(location, dict) and isinstance(location.get("uri"), str),
                "URI SARIF ausente")
        uri = location["uri"]
        parsed = urlsplit(uri)
        decoded = unquote(parsed.path)
        require(decoded and not parsed.query and not parsed.fragment and not parsed.netloc
                and parsed.scheme in ("", "file") and ".." not in PurePosixPath(decoded).parts
                and not any(c in decoded for c in ("\x00", "\n", "\r", "\\")),
                "URI SARIF externa ou ambígua")
        base = location.get("uriBaseId")
        root_uri = "file:///project/" + ("" if source == "." else source + "/")
        if base is not None:
            require(isinstance(base, str) and base not in trail, "base SARIF cíclica")
            if base == "%SRCROOT%" and base not in bases:
                # --source-root fixa a base implícita emitida pelo CodeQL nativo.
                parent = root_uri
            else:
                require(base in bases, "base SARIF desconhecida")
                parent = resolved_uri(bases[base], trail + (base,))
                require(parent.endswith("/"), "base SARIF não é diretório")
                require(base != "%SRCROOT%" or parent == root_uri, "SRCROOT SARIF divergente")
            require(not parsed.scheme and not decoded.startswith("/"), "URI/base SARIF divergente")
            uri = urljoin(parent, uri)
        elif not parsed.scheme and not decoded.startswith("/"):
            uri = urljoin("file:///project/" if source != "." and decoded.startswith(source + "/")
                          else root_uri, uri)
        decoded = unquote(urlsplit(uri).path)
        require(decoded.startswith("/project/"), "caminho SARIF fora das fontes")
        return "file://" + decoded

    def uri_path(location):
        path = resolved_uri(location).removeprefix("file:///project/")
        require(path and not PurePosixPath(path).is_absolute(), "fonte SARIF ausente")
        return PurePosixPath(path).as_posix()

    def artifact_location(location):
        require(isinstance(location, dict), "artifactLocation inválido")
        artifacts = run.get("artifacts", [])
        index = location.get("index")
        descriptor = None
        if "index" in location:
            require(type(index) is int and 0 <= index < len(artifacts), "índice de artefato inválido")
            descriptor = artifacts[index]
            require("parentIndex" not in descriptor, "artefato pai SARIF não reconhecido")
            reference = descriptor.get("location", {})
            require("index" not in reference or (type(reference["index"]) is int
                                                 and reference["index"] == index),
                    "índice do artefato divergente")
            path = uri_path(reference)
            require("uri" not in location or uri_path(location) == path,
                    "URI/índice de artefato divergentes")
            require("uriBaseId" not in location or "uri" in location,
                    "base de referência sem URI")
        else:
            path = uri_path(location)
            matches = [item for item in artifacts if uri_path(item.get("location", {})) == path]
            require(len(matches) <= 1, "artefato SARIF ambíguo")
            descriptor = matches[0] if matches else None
        require(path in selected and path in sources, "fonte SARIF fora da seleção")
        digest = sources[path].get("sha256")
        require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest),
                "SHA-256 da fonte SARIF ausente")
        require(not descriptor or "parentIndex" not in descriptor, "artefato pai SARIF não reconhecido")
        if descriptor and "hashes" in descriptor:
            hashes = descriptor["hashes"]
            require(isinstance(hashes, dict) and ("sha-256" not in hashes or hashes["sha-256"] == digest),
                    "hash do artefato SARIF divergente")
        referred.add(path)
        normalized = {k: v for k, v in location.items() if k not in ("uri", "index", "uriBaseId")}
        normalized["uri"] = path
        if descriptor and set(descriptor) - {"location"}:
            require("resolvedArtifact" not in normalized, "artefato SARIF ambíguo")
            normalized["resolvedArtifact"] = {k: v for k, v in descriptor.items() if k != "location"}
        return normalized

    def local(location):
        require(isinstance(location, dict) and isinstance(location.get("physicalLocation"), dict)
                and "artifactLocation" in location["physicalLocation"]
                and not location.get("logicalLocations"), "local SARIF não reconhecido")

    def locations(value):
        require(isinstance(value, list) and value, "locais SARIF ausentes")
        for location in value:
            local(location)

    locations(result.get("locations"))
    if "relatedLocations" in result:
        locations(result["relatedLocations"])
    require(isinstance(result.get("codeFlows", []), list), "fluxos SARIF não reconhecidos")
    require(isinstance(result.get("stacks", []), list), "stacks SARIF não reconhecidas")
    require(not result.get("graphTraversals"), "travessia de grafo SARIF não reconhecida")
    for flow in result.get("codeFlows", []):
        require(isinstance(flow, dict) and isinstance(flow.get("threadFlows"), list) and flow["threadFlows"], "fluxo SARIF não reconhecido")
        for thread in flow["threadFlows"]:
            require(isinstance(thread, dict) and isinstance(thread.get("locations"), list) and thread["locations"], "thread SARIF não reconhecida")
            for step in thread["locations"]:
                require(isinstance(step, dict) and "location" in step and "index" not in step,
                        "passo SARIF não reconhecido")
                local(step["location"])
    for stack in result.get("stacks", []):
        require(isinstance(stack, dict) and isinstance(stack.get("frames"), list) and stack["frames"], "stack SARIF não reconhecida")
        for frame in stack["frames"]:
            require(isinstance(frame, dict) and "location" in frame, "frame SARIF não reconhecido")
            local(frame["location"])

    def normalize(value):
        if isinstance(value, list):
            return [normalize(v) for v in value]
        if not isinstance(value, dict):
            return value
        normalized = {}
        for key, item in value.items():
            if key == "artifactLocation" or key == "analysisTarget":
                normalized[key] = artifact_location(item)
            else:
                if key == "physicalLocation":
                    require(isinstance(item, dict) and "artifactLocation" in item,
                            "local físico SARIF não reconhecido")
                if key == "location":
                    local(item)
                if key == "logicalLocations":
                    require(not item, "local lógico SARIF não reconhecido")
                normalized[key] = normalize(item)
        return normalized

    driver = run["tool"]["driver"]
    reference = result.get("rule", {})
    require(isinstance(reference, dict), "referência de regra inválida")
    component = driver
    component_reference = reference.get("toolComponent")
    if component_reference is not None:
        require(isinstance(component_reference, dict) and "index" in component_reference
                and not set(component_reference) - {"index", "name", "guid"},
                "componente da regra não reconhecido")
        index = component_reference["index"]
        extensions = run["tool"].get("extensions", [])
        require(type(index) is int and 0 <= index < len(extensions), "índice de componente inválido")
        component = extensions[index]
        require(all(component_reference[k] == component.get(k) for k in ("name", "guid")
                    if k in component_reference), "componente da regra divergente")
    rules = component.get("rules", [])
    indices = [v for k, v in (("ruleIndex", result.get("ruleIndex")), ("index", reference.get("index")))
               if k in (result if k == "ruleIndex" else reference)]
    ids = [value for value in (result.get("ruleId"), reference.get("id")) if value is not None]
    require(ids and len(set(ids)) == 1, "ID de regra divergente")
    if indices:
        require(all(type(i) is int and 0 <= i < len(rules) for i in indices)
                and len(set(indices)) == 1, "índice de regra inválido ou divergente")
        descriptor = rules[indices[0]]
        require(descriptor.get("id") == ids[0], "ID/índice de regra divergentes")
    else:
        matches = [r for r in rules if r.get("id") == ids[0]]
        require(len(matches) == 1, "descritor de regra ausente/ambíguo")
        descriptor = matches[0]
    require(sum(r.get("id") == ids[0] for r in rules) == 1, "regra SARIF ambígua")
    require("guid" not in reference or reference["guid"] == descriptor.get("guid"),
            "GUID/descritor de regra divergentes")
    semantic = normalize({k: v for k, v in result.items() if k not in ("ruleIndex", "rule")})
    if reference:
        semantic["rule"] = {k: v for k, v in reference.items() if k not in ("index", "toolComponent")}
        if component_reference is not None:
            semantic["rule"]["toolComponent"] = {k: v for k, v in component.items() if k not in ("rules", "notifications")}
    metadata = {k: v for k, v in run["tool"].items() if k not in ("driver", "extensions")}
    metadata["driver"] = {k: v for k, v in driver.items() if k not in ("rules", "notifications")}
    metadata["extensions"] = sorted(
        [{k: v for k, v in item.items() if k not in ("rules", "notifications")}
         for item in run["tool"].get("extensions", [])], key=canonical_sha256)
    interpretation = {k: v for k, v in run.items() if k not in (
        "tool", "results", "artifacts", "invocations", "originalUriBaseIds", "properties")}
    interpretation["properties"] = {k: v for k, v in run.get("properties", {}).items() if k != "metricResults"}
    identity = {
        "target": project["name"], "source": source, "language": project["language"],
        "suite": {"path": project["suite"], "sha256": suite_sha256},
        "tool": {"image": execution["image"], "version": execution["version"],
                 "sarif_sha256": canonical_sha256(metadata)},
        "rule": {"id": ids[0], "descriptor_sha256": canonical_sha256(descriptor)},
        "result_sha256": canonical_sha256(semantic), "run_sha256": canonical_sha256(interpretation),
        "sources": [{"path": path, "sha256": sources[path]["sha256"]} for path in sorted(referred)],
    }
    return {"identity": identity, "occurrence_sha256": canonical_sha256(identity),
            "semantic_result": semantic, "rule_descriptor": descriptor, "sarif_tool": metadata}


def build_occurrence_review(run, result, project, sources, targets, suite_sha256, execution,
                            *, disposition, reason):
    """Constrói candidato; razão e decisão continuam sendo escolhas individuais explícitas."""
    from tools.quality.automation_config import validate_occurrence_reviews

    evaluate({"version": "2.1.0", "runs": [run]}, targets, project["source"], project["language"])
    observed = occurrence_identity(run, result, project, sources, targets, suite_sha256, execution)
    review = {"identity": observed["identity"], "disposition": disposition, "reason": reason}
    validate_occurrence_reviews([review], [project])
    return review


def review_occurrences(report, project, sources, targets, suite_sha256, execution, reviews):
    from tools.quality.automation_config import validate_occurrence_reviews

    raw = evaluate(report, targets, project["source"], project["language"])
    validate_occurrence_reviews(reviews, [project])
    for run in report["runs"]:
        _review_execution(run, execution)
    consumed, reviewed, pending = set(), [], []
    for run_index, run in enumerate(report["runs"]):
        for result_index, result in enumerate(run["results"]):
            receipt = {"run": run_index, "result": result_index}
            try:
                observed = occurrence_identity(run, result, project, sources, targets,
                                               suite_sha256, execution)
            except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
                pending.append(dict(receipt, reason=str(error)))
                continue
            receipt.update(observed)
            matches = [i for i, r in enumerate(reviews) if i not in consumed
                       and r["identity"] == observed["identity"]]
            if len(matches) == 1:
                index = matches[0]
                consumed.add(index)
                reviewed.append(dict(receipt, disposition=reviews[index]["disposition"],
                                     reason=reviews[index]["reason"]))
            else:
                pending.append(dict(receipt, reason="ocorrência sem revisão exata disponível"))
    unused = [r for i, r in enumerate(reviews) if i not in consumed]
    return {"state": "findings" if pending else "passed", "finding_count": len(pending),
            "native_finding_count": raw["finding_count"], "reviewed_count": len(reviewed),
            "reviewed": reviewed, "pending": pending, "unused_reviews": unused,
            "unused_review_count": len(unused)}


def main():
    try:
        print(json.dumps(evaluate(json.loads(Path(sys.argv[1]).read_text()))))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, OSError):
        print(
            "SARIF inválido, parcial, suprimido ou com diagnósticos de erro/aviso", file=sys.stderr
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())
