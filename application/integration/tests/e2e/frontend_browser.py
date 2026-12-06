"""Sessão e jornada YAML/publicação/run via navegador e serviços reais.

Oráculos HTTP/SQL e bytes Git independem da apresentação. Falhas de transporte
existem apenas no wrapper fetch do teste. Sem credenciais nos artefatos.
"""

import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integration"))
import publication_http as h
from agent_http import AGENT
from browser_driver import Blocked, Browser
from pipeline_form import workflow as form_workflow
from settings import CONFIG

ART = (
    Path(os.environ["EC_E2E_ARTIFACT_DIR"])
    if "EC_E2E_ARTIFACT_DIR" in os.environ
    else Path(tempfile.mkdtemp(prefix="ec-login-evidence-"))
)
FRONTEND_URL = "http://" + h.SERVICES["http"]["host"] + ":" + str(h.SERVICES["frontend"]["port"])


def api(method, path, token, body=None):
    status, value = h.call(method, path, token, body)
    assert status == 200, (method, path, status, value)
    return value


def workflow(browser, tokens, tmp, login, screenshot, passed):
    """AC-01-05: ações públicas da UI, efeitos reais e oráculos independentes."""
    browser.viewport(1440, 1000)
    writer = tokens["operator"]
    repo = tmp / "source"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    artifact = b"Ec browser artifact\nfixture from pinned Git\n"
    (repo / "pinned.txt").write_bytes(artifact)
    subprocess.run(["git", "-C", str(repo), "add", "pinned.txt"], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Ec Test", "-c",
         "user.email=test@example.invalid", "commit", "-qm", "browser fixture"],
        check=True,
    )  # Commit somente na fixture Git temporária; não toca o repositório Ec.
    commit = subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True
    ).strip()
    h.cli("admit-repository", "ec", str(repo), commit)
    credential = tmp / "agent-credential"
    h.cli("provision-agent", "browser-agent", "ec", str(credential))
    original = "\r\n".join([
        "# browser fixture: preserve comment and CRLF",
        "apiVersion: ec/v1alpha1", "kind: ProjectPipeline", "project: ec",
        "pipeline: build", "repository: " + str(repo), "commit: " + commit,
        'script: "cat pinned.txt > result.txt; printf browser-stdout; printf browser-stderr >&2"',
        "timeoutSeconds: 10", "artifact: result.txt", "",
    ])
    first = api("POST", "/projects/ec/publications", tokens["admin"],
                dict(requestId="browser-seed", baseRevision=0, yaml=original))
    assert first["revision"] == 1
    stored = api("GET", "/projects/ec/revisions/1", tokens["admin"])
    assert stored["yaml"].encode() == original.encode()
    assert stored["sha256"] == hashlib.sha256(original.encode()).hexdigest()

    def contains(text):
        browser.wait("return document.body.innerText.includes(" + json.dumps(text) + ")")

    def route(hash_value):
        browser.js("location.hash=arguments[0]", hash_value)
        browser.wait("return location.hash===" + json.dumps(hash_value))

    def editor(text):
        browser.wait("return !!document.querySelector('textarea')")
        browser.input("textarea", text)

    def value():
        return browser.js("return document.querySelector('textarea')?.value")

    def install_transport():
        browser.js("""
            const nativeFetch=window.fetch.bind(window);
            window.__ecJourney={requests:[],drop:null};
            window.fetch=async function(input,init) {
              const path=new URL(typeof input==='string'?input:input.url,location.href).pathname;
              const observed=(init?.method==='POST' &&
                /\\/(validation|publications|runs)$/.test(path)) ||
                (init?.method==='GET' && path.endsWith('/output'));
              if(!observed) return nativeFetch(input,init);
              const entry={path,body:init.body,status:null,done:false};
              window.__ecJourney.requests.push(entry);
              const drop=window.__ecJourney.drop;
              const selected=drop && path.endsWith('/'+drop.kind);
              if(selected) window.__ecJourney.drop=null;
              if(selected && drop.when==='before') {
                entry.done=true; entry.lost='before';
                throw new TypeError('fixture transport interrupted before send');
              }
              const response=await nativeFetch(input,init);
              await response.clone().arrayBuffer();
              entry.status=response.status; entry.done=true;
              if(selected) {
                entry.lost='after';
                throw new TypeError('fixture transport interrupted after response');
              }
              return response;
            };
        """)

    def requests(kind):
        return browser.js(
            "return window.__ecJourney.requests.filter(v=>v.path.endsWith('/'+arguments[0]))",
            kind,
        )

    def completed_request(kind):
        browser.wait("return window.__ecJourney.requests.filter(v=>v.path.endsWith('/" + kind + "')).at(-1)?.done===true")
        return requests(kind)[-1]

    def drop(kind, when):
        browser.js("window.__ecJourney.drop={kind:arguments[0],when:arguments[1]}", kind, when)

    def validate():
        count = len(requests("validation"))
        browser.click("Validar YAML")
        browser.wait("return window.__ecJourney.requests.filter(v=>v.path.endsWith('/validation') && v.done).length>" + str(count))

    login("operator")
    browser.click("Fechar painel")
    browser.wait("return document.querySelectorAll('#active-projects .project-title').length===2")
    browser.link("Abrir projeto second")
    contains("ainda não tem uma configuração publicada")
    browser.link("Configuração YAML")
    browser.wait("return document.querySelector('textarea')?.value===''")
    route("#/projects/ec")
    contains("ec")
    assert api("GET", "/projects/ec", tokens["admin"])["published"] == 1
    browser.js("history.back()")
    browser.wait("return location.hash==='#/projects/second/configuration' && !!document.querySelector('textarea')")
    assert value() == ""
    browser.js("history.forward()")
    browser.wait("return location.hash==='#/projects/ec' && !document.querySelector('textarea')")
    route("#/projects/other")
    contains("Projeto indisponível")
    assert not browser.js("return !!document.querySelector('textarea')")
    assert "browser fixture" not in browser.text()
    assert h.call("GET", "/projects/other", tokens["admin"])[0] == 404
    route("#/projects/ec")
    browser.wait("return !!Array.from(document.querySelectorAll('a')).find(e=>e.textContent==='Configuração YAML')")
    assert browser.js("return location.hash==='#/projects/ec'")
    browser.reload()
    browser.wait("return !!document.querySelector('#login')")
    assert browser.js("return location.hash==='#/projects/ec'")
    assert not browser.js("return !!document.querySelector('textarea')")
    route("#/")
    login("operator")
    browser.click("Fechar painel")
    browser.link("Abrir projeto ec")
    browser.wait("return document.activeElement.tagName==='H1' && document.activeElement.textContent==='ec'")
    detail = api("GET", "/projects/ec", writer)
    contains("Publicada: r" + str(detail["published"]) + " · Efetiva: r" + str(detail["effective"]))
    screenshot("project-desktop.png")
    browser.js("document.querySelector('.project-tabs a[href$=\"/configuration\"]').focus()")
    browser.key("Enter")
    browser.wait("return !!document.querySelector('textarea') && document.querySelector('textarea').value.includes('preserve comment')")
    assert value() == original.replace("\r\n", "\n")
    install_transport()
    validate()
    assert json.loads(requests("validation")[-1]["body"])["yaml"].encode() == original.encode()
    contains("YAML válido")
    unchanged = h.snapshot()
    editor("x: [")
    validate()
    contains("YAML inválido")
    assert h.snapshot() == unchanged
    draft = original.replace("\r\n", "\n") + "# local draft\n"
    editor(draft)
    validate()
    contains("YAML válido")
    assert json.loads(requests("validation")[-1]["body"])["yaml"] == draft
    editor(draft + "# editing invalidates validation\n")
    assert not browser.js("return document.body.innerText.includes('YAML válido')")
    draft = value()
    route("#/projects/second/configuration")
    browser.wait("return document.querySelector('textarea')?.value===''")
    route("#/projects/ec/configuration")
    browser.wait("return document.querySelector('textarea')?.value===" + json.dumps(draft))
    passed("AC-01/02: dois projetos, 404 sem grant, URL/histórico/recarga, YAML CRLF original, validação real e rascunhos por projeto")

    remote = original + "# concurrent server revision\r\n"
    api("POST", "/projects/ec/publications", tokens["admin"],
        dict(requestId="browser-concurrent", baseRevision=1, yaml=remote))
    validate()
    browser.click("Publicar configuração")
    contains("Conflito de publicação")
    assert value() == draft
    assert requests("publications")[-1]["status"] == 409
    browser.click("Comparar revisão remota")
    contains("concurrent server revision")
    browser.click("Usar base remota e manter rascunho")
    assert value() == draft
    validate()
    drop("publications", "after")
    browser.click("Publicar configuração")
    contains("Confirmação de publicação pendente")
    publication = completed_request("publications")
    payload = json.loads(publication["body"])
    assert set(payload) == {"requestId", "baseRevision", "yaml"}
    assert payload["baseRevision"] == 2 and payload["yaml"] == draft
    assert publication["status"] == 200
    receipt = api("GET", "/projects/ec/receipts/" + payload["requestId"], writer)
    assert receipt["revision"] == 3
    later_draft = draft + "# edited after pending request\n"
    editor(later_draft)
    browser.click("Consultar recibo de publicação")
    contains("Publicação confirmada")
    assert value() == later_draft
    assert h.sql("SELECT count(*) FROM receipts WHERE request_id=:'request_id'", request_id=payload["requestId"]).stdout.strip() == "1"
    assert api("GET", "/projects/ec/revisions/3", tokens["admin"])["yaml"] == draft

    # Pedido perdido antes do envio: recibo 404, replay público com mesmos bytes/ID.
    validate()
    drop("publications", "before")
    browser.click("Publicar configuração")
    contains("Confirmação de publicação pendente")
    missed = completed_request("publications")
    missed_payload = json.loads(missed["body"])
    assert h.call("GET", "/projects/ec/receipts/" + missed_payload["requestId"], writer)[0] == 404
    browser.click("Consultar recibo de publicação")
    browser.click("Reenviar publicação")
    contains("Publicação confirmada")
    replay = requests("publications")[-1]
    assert replay["body"] == missed["body"] and replay["status"] == 200
    confirmed = api("GET", "/projects/ec/receipts/" + missed_payload["requestId"], writer)
    assert confirmed["revision"] == 4
    assert h.sql("SELECT count(*) FROM revisions WHERE project='ec'").stdout.strip() == "4"
    passed("AC-03: conflito 409 preserva texto; resposta perdida e recibo 404 recuperam o mesmo pedido sem duplicar revisão")

    browser.link("Execuções")
    browser.wait("return !!Array.from(document.querySelectorAll('button')).find(e=>e.textContent==='Executar revisão publicada')")
    drop("runs", "after")
    browser.click("Executar revisão publicada")
    contains("Confirmação de execução pendente")
    submission = completed_request("runs")
    submitted = json.loads(submission["body"])
    assert set(submitted) == {"requestId", "revisionId"}
    assert submitted["revisionId"] == 4 and submission["status"] == 200
    run_receipt = api("GET", "/projects/ec/run-receipts/" + submitted["requestId"], writer)
    browser.click("Reenviar execução")
    browser.wait("return location.hash.endsWith('/runs/" + str(run_receipt["runId"]) + "')")
    assert requests("runs")[-1]["body"] == submission["body"]
    contains("Aguardando tentativa")
    assert not browser.js("return !!document.querySelector('a[download]')")
    assert h.sql("SELECT count(*) FROM runs WHERE project='ec'").stdout.strip() == "1"
    assert h.sql("SELECT count(*) FROM run_receipts WHERE request_id=:'request_id'", request_id=submitted["requestId"]).stdout.strip() == "1"
    api("POST", "/projects/ec/publications", tokens["admin"],
        dict(requestId="browser-after-submission", baseRevision=4, yaml=remote))
    run_path = "/projects/ec/runs/" + str(run_receipt["runId"])
    state = api("GET", run_path, tokens["admin"])
    for field in ("revisionId", "configHash", "commit"):
        assert state[field] == run_receipt[field]
    assert state["revisionId"] == 4 and state["commit"] == commit
    assert h.sql("SELECT revision::text||':'||config_hash||':'||commit_sha FROM runs WHERE id=:'run_id'", run_id=run_receipt["runId"]).stdout.strip() == "4:" + run_receipt["configHash"] + ":" + commit
    passed("AC-04: resposta de submissão perdida e replay idêntico mantêm um run fixado à revisão 4 após publicação 5")

    root = tmp / "agent"
    root.mkdir(mode=0o700)
    config = root / "config.json"
    config.write_text(json.dumps(dict(address=h.HTTP_ADDRESS, root=str(root), credentialFile=str(credential), repositories=[str(repo)], once=True)))
    config.chmod(0o600)
    process = subprocess.Popen([str(AGENT), str(config)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        _, errors = process.communicate(timeout=45)
        assert process.returncode == 0, errors
    finally:
        if process.poll() is None:
            process.terminate()
            process.communicate(timeout=10)
    state = api("GET", run_path, tokens["admin"])
    assert state["state"] == "succeeded" and len(state["attempts"]) == 1
    attempt = state["attempts"][0]
    output_path = run_path + "/attempts/" + str(attempt["attemptId"]) + "/output"
    output = api("GET", output_path, tokens["admin"])
    logs = {stream: b"".join(bytes.fromhex(chunk["data"]) for chunk in output["logs"] if chunk["stream"] == stream) for stream in ("stdout", "stderr")}
    assert logs == {"stdout": b"browser-stdout", "stderr": b"browser-stderr"}
    assert [chunk["sequence"] for chunk in output["logs"]] == list(range(1, len(output["logs"]) + 1))
    assert b"".join(bytes.fromhex(part["data"]) for part in output["parts"]) == artifact
    assert output["upload"]["receipt"] is not None
    assert output["upload"]["size"] == len(artifact)
    assert output["upload"]["sha256"] == hashlib.sha256(artifact).hexdigest()
    contains("succeeded")
    browser.click("Tentativa 1")
    contains("browser-stdout")
    contains("browser-stderr")
    contains("stdout")
    contains("stderr")
    drop("output", "after")
    browser.click("Atualizar execuções")
    contains("Falha ao consultar a saída da tentativa")
    assert not browser.js("return !!document.querySelector('a[download]')")
    assert "Nenhum log recebido nesta tentativa" not in browser.text()
    browser.click("Atualizar execuções")
    contains("browser-stdout")
    contains("browser-stderr")
    screenshot("run-output-desktop.png")
    browser.link("Baixar artefato")
    files = browser.downloaded_files()
    assert len(files) == 1 and files[0] is not False
    downloaded = browser.downloads / files[0]
    deadline = time.monotonic() + 10
    while not downloaded.exists() and time.monotonic() < deadline:
        time.sleep(0.025)
    assert downloaded.read_bytes() == artifact
    assert hashlib.sha256(downloaded.read_bytes()).hexdigest() == hashlib.sha256(artifact).hexdigest()
    assert (root / ("attempt-" + str(attempt["attemptId"])) / "checkout/pinned.txt").read_bytes() == artifact
    assert h.call("GET", output_path, tokens["foreign"])[0] == 404
    passed("AC-05: Agent/Git reais, run succeeded, streams sequenciados e download iguais aos bytes e SHA-256 independentes da fixture")

    captures = []
    for suffix, hash_value in (("project", "#/projects/ec"), ("yaml", "#/projects/ec/configuration"), ("runs", "#/projects/ec/runs/" + str(run_receipt["runId"]))):
        route(hash_value)
        readiness = {
            "project": "return document.querySelector('h1')?.textContent==='ec' && !document.querySelector('textarea,#runs-heading')",
            "yaml": "return document.querySelector('textarea')?.value===" + json.dumps(later_draft),
            "runs": "return document.querySelector('#run-heading') && document.body.innerText.includes('browser-stdout')",
        }
        browser.wait(readiness[suffix])
        for theme, button in (("light", "Claro"), ("dark", "Escuro")):
            browser.click("Configurações")
            browser.click(button)
            browser.click("Fechar painel")
            for width, height, size in ((1440, 1000, "desktop"), (768, 1024, "tablet"), (320, 900, "reflow")):
                browser.viewport(width, height)
                assert browser.js("return document.documentElement.scrollWidth<=innerWidth")
                screenshot(suffix + "-" + theme + "-" + size + ".png")
                browser.js("document.querySelector('.skip').focus()")
                browser.key("Enter")
                captures.append(browser.js("return {route:location.hash,width:innerWidth,focus:document.activeElement.id,theme:document.documentElement.dataset.theme}"))
                assert browser.js("return document.activeElement.id==='workspace-content'")
                browser.key("Tab")
                assert browser.js("return document.activeElement!==document.body")
                browser.key("Shift+Tab")
                assert browser.js("return document.activeElement!==document.body")
    browser.viewport(1440, 1000)
    browser.click("Opções do usuário")
    browser.click("Revogar e sair")
    browser.wait("return !!document.querySelector('#login')")
    browser.navigate(FRONTEND_URL)
    login("viewer")
    browser.click("Fechar painel")
    browser.link("Abrir projeto ec")
    browser.link("Configuração YAML")
    browser.wait("return !!document.querySelector('textarea')")
    assert not browser.js("return Array.from(document.querySelectorAll('button')).some(e=>e.textContent==='Publicar configuração')")
    viewer_before = h.snapshot()
    assert h.call("POST", "/projects/ec/publications", tokens["viewer"], dict(requestId="viewer-denied", baseRevision=5, yaml=remote))[0] == 403
    assert h.call("POST", "/projects/ec/runs", tokens["viewer"], dict(requestId="viewer-run-denied", revisionId=5))[0] == 403
    assert h.snapshot() == viewer_before
    assert h.sql("SELECT count(*) FROM runs WHERE project='ec'").stdout.strip() == "1"
    browser.link("Execuções")
    assert not browser.js("return Array.from(document.querySelectorAll('button')).some(e=>e.textContent==='Executar revisão publicada')")
    passed("AC-03/04: viewer não recebe escrita; Server devolve 403 sem revisão/run novos")
    return {"seedSha256": first["sha256"], "publication": confirmed, "submission": run_receipt,
            "artifactSha256": hashlib.sha256(artifact).hexdigest(), "keyboard": captures,
            "visualVerdict": "BLOCKED: capturas técnicas sem parecer visual qualificado"}


def main(engine):
    ART.mkdir(exist_ok=True, parents=True)
    subprocess.run(
        ["docker", "exec", h.CONTAINER, "createdb", "-U", h.POSTGRES["user"], h.DATABASE],
        check=True,
    )  # Docker confiável; container dedicado e banco UUID, argv sem shell.
    results = []
    viewports = {}

    def passed(message):
        results.append(message)
        print("PASS " + message, flush=True)

    try:
        with (
            tempfile.TemporaryDirectory(prefix="ec-login-", dir=h.temporary_parent()) as directory,
            ExitStack() as cleanup,
        ):
            tmp = Path(directory)
            h.cli("migrate")
            tokens = {}
            for actor, project, role in [
                ("admin", "ec", "admin"),
                ("operator", "ec", "operator"),
                ("viewer", "ec", "viewer"),
                ("second-owner", "second", "admin"),
                ("archive-owner", "archived", "admin"),
                ("foreign", "other", "admin"),
                ("expired", "ec", "viewer"),
                ("revoked", "ec", "viewer"),
            ]:
                path = tmp / actor
                h.cli("provision", actor, project, role, str(path), "local")
                tokens[actor] = path.read_text()
            h.sql("INSERT INTO grants(project, identity, role) VALUES ('archived', 'admin', 'admin')")
            h.sql("INSERT INTO grants(project, identity, role) VALUES ('second', 'admin', 'viewer'), ('second', 'operator', 'viewer')")
            h.cli("set-project-active", "archived", "false")
            h.sql("UPDATE sessions SET expires=clock_timestamp()-interval '1 second' WHERE identity='expired'")
            h.cli("revoke", "revoked")
            server = h.start()
            cleanup.callback(h.stop, server)

            # Oráculos HTTP independentes da apresentação e sem efeitos de publicação.
            before = h.snapshot()
            for credential in (None, "invalid-session", tokens["expired"], tokens["revoked"]):
                assert h.call("GET", "/session", credential)[0] == 401
            session_status, session = h.call("GET", "/session", tokens["admin"])
            assert session_status == 200 and session["identity"] == "admin" and session["expires"]
            assert h.call("GET", "/projects", tokens["viewer"])[1]["projects"][0]["role"] == "viewer"
            assert h.call("GET", "/projects/ec/agents", tokens["foreign"])[0] == 404
            assert h.snapshot() == before
            passed("HTTP real rejeita sessão ausente/inválida/expirada/revogada e mantém escopo de projeto sem publicação")

            passwords = {actor: "fixture-password-for-" + actor for actor in tokens}
            for actor, password in passwords.items():
                subprocess.run(
                    [str(h.BIN), "set-password", actor], env=h.ENV,
                    input=password + "\n", text=True, capture_output=True, check=True,
                )

            browser = cleanup.enter_context(Browser(engine))
            browser.viewport(1440, 1000)
            browser.navigate(FRONTEND_URL)
            browser.wait("return !!document.querySelector('#login')")

            def screenshot(name):
                # A senha é esvaziada antes do request; nunca capturar segredo digitado.
                assert browser.js("return !document.querySelector('#password')?.value")
                viewports[name] = browser.js(
                    "return {width:innerWidth,height:innerHeight,dpr:devicePixelRatio,route:location.hash,theme:document.documentElement.dataset.theme,locale:navigator.language,platform:navigator.platform,zoom:'unknown'}"
                )
                (ART / name).write_bytes(base64.b64decode(browser.screenshot()))

            def private_state_absent():
                return browser.js(
                    """return localStorage.length===0 && sessionStorage.length===0 &&
                    !location.search && !location.hash &&
                    !document.body.innerText.includes(arguments[0]) &&
                    !document.documentElement.outerHTML.includes(arguments[0])""",
                    passwords["admin"],
                )

            def login(actor):
                browser.input("#login", actor)
                browser.input("#password", passwords[actor])
                browser.key("Enter")
                browser.wait("return document.querySelector('h1')?.textContent==='Projetos'")
                browser.wait("return document.activeElement.textContent==='Projetos'")
                browser.wait("return !!document.querySelector('#active-heading')")
                browser.click('Opções do usuário')
                assert browser.js(
                    "return Array.from(document.querySelectorAll('dd')).some(e=>e.textContent===arguments[0])",
                    actor,
                )
                assert not browser.js("return !!document.querySelector('#login')")

            assert browser.js("return document.activeElement.id==='login'")
            assert not browser.js("return !!document.querySelector('nav, .shell')")
            screenshot("login-desktop.png")
            browser.click("Entrar")
            browser.wait("return document.body.innerText.includes('Informe seu usuário')")
            assert browser.js("return document.activeElement.id==='login'")
            passed("Formulário vazio mantém foco e rejeita envio antes de autenticar")

            for actor in ("unknown-user", "admin"):
                browser.input("#login", actor)
                browser.input("#password", "incorrect-fixture-password")
                browser.key("Enter")
                browser.wait("return document.body.innerText.includes('Usuário ou senha incorretos')")
                assert browser.js("return document.activeElement.id==='password'")
                assert browser.js("return document.querySelector('#password').value===''")
                assert not browser.js("return !!document.querySelector('.session-confirmation')")
            screenshot("login-refused.png")
            assert h.snapshot() == before
            passed("Navegador recebe recusa genérica para usuário desconhecido/senha incorreta, limpa senha e permite nova tentativa")

            login("admin")
            assert browser.js("return !!document.querySelectorAll('dd')[1].textContent")
            assert private_state_absent()
            browser.click("Fechar painel")
            browser.wait("return document.querySelector('#active-projects')?.textContent.includes('ec')")
            assert browser.js("return document.querySelector('#inactive-projects').textContent.includes('archived')")
            assert not browser.js("return Array.from(document.querySelectorAll('.project-title')).some(e=>e.textContent==='other')")
            screenshot("home-desktop.png")
            browser.js("document.querySelector('#active-heading button').focus()")
            browser.key("Enter")
            assert not browser.js("return !!document.querySelector('#active-projects')")
            browser.key("Enter")
            assert browser.js("return !!document.querySelector('#active-projects')")
            browser.click("Configurações")
            browser.click("Escuro")
            browser.click("Fechar painel")
            screenshot("home-dark.png")
            for width, height, name in [(768, 1024, "home-tablet.png"), (390, 844, "home-mobile.png"), (320, 640, "home-reflow.png")]:
                browser.viewport(width, height)
                assert browser.js("return document.documentElement.scrollWidth<=innerWidth")
                screenshot(name)
            browser.viewport(1440, 1000)
            browser.click("Configurações")
            browser.click("Claro")
            browser.click("Fechar painel")
            passed("Home real agrupa ativos/inativos, filtra autorização, recolhe/reabre via teclado e mantém reflow/temas")
            passed("Login e senha confirmam identidade e validade reais; credencial ausente de DOM, URL e storages")

            # Recarregar perde somente a sessão em memória; não revoga no servidor.
            browser.navigate(FRONTEND_URL)
            browser.wait("return !!document.querySelector('#login')")
            assert not browser.js("return !!document.querySelector('.session-confirmation')")
            assert private_state_absent()
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='admin' AND NOT revoked").stdout.strip() != "0"
            passed("Recarregar remove sessão da aba sem inventar revogação remota")

            login("admin")
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='admin' AND NOT revoked").stdout.strip() == "2"
            browser.click("Revogar e sair")
            browser.wait("return !!document.querySelector('#login')")
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='admin' AND NOT revoked").stdout.strip() == "1"  # sessão da aba anterior permanece independente
            assert browser.js("return document.activeElement.id==='login'")
            assert private_state_absent()
            screenshot("login-ended.png")
            passed("Sair revoga sessão no Server e retorna formulário vazio com foco")

            # Outra identidade não herda a confirmação da sessão anterior.
            login("viewer")
            assert browser.js("return document.querySelector('#workspace-user dd').textContent==='viewer'")
            assert not browser.js("return Array.from(document.querySelectorAll('.project-title')).some(e=>e.textContent==='archived')")
            browser.click("Revogar e sair")
            browser.wait("return !!document.querySelector('#login')")
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='viewer' AND NOT revoked AND expires>clock_timestamp()").stdout.strip() == "0"
            passed("Troca de identidade usa nova sessão e revoga somente seu token")

            # O foco da janela revalida a sessão no Server, sem simular seu relógio.
            fresh = tmp / "viewer-fresh"
            h.cli("provision", "viewer", "ec", "viewer", str(fresh), "local")
            tokens["viewer"] = fresh.read_text()
            login("viewer")
            h.sql("UPDATE sessions SET expires=clock_timestamp()-interval '1 second' WHERE identity='viewer'")
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='viewer' AND NOT revoked AND expires>clock_timestamp()").stdout.strip() == "0"
            browser.js("window.dispatchEvent(new Event('focus'))")
            browser.wait("return !!document.querySelector('#login')")
            assert not browser.js("return !!document.querySelector('.workspace, .session-details')")
            assert browser.js("return document.querySelector('#password').value===''")
            browser.wait("return document.activeElement.id==='login'")
            screenshot("login-expired.png")
            passed("Expiração real no PostgreSQL é detectada ao retornar à janela e remove identidade e confirmação")

            fresh = tmp / "viewer-revalidation"
            h.cli("provision", "viewer", "ec", "viewer", str(fresh), "local")
            tokens["viewer"] = fresh.read_text()
            login("viewer")
            h.cli("revoke", "viewer")
            assert h.sql("SELECT count(*) FROM sessions WHERE identity='viewer' AND NOT revoked AND expires>clock_timestamp()").stdout.strip() == "0"
            browser.js("window.dispatchEvent(new Event('focus'))")
            browser.wait("return !!document.querySelector('#login')")
            assert not browser.js("return !!document.querySelector('.workspace, .session-details')")
            assert browser.js("return document.querySelector('#password').value===''")
            browser.wait("return document.activeElement.id==='login'")
            screenshot("login-revoked.png")
            passed("Revogação administrativa real é detectada ao retornar à janela e remove identidade e confirmação")

            for width, height, name in [
                (768, 1024, "login-tablet.png"),
                (390, 844, "login-mobile.png"),
                (320, 900, "login-reflow.png"),
                (320, 480, "login-short.png"),
            ]:
                browser.viewport(width, height)
                assert browser.js("return document.documentElement.scrollWidth<=innerWidth")
                assert browser.js("return document.querySelector('#login').getBoundingClientRect().width>0")
                screenshot(name)
                if height == 480:
                    browser.js("document.querySelector('button[type=submit]').scrollIntoView({block:'center'})")
                    assert browser.js("const r=document.querySelector('button[type=submit]').getBoundingClientRect(); return r.top>=0 && r.bottom<=innerHeight")
                    browser.js("document.querySelector('#login').focus()")
                    assert browser.js("const r=document.querySelector('#login').getBoundingClientRect(); return r.top>=0 && r.bottom<=innerHeight")
            browser.js("document.querySelector('.skip').focus()")
            browser.key("Enter")
            assert browser.js("return document.activeElement.id==='access-content'")
            browser.key("Tab")
            assert browser.js("return document.activeElement.id==='login'")
            assert h.snapshot() == before
            passed("Desktop/tablet/mobile e reflow 320 CSS px sem overflow; skip link e Tab alcançam o campo")

            # Todos os oráculos sem mutação acima terminam antes da jornada de escrita.
            session_unchanged = h.snapshot() == before
            assert session_unchanged
            # set-password revogou os bearers iniciais. Os oráculos de domínio
            # usam sessões novas e independentes dos logins/logout do navegador.
            journey_tokens = {}
            for actor in ("admin", "operator", "viewer", "foreign"):
                issued = api("POST", "/session", None,
                             dict(login=actor, password=passwords[actor]))
                assert issued["identity"] == actor and issued["expires"]
                journey_tokens[actor] = issued["token"]
                assert api("GET", "/session", journey_tokens[actor])["identity"] == actor
            journey = workflow(browser, journey_tokens, tmp, login, screenshot, passed)
            form_journey = form_workflow(
                browser, journey_tokens, login, screenshot, passed, api, h,
            )
            browser.close()
            (ART / "browser-results.json").write_text(
                json.dumps(
                    {
                        "browser": browser.observed,
                        "results": results,
                        "viewports": viewports,
                        "oracles": {
                            "sessionEndpoint": "/api/v1/session",
                            "logoutStatus": 401,
                            "sessionOnlyStateUnchanged": session_unchanged,
                            "journey": journey,
                            "pipelineForm": form_journey,
                        },
                        "limitations": [
                            "Campos usam eventos DOM; envio por Enter, cliques e teclado via Playwright. Sem leitor de tela.",
                            "Reflow observado em 320 CSS px; não demonstra zoom nativo 400% nem certificação WCAG completa.",
                            "Capturas e trilhas são técnicas; AC-07 bloqueado sem autoridade/adaptador/parecer visual qualificados.",
                            "Revalidação exercitada pelo evento de foco da janela; intervalo periódico não é acelerado por este harness.",
                        ],
                    },
                    ensure_ascii=False,
                    indent=2,
                ) + "\n"
            )
    finally:
        subprocess.run(
            ["docker", "exec", h.CONTAINER, "dropdb", "-U", h.POSTGRES["user"], "--force", h.DATABASE],
            check=True,
        )  # Docker confiável; banco UUID dedicado, argv sem shell.


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CONFIG["browser"]["journey"]["engines"]:
        raise SystemExit("uso: frontend_browser.py chromium|firefox")
    try:
        main(sys.argv[1])
    except Blocked as error:
        print("blocked: " + str(error), file=sys.stderr)
        raise SystemExit(3) from error
