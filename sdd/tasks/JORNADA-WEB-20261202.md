# JORNADA-WEB-20261202 — Operar o primeiro pipeline pela interface

- Data de abertura: 2026-12-02
- Rota: Completa — publicação e submissão pela interface exigem preservar autorização, revisão imutável e recuperação de resposta incerta
- Revisão atual: r1
- Impacto de layout: sim — home, projeto, configuração YAML e execuções
- ACs visuais: AC-07
- Spec(s): `sdd/specs/first-functional-journey.md`, `sdd/specs/web-access.md`
- Estado: bloqueada
- Base de governança: `sdd/tasks/JORNADA-WEB-20261202/base-r1.json` | SHA-256: `ee99e86a65426190ae7d1532cb383898b29fb9f3b0a47e30f8a028a2f82d54a2`

**Aceite visual bloqueado** — faltam autoridade protegida instalada, adaptador de sessão real
e qualificação com ensaios reais. Retomada pelo mantenedor em
[REVISOR-VISUAL-E0-20261201](REVISOR-VISUAL-E0-20261201.md) e no
[procedimento](../../tools/governance/visual-review/README.md#autoridade-e-retomada-real).

## 1. Prompt

Pedido original (literal): "Execute as próximas etapas, delimitando critérios e definindo metas"

### 1 - Objetivos

Dar a usuários autenticados uma jornada web de CI/CD com projeto autorizado, configuração
YAML de uma etapa e execução real em Linux/Git local confiável. Usar a home, o contrato HTTP v1,
a [spec da jornada](../specs/first-functional-journey.md) e o contrato visual do frontend.

### 2 - Requisitos

- Meta 1 — abrir um projeto autorizado da home, ver as revisões publicada e efetiva e identificar a ausência de configuração.
- Meta 2 — carregar o YAML da revisão publicada quando existir, editar rascunho, validar pelo Server e publicar com base explícita. Distinguir recibo, conflito e confirmação pendente.
- Meta 3 — submeter a revisão publicada confirmada, acompanhar execução e tentativas e acessar logs e artefato conforme o Server. Exibir ausência de saídas e falhas explicitamente.
- Preservar sessão, papéis, links, histórico e retorno à home. Viewer consulta os dados autorizados; operador/admin publica e submete conforme autorização do backend.
- Cumprir as regras de navegação contextual, estados operacionais, teclado, foco, reflow e temas do Ec.

### 3 - Restrições

- NÃO introduzir schema, transporte, migração ou formato declarativo novos. Usar YAML canônico e APIs existentes.
- NÃO admitir credenciais nos rascunhos de exemplo, repositórios remotos ou workloads não confiáveis. Usar fixture local conhecida em testes.
- NÃO ampliar este incremento para hierarquia, DAG, modos Formulário/Visual, cancelamento, retry manual ou Console de Agents.
- NÃO misturar dados de demonstração com resultados de aceite nem enfraquecer o gate visual.
- Permissões: implementação e testes focados locais. Commit, push, publicação do repositório, downloads e verificação completa seguem AGENTS.md.

### 4 - Critérios de Aceitação

- AC-01: Home, URL e histórico abrem o detalhe de um projeto disponível à sessão | método: teste de navegador com API e dois projetos autorizados, tentativa de projeto sem grant, voltar e recarregar | esperado: detalhe mostra nome e ponteiros do Server, estado sem configuração quando aplicável, 404 sem expor dados e volta à lista; recarga respeita a política de sessão existente.
- AC-02: Rascunho YAML é carregado e validado pelo backend | método: teste de navegador com revisão existente e YAML inválido seguido de YAML válido | esperado: bytes originais preservados ao carregar, diagnóstico visível sem gravar e edição posterior invalida a confirmação da validação antiga.
- AC-03: Publicação preserva papel, base e idempotência | método: cenários viewer, operador, conflito de base, resposta interrompida e confirmação/reenvio com o mesmo pedido | esperado: somente operador/admin tem ação de escrita, Server decide acesso, 409 preserva rascunho, recibo determina revisão confirmada e recuperação não cria segunda revisão.
- AC-04: Submissão fixa a revisão e recupera resultado incerto | método: exercitar pedido com revisão publicada, resposta perdida e repetição idêntica e comparar recibo e registros da API | esperado: um único run com revisionId, hash e commit persistidos e confirmação exibida somente com recibo; viewer tem leitura.
- AC-05: Jornada integrada entrega saída real | método: navegador com Server, PostgreSQL, Agent e Git local confiável, publicar, executar e consultar tentativa com saída conhecida | esperado: run terminal com revisão/commit do recibo, logs correspondentes e bytes de artefato iguais à fixture, distinguindo carregamento, sem saída e falhas de consulta.
- AC-06: Build e regressões focados do frontend passam | método: npm --prefix application/server/frontend run typecheck; npm --prefix application/server/frontend test; npm --prefix application/server/frontend run build | esperado: exit 0 nos três comandos, cobertura dos cenários novos na suíte Vitest e no teste de navegador e sessão/lista existentes preservadas.
- AC-07: Layout renderizado de home, projeto, YAML e execuções atende DESIGN.md e seções 3–8, 14, 15 e 17 das regras de telas nas superfícies aplicáveis | método: revisor visual isolado observa capturas desktop, tablet e reflow de 320 CSS px, temas claro/escuro e estados representativos, com trilha de teclado e foco | esperado: ações/status e escopo legíveis, sem corte de controles, foco visível e parecer qualificado sem bloqueante conforme RQ-01.

### 5 - Entrega

- Frontend e harnesses focados, evidências da task, specs e guia de frontend atualizados.
- Regra de conclusão: fechar pelo SDD quando AC-01 a AC-07 estiverem APPROVED ou NOT APPLICABLE justificado e o fechamento sair 0. Registrar estado bloqueado quando faltar o parecer visual qualificado.

## 2. Esclarecimentos

Suposição: os três incrementos são fatiados dentro desta task e usam a API local vigente.
O acesso parte da home de projetos, e o editor usa o modo YAML neste incremento. O aceite da
jornada ampliada inclui outros modos conforme a spec viva.

## 3. Especificação

Motivação: o Server e o Agent já persistem revisão, recibos, execução e saída, mas a home não oferece o percurso operacional. O incremento liga essas capacidades pela interface sem mudar o HTTP v1, a autoridade PostgreSQL ou o YAML canônico.

Atores: viewer consulta projeto, revisão, validação e saída; operator/admin também publicam e submetem. Um Agent Linux confiável executa somente Git local admitido administrativamente. O navegador nunca recebe credencial de Agent.

- REQ-01: Oferecer links da home para detalhe de projeto, configuração YAML e execuções, com URL reproduzível, Voltar/Avançar, retorno à home e foco no título após navegação. Carregar nome, publicada e efetiva da API; obter papel da listagem autorizada. Distinguir carregamento, erro recuperável, 404 e projeto sem configuração, sem mostrar dados anteriores de outro projeto. Recarga conserva a política vigente de sessão somente em memória.
- REQ-02: Carregar a string YAML original da revisão publicada, preservando espaços, comentários e terminadores; projeto sem revisão começa com rascunho vazio identificado. Validar exatamente o texto atual em POST de validation; diagnóstico exibe mensagem e localização disponível. Alteração do texto invalida a validação anterior; resposta de validação obsoleta não confirma texto novo. Manter rascunho por projeto durante a sessão e descartá-lo junto com dados e pedidos privados ao trocar/encerrar sessão.
- REQ-03: Publicação usa exclusivamente {requestId,baseRevision,yaml}, com base explícita e papel operator/admin; backend decide acesso. Conservar payload imutável do pedido enviado e rascunho atual separadamente. 409 mantém texto e exige resolução explícita da base. Resposta perdida mantém confirmação pendente: consultar recibo próprio ou repetir o mesmo payload/requestId. Somente recibo compatível confirma publicação; atualizar publicada/efetiva por consulta do Server, sem inferir aplicação pelo clique nem descartar edição posterior.
- REQ-04: Submeter somente revisão publicada confirmada por consulta de projeto/revisão ou recibo, com {requestId,revisionId}. Pedido incerto conserva ID e revisão e é recuperado por run-receipts/repetição idêntica. Somente recibo confirma runId, revisionId, configHash e commit; edição/publicação posterior não altera o vínculo. Viewer permanece com consulta e não recebe ação de submissão.
- REQ-05: Exibir lista/detalhe de runs e tentativas com estados e proveniência do Server, incluindo cancelRequested quando vier no contrato, sem oferecer cancelamento/retry neste incremento. Atualização automática de execução ativa não sobrepõe consultas nem atravessa projeto/sessão; falha de transporte mostra observação desatualizada e recuperação. Logs por tentativa identificam etapa 1, sequência e stdout/stderr, escapando controles. Download só existe com upload.receipt publicado e bytes que passam sequência, tamanho e SHA-256; staging, ausência de logs/artefato, truncamento, artifactError e falha de consulta têm mensagens distintas.
- REQ-06: Preservar login, sessão, home ativa/inativa, busca e preferências existentes. Entregar typecheck, Vitest e build com exit 0 e testes de navegador contra API real que observem os fluxos e os efeitos persistidos, incluindo autorização, conflito, respostas perdidas e saída do Agent. Respeitar índices públicos de domínio e independência de shared em relação à composição. Atualizar specs existentes, guia e estado do projeto sem promover aceite agregado das capacidades ainda fora do recorte.
- REQ-07: Aplicar DESIGN.md e as seções aplicáveis 3–8, 14, 15 e 17 das regras de telas à home, projeto, YAML e execuções: shell consistente, contexto de projeto, ações/status textuais, tipos monoespaçados técnicos, temas claro/escuro, teclado/foco e reflow 320 CSS px sem corte de controles. Capturas e trilhas técnicas preparam evidência; AC-07 exige parecer visual isolado qualificado e permanece bloqueado enquanto faltarem os pré-requisitos protegidos.

- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06
- AC-07 → REQ-07

Cenários rejeitados: projeto sem grant → 404 sem nome/conteúdo protegido; viewer publica/submete → 403 no Server sem nova revisão/run; YAML inválido → diagnóstico sem persistência; resposta de validação antiga após editar → não confirma novo rascunho; base antiga → 409 e texto preservado; payload diferente com requestId repetido → 409; resposta perdida → confirmação pendente com reconciliação do mesmo pedido; staging/corrompimento → download ausente/bloqueado; logout seguido de resposta antiga → nenhum dado reaparece; falha de logs → erro de consulta, nunca aparência de saída vazia bem-sucedida.

Specs: atualizar first-functional-journey e web-access com vínculo ao incremento. Não criar spec concorrente: ambas já possuem a capacidade. Os modos Formulário/Visual e segredos por referência continuam pendentes; esta task não reaprova os ACs agregados herdados.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Navegação hash local #/projects/<nome>, #/projects/<nome>/configuration e #/projects/<nome>/runs[/<id>], com links nativos, parser restrito, listener limpo e contexto autenticado. Compartilhar shell Home por slot; links usam helper puro em shared e componentes entre domínios são consumidos exclusivamente pelos índices públicos. Project expõe o contexto autorizado por slot; App compõe as páginas Configuration/Runs e limpa seus estados ao mudar a geração da sessão, por observação síncrona. | Introduzir Vue Router/download ou history path dependente de fallback desconhecido: o manifest não tem router e a hospedagem do backend não fornece tal contrato. Estado apenas local sem URL não satisfaz histórico/link. |
| D-02 | REQ-02 | YAML original como texto canônico no rascunho; baseline e validação vinculadas ao texto/base e geração da sessão. Projeto sem configuração começa vazio. Form nativo rotulado com diagnóstico do Server e consulta da revisão, sem reserialização automática. | Usar serialize(projection) ao abrir perderia comentários/formatação; seed atual contém caminho/commit ilustrativos e não representa configuração real. Validação local duplicaria parser/schema. |
| D-03 | REQ-03 | Máquina de estados separa rascunho, validação atual, pedido enviado, confirmação pendente, conflito e recibo. Guardar snapshot do payload antes do POST, recuperar por GET receipts e repetir sem trocar ID. Atualizar ponteiros após confirmação por GET. | Gerar ID a cada retry duplica revisões; avançar base automaticamente no 409 pode sobrescrever alteração concorrente; sucesso otimista confunde clique com publicação. |
| D-04 | REQ-04 | Snapshot de revisão confirmada e pending de submissão independente do pending de publicação. O recibo usa revisionId/configHash/commit e determina navegação para runId. | Submeter YAML ou hash do rascunho viola envelope; deduzir sucesso pela lista de runs ou recriar ID depois de timeout não demonstra idempotência. |
| D-05 | REQ-05 | Consultas HTTP existentes para runs, tentativas e output, com poll sequencial/limpeza e proteção contra resposta tardia; renderizar estados literais conhecidos. Reusar logText e verifiedArtifact; liberar Blob/download somente depois de receipt de upload e verificação, revogando object URL. | SSE/WebSocket exigiria transporte inexistente; usar parts como artefato concluído expõe staging; HTML de log executaria conteúdo não confiável. |
| D-06 | REQ-06 | Vitest próximo às fontes para regras de rascunho/recibos/concorrência; ampliar harness Playwright real existente e oráculos HTTP/SQL para o percurso agregado. Documentar resultados efetivamente executados e limites. | Novo framework/dependência ou apenas API simulada aumenta custo e não prova Server/PostgreSQL/Agent reais. Não reexecutar full verification fora de autorização. |
| D-07 | REQ-07 | Modo Operate com tokens existentes, breadcrumb e navegação contextual: projeto lidera metadados/revisões; configuração lidera texto e confirmação; execução lidera estado, tentativas e saída. Capturar desktop/tablet/320 CSS px em claro/escuro e trilha de foco; preservar bloqueio visual real. | Redesign global, cards decorativos e controles sem backend ampliam escopo; capturas do implementador ou diagnóstico shell não substituem revisor qualificado. |
| D-08 | REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07 | Harness real independente da implementação usa dois projetos autorizados/um estrangeiro, viewer/operator/admin, Git e Agent locais; interceptação exclusiva do teste perde a resposta após request real e confere unicidade no Server/SQL. | Instrumentar produto com falhas de UI ou simular publicação/execução não observa os efeitos reais exigidos pelos ACs. |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 pela raiz | pedido, restrições e ACs objetivos |
| `.codex/skills/frontend-routing/SKILL.md` | URL/histórico e acesso contextual | links, hash restrito, Back/Forward, foco e limpeza por sessão |
| `.codex/skills/frontend-form-engineering/SKILL.md` | rascunho e confirmação | baseline, texto atual, validação, pedido imutável e recuperação |
| `.codex/skills/frontend-state-and-cache/SKILL.md` | dados por projeto/principal | dono único, geração, invalidação e resposta obsoleta |
| `.codex/skills/ec-configuration-publication/SKILL.md` | publicação/reconciliação | base explícita, recibo e perda de resposta |
| `.codex/skills/ec-run-execution-operations/SKILL.md` | submissão e status | revisão fixa, intenção e estado observado separados |
| `.codex/skills/frontend-testing/SKILL.md` | testes de navegador/componentes | escopos distintos, prontidão e falhas observáveis |
| `.codex/skills/software-testing/SKILL.md` | estratégia de regressão | oráculos e negativos por risco |
| `.codex/skills/web-accessibility/SKILL.md` | teclado/foco/reflow | nomes nativos, anúncios e limites do método |
| `.codex/skills/design-system/SKILL.md` | composição das telas | núcleo de layout lido, modo Operate e reaproveitamento dos tokens |
| `.codex/skills/vue3-engineering/SKILL.md` | efeitos Vue | cleanup, props/eventos e proteção contra respostas tardias |
| `.codex/skills/http-api-contracts/SKILL.md` | consumidor HTTP v1 | envelope estrito, autorização e confirmação do Server |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | escrita paralela disjunta | bases observadas e preservação das alterações preexistentes |
| `.codex/skills/api-testing/SKILL.md` | revisão independente HTTP/SQL | confrontar autorização, envelopes e efeitos reais da jornada |
| `.codex/skills/software-design/SKILL.md` | correção das fronteiras públicas | helper puro e limpeza de sessão encapsulada nos índices dos domínios |
| `.codex/skills/readme-lifecycle-engineering/SKILL.md` | estado desatualizado do README de entrada | atualizar percurso e limites sem ampliar o contrato arquitetural |
| `.codex/skills/technical-documentation/SKILL.md` | guias e specs afetadas | requisitos versus funcionamento observado e pendências |
| `/home/rodrigo/.cache/JetBrains/IntelliJIdea2026.3/ai-agent-extensions/agents/air-views/0b3c948d23c4f07e53dea0043f9e2efd/codex/4304b47c0aadc29a/.agents/skills/command-monitor/SKILL.md` | comandos npm longos pelo implementador | sandbox workspace-write usa execução nativa com sessão e polling |

ADR: NOT APPLICABLE — o incremento consome contratos vigentes, sem política nova, mudança de transporte, schema, persistência ou fronteira arquitetural.

## 5. Itens de trabalho

Donos: implementador-frontend é o único escritor das fontes e testes unitários frontend; implementador-harness é o único escritor dos harnesses e seus guias; orquestrador é o único escritor da task, specs e documentação principal. Não sobrescrever alterações de outros autores. Nomes de arquivos novos abaixo são destinos propostos; reuso de arquivo existente exige conferir conteúdo observado.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | application/server/frontend/src/app/App.vue; app/navigation.ts e navigation.test.ts novos; domains/projects/src/Home.vue, Home.test.ts, Project.vue/Project.test.ts novos, index.ts; app/Workspace.vue novo se extração necessária (implementador-frontend) | — | AC-01: Vitest parser/serialização, projeto/erro e resposta tardia; navegador real home→projeto→Back/Forward, URL de outro projeto, 404 e recarga | URL dirige projeto sem conteúdo anterior, ponteiros vêm do Server, papel vem da lista e sessão continua efêmera | `frontend-routing`, `frontend-state-and-cache`, `vue3-engineering` |
| T-02 | D-02 | application/server/frontend/src/domains/configuration/src/drafts.ts, drafts.test.ts, model.ts; Configuration.vue/Configuration.test.ts novos; index.ts; domains/access/src/index.ts e session.test.ts (implementador-frontend) | T-01 | AC-02: bytes de revisão com comentários/CRLF preservados, invalid→valid, edição durante validação, troca de projeto e sessão; navegador valida backend real | texto carregado sem serialização, vazio inicial honesto, diagnóstico atual e cleanup integral por sessão | `frontend-form-engineering`, `frontend-state-and-cache`, `vue3-engineering` |
| T-03 | D-03 | application/server/frontend/src/domains/configuration/src/publication.ts/publication.test.ts novos e Configuration.vue/Configuration.test.ts; drafts.ts/drafts.test.ts (implementador-frontend) | T-02 | AC-03: payload estável, viewer, base_conflict, resposta perdida, GET recibo, 404 seguido de replay, edição posterior preservada e negação backend no navegador | nenhum novo ID na recuperação, nenhuma revisão confirmada sem recibo, conflito não muda base/texto implicitamente | `ec-configuration-publication`, `frontend-form-engineering`, `http-api-contracts` |
| T-04 | D-04 | application/server/frontend/src/domains/runs/src/submission.ts/submission.test.ts novos, Runs.vue/Runs.test.ts novos, index.ts; Project.vue (implementador-frontend) | T-03 | AC-04: revisão positiva confirmada, viewer, recibo de submissão e resposta perdida/repetição; oráculo real identifica um run | recibo determina runId/revisionId/configHash/commit e revisão não muda com publicação posterior | `ec-run-execution-operations`, `frontend-state-and-cache` |
| T-05 | D-05 | application/server/frontend/src/domains/runs/src/Runs.vue/Runs.test.ts, output.ts/output.test.ts novos se necessário, bytes.ts/bytes.test.ts, index.ts (implementador-frontend) | T-04 | AC-05: polling sem overlap/cleanup, estados queued→terminal, saída vazia/erro/staging/truncada, controle escapado e integridade; navegador baixa bytes conhecidos do Agent | estado e saída pertencem à tentativa selecionada, artefato não íntegro bloqueia download, erro de consulta não aparenta vazio | `ec-run-execution-operations`, `vue3-engineering`, `frontend-testing` |
| T-06 | D-06 | application/server/frontend/src/app/App.test.ts e testes de regressão existentes; docs/development/frontend.md, application/server/frontend/README.md, sdd/project.md, sdd/specs/first-functional-journey.md e web-access.md (fontes: implementador-frontend; docs/specs: orquestrador) | T-01, T-02, T-03, T-04, T-05 | AC-06: typecheck, Vitest, build e `python3 -m unittest scripts.tests.test_application_boundaries`, todos exit 0; inspeção de documentação contra rotas/limites e resultados reais | sessão/lista preservadas, novos testes descobertos e docs relatam recorte e aceite visual bloqueado | `software-testing`, `frontend-testing`, `technical-documentation` |
| T-07 | D-07 | application/server/frontend/src/app/style.css; DESIGN.md; apresentação nas fontes T-01–T-05 (implementador-frontend); pacote/registro visual (orquestrador) | T-01, T-02, T-03, T-04, T-05 | AC-07: capturas e teclado nos dois temas, desktop/tablet/320px; parecer isolado qualificado quando instalado | contexto e ações legíveis, nenhum controle cortado, foco visível; aprovação visual só com parecer/recibo qualificados, mantendo bloqueio enquanto ausentes | `design-system`, `web-accessibility`, `frontend-testing` |
| T-08 | D-08 | application/integration/tests/e2e/frontend_browser.py; e2e/browser_driver.py se operação semântica de link necessária; application/server/frontend/tests/browser-journey/bridge.spec.mjs se extensão IPC necessária; application/integration/tests/e2e/README.md (implementador-harness) | Contrato de URLs/nomes acordado com T-01–T-05; execução após congelar fontes | AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07: Chromium e Firefox com Server/PostgreSQL/Agent/Git reais, efeitos SQL, bytes baixados e capturas/trilha técnica | cenários normais/negativos/recovery realmente observados, cleanup elimina só recursos temporários próprios, relatório separa resultado técnico de AC-07 bloqueado | `frontend-testing`, `software-testing`, `web-accessibility` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task JORNADA-WEB-20261202 --matrix`): exit 0; sete REQs, oito decisões e oito itens ligados, sem órfãos.

Conflitos com POL/GOV/RQ: nenhum. AC-07 permanece bloqueado pela qualificação visual externa ausente; capturas técnicas não o aprovam.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `application/server/frontend/src/app/App.vue`, `application/server/frontend/src/app/navigation.ts`, `application/server/frontend/src/app/navigation.test.ts`, `application/server/frontend/src/shared/navigation.ts`, `application/server/frontend/src/domains/projects/src/index.ts`, `application/server/frontend/src/domains/projects/src/Home.vue`, `application/server/frontend/src/domains/projects/src/Project.vue`, `application/server/frontend/src/domains/projects/src/Project.test.ts` | AC-01: Vitest parser, projeto e geração; suite final | 0 | Home compartilhada por slot; links hash, foco e contexto autorizado |
| T-02 | `application/server/frontend/src/domains/configuration/src/drafts.ts`, `application/server/frontend/src/domains/configuration/src/drafts.test.ts`, `application/server/frontend/src/domains/access/src/index.ts`, `application/server/frontend/src/domains/access/src/session.test.ts` | AC-02: Vitest texto CRLF, invalidação e limpeza da sessão | 0 | Rascunho vazio novo; bytes carregados sem reserialização |
| T-03 | `application/server/frontend/src/domains/configuration/src/index.ts`, `application/server/frontend/src/domains/configuration/src/publication.ts`, `application/server/frontend/src/domains/configuration/src/Configuration.vue`, `application/server/frontend/src/domains/configuration/src/Configuration.test.ts` | AC-03: Vitest recibo, snapshot, perda, conflito e edição posterior | 0 | Base explícita, mesma chave no reenvio; referências verificadas na publicação |
| T-04 | `application/server/frontend/src/domains/runs/src/index.ts`, `application/server/frontend/src/domains/runs/src/submission.ts`, `application/server/frontend/src/domains/runs/src/submission.test.ts` | AC-04: Vitest revisão fixa, pending e recibo | 0 | Pending separado da publicação |
| T-05 | `application/server/frontend/src/domains/runs/src/Runs.vue`, `application/server/frontend/src/domains/runs/src/Runs.test.ts`, `application/server/frontend/src/domains/runs/src/output.ts`, `application/server/frontend/src/domains/runs/src/output.test.ts` | AC-05: Vitest polling, saída, staging e integridade | 0 | GET sequencial; URL de download só após receipt e SHA-256 |
| T-06 | `application/server/frontend/src/app/App.test.ts`, `docs/development/frontend.md`, `application/server/frontend/README.md`, `sdd/project.md`, `sdd/specs/first-functional-journey.md`, `sdd/specs/web-access.md`, `sdd/tasks/JORNADA-WEB-20261202.md`, `sdd/tasks/JORNADA-WEB-20261202/` | AC-06: `npm --prefix application/server/frontend run typecheck`; `npm --prefix application/server/frontend test`; `npm --prefix application/server/frontend run build` | 0/0/0 | 14 arquivos, 64 testes na rodada final. Logs frontend-*-final.log preservados; fronteiras 10 testes exit 0; documentação confrontada pelo verificador |
| T-07 | `application/server/frontend/src/app/style.css`, `application/server/frontend/DESIGN.md`, apresentação nas fontes T-01–T-05 | AC-07: typecheck/build técnicos; mecanismo visual conferido | 0 técnicos; parecer não executado | Realce lexical read-only/linhas, inserção de chave ausente, diff por posição, histórico e projeção validada; não certifica §14 integral nem WCAG. Aceite visual bloqueado |
| T-08 | `application/integration/tests/e2e/frontend_browser.py`, `application/integration/tests/e2e/browser_driver.py`, `application/server/frontend/tests/browser-journey/bridge.spec.mjs`, `application/integration/tests/e2e/README.md` | AC-01–AC-07: sintaxe Python/JS e diff; runner focado real --surface e2e --check chromium --check firefox | 0 | Harness real executado em run-nWKaIDkj: Chromium 158.0.8127.18 e Firefox 159.0, 16 checkpoints PASS cada, exits 0; Server/PostgreSQL/Agent/Git reais |

Falhas e tentativas abandonadas: primeiro typecheck dos novos testes rejeitou tipo de tuple de mock,
corrigido antes da rodada final. Teste de Blob aguardava apenas microtasks e não o digest nativo;
espera passou a observar a condição com waitFor. Nenhum critério foi reduzido. Modelos Formulário/
Visual não implementados neste incremento. A primeira execução real `run-swCQaCJI` terminou
exit 2: oito imports violavam as fronteiras públicas dos domínios e ambos browsers chegaram à
regressão login/home, mas o seed da jornada recebeu 401 por bearer revogado por set_password.
Correções focadas em APIs públicas/helpers e renovação de sessões das fixtures, sem alterar guards
ou enfraquecer os oráculos. A revisão estática inicial não identificou a regressão de imports;
o guard será incluído na reobservação independente. A segunda rodada `run-DGEgzkvK` passou
506 testes de governança e corrigiu a autenticação da fixture, mas o cenário de recarga usava
page.goto da mesma URL fragmentada, que não recarrega o documento: substituído por page.reload
real via IPC. A revisão independente também constatou que imports públicos ainda cruzavam
domínios fora da composição prevista no README; a composição e a limpeza de estado foram
movidas para App, com teste do entrypoint montado. O guard textual passar não substituiu esse
contrato. A documentação agora distingue expandir pelo nome e navegar por Abrir projeto. As limitações do editor descritas em T-07 devem ser
consideradas pelo revisor qualificado; não se infere aceite das capturas técnicas.

## 8. Validação

Conferência de impacto de layout: **sim**, confirmado pelo verificador independente no diff e
na composição. A home passa a abrir projetos; projeto, editor YAML e execuções são novas
superfícies. CSS acrescenta contexto, abas, ações, comparação, logs, reflow e quebra de hashes.
O gate visual continua obrigatório e não foi substituído pelos checkpoints de overflow/foco.

| AC visual | Configuração | Qualificação | Recibo | Parecer |
|---|---|---|---|---|
| AC-07 | Não instalada: autoridade/configuração protegidas ausentes | Não realizada | Não emitido | Não emitido |

Rodada real: `TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox TOOLBOX_SELINUX_LABEL=shared bash scripts/automate.sh run --surface e2e --check chromium --check firefox`,
`run-nWKaIDkj`, exit 0. Os onze passos do runner, incluindo governança (506 testes), builds
preparados offline, PostgreSQL e ambos browsers passaram. Não foi verificação completa.
O verificador observou resultados JSON, stdout, exits e snapshots exportados pelo runner.
Ele leu diretamente o download Chromium antes da limpeza; para Firefox observou as assertivas
executadas e o hash exportado. Downloads e PNGs temporários foram descartados pelo runner;
não são inputs retidos nem parecer visual. Os logs e resultados citados abaixo foram preservados
sem alteração dos bytes. O único ajuste posterior ao runner no frontend foi remover uma linha
vazia de EOF em session.test.ts; Vitest 64 e fronteiras 10 foram reexecutados, ambos exit 0.
53 fontes funcionais permaneceram iguais ao snapshot do runner; os manifests de entrada e saída
são idênticos. Alterações documentais posteriores não renovam nem contradizem os checks do produto.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/server/frontend/src/app/App.vue` | material | `7d69b15507fb43b1a428abdf6e95c3d5f2e564f5fff6aed9bad434f0621fa9ed` |
| I-02 | `application/server/frontend/src/app/navigation.ts` | material | `e80abbfcee90f919ad705ef460eeca1f89b226d683cbc69999d41c097d14f1a2` |
| I-03 | `application/server/frontend/src/shared/navigation.ts` | material | `ea191542b8f222ad75f62c3e07d9b70c989916a52b8324e704113ce63c2486b0` |
| I-04 | `application/server/frontend/src/domains/projects/src/Home.vue` | material | `0894670903e44a1af1c36b98724eeabdc3ab092de4f90aa0f139642c190ada3f` |
| I-05 | `application/server/frontend/src/domains/projects/src/Project.vue` | material | `56a9414e66db18ff62378d70dd89d2001cc7833ddc84ee99e53fed6d712c7e9e` |
| I-06 | `application/server/frontend/src/domains/access/src/index.ts` | material | `7f03b0fd7713d5340160c84a77a594ea2c1b31dcf17f5e675ee6057071af119c` |
| I-07 | `application/server/frontend/src/domains/configuration/src/drafts.ts` | material | `32ebadd937fb9621db2b2a348f35c426ab46053adc6ef5b3c0ff25dce8bc7031` |
| I-08 | `application/server/frontend/src/domains/configuration/src/publication.ts` | material | `f734af0dde977426764b970f3a39275afe20f6a91f0895804a8dc109d6b239f7` |
| I-09 | `application/server/frontend/src/domains/configuration/src/Configuration.vue` | material | `75b6100b27ac53f565f9c3bd373a5bbbb4e1f567d80a2eb373da451d1ade576f` |
| I-10 | `application/server/frontend/src/domains/runs/src/submission.ts` | material | `4c274045cef98a7c9a4ae3f1e443d27bf9e7f53470eb79bdd7d06a804ec36fad` |
| I-11 | `application/server/frontend/src/domains/runs/src/Runs.vue` | material | `6db0d3224da074c0b0b020a7713554387d753288f381c468c7b43474597f3ca8` |
| I-12 | `application/server/frontend/src/domains/runs/src/output.ts` | material | `0a68766e5798e305c5401743196d0745c0720028379a034a6b5de798284c0fec` |
| I-13 | `application/server/frontend/src/domains/runs/src/bytes.ts` | material | `853b1952d2a2bed93beb78e716f7fa4bd08488e9c4add767a7a7a7c2f938f268` |
| I-14 | `application/server/frontend/src/app/style.css` | material | `d73ca89a8dd55108d491b1e12b11a96605af48de7aaebea47ed5f90b7fd01b8f` |
| I-15 | `application/server/frontend/src/domains/projects/src/index.ts` | material | `567e3348c3a51df937903e6ec9ee159f840ca4098b8f486ef5371d9393f2fab7` |
| I-16 | `application/server/frontend/src/domains/configuration/src/index.ts` | material | `428afe460e69a6006ab17d0bd9bce5296f1c9ec0f51492a6a59416e70f53315c` |
| I-17 | `application/server/frontend/src/domains/runs/src/index.ts` | material | `5b134973122ee45654b8265f079913cbc1048baca8c4afb207ebfac4cfbe9cf9` |
| I-18 | `application/server/frontend/src/app/App.test.ts` | oráculo | `ae365df28a4cca65f07d0df41db0338cb66a415478c85d2e82db5a6ff4ef6e21` |
| I-19 | `application/server/frontend/src/app/navigation.test.ts` | oráculo | `c47bf15cad93fcac01d71339915b4782e2f2cbac628e5ce92741d2b59475f970` |
| I-20 | `application/server/frontend/src/domains/projects/src/Project.test.ts` | oráculo | `9e4ecfafcd090762e9d001d4e2381e628275da8731a0d7479f3e1ff039e7aea1` |
| I-21 | `application/server/frontend/src/domains/configuration/src/drafts.test.ts` | oráculo | `7a594bdf71c81e9b5501b1388ffef47dc71140730bca3656ff23872a4df715e1` |
| I-22 | `application/server/frontend/src/domains/configuration/src/Configuration.test.ts` | oráculo | `b614cf234d10c76e45e237934e34a2b795faefe4d1f266db9bd3d458bd13cc50` |
| I-23 | `application/server/frontend/src/domains/runs/src/submission.test.ts` | oráculo | `99e50e5b7d75681b3e77173a38dea92d2cb5b927d1caf8bc5efa554190c11b06` |
| I-24 | `application/server/frontend/src/domains/runs/src/Runs.test.ts` | oráculo | `d2d927340afb1d5c2a9b85e6a1a4b23f24c66d89c6b059a0e1f287b5b8e73db8` |
| I-25 | `application/server/frontend/src/domains/runs/src/output.test.ts` | oráculo | `75899979dd09de47f6cb437d3be8f62c93ade0d0bfdbc1f382012026ab3bb120` |
| I-26 | `application/server/frontend/src/domains/runs/src/bytes.test.ts` | oráculo | `5d74f664ca9049631e2ee6080db0121e054814e967d5520fda0b06b111e05528` |
| I-27 | `application/server/frontend/src/domains/access/src/session.test.ts` | oráculo | `87d6e2436ce5f6e9209a59186df346c576d483c6097f85f82cad70a018980510` |
| I-28 | `application/server/frontend/src/domains/projects/src/Home.test.ts` | oráculo | `ad4e31b72bc19785ec750639129f8dd0762a9fa2218772578b216d7a5e3975e2` |
| I-29 | `application/integration/tests/e2e/frontend_browser.py` | oráculo | `38c308a5672426a8003e9538a000307d69adee740c6aec9ac46f4694b74621d8` |
| I-30 | `application/integration/tests/e2e/browser_driver.py` | oráculo | `41122081cabc14dabc42bbda67d85aeb707a2ab5bcd2a86ad6faca9195b00c8c` |
| I-31 | `application/server/frontend/tests/browser-journey/bridge.spec.mjs` | oráculo | `a4d790ac46aeb6ab6b00d64d4b2cc3957991f8efa4e892af2ccced9c5aa2a8b8` |
| I-32 | `scripts/tests/test_application_boundaries.py` | oráculo | `14696b72396d242e1d5c62e35d57418fe7dc24f5cac522338c7f998883d910de` |
| I-33 | `tools/quality/application_boundaries.py` | oráculo | `a573c9081bc22a9e5b8deb309dcd03b5de66932fb7cd40fcce71c08090213ceb` |
| I-34 | `sdd/specs/first-functional-journey.md` | oráculo | `fe4ddf5ee7dcb846d31eaffa74aa020f5de2c1d623ed3e2ee8f6aa41efc44f22` |
| I-35 | `sdd/specs/web-access.md` | oráculo | `f7d84f2739898de3dfd16cf7c00ea688c376fca45042f10ae585a0ac499f9334` |
| I-36 | `application/server/frontend/DESIGN.md` | oráculo | `47013035b3faf07376e90de35c8d88e3e05617156d288e33f20c1b0584438247` |
| I-37 | `docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md` | oráculo | `fe1efe3e000263d4d9a39350a464945c97f7d1d5d746f6ed89593349751b8e62` |
| I-38 | `application/server/frontend/README.md` | oráculo | `36e33b6286c87574dc03181c1c493288f5ac32f9b831e52b4606f3d94ff567ed` |
| I-39 | `application/server/frontend/package.json` | configuração | `fa4e5f8b1e4206a97ef6f7ec240de9351b660d21daf8e1f7f68a94f6648baccb` |
| I-40 | `application/server/frontend/package-lock.json` | configuração | `5ae33646980786210879179df4428d872a44d1c419a93f8c9e21a5e9f0fa6364` |
| I-41 | `application/server/frontend/vite.config.ts` | configuração | `7c5d40eb74881bc41ec80eb792b427c428c24e0fc76daec8e500a70953c01665` |
| I-42 | `application/server/frontend/test-support/environment.ts` | configuração | `6ef31c0de9787fe665d5a7d0e9e3a96a246f6fc8f3918c2adddf2e86d8845d42` |
| I-43 | `sdd/tasks/JORNADA-WEB-20261202/frontend-typecheck-final.log` | material | `cd7512cbdbb587e93db2f25aa3601d10383a820133d0ebe1262ea612468a9252` |
| I-44 | `sdd/tasks/JORNADA-WEB-20261202/frontend-test-final.log` | material | `a38c1612c18c3b27c8f6642e453a23f37f7afe698d5505289c576b42b23ef503` |
| I-45 | `sdd/tasks/JORNADA-WEB-20261202/frontend-build-final.log` | material | `068e0b87ed6f351a1825aacf0b54adb64448aba955e4746f9c8e90380628de36` |
| I-46 | `sdd/tasks/JORNADA-WEB-20261202/frontend-boundaries-final.log` | material | `45629e08d8c41ba474e149425cf4477b6ed2d14afbd48b41a5dea35ddb36ae32` |
| I-47 | `sdd/tasks/JORNADA-WEB-20261202/chromium-stdout-final.log` | material | `a2b39c4b8b483f9a33113ec3a960791f2b6307ac4b9950bc6cf8b1e921fc69da` |
| I-48 | `sdd/tasks/JORNADA-WEB-20261202/chromium-stderr-final.log` | material | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| I-49 | `sdd/tasks/JORNADA-WEB-20261202/firefox-stdout-final.log` | material | `a2b39c4b8b483f9a33113ec3a960791f2b6307ac4b9950bc6cf8b1e921fc69da` |
| I-50 | `sdd/tasks/JORNADA-WEB-20261202/firefox-stderr-final.log` | material | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| I-51 | `sdd/tasks/JORNADA-WEB-20261202/visual-prerequisites.txt` | material | `ea77a9531352a888041fdfdaa80f0b42c9d99ac93d3db891ce2a8a33b11df2d6` |
| I-52 | `sdd/tasks/JORNADA-WEB-20261202/chromium-browser-results-final.log` | material | `4b517f720a6aa7949aae7765d96793dc1116d3fb7d1749e016698257baff9518` |
| I-53 | `sdd/tasks/JORNADA-WEB-20261202/firefox-browser-results-final.log` | material | `7376abeae96e8e1f50ff4f7de9cc78ab086ec40b57dcb88bb51a440a659ac4b3` |
| I-54 | `sdd/tasks/JORNADA-WEB-20261202/chromium-result-final.log` | material | `2e77c28d57005344a8808fe10c6bc5661cd999adc5001eb487a3a3b448a9a68d` |
| I-55 | `sdd/tasks/JORNADA-WEB-20261202/firefox-result-final.log` | material | `3328e3b86b6f9c412bcc55153cc37bfff8a033d3b1949649e901067310f9178b` |
| I-56 | `sdd/tasks/JORNADA-WEB-20261202/runner-results-final.log` | material | `3003ea8782559890277fd96bff5ecf49515c93ccdb83c1e75196ca11219b2ab7` |
| I-57 | `sdd/tasks/JORNADA-WEB-20261202/runner-exit-final.log` | material | `c3ae03f5019ed2eaa7d1601d0e28f2d0b5462141770321ec91d80dad9cb4d5c0` |
| I-58 | `sdd/tasks/JORNADA-WEB-20261202/runner-inputs-final.log` | configuração | `3e8acb4ff3d41330a7e3864339362b7c18508677b718181fade526768e775c26` |
| I-59 | `sdd/tasks/JORNADA-WEB-20261202/runner-inputs-after-final.log` | configuração | `3e8acb4ff3d41330a7e3864339362b7c18508677b718181fade526768e775c26` |
| I-60 | `sdd/tasks/JORNADA-WEB-20261202/runner-sources-final.log` | configuração | `2d4f3f96db968ca0bfb571549c0ac4f890b2de8c32ccb0ba43ae2a5bc1669a56` |
| I-61 | `sdd/tasks/JORNADA-WEB-20261202/final-source-comparison.json` | material | `47d754ba27ada331c6fe657e84201cd20222ed61869ed71a8661946438bd0660` |
| I-62 | `sdd/tasks/JORNADA-WEB-20261202/verification-final.md.txt` | material | `5bcdf05eb24e38dcf957aacb85d88a9041d774ec4a974c894c8df5660acfa3b6` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `75f614394656073bed274edaa3783b2725cf71e7c4ce0210a845f18a1c4fbb7b` | Chromium/Firefox reais, navegação home/projetos, URL, Back/Forward, 404 e page.reload; revisão independente dos componentes e contratos | I-01, I-02, I-03, I-04, I-05, I-06, I-15, I-18, I-19, I-20, I-28, I-29, I-30, I-31, I-35, I-47, I-49, I-52, I-53, I-54, I-55, I-62 | Dois projetos autorizados, metadados/ponteiros e vazio observados; projeto sem grant retorna 404 sem dados; histórico funciona; recarga mantém URL e exige login. Ambos exit 0 | APPROVED |
| AC-02 | `08ff5a98a6b010dec7f03fa9b671f34baacb42be0801a77a0b4dfee8700a09ba` | Navegador com validation real; comparação do YAML original/POST e testes de resposta obsoleta/limpeza por sessão | I-01, I-06, I-07, I-09, I-16, I-18, I-21, I-22, I-27, I-29, I-30, I-31, I-34, I-47, I-49, I-52, I-53, I-62 | Comentários/CRLF originais preservados no rascunho e payload; inválido seguido de válido sem gravação; editar invalida validação. Garantias de respostas tardias/teardown exercitadas no renderer Node, sem alegar navegador nesses negativos | APPROVED |
| AC-03 | `b146992762b93282eb87122a94af37b0545204aa129f8c16062af3d4e4a7b086` | Browser/API/SQL reais: viewer, conflito concorrente e perdas antes do envio/depois da resposta real; consulta e reenvio idêntico | I-07, I-08, I-09, I-16, I-21, I-22, I-29, I-30, I-31, I-34, I-47, I-49, I-52, I-53, I-54, I-55, I-62 | Viewer recebe 403 sem efeito; 409 preserva texto/base até resolução explícita; recibo 404 seguido de replay e resposta perdida retornam mesmo pedido sem duplicar revisão; revisão 4 confirmada em ambos browsers | APPROVED |
| AC-04 | `77f25d39a9d02043e244c143eab686f081db2420db0f8c85e98bd482b8c879bd` | Browser/API/SQL reais: submissão com revisão publicada, resposta perdida/replay, recibo e nova publicação após submissão | I-01, I-10, I-11, I-17, I-18, I-23, I-29, I-30, I-31, I-34, I-47, I-49, I-52, I-53, I-62 | Um run fixado na revisão 4 mantém configHash/commit do recibo após publicação 5; viewer só consulta e recebe 403 na tentativa de escrita. Confirmação deriva do recibo, não do clique | APPROVED |
| AC-05 | `3ba3d81f412f14adad500a52e81b604ebda7dfe8c45b59b60f0d5f1ca6c90ac4` | Jornada real Server/PostgreSQL/Agent/Git nos dois browsers; comparação independente de stdout/stderr e download; testes focados de staging/erro/truncamento/integridade | I-11, I-12, I-13, I-24, I-25, I-26, I-29, I-30, I-31, I-34, I-47, I-49, I-52, I-53, I-54, I-55, I-62 | Run succeeded com tentativa, streams sequenciados e artefato de 44 bytes iguais à fixture Git, SHA-256 7b818a8fb8d904bb9bd4d4e3d97b89e4f17e07b7a591a3e4e9cc178c52f68b9e; vazios/falhas e download bloqueado sem receipt/integridade cobertos no renderer Node. Ambos browsers exit 0 | APPROVED |
| AC-06 | `d2b00621cfab1c43c92a73c0179b43931a03ac7449d5b86bd5225375f93a796b` | npm typecheck, test e build; teste independente de fronteiras; inspeção do contrato de composição; runner focado e comparação das fontes finais | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-27, I-28, I-29, I-30, I-31, I-32, I-33, I-38, I-39, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-48, I-50, I-56, I-57, I-58, I-59, I-60, I-61, I-62 | Typecheck 0; Vitest 64 testes em 14 arquivos, exit 0; build 48 módulos, exit 0; fronteiras 10 testes, exit 0. Composição transversal/cleanup ficam em App; sessão/lista preservadas e browser real passou. Fontes funcionais iguais às testadas | APPROVED |
| AC-07 | `3e780df633babe70a7b7caa1cecad8a98b4c84ea1041e792ce79238839daf472` | Inspeção independente do impacto, diagnóstico dos pré-requisitos e confronto dos limites do editor; nenhum parecer visual qualificado executado | I-01, I-04, I-05, I-09, I-11, I-14, I-36, I-37, I-51, I-52, I-53, I-62 | Autoridade trust.json/service.json e session-adapter protegidos ausentes; qualificação/recibo/parecer não emitidos. Checkpoints técnicos de foco/reflow não aprovam layout. Realce/linhas em vista separada, completar chaves sem contexto de valores, diff por posição e preview da projeção; busca/formatação/folding do editor amplo ausentes. Não se alega §14 integral ou WCAG | UNVERIFIED |

Contexto do validador: independente — `/root/jornada_web/verificar`, separado dos autores
`/root/jornada_web/frontend` e `/root/jornada_web/harness`. Raiz executou o runner; o verificador
confrontou suas saídas com fontes, contratos e oráculos reais. Orquestrador integra a observação
e calcula hashes por ferramenta. O parecer técnico não é revisão visual isolada.

### Observações anteriores substituídas (obsoletas)

A primeira revisão estática aprovava somente AC-06 e deixava runtime pendente; conservada em
`verification-initial.md.txt`. A r2 da revisão técnica rejeitou cruzamentos entre domínios mesmo
com guard verde; conservada em `verification-r2.md.txt`. `verification-final.md.txt` preserva
essas etapas e explicita sua substituição pela observação dos inputs finais. Logs das tentativas
iniciais guardam 401 da fixture e a falsa recarga por navigate; não são evidência do aceite atual.

## 9. Fechamento

- Documentação: `docs/development/frontend.md`, `application/server/frontend/README.md`, `application/server/frontend/DESIGN.md`, `application/integration/tests/e2e/README.md`, `sdd/specs/first-functional-journey.md` e `sdd/specs/web-access.md` atualizados.
- `sdd/project.md`: atualizado preservando alterações preexistentes; jornada YAML verificada tecnicamente, três modos/visual ainda pendentes. AC-07 específico da spec aprovado pelos AC-04/05 desta task; demais aceites herdados não promovidos.
- Inputs da seção 8 alterados no fechamento: nenhum após a observação final e gravação dos hashes; ajuste de whitespace do teste reobservado antes dos hashes.
- Checks de governança: `close --declare --governance` executou `validate.py --root .`, `tools/governance/scripts/check-ox.py` e `tools/governance/scripts/run-tests.py`, todos exit 0. A declaração saiu 1 exclusivamente pelo AC-07 UNVERIFIED: estrutura 0 falhas, observação 0, veredito 6/7; log `sdd/tasks/JORNADA-WEB-20261202/closure-declare.log`. Os 59 avisos informativos de outras tasks não são falhas deste fechamento. Runner focado final também passou seus onze passos.
- Releitura: `close --task JORNADA-WEB-20261202` exit 1; observação 0 problemas e veredito 6/7. Duas sinalizações estruturais decorrem da declaração recusada sem recibo de conclusão e do estado persistido bloqueada; não há conclusão declarada. Log `sdd/tasks/JORNADA-WEB-20261202/closure-read.log`. `evidence --check --require-all` exit 0 (62 inputs atuais) e matriz exit 0; diff check do escopo exit 0.
- Pendências: AC-07 → mecanismo protegido e parecer visual qualificado ausentes → mantenedor retoma E0–E8 em REVISOR-VISUAL-E0-20261201, depois revisor observa superfícies finais e os limites do editor (§14), corrigindo bloqueantes antes do aceite. Auditoria externa independente permanece pendente; esta task não inclui commit, push, publicação, download ou verificação completa.
- Estado final: bloqueada
