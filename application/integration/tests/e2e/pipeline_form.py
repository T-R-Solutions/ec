"""Formulário real: bytes enviados, projeção do Server e persistência HTTP/SQL.

Este trecho roda depois da jornada YAML, sem alterar seus contadores/oráculos.
Capturas registram estados técnicos; não constituem parecer visual.
"""

import hashlib
import json


FIELDS = (
    "apiVersion", "kind", "project", "pipeline", "repository", "commit",
    "script", "timeoutSeconds", "artifact",
)
IDENTITY = ("apiVersion", "kind", "project")


def quoted_scalar(value):
    """Fixture YAML independente; escapes impedem folding de C1/BOM/LS/PS."""
    encoded = json.dumps(value, ensure_ascii=False)
    for character in (*map(chr, range(0x7F, 0xA0)), "\ufeff", "\u2028", "\u2029"):
        encoded = encoded.replace(character, "\\u" + format(ord(character), "04x"))
    return encoded


def source_for(model, *, comment=None, newline="\n"):
    lines = [field + ": " + quoted_scalar(model[field]) for field in FIELDS]
    if comment:
        lines.insert(0, "# " + comment)
    return newline.join([*lines, ""])


def workflow(browser, tokens, login, screenshot, passed, api, harness):
    """FORMULARIO-PIPELINE AC-01–04: browser/Server/PostgreSQL, sem mocks."""
    admin = tokens["admin"]
    project = api("GET", "/projects/ec", admin)
    previous = api("GET", "/projects/ec/revisions/" + str(project["published"]), admin)
    model = dict(previous["projection"])
    model["timeoutSeconds"] = "0030"
    model["script"] = 'printf "aspas" \\caminho\tTAB\nLF\rCR\x01\x7f\x85\ufeff😀\u2028LS\u2029PS'
    original = source_for(model, comment="form fixture: comentários e CRLF", newline="\r\n")
    validation = api("POST", "/projects/ec/validation", admin, {"yaml": original})
    assert validation == {"valid": True, "projection": model}
    seed = api("POST", "/projects/ec/publications", admin, {
        "requestId": "browser-form-seed", "baseRevision": project["published"], "yaml": original,
    })
    base = seed["revision"]
    assert api("GET", "/projects/ec/revisions/" + str(base), admin)["yaml"].encode() == original.encode()

    # A jornada anterior termina como viewer. Recarregar realmente o documento
    # limpa a sessão e o wrapper de transporte anteriores, preservando a rota.
    browser.click("Opções do usuário")
    browser.click("Revogar e sair")
    browser.wait("return !!document.querySelector('#login')")
    browser.reload()
    browser.wait("return !!document.querySelector('#login')")
    browser.js("location.hash='#/'")
    login("admin")
    browser.click("Fechar painel")
    browser.js(r"""
        const nativeFetch=window.fetch.bind(window);
        window.__ecForm={requests:[]};
        window.fetch=async function(input,init) {
          const path=new URL(typeof input==='string'?input:input.url,location.href).pathname;
          if(init?.method!=='POST' || !/\/(validation|publications)$/.test(path))
            return nativeFetch(input,init);
          const entry={path,body:init.body,done:false};
          window.__ecForm.requests.push(entry);
          const response=await nativeFetch(input,init);
          entry.status=response.status;
          entry.response=await response.clone().json();
          entry.done=true;
          return response;
        };
    """)

    def contains(text):
        browser.wait("return document.body.innerText.includes(" + json.dumps(text) + ")")

    def route(value):
        browser.js("location.hash=arguments[0]", value)
        browser.wait("return location.hash===" + json.dumps(value))

    def requests(kind):
        return browser.js(
            "return window.__ecForm.requests.filter(v=>v.path.endsWith('/'+arguments[0]))", kind,
        )

    def mode(name):
        label = "YAML" if name == "yaml" else "Formulário"
        browser.wait("return !!document.querySelector('#configuration-mode-" + name + "')")
        browser.click(label)
        browser.wait("return document.querySelector('#configuration-mode-" + name + "').getAttribute('aria-pressed')==='true'")
        if name == "form":
            browser.wait("return !!document.querySelector('#pipeline-field-artifact')")
        else:
            browser.wait("return !!document.querySelector('#yaml-editor')")

    def fields_equal(expected, *, readonly=False):
        browser.wait("""
            return Object.entries(""" + json.dumps(expected) + """).every(([field,value])=>{
              const element=document.querySelector('#pipeline-field-'+field);
              return element && element.value===value.replace(/\\r\\n?/g,'\\n');
            })
        """)
        assert browser.js("""
            return arguments[0].every(field=>{
              const element=document.querySelector('#pipeline-field-'+field);
              return element.readOnly || element.disabled;
            })
        """, list(FIELDS if readonly else IDENTITY))

    def base_is(revision):
        contains("Rascunho da sessão · base r" + str(revision) + " ·")

    def validate(expected_source, expected_projection=None):
        count = len(requests("validation"))
        browser.wait("return Array.from(document.querySelectorAll('button')).some(e=>e.textContent==='Validar YAML' && !e.disabled)")
        browser.click("Validar YAML")
        browser.wait("return window.__ecForm.requests.filter(v=>v.path.endsWith('/validation')&&v.done).length>" + str(count))
        request = requests("validation")[-1]
        assert request["status"] == 200
        assert json.loads(request["body"])["yaml"].encode() == expected_source.encode()
        if expected_projection is not None:
            assert request["response"] == {"valid": True, "projection": expected_projection}
            contains("YAML válido")
        return request["response"]

    captures = []

    def capture_state(state):
        for theme, button in (("light", "Claro"), ("dark", "Escuro")):
            browser.click("Configurações")
            browser.click(button)
            browser.click("Fechar painel")
            for width, height, size in ((1440, 1000, "desktop"), (768, 1024, "tablet"), (320, 900, "reflow")):
                browser.viewport(width, height)
                assert browser.js("return document.documentElement.scrollWidth<=innerWidth")
                target = {"confirmation": "#form-comparison", "invalid": "#yaml-validation"}.get(state, "#pipeline-form-heading")
                browser.js("document.querySelector(arguments[0]).scrollIntoView({block:'start'})", target)
                name = "form-" + state + "-" + theme + "-" + size + ".png"
                screenshot(name)
                captures.append({"state": state, "theme": theme, "width": width, "artifact": name})
        browser.viewport(1440, 1000)

    route("#/projects/ec/configuration")
    browser.wait("return document.querySelector('#yaml-editor')?.value.includes('form fixture')")
    assert browser.js("return document.querySelector('#configuration-mode-yaml').getAttribute('aria-pressed')==='true'")
    unchanged = harness.snapshot()
    validate(original, model)
    mode("form")
    fields_equal(model)
    capture_state("valid")
    # Keyboard activation follows the same mode contract as pointer activation.
    browser.js("document.querySelector('#configuration-mode-yaml').focus()")
    browser.key("Enter")
    browser.wait("return document.querySelector('#configuration-mode-yaml').getAttribute('aria-pressed')==='true'")
    validate(original, model)
    mode("form")
    fields_equal(model)
    mode("yaml")
    validate(original, model)
    base_is(base)
    assert harness.snapshot() == unchanged and requests("publications") == []
    passed("FORM AC-01: nove campos, strings 0030/escapes/Unicode, comentários e CRLF; alternância por clique/teclado conserva bytes e base")

    mode("form")
    edited = {**model, "pipeline": "form-edited", "artifact": "form-result.txt"}
    browser.input("#pipeline-field-pipeline", edited["pipeline"])
    browser.input("#pipeline-field-artifact", edited["artifact"])

    def review():
        browser.click("Revisar alteração do Formulário")
        browser.wait("return !!document.querySelector('#form-candidate-yaml')")
        assert browser.js("return document.querySelector('#form-original-yaml').textContent") == original
        notice = browser.js("return document.querySelector('#form-comparison').innerText")
        assert "comentários" in notice.casefold() and "CRLF" in notice
        candidate = browser.js("return document.querySelector('#form-candidate-yaml').textContent")
        assert candidate != original
        result = api("POST", "/projects/ec/validation", admin, {"yaml": candidate})
        assert result == {"valid": True, "projection": edited}
        candidate_requests = [entry for entry in requests("validation")
                              if json.loads(entry["body"])["yaml"] == candidate]
        assert candidate_requests and candidate_requests[-1]["done"]
        assert candidate_requests[-1]["response"] == result
        base_is(base)
        return candidate

    candidate = review()
    capture_state("confirmation")
    browser.click("Cancelar alteração")
    browser.wait("return !document.querySelector('#form-comparison')")
    mode("yaml")
    validate(original, model)
    base_is(base)
    assert harness.snapshot() == unchanged and requests("publications") == []
    mode("form")
    # Cancellation may discard the separate form edit buffer; repeat explicit edits.
    browser.input("#pipeline-field-pipeline", edited["pipeline"])
    browser.input("#pipeline-field-artifact", edited["artifact"])
    assert review() == candidate
    browser.click("Aplicar ao rascunho")
    browser.wait("return !document.querySelector('#form-comparison')")
    mode("yaml")
    assert browser.js("return document.querySelector('#yaml-editor').value") == candidate
    validate(candidate, edited)
    mode("form")
    fields_equal(edited)
    base_is(base)
    assert harness.snapshot() == unchanged and requests("publications") == []
    passed("FORM AC-02: comparação explicita comentários/CRLF; cancelar conserva bytes/base e aplicar muda só pipeline/artifact sem publicação")

    mode("yaml")
    invalid = "pipeline: ["
    browser.input("#yaml-editor", invalid)
    invalid_result = validate(invalid)
    assert invalid_result["valid"] is False and invalid_result["diagnostic"]["code"]
    contains("YAML inválido")
    assert browser.js("return Array.from(document.querySelectorAll('button')).find(e=>e.textContent==='Publicar configuração').disabled")
    mode("form")
    fields_equal(edited, readonly=True)
    assert browser.js("return /última projeção válida/i.test(document.body.innerText)")
    capture_state("invalid")
    mode("yaml")
    assert browser.js("return document.querySelector('#yaml-editor').value") == invalid
    corrected = {**edited, "pipeline": "form-corrected"}
    corrected_source = source_for(corrected, comment="corrected after invalid YAML")
    browser.input("#yaml-editor", corrected_source)
    validate(corrected_source, corrected)
    mode("form")
    fields_equal(corrected)
    assert harness.snapshot() == unchanged and requests("publications") == []
    base_is(base)
    passed("FORM AC-03: válido→inválido→corrigido mostra diagnóstico/última projeção readonly, bloqueia publicação e recupera projeção atual")

    # Publicação da edição por Formulário usa a base da revisão carregada.
    final_model = {**corrected, "pipeline": "form-published"}
    browser.input("#pipeline-field-pipeline", final_model["pipeline"])
    browser.click("Revisar alteração do Formulário")
    browser.wait("return !!document.querySelector('#form-candidate-yaml')")
    publication_source = browser.js("return document.querySelector('#form-candidate-yaml').textContent")
    assert api("POST", "/projects/ec/validation", admin, {"yaml": publication_source}) == {"valid": True, "projection": final_model}
    browser.click("Aplicar ao rascunho")
    mode("yaml")
    validate(publication_source, final_model)
    base_is(base)
    mode("form")
    browser.click("Publicar configuração")
    contains("Publicação confirmada")
    publication = requests("publications")[-1]
    assert publication["done"] and publication["status"] == 200
    payload = json.loads(publication["body"])
    assert set(payload) == {"requestId", "baseRevision", "yaml"}
    assert payload["baseRevision"] == base and payload["yaml"] == publication_source
    receipt = api("GET", "/projects/ec/receipts/" + payload["requestId"], admin)
    revision = api("GET", "/projects/ec/revisions/" + str(base + 1), admin)
    digest = hashlib.sha256(publication_source.encode()).hexdigest()
    assert receipt["revision"] == base + 1 and receipt["sha256"] == digest
    assert revision["yaml"].encode() == publication_source.encode()
    assert revision["sha256"] == digest and revision["projection"] == final_model
    persisted = harness.sql(
        "SELECT encode(yaml,'hex'),hash,projection FROM revisions WHERE project='ec' AND revision=:'revision'",
        revision=base + 1,
    ).stdout.strip().split("|", 2)
    assert bytes.fromhex(persisted[0]) == publication_source.encode()
    assert persisted[1] == digest and json.loads(persisted[2]) == final_model
    assert harness.sql(
        "SELECT base::text||':'||revision::text FROM receipts WHERE project='ec' AND identity='admin' AND request_id=:'request_id'",
        request_id=payload["requestId"],
    ).stdout.strip() == str(base) + ":" + str(base + 1)
    assert harness.sql("SELECT count(*) FROM revisions WHERE project='ec'").stdout.strip() == str(base + 1)
    base_is(base + 1)
    contains("Último recibo confirmado: r" + str(base + 1))
    passed("FORM AC-04: publicação por Formulário envia YAML exibido/base original; HTTP e SQL conferem nove campos, bytes, hash e recibo únicos")

    empty_before = harness.snapshot()
    route("#/projects/archived/configuration")
    browser.wait("return document.querySelector('#yaml-editor')?.value===''")
    mode("form")
    empty = {field: "" for field in FIELDS}
    empty.update(apiVersion="ec/v1alpha1", kind="ProjectPipeline", project="archived")
    fields_equal(empty)
    base_is(0)
    mode("yaml")
    assert browser.js("return document.querySelector('#yaml-editor').value") == ""
    mode("form")
    first_draft = {**final_model, "project": "archived", "pipeline": "first-form-draft"}
    # Values come from this run's admitted Git fixture, never product defaults.
    for field in FIELDS:
        if field not in IDENTITY:
            browser.input("#pipeline-field-" + field, first_draft[field])
    # The textarea DOM normalizes the explicit script edit, unlike untouched fields.
    first_draft["script"] = first_draft["script"].replace("\r\n", "\n").replace("\r", "\n")
    browser.click("Revisar alteração do Formulário")
    browser.wait("return !!document.querySelector('#form-candidate-yaml')")
    empty_candidate = browser.js("return document.querySelector('#form-candidate-yaml').textContent")
    assert api("POST", "/projects/archived/validation", admin, {"yaml": empty_candidate}) == {"valid": True, "projection": first_draft}
    browser.click("Aplicar ao rascunho")
    mode("yaml")
    validate(empty_candidate, first_draft)
    base_is(0)
    assert harness.snapshot() == empty_before
    assert len(requests("publications")) == 1
    assert api("GET", "/projects/archived", admin)["published"] == 0
    passed("FORM AC-01/02: projeto sem revisão inicia só identidade, alterna vazio sem gerar YAML e aplica primeiro rascunho validado sem publicar")
    return {
        "baseRevision": base, "seedSha256": seed["sha256"], "publication": receipt,
        "publishedSha256": digest, "fields": list(FIELDS), "captures": captures,
        "emptyProjectPublishedRevision": 0,
        "visualVerdict": "BLOCKED: capturas técnicas sem parecer visual qualificado",
    }
