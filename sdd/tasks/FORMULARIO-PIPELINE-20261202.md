# FORMULARIO-PIPELINE-20261202 — Editar pipeline de uma etapa em Formulário e YAML

- Data de abertura: 2026-12-02
- Rota: Completa — a projeção bidirecional pode alterar os bytes e a semântica de configuração publicados e deve preservar a revisão-base
- Revisão atual: r1
- Impacto de layout: sim — abas de configuração, Formulário e comparação da alteração textual
- ACs visuais: AC-06
- Spec(s): `sdd/specs/first-functional-journey.md`
- Estado: bloqueada
- Base de governança: `sdd/tasks/FORMULARIO-PIPELINE-20261202/base-r1.json` | SHA-256: `e992196d4fa81fdf37985dcc63cf0bd2e47a2b8f2b83989e5f5b667d5875511a`

**Aceite visual bloqueado.** Em 2026-12-02 seguem ausentes a autoridade protegida e o
adaptador de sessão real. A qualificação requer os ensaios reais e a retomada manual
do mantenedor em [REVISOR-VISUAL-E0-20261201](REVISOR-VISUAL-E0-20261201.md#revisão-r2--2026-12-01).

## 1. Prompt

Pedido original (literal): "1execute"

### 1 - Objetivos

Adicionar o modo Formulário para a configuração web de um pipeline de uma etapa.
Operadores e administradores editam e publicam pelo fluxo vigente, e leitores consultam
os dados do projeto conforme o contrato. Reusar a jornada YAML de
[JORNADA-WEB-20261202](JORNADA-WEB-20261202.md) e o modelo de ProjectPipeline da
[primeira jornada](../specs/first-functional-journey.md).

### 2 - Requisitos

- Alternar Formulário e YAML no rascunho do projeto corrente. Os nove campos de ProjectPipeline v1alpha1 compartilham semântica e revisão-base sob POL-02.
- Reutilizar o parser/schema do Server para obter a projeção e validar a alteração. Mostrar diagnóstico no YAML inválido e conservar a última projeção válida, sem permitir que ela substitua implicitamente o YAML inválido.
- Ao abrir ou alternar modos sem editar, preservar os bytes originais, inclusive comentários e quebras de linha. Quando uma edição exigir reserialização com mudança de apresentação, mostrar a comparação antes de aplicar explicitamente ao rascunho. Cancelar conserva os bytes.
- Permitir o primeiro rascunho sem revisão publicada, com valores de identidade do recurso conhecidos e campos editáveis sem fixture de caminho ou de commit.
- Reutilizar validação, publicação, base, conflitos e recibo existentes. Edições posteriores, respostas atrasadas e mudança de projeto ou sessão não podem reaplicar uma projeção antiga nem alterar um pedido de publicação já enviado.

### 3 - Restrições

- NÃO introduzir outro formato canônico, parser yaml divergente, dependência nova sem necessidade, alteração de schema, contrato HTTP, dados ou mecanismos de publicação.
- NÃO ampliar o escopo para modo Visual, DAG, Console de Agents, segredos ou jobs não confiáveis. Usar as regras de layout e teclado do Ec.
- NÃO substituir o parecer visual formal por captura técnica e não mudar critérios de outras tasks para preservar aprovações.
- Permissões: código, documentação e verificações focadas locais. Commit, push, downloads, manutenção central e verificação completa seguem AGENTS.md.

### 4 - Critérios de Aceitação

- AC-01: Formulário e YAML representam o mesmo pipeline de uma etapa | método: testes focados de projeção e navegador com revisão real contendo todos os campos, comentários e CRLF, além de projeto sem revisão | esperado: campos v1 exibidos e sincronizados, abrir ou alternar sem editar conserva os bytes e a base, e projeto sem revisão pode iniciar o rascunho sem dados ilustrativos.
- AC-02: Alteração pelo Formulário escreve somente o rascunho escolhido | método: editar campos, revisar comparação, cancelar, repetir/aplicar, alternar para YAML e voltar e comparar projeção do Server | esperado: cancelar mantém texto e base, aplicar atualiza apenas os campos editados semanticamente, perdas de apresentação são revisáveis antes da confirmação e a troca de modo não publica.
- AC-03: YAML inválido e respostas obsoletas não sobrescrevem rascunho ou projeção válida | método: teste de navegador válido → inválido → corrigido e testes determinísticos de validação concorrente, troca de projeto e saída | esperado: diagnóstico do Server e última projeção válida distinguíveis, publicação bloqueada para texto inválido, resposta velha não altera estado atual e correção atualiza projeção.
- AC-04: Publicação pelo fluxo do Formulário usa a mesma base e os mesmos controles do YAML | método: browser com Server/PostgreSQL, editar e aplicar no Formulário, publicar e consultar a revisão persistida e o recibo, rodando regressões atuais de viewer e conflito/reenvio | esperado: payload é o YAML exibido, base original permanece até aceite do Server, revisão e recibo refletem todos os campos e mantêm os controles existentes.
- AC-05: Verificação técnica e documentação do incremento | método: npm --prefix application/server/frontend run typecheck, npm --prefix application/server/frontend test, npm --prefix application/server/frontend run build, teste de fronteiras e inspeção de docs/specs | esperado: comandos exit 0, critérios técnicos observados em testes focados e documentação descreve alternância, confirmação antes de reserializar e limites da capacidade.
- AC-06: Formulário, alternância e prévia renderizados atendem RQ-01 | método: parecer isolado qualificado conferindo DESIGN.md, regras de telas §§13–14 e 17, navegação por teclado, desktop/tablet/320 CSS px, temas claro/escuro e estados válido, inválido e confirmação | esperado: controles rotulados, foco perceptível, conteúdo e ações legíveis sem corte e parecer qualificado sem bloqueante obrigatório.

### 5 - Entrega

- Componentes e modelo do Formulário, testes focados, harness real, doc/spec e evidências do SDD.
- Regra de conclusão: declarar somente com AC-01 a AC-06 APPROVED ou NOT APPLICABLE justificado e fechamento exit 0. Registrar bloqueio com a retomada quando faltar o parecer visual qualificado.

## 2. Esclarecimentos

SUPOSIÇÃO: "1execute" autoriza a execução do próximo incremento de produto proposto,
o Formulário do pipeline de uma etapa no recorte local já implementado. A qualificação
E0 do revisor segue com o mantenedor conforme sua autorização vigente.

## 3. Especificação

Motivação: editar o recurso de uma etapa por campos sem criar outra autoridade de configuração. Atores: operator/admin editam e publicam; viewer consulta. Cenário principal: abrir revisão, projetar, editar, comparar, aplicar e publicar com a mesma base.

- REQ-01: representar os nove campos pelo parser/schema do Server, preservar bytes/base no no-op e iniciar projeto vazio sem exemplo executável.
- REQ-02: editar campos em estado separado, validar candidato e exigir comparação/confirmar antes de substituir o YAML; cancelar conserva o original.
- REQ-03: distinguir texto inválido e última projeção válida; bloquear aplicação obsoleta por texto/base/projeto/sessão.
- REQ-04: reutilizar publicação e recibos com snapshot imutável e autorização existente.
- REQ-05: demonstrar os cenários técnicos em testes locais e browser real, documentando capacidade e limites.
- REQ-06: controles, alternância e comparação seguem RQ-01; aprovação depende de revisor isolado qualificado.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06

Cenários rejeitados: YAML inválido → diagnóstico e última projeção identificada, sem substituir texto; candidato com semântica divergente → recusa; confirmação antiga após edição/base/sessão → não aplicar; publicação pendente → mesmo snapshot para recibo/reenvio; falta de parecer protegido → AC-06 UNVERIFIED.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Model e projeção textual dos nove campos obtidos em /validation; YAML inicial | Parser paralelo e conversão numérica perderiam semântica ou bytes |
| D-02 | REQ-02 | Cópia editável, serialize existente, candidato validado e projeção comparada campo a campo, prévia e confirmação vinculada | Regravar ao trocar modo descartaria comentários/CRLF silenciosamente |
| D-03 | REQ-03 | Última projeção válida separada; respostas vinculadas a texto/base/projeto/geração de sessão | Resposta sem vínculo reaplicaria rascunho obsoleto |
| D-04 | REQ-04 | Reusar store de publicação/base/recibo e seu pedido imutável | Novo pipeline de envio duplicaria controles existentes |
| D-05 | REQ-01, REQ-02, REQ-03, REQ-04, REQ-05 | Testes determinísticos + harness Chromium/Firefox com Server/PostgreSQL e oráculos HTTP/SQL; docs vivas | Só mocks não demonstrariam persistência e equivalência real |
| D-06 | REQ-06 | Controles nativos, tokens existentes, comparação legível; manter bloqueio visual explícito | Captura técnica não substitui parecer qualificado |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2, raiz | prompt e critérios observáveis |
| `.codex/skills/ec-semantic-configuration-projections/SKILL.md` | projeção bidirecional | no-op, fonte preservada e modelo válido separado |
| `.codex/skills/frontend-form-engineering/SKILL.md` | campos e confirmação | baseline, candidato, pedido e aceite separados |
| `.codex/skills/frontend-testing/SKILL.md` | testes browser e componente | fronteiras, estados e oráculos independentes |
| `.codex/skills/design-system/SKILL.md` | planejamento/composição | controles e tokens existentes; layout-core como referência de método |
| `.codex/skills/software-testing/SKILL.md` | planejamento/verificação | cobertura de risco e limites da evidência |
| `.codex/skills/technical-documentation/SKILL.md` | guias/spec | comportamento implementado e limites |
| `.codex/skills/readme-lifecycle-engineering/SKILL.md` | README configuration obsoleto | entrada atual e links para guia canônico |

ADR: NOT APPLICABLE — sem política, schema ou contrato HTTP novos.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `application/server/frontend/src/domains/configuration/src/` (frontend) | — | Vitest AC-01 | nove campos e vazio projetados sem alterar bytes | `ec-semantic-configuration-projections` |
| T-02 | D-02 | `application/server/frontend/src/domains/configuration/src/` (frontend) | T-01 | Vitest AC-02 | candidato validado e confirmação preserva cancelamento | `frontend-form-engineering` |
| T-03 | D-03 | `application/server/frontend/src/domains/configuration/src/` (frontend) | T-01 | Vitest AC-03 | obsoletos e inválidos protegidos | `ec-semantic-configuration-projections` |
| T-04 | D-04 | `application/server/frontend/src/domains/configuration/src/` (frontend) | T-02, T-03 | Vitest AC-04 | pending e recibos preservados | `frontend-form-engineering` |
| T-05 | D-05 | `application/integration/tests/e2e/frontend_browser.py`, `application/integration/tests/e2e/pipeline_form.py`, `application/integration/tests/e2e/README.md` (harness) | T-04 para execução; seletores permitem escrita paralela | Chromium/Firefox reais AC-01, AC-02, AC-03, AC-04, AC-05 | campos, bytes, cancelamento, publicação/recibo e regressões observados | `frontend-testing` |
| T-06 | D-05 | `docs/development/frontend.md`, `application/server/frontend/README.md`, `application/server/frontend/src/domains/configuration/README.md`, `sdd/specs/first-functional-journey.md`, `sdd/project.md`, `sdd/tasks/FORMULARIO-PIPELINE-20261202.md` (orquestrador) | T-04, T-05 | typecheck/test/build, fronteiras e inspeção docs AC-05 | documentação atual e verificação independente registradas | `technical-documentation`, `readme-lifecycle-engineering`, `software-testing` |
| T-07 | D-06 | `application/server/frontend/src/app/style.css` (frontend), `application/server/frontend/DESIGN.md` (orquestrador) | T-02 | inspeção técnica AC-06; parecer isolado quando disponível | superfícies prontas, bloqueio visual explícito | `frontend-form-engineering` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task FORMULARIO-PIPELINE-20261202 --matrix`): exit 0. A primeira tentativa usou várias decisões numa célula e abreviou ACs; o parser exige uma decisão por item e IDs completos. A tabela foi separada antes da execução.

Conflitos com POL/GOV/RQ: nenhum. POL-02 conserva YAML canônico; RQ-01 mantém AC-06 obrigatório bloqueado por capacidade externa.

## 7. Execução

Planejamento independente: `/root/formulario/planejamento`, sem edição de código.
Implementação: `/root/formulario/frontend` (extra alto pela preservação bidirecional e concorrência),
`/root/formulario/harness` (normal, escrita disjunta). Nenhum especialista subdelegou.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01, T-02, T-03, T-04, T-07 | `application/server/frontend/src/domains/configuration/src/Configuration.vue`, `application/server/frontend/src/domains/configuration/src/Configuration.test.ts`, `application/server/frontend/src/domains/configuration/src/drafts.ts`, `application/server/frontend/src/domains/configuration/src/drafts.test.ts`, `application/server/frontend/src/domains/configuration/src/form.ts`, `application/server/frontend/src/domains/configuration/src/form.test.ts`, `application/server/frontend/src/domains/configuration/src/model.ts`, `application/server/frontend/src/domains/configuration/src/model.test.ts`, `application/server/frontend/src/app/style.css` | npm --prefix application/server/frontend run typecheck; npm --prefix application/server/frontend test; npm --prefix application/server/frontend run build; python3 -m unittest scripts.tests.test_application_boundaries | 0 | 87 testes em 15 arquivos; 10 testes de fronteiras. Logs frontend-* nesta task. |
| T-05 | `application/integration/tests/e2e/frontend_browser.py`, `application/integration/tests/e2e/pipeline_form.py`, `application/integration/tests/e2e/README.md` | py_compile com warnings como erro, inspeção do corpus/seletores e git diff --check | 0 | Escape Python inválido corrigido antes do gate. Rodada real run-JZz7LqmE Chromium e Firefox passou, com Server/PostgreSQL/Agent/Git e oráculos HTTP/SQL. |
| T-06 | `docs/development/frontend.md`, `application/server/frontend/README.md`, `application/server/frontend/src/domains/configuration/README.md`, `sdd/specs/first-functional-journey.md`, `sdd/project.md`, `sdd/tasks/FORMULARIO-PIPELINE-20261202.md`, `sdd/tasks/FORMULARIO-PIPELINE-20261202/` | inspeção de links locais de seis documentos | 0 | Guia canônico, capacidade incremental e limites atualizados; resultados finais dependem de observação. |
| T-07 | `application/server/frontend/DESIGN.md` | inspeção dos pré-requisitos visuais com Path.exists | 0 | Trust/service/session-adapter ausentes; não é parecer qualificado. |

Falhas e tentativas abandonadas: primeira matriz corrigida antes da execução; detalhes no item 6. Revisão durante execução identificou inicial vazio confundido com YAML apagado, watcher vinculado à rota, descarte de campos na alternância/revalidação e novo publish com campos pendentes. Corrigidos com testes focados antes do freeze. A primeira rodada passou 82 testes; a final passou 87 após regressões de bindings/edição pendente. Não houve falha browser na rodada deste incremento.

Runner focado (raiz): `TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox TOOLBOX_SELINUX_LABEL=shared bash scripts/automate.sh run --surface e2e --check chromium --check firefox`, exit 0, run-JZz7LqmE. Os onze passos passaram, incluindo governança, builds e ambos browsers. Inventários entrada/saída idênticos; 112 fontes funcionais conferidas com o snapshot sem divergência. PNGs temporários foram descartados pelo runner; browser-results conserva condições, estados e oráculos, sem parecer visual. Logs foram copiados byte a byte. Ajustes documentais posteriores registram os resultados; produto/harness permaneceram congelados.

## 8. Validação

Conferência de impacto de layout: alternância YAML/Formulário, campos, feedback da última projeção e comparação original/candidato acrescentam superfícies visíveis e interativas. A declaração sim e AC-06 correspondem à mudança. Capturas técnicas não substituem revisão visual qualificada; os quatro artefatos protegidos não foram emitidos porque os pré-requisitos estão ausentes.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/visual-prerequisites.txt` | material | `2b503d14c73ea9d47d7d0d378b26f0ae6ca2447d208af0a23122887a158b488a` |
| I-02 | `application/server/frontend/DESIGN.md` | oráculo | `e68774344d9246f1d47c11ed5c113a5c37f6fe6118ded6865ff7642978c46111` |
| I-03 | `application/server/frontend/src/domains/configuration/src/Configuration.vue` | material | `66d8b8a7982bd0551cecc340fa5e918ba1d0b0beb93df90ebb2e466fbc02356d` |
| I-04 | `application/server/frontend/src/domains/configuration/src/drafts.ts` | material | `4b879c39cb5a57201355d7b616194b9b9b502038d499436e87e61b68cfa88634` |
| I-05 | `application/server/frontend/src/domains/configuration/src/form.ts` | material | `9b643e3a5c1255d4c4ad73c18cd008dafad2055878baee3390a7c7cda38e8947` |
| I-06 | `application/server/frontend/src/domains/configuration/src/model.ts` | material | `8ad4aec438f236132403729bbcb9c1182a58bee538d40026956f5e0e33ab27e0` |
| I-07 | `application/server/frontend/src/domains/configuration/src/publication.ts` | material | `f734af0dde977426764b970f3a39275afe20f6a91f0895804a8dc109d6b239f7` |
| I-08 | `application/server/frontend/src/app/style.css` | material | `60d462230e36c5b7dbcd89fce0dd07c736b8b7a91a6c31e7e37bccd5add94a7b` |
| I-09 | `application/server/frontend/src/domains/configuration/src/Configuration.test.ts` | oráculo | `5e3fc016e4ac57d51ba5d459b066c0df8260295c54a53315132dce48899c4b6e` |
| I-10 | `application/server/frontend/src/domains/configuration/src/drafts.test.ts` | oráculo | `57ff1b2cbf9dc323cac40c9a10fb939e20eedb0d6eea0d79e3a30ae7c1e6f3f6` |
| I-11 | `application/server/frontend/src/domains/configuration/src/form.test.ts` | oráculo | `ee96d5cd69aeb8aa4a85cc0186137cb3422f718014b99c13ef179d5e36c32a11` |
| I-12 | `application/server/frontend/src/domains/configuration/src/model.test.ts` | oráculo | `47de7d4512d765e1100154d5020e9c10a8edae5bd52b9d88f6b3964b5b9525bb` |
| I-13 | `application/integration/tests/e2e/pipeline_form.py` | oráculo | `a473337259e853bae0ff36ec0c2df5ca4d21d69b06375fd7c9630e1ea1cf59e5` |
| I-14 | `application/integration/tests/e2e/frontend_browser.py` | oráculo | `91b131ac9bc2eb126c8e96a1eb3cfc67e50198dc8fd4b866cc24d3ff027b5ceb` |
| I-15 | `application/integration/tests/e2e/browser_driver.py` | oráculo | `41122081cabc14dabc42bbda67d85aeb707a2ab5bcd2a86ad6faca9195b00c8c` |
| I-16 | `application/contracts/pipeline-v1.json` | oráculo | `e30c3b38a1002ebf67efba4bbb46b4a842b79fdd87a0cf0b1dfce794230f3f9d` |
| I-17 | `application/server/backend/crates/ec-server-app/src/service/protocol.rs` | oráculo | `06bf32c38471cecf534a309571e9374d301acc0de2b850de5beb92f4682ac987` |
| I-18 | `application/server/backend/migrations/001_publication.sql` | oráculo | `5c88172bc0fd0e4ce06356b508c2ff51e2b6d0870e69587d4bc8044405525a71` |
| I-19 | `scripts/tests/test_application_boundaries.py` | oráculo | `14696b72396d242e1d5c62e35d57418fe7dc24f5cac522338c7f998883d910de` |
| I-20 | `tools/quality/application_boundaries.py` | oráculo | `a573c9081bc22a9e5b8deb309dcd03b5de66932fb7cd40fcce71c08090213ceb` |
| I-21 | `docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md` | oráculo | `fe1efe3e000263d4d9a39350a464945c97f7d1d5d746f6ed89593349751b8e62` |
| I-22 | `docs/development/frontend.md` | material | `baee971df2575f38217f389619b8359113effb72354235464012c7d6a0aa37fd` |
| I-23 | `application/server/frontend/README.md` | material | `5289ca8e9fe0c8b2c0e42dfa99e9a06b498d5cfc3be853fb03fce8b0e37fec8e` |
| I-24 | `application/server/frontend/src/domains/configuration/README.md` | material | `7164979f8b29641c974c5abe9882337455c44088709acfc72998893c5c51c953` |
| I-25 | `application/integration/tests/e2e/README.md` | material | `3bbfe713d7c5a248586b64c6f56cbd15367db503d782e8c136fbc1a9347471b5` |
| I-26 | `sdd/specs/first-functional-journey.md` | material | `3884ff566bc5e24d2ab19cf688edce1bd2d84b13345beae9ca8d2347b576c926` |
| I-27 | `sdd/project.md` | material | `263e3487130405aac89c112fc0e0863ef157f9de4b9de9cf94d341231c02e89c` |
| I-28 | `application/server/frontend/package.json` | configuração | `fa4e5f8b1e4206a97ef6f7ec240de9351b660d21daf8e1f7f68a94f6648baccb` |
| I-29 | `application/server/frontend/package-lock.json` | configuração | `5ae33646980786210879179df4428d872a44d1c419a93f8c9e21a5e9f0fa6364` |
| I-30 | `application/server/frontend/vite.config.ts` | configuração | `7c5d40eb74881bc41ec80eb792b427c428c24e0fc76daec8e500a70953c01665` |
| I-31 | `application/server/frontend/test-support/environment.ts` | configuração | `6ef31c0de9787fe665d5a7d0e9e3a96a246f6fc8f3918c2adddf2e86d8845d42` |
| I-32 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/frontend-typecheck.log` | material | `cd7512cbdbb587e93db2f25aa3601d10383a820133d0ebe1262ea612468a9252` |
| I-33 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/frontend-test.log` | material | `af600cd48de39d485d0f31e447a1e835b5b8902e733c6dd1a6c8f59ca055752a` |
| I-34 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/frontend-build.log` | material | `882fa48ec093e5a43419cda468c614641e18cb2f8be967ebf282910dc9db6602` |
| I-35 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/frontend-boundaries.log` | material | `2d407504d003cfe404f23be48347e686ae1f67393860d4067d9a0bf06b1ddd60` |
| I-36 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-stdout.log` | material | `6b509e8a8d5f349a73e2135a4e087638579d7381ddfb89a18774fc5610348490` |
| I-37 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-stderr.log` | material | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| I-38 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-browser-results.log` | material | `ab644e83f46ac9045c9f093f25aca9e0a301ee1cc377db14d60f0d367cef34cc` |
| I-39 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-result.log` | material | `2e77c28d57005344a8808fe10c6bc5661cd999adc5001eb487a3a3b448a9a68d` |
| I-40 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-native-exit.log` | material | `28ba942544e1cffa99ee8e79e8bbf3726d7a811e82b6f9a08a36f0db5b46c7a3` |
| I-41 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-stdout.log` | material | `6b509e8a8d5f349a73e2135a4e087638579d7381ddfb89a18774fc5610348490` |
| I-42 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-stderr.log` | material | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| I-43 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-browser-results.log` | material | `531a191bc027012e19d9a209ecf4c34caf34c8badb6f3f6936c02638a10adc1d` |
| I-44 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-result.log` | material | `3328e3b86b6f9c412bcc55153cc37bfff8a033d3b1949649e901067310f9178b` |
| I-45 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-native-exit.log` | material | `b8c1ff5cb580255e0eb244d070be00f7867019e4836f7dae43668e50b89fb50c` |
| I-46 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/runner-inputs.log` | configuração | `a8eb0b0f5c9b9ee534830f2e40569bda7285acd6a48527708673644a40b8d563` |
| I-47 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/runner-inputs-after.log` | configuração | `a8eb0b0f5c9b9ee534830f2e40569bda7285acd6a48527708673644a40b8d563` |
| I-48 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/chromium-sources.log` | configuração | `d77661162939acf4b88af7e864ccd033c0c647a4308cf501892f9aad4ea0e67d` |
| I-49 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/firefox-sources.log` | configuração | `d77661162939acf4b88af7e864ccd033c0c647a4308cf501892f9aad4ea0e67d` |
| I-50 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/runner-results.log` | material | `886a0fc562cd9fae24509f8de2c7117aaeb37b3ede9035ab0ec2eaf311a4cc4e` |
| I-51 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/runner-exit.log` | material | `902829f44fabf30068aad8e6a9630482ce521ef01410d8a2d27c0a619c6f6366` |
| I-52 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/final-source-comparison.json` | material | `e5fa822576d0aac97121a83a06d7f64ea56c0b6119747ccda6974a8c49753814` |
| I-53 | `sdd/tasks/FORMULARIO-PIPELINE-20261202/verification-final.md.txt` | material | `275f0c36a430284965c236301c660b4c0828126a94cd126695f67e9dec95c8d9` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `9c7f26c48684d4281f17cc08ecba4f71b9db2d32e2124a28c220f89432604ed0` | Chromium/Firefox reais com revisão nove campos/comentários/CRLF, alternância clique/teclado, inicial vazio; revisão independente dos testes | I-53, I-50, I-36, I-41, I-38, I-43, I-39, I-44, I-13, I-14, I-16, I-03, I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12 | Nove strings, 0030 e escapes/Unicode equivalentes à projeção real; sem edição mantém payload/base; projeto archived r0 inicia identidade e primeiro rascunho sem dados ilustrativos. Ambos exit 0 | APPROVED |
| AC-02 | `915d666cffec65e0e4bad70a80b4eb3c0ef4faed80938b99b2defb4db728ef96` | Browser real cancelar/repetir/aplicar e projeção independente do candidato; testes de campos pendentes | I-53, I-50, I-36, I-41, I-38, I-43, I-39, I-44, I-13, I-14, I-16, I-03, I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12 | Comparação anterior/candidato antes da confirmação; cancelar mantém bytes/base; aplicar altera semanticamente apenas pipeline/artifact e não publica. Alternância/revalidação preservam edição provisória; candidato exige igualdade remota dos nove campos | APPROVED |
| AC-03 | `43727a239ab9c553d1e89ca91a86b5901cbb7ba369b6a8fba3ccb080c155d782` | Browser válido→inválido→corrigido; testes determinísticos de concorrência/ABA/projeto/sessão/descarte | I-53, I-50, I-36, I-41, I-38, I-43, I-39, I-44, I-13, I-14, I-16, I-03, I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12 | Diagnóstico real, última projeção readonly e publicação bloqueada no inválido; correção renova modelo. Tokens monotônicos e lifetime próprio impedem resposta antiga/reabertura reaplicar estado; YAML apagado não é autoria inicial | APPROVED |
| AC-04 | `89ed1cff1ab782dceff9d260ad9914dc83cba914da5d308dedb82a1ff042882c` | Browser Server/PostgreSQL; POST capturado, consulta HTTP e SQL da revisão/recibo; regressões viewer/conflito/reenvio | I-53, I-50, I-36, I-41, I-38, I-43, I-39, I-44, I-13, I-14, I-16, I-03, I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12, I-18, I-17 | Base r6 preservada até recibo r7; YAML, SHA-256 e nove valores conferidos em HTTP/SQL; recibo único. Novo publish bloqueado com campos pendentes; consulta/reenvio conserva snapshot anterior. Regressões reais viewer 403, conflito 409 e resposta perdida passaram | APPROVED |
| AC-05 | `4a111a86085204e72d6247727600362e78369e7d7c49f448e63f15ada6ec9c40` | Typecheck, Vitest, build, fronteiras, inspeção docs e comparação das fontes congeladas | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-27, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-37, I-38, I-39, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-49, I-50, I-51, I-52, I-53 | Typecheck 0; 87 testes/15 arquivos 0; build 0; 10 testes de fronteiras 0. Runner focado onze passos 0. Inventários entrada/saída idênticos e 112 inputs funcionais iguais ao snapshot; docs finais reobservadas pelo verificador | APPROVED |
| AC-06 | `dd27961b56505ec4a1c693937dcbeb2e5cb13f29f401d3697aff23a508b7a7e5` | Inspeção independente do impacto e Path.exists dos pré-requisitos; nenhum parecer visual qualificado | I-01, I-02, I-08, I-03, I-21, I-53, I-38, I-43 | Trust/service/session-adapter ausentes. 18 capturas técnicas por browser cobriram estados/temas/reflow, mas PNGs não retidos e não são parecer isolado. Sem certificação WCAG integral, leitor de tela ou zoom nativo | UNVERIFIED |

Contexto do validador: independente — `/root/formulario/verificador`, separado dos autores frontend/harness. Raiz executou runner real; verificador confrontou resultados com fontes e oráculos HTTP/SQL. Orquestrador integra observações e calcula hashes por ferramenta. Parecer técnico não é revisão visual isolada.

## 9. Fechamento

- Documentação: `docs/development/frontend.md`, READMEs frontend/configuration/e2e, DESIGN e spec first-functional-journey atualizados na etapa 7 e reobservados após os resultados.
- `sdd/project.md`: atualizado com 87 testes, fronteiras 10 e rodada real do incremento; AC agregado da primeira jornada permanece UNVERIFIED.
- Inputs da seção 8 alterados no fechamento: nenhum após observação final; produto congelado, docs finais reobservadas antes dos hashes.
- Checks de governança: `close --declare --governance` executou validate.py, check-ox.py e run-tests.py no checkout real, todos exit 0. Declaração exit 1 exclusivamente pelo AC-06 UNVERIFIED: estrutura 0 falhas, observação 0, veredito 5/6. Os 68 avisos sobre outras tasks são informativos; nenhum registro anterior foi reescrito. Log `sdd/tasks/FORMULARIO-PIPELINE-20261202/closure-declare.log`.
- Releitura: `close --task FORMULARIO-PIPELINE-20261202` exit 1, observação 0 e veredito 5/6; duas sinalizações estruturais refletem estado bloqueada e ausência de recibo de conclusão após declaração recusada. Não há conclusão declarada. Log `sdd/tasks/FORMULARIO-PIPELINE-20261202/closure-read.log`. `evidence --check --require-all` e matriz exit 0; 53 inputs atuais.
- Pendências: AC-06 → autoridade/adaptador e parecer visual qualificado ausentes → mantenedor retoma E0–E8, revisor observa superfícies finais e corrige bloqueantes antes do aceite. Auditoria externa independente pendente. Sem download, commit, push, publicação ou verificação completa.
- Estado final: bloqueada
