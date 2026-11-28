"""Login real via Playwright, Server e PostgreSQL descartável.

A reconstrução do frontend retirou editor, execução e demonstrações da UI.
Esses contratos de domínio continuam nos harnesses HTTP de integração; esta
jornada observa sessão e home de projetos autorizados realmente expostos pela tela.
Sem credenciais em traces, URLs, resultados ou screenshots.
"""

import base64
import json
import os
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "integration"))
import publication_http as h
from browser_driver import Blocked, Browser
from settings import CONFIG

ART = (
    Path(os.environ["EC_E2E_ARTIFACT_DIR"])
    if "EC_E2E_ARTIFACT_DIR" in os.environ
    else Path(tempfile.mkdtemp(prefix="ec-login-evidence-"))
)
FRONTEND_URL = "http://" + h.SERVICES["http"]["host"] + ":" + str(h.SERVICES["frontend"]["port"])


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
                ("viewer", "ec", "viewer"),
                ("archive-owner", "archived", "admin"),
                ("foreign", "other", "admin"),
                ("expired", "ec", "viewer"),
                ("revoked", "ec", "viewer"),
            ]:
                path = tmp / actor
                h.cli("provision", actor, project, role, str(path), "local")
                tokens[actor] = path.read_text()
            h.sql("INSERT INTO grants(project, identity, role) VALUES ('archived', 'admin', 'admin')")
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
                    "return {width:innerWidth,height:innerHeight,dpr:devicePixelRatio}"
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
                            "publishedStateUnchanged": h.snapshot() == before,
                        },
                        "limitations": [
                            "Campos usam eventos DOM; envio por Enter, cliques e teclado via Playwright. Sem leitor de tela.",
                            "Reflow observado em 320 CSS px; não demonstra zoom nativo 400% nem certificação WCAG completa.",
                            "Editor e operação retirados da UI por reconstrução; contratos de domínio permanecem nos harnesses HTTP.",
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
