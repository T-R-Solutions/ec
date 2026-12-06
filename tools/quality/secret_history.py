"""Identidade do histórico Git local sem transportar configuração pessoal."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path, PurePosixPath


def _git_environment():
    environment = {
        key: os.environ[key] for key in ("PATH", "HOME", "LANG", "LC_ALL") if key in os.environ
    }
    environment.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_OPTIONAL_LOCKS="0",
        GIT_TERMINAL_PROMPT="0",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_ALLOW_PROTOCOL="",
        GIT_NO_LAZY_FETCH="1",
    )
    return environment


def history_identity(root, timeout):
    root = Path(root).resolve()
    environment = _git_environment()

    def git(*arguments):
        result = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(root), *arguments],
            capture_output=True,
            env=environment,
            check=False,
            timeout=timeout,
        )
        if result.returncode != 0:
            raise ValueError("histórico Git local indisponível; scan completo não demonstrado")
        return result.stdout

    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != root:
        raise ValueError("histórico deve pertencer à raiz analisada")
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("histórico Git raso; preparar histórico completo antes do scan")
    head = git("rev-parse", "HEAD").decode().strip()
    commits = sorted(set(git("rev-list", "--all", "--reflog", "HEAD").decode().splitlines()))
    if not commits or any(
        not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", item) for item in [head, *commits]
    ):
        raise ValueError("inventário Git inválido ou vazio")
    git_dir = Path(git("rev-parse", "--absolute-git-dir").decode().strip()).resolve()
    common = Path(
        git("rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip()
    ).resolve()
    if not git_dir.is_dir() or not common.is_dir():
        raise ValueError("objetos Git indisponíveis")
    alternates = common / "objects/info/alternates"
    if alternates.exists() and alternates.read_bytes().strip():
        raise ValueError("histórico com objetos externos; preparar objetos locais completos")
    if any((common / "objects/pack").glob("*.promisor")):
        raise ValueError("histórico parcial; preparar objetos locais completos antes do scan")
    references = git("for-each-ref", "--format=%(refname) %(objectname)")
    return dict(
        head=head,
        references_sha256=hashlib.sha256(references).hexdigest(),
        commits_sha256=hashlib.sha256("\n".join(commits).encode()).hexdigest(),
        commit_count=len(commits),
        git_dir=str(git_dir),
        common_dir=str(common),
    )


def history_options(identity):
    options = [
        "--mount",
        identity["git_dir"] + ":/ec-git:ro",
        "--env",
        "GIT_DIR=/ec-git",
        "--env",
        "GIT_WORK_TREE=/project",
    ]
    if identity["common_dir"] != identity["git_dir"]:
        options += [
            "--mount",
            identity["common_dir"] + ":/ec-git-common:ro",
            "--env",
            "GIT_COMMON_DIR=/ec-git-common",
        ]
    for key, value in dict(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_OPTIONAL_LOCKS="0",
        GIT_TERMINAL_PROMPT="0",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_ALLOW_PROTOCOL="",
        GIT_NO_LAZY_FETCH="1",
        GIT_CONFIG_COUNT="2",
        GIT_CONFIG_KEY_0="safe.directory",
        GIT_CONFIG_VALUE_0="/project",
        GIT_CONFIG_KEY_1="core.fsmonitor",
        GIT_CONFIG_VALUE_1="false",
    ).items():
        options += ["--env", key + "=" + value]
    return options


def _safe_path(name):
    path = PurePosixPath(name)
    return bool(name) and not path.is_absolute() and ".." not in path.parts and str(path) == name and "\0" not in name


def _blob_reader(root, timeout, maximum_bytes):
    blobs = {}

    def blob(commit, name):
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit) or not _safe_path(name):
            raise ValueError("identidade de ocorrência histórica inválida")
        key = commit + ":" + name
        if key not in blobs:
            with tempfile.TemporaryFile() as output:
                result = subprocess.run(
                    ["git", "-c", "core.fsmonitor=false", "-C", str(Path(root).resolve()),
                     "show", "--no-ext-diff", "--no-textconv", key],
                    stdout=output, stderr=subprocess.PIPE, env=_git_environment(),
                    check=False, timeout=timeout,
                )
                if result.returncode != 0 or output.seek(0, os.SEEK_END) > maximum_bytes:
                    raise ValueError("arquivo histórico indisponível ou maior que limite")
                output.seek(0)
                blobs[key] = output.read()
        return blobs[key]

    return blob


def _snapshot_path(name):
    return re.fullmatch(r"sdd/tasks/[A-Z0-9-]+/runner-inputs(?:-after)?(?:-final)?\.log", name) is not None


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("snapshot contém chave duplicada")
        result[key] = value
    return result


def _digest_proof(finding, name, content, commit, blob):
    # O runner remove Secret/Match antes da triagem. Nunca aprovar metadados
    # adicionais cujo conteúdo possa indicar outro segredo na mesma linha.
    if "Secret" in finding or "Match" in finding:
        return None
    if finding.get("RuleID") not in ("generic-api-key", "sumologic-access-token"):
        return None
    if not (_snapshot_path(name) or (name.startswith("docs/validation/") and name.endswith(".json"))):
        return None
    try:
        text = content.decode("utf-8")
        document = json.loads(text, object_pairs_hook=_unique_object)
    except (UnicodeError, ValueError):
        return None
    if _snapshot_path(name) and (
        not isinstance(document, dict) or not document
        or any(not _safe_path(key) or not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value)
               for key, value in document.items())
    ):
        return None
    line_number = finding.get("StartLine")
    end_line = finding.get("EndLine")
    start, end = finding.get("StartColumn"), finding.get("EndColumn")
    lines = text.splitlines()
    if (
        type(line_number) is not int or not 1 <= line_number <= len(lines)
        or end_line != line_number or type(end_line) is not int
        or type(start) is not int or type(end) is not int
    ):
        return None
    line = lines[line_number - 1]
    match = re.fullmatch(r'\s*("[^"\n]+")\s*:\s*"([0-9a-f]{64})"[,]?\s*', line)
    if not match or not (match.start(1) + 1 <= start <= match.end(1) and match.end(2) <= end <= len(line.rstrip())):
        return None
    reference, expected = json.loads(match.group(1)), match.group(2)
    if not _safe_path(reference):
        return None
    try:
        referenced = blob(commit, reference)
    except ValueError:
        return None
    if hashlib.sha256(referenced).hexdigest() != expected:
        return None
    return dict(rule=finding["RuleID"], line=line_number, end_line=end_line,
                start_column=start, end_column=end, reference=reference,
                reference_sha256=expected, commit=commit)


def history_blob_identities(root, report, timeout, maximum_bytes):
    """Comprova cada digest contra bytes da referência no commit da ocorrência."""
    blob = _blob_reader(root, timeout, maximum_bytes)
    sources = {}
    for finding in report:
        commit, name = finding.get("Commit", ""), finding.get("File", "")
        content = blob(commit, name)
        source = sources.setdefault(commit + ":" + name, {
            "sha256": hashlib.sha256(content).hexdigest(), "verified_digest_findings": [],
        })
        proof = _digest_proof(finding, name, content, commit, blob)
        if proof is not None and proof not in source["verified_digest_findings"]:
            source["verified_digest_findings"].append(proof)
    return sources


def snapshot_digest_identities(root, snapshot, report, timeout, maximum_bytes):
    """Árvore: só prova mapas idênticos ao último blob local daquele caminho."""
    blob = _blob_reader(root, timeout, maximum_bytes)
    sources, commits = {}, {}
    for finding in report:
        name = finding.get("File", "").removeprefix("/project/")
        if not _snapshot_path(name):
            continue
        if name not in commits:
            result = subprocess.run(
                ["git", "-c", "core.fsmonitor=false", "-C", str(Path(root).resolve()),
                 "log", "-1", "--format=%H", "--", name],
                capture_output=True, env=_git_environment(), check=False, timeout=timeout,
            )
            commits[name] = result.stdout.decode().strip() if result.returncode == 0 else ""
        commit = commits[name]
        if not commit:
            continue
        content = (Path(snapshot) / name).read_bytes()
        try:
            historical = blob(commit, name)
        except ValueError:
            continue
        if len(content) > maximum_bytes or content != historical:
            continue
        source = sources.setdefault(name, {
            "sha256": hashlib.sha256(content).hexdigest(), "verified_digest_findings": [],
        })
        proof = _digest_proof(finding, name, content, commit, blob)
        if proof is not None and proof not in source["verified_digest_findings"]:
            source["verified_digest_findings"].append(proof)
    return sources
