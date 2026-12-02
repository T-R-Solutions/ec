# Spec — first-functional-journey

Spec viva da primeira jornada funcional do Ec. Migrada em 2026-11-26, pela task
[ADOCAO-SDD-20261126](../tasks/ADOCAO-SDD-20261126.md), da feature
`first-functional-journey` do modelo anterior (texto original em
`0dd3fc6:sdd/features/first-functional-journey/spec.md`). Requisitos e contratos foram
preservados; ACs marcados `(herdado)` mantêm o estado registrado até 2026-11-26, mas a evidência
bruta foi removida e não sustenta nova aprovação. A task que tocar a capacidade reescreve o AC na
forma `| método: … | esperado: …` e o reavalia.

## O quê

Configuração YAML de um projeto e um pipeline de uma etapa, publicação imutável no Server,
submissão e execução por um Agent, com logs e artefato, e as telas que operam essa jornada.

## Por quê

É o primeiro recorte que demonstra o produto de ponta a ponta sob POL-02 (YAML canônico),
POL-03 (PostgreSQL e HTTP), POL-04 (segredos por referência e autorização no backend) e RQ-01.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Publicar | operator/admin | sessão válida e grant no projeto | POST de publicação com base e YAML | revisão imutável e recibo; repetição idêntica devolve o mesmo recibo |
| Executar | operator/admin e Agent | revisão publicada, Agent com sessão | submeter run; Agent reserva, executa e finaliza | run terminal com tentativa, logs e artefato íntegros |
| Consultar | viewer | grant de leitura | ler projeto, revisões, runs e saída | dados só dos projetos autorizados |

Cenários rejeitados: YAML com duplicatas, aliases, tags, campos desconhecidos ou acima dos limites
→ 422/413 sem efeito; base desatualizada ou requestId reutilizado com outro payload → 409; sessão
ausente ou expirada → 401; viewer publicando → 403; projeto sem grant → 404; resultado de
tentativa com lease vencido → 409.

## Requisitos

- REQ-01: configuração canônica YAML de um projeto e um pipeline de uma etapa, sem DAG, triggers, herança ou plugins. `apiVersion: ec/v1alpha1`, `kind: ProjectPipeline`, `project`, `pipeline`, `repository`, `commit`, `script`, `timeoutSeconds`, `artifact`. Todos obrigatórios; nomes ASCII minúsculos/hífen até 64 caracteres, commit Git SHA-1 de 40 dígitos hexadecimais, repositório local absoluto controlado pelo operador, script até 8192 bytes, timeout decimal entre 1 e 3600 segundos (aspas aceitas; o schema define a interpretação numérica), artefato relativo sem traversal. Repositórios remotos e credenciais VCS ficam para próxima revisão de schema. O operador configura allowlist fora do YAML antes de habilitar execução. O schema sozinho não autoriza caminhos ou execução.
- REQ-02: revisão imutável identifica bytes YAML por SHA-256; configurações desejadas têm autoridade nos bytes versionados, projeções são reconstruíveis. Publicação recebe request ID, base revision e YAML; autenticação e autorização precedem efeitos. Na transação PostgreSQL: bloquear projeto, comparar base, inserir revisão imutável e projeção, atualizar publicada/efetiva e recibo. Neste recurso sem efeitos externos, publicada e efetiva podem avançar na mesma transação, com campos distintos. Antes de commit, queda reverte; depois de commit, repetir request ID retorna recibo idêntico ou rejeita payload diferente. Preferência futura por Git para configuração exige mecanismo de reconciliação separado; não há dupla gravação banco/Git neste primeiro fluxo proposto.
- REQ-03: usuário possui identidade opaca, sessão expirada/revogada é rejeitada. Papéis iniciais viewer/operator/admin por projeto; viewer apenas lê. Agent possui identidade e credencial separadas, nunca sessão de usuário. Segredos por referências resolvidas fora do YAML, ainda pendentes. Server decide acesso por ação/recurso. Operação negada não grava revisão, fila, logs nem recibo de sucesso. HTTP `/api/v1`, erros JSON com code/message/requestId; 400 sintaxe, 401 sessão, 403 permissão, 404 recurso autorizado ausente, 409 conflito/fence/requestId, 422 regra ou referência, 413 limite. IDs fornecidos pelo cliente não autenticam.
- REQ-04: execução fixa revisionId/configHash e commit SHA completo na submissão; edição posterior não os altera. Run: queued → assigned → running → succeeded/failed/timed_out/cancelled; cancel_requested é intenção persistida separada, exibida até confirmação. Attempt tem ID, ordinal, agentSessionId, fence crescente, leaseUntil e receipt. Capacidade inicial Linux com um slot anunciado. Agent registra e estabelece sessão autenticada; reinício cria sessão nova e invalida a anterior. Reserva bloqueia slot e job em uma transação PostgreSQL; nenhum slot pode possuir duas tentativas ativas. Heartbeat renova somente lease/fence/sessão vigentes. Lease vencido perde autoridade antes de reatribuição. Retry por perda de lease, máximo duas tentativas; falha de script não recebe retry automático. Podem repetir efeitos externos. Cancelamento e conclusão disputam o mesmo lock; cancelamento confirmado vence se solicitado primeiro; conclusão já commitada torna cancelamento sem efeito com resposta explícita. Resultado obsoleto é rejeitado. Replay do resultado aceito devolve recibo persistido; divergência no payload é conflito. Reconexão consulta tentativa e recibos antes de executar novamente.
- REQ-05: workspace por tentativa; checkout verifica HEAD igual ao SHA fixado. Execução confiável local, sem isolamento alegado. Preparação falha antes de running; processo e descendentes recebem término no timeout/cancelamento, com causa distinta de exit code. stdout/stderr drenados independentemente; logs contêm run/attempt/step/stream/sequence, chunks até 64 KiB e total até 16 MiB por tentativa com truncamento explícito. Persistir chunk e ack juntos; replay igual é idempotente, divergente é conflito. Finalização inclui último sequence confirmado. Artefato até 16 MiB: staging, tamanho/hash esperados, finalização verifica bytes e publica identidade imutável em transação; incompleto/corrompido não aparece como íntegro. Downloads exigem acesso ao projeto. Retenção e controles para jobs não confiáveis permanecem planejados.
- REQ-06: Vue 3/TypeScript/Pinia oferece projetos, configuração, execuções e agentes. Visual estruturado de uma etapa, formulário e YAML usam mesmo modelo; YAML inválido mantém último modelo válido e diagnóstico. Rascunho, validação local, pedido enviado, aceito, iniciado, finalizado e confirmado têm rótulos separados; frontend não infere confirmação pela ausência de erro. Teclado e foco, estados vazios/erro/acesso negado/desconectado devem ser exercitados no navegador com API real.
- REQ-07: cada regra compartilhada da jornada tem um proprietário: publicação e submissão decidem replay no domínio; o contrato v1 fornece campos, limites e identificadores aos consumidores; dependências são herdadas de cada workspace; composição não replica decisões de negócio. Preservar bytes, recibos, autorização, locks, failpoints e rejeições. Verificações em fronteiras independentes permanecem. O pedido desta sessão autoriza planejamento, implementação, testes e revalidação iterativa, sem commit/publicação e sem downloads por inferência.

Limites do parser: Parser aceita um documento UTF-8 até 64 KiB, profundidade até 16, até 4096 eventos e escalares até 8192 bytes. São limites conservadores iniciais, sem promessa de capacidade. Rejeitar chaves duplicadas antes de criar mapas, chaves complexas, aliases, anchors, tags, merge keys, campos desconhecidos, null e coleções nos campos escalares. Credenciais/sessões não possuem campos; segredos literais dentro de scripts arbitrários não são detectáveis genericamente: a política inicial proíbe fornecê-los. Suporte a referências de segredos e sua resolução ainda precisa ser implementado antes de aceitar jobs que precisem de credenciais. Comentários não fazem parte do modelo; editor deverá preservar texto original ou apresentar diff antes de reserializar.

## Critérios de aceitação

- AC-01 → REQ-01: parser/schema executáveis rejeitam duplicatas, construções proibidas, referências/campos inválidos e limites; round-trip sem perda de campos suportados. (herdado)
- AC-02 → REQ-02: publicação real sobre PostgreSQL demonstra conflito, revisão imutável, repetição idempotente e reinício antes/depois do commit. (herdado)
- AC-03 → REQ-03: API real autentica e rejeita acesso sem produzir efeitos; credenciais não entram no YAML. (herdado)
- AC-04 → REQ-04: reservas concorrentes em PostgreSQL real, leases/fencing, replay, desconexão/reconexão, reinício e corrida cancelamento/conclusão demonstrados. (herdado)
- AC-05 → REQ-05: Agent real executa checkout fixo, sucesso, nonzero, preparação falha, volume, timeout e cancelamento de descendentes; logs e artefatos reais com integridade e acesso. (herdado)
- AC-06 → REQ-06: frontend demonstra três modos equivalentes, teclado e estados de erro | método: navegador com Server/PostgreSQL/Agent reais, alternância Visual/Formulário/YAML e revisor visual isolado | esperado: campos e revisão equivalentes, estados honestos e parecer qualificado sem bloqueante. O incremento YAML é observado separadamente em JORNADA-WEB-20261202.
- AC-07 → REQ-04: jornada integrada publica, submete e consulta resultado/artefato com revisões fixadas mesmo após alterações posteriores | método: navegador e API reais com Server/PostgreSQL/Agent/Git local, comparar recibo, execução persistida e bytes de saída após nova publicação | esperado: execução mantém revisionId/configHash/commit do recibo e artefato coincide com a fixture.
- AC-08 → REQ-07: testes de contrato e arquitetura rejeitam deriva de campos, limites, dependências e imports; regressões reais mantêm publicação, replay, concorrência, execução e projeções. Revisão manual confirma responsabilidade única e documentação atual. A suíte deve concluir com sucesso nos inputs finais. (herdado)

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | UNVERIFIED | modelo anterior (herdado) | ≤ 2026-11-26 |
| AC-02 | UNVERIFIED | modelo anterior (herdado) | ≤ 2026-11-26 |
| AC-03 | UNVERIFIED | modelo anterior (herdado) | ≤ 2026-11-26 |
| AC-04 | UNVERIFIED | modelo anterior (herdado) | ≤ 2026-11-26 |
| AC-05 | UNVERIFIED | modelo anterior (herdado) | ≤ 2026-11-26 |
| AC-06 | UNVERIFIED | JORNADA-WEB-20261202 — recorte YAML, demais modos e revisão visual pendentes | 2026-12-02 |
| AC-07 | APPROVED | JORNADA-WEB-20261202 — AC-04/05, Chromium e Firefox reais, run r4 preservado após publicação r5 | 2026-12-02 |
| AC-08 | APPROVED | modelo anterior (herdado) | ≤ 2026-11-26 |

## Contratos detalhados

Texto original dos contratos especificados antes de cada implementação; vale como requisito
até uma task o substituir com registro próprio.

### Contrato da publicação persistente — 2026-11-05

REQ-01/02/03: projeto e pipeline usam nomes do schema; criação inicial administrativa local cria projeto vazio e grant admin, sem revisão. Pipeline nasce na primeira publicação; a revisão base é global por projeto (0 vazio). POST /api/v1/projects/{project}/publications recebe JSON estrito {requestId, baseRevision, yaml}; requestId ASCII alfanumérico/hífen, 1–64 bytes. GET /api/v1/projects/{project} retorna ponteiros; GET /api/v1/projects/{project}/revisions/{revision} retorna YAML textual exato, SHA-256 e projeção; GET /api/v1/projects/{project}/receipts/{requestId} recupera recibo da própria identidade.

Request ID tem escopo identidade/projeto, retenção indefinida nesta fatia. Payload igual significa mesma base e mesmos bytes UTF-8 YAML; replay exige permissão atual de publicar e retorna recibo original. Reuso diferente e base desatualizada: 409. Lock de projeto serializa publicações; revisão, projeção, publicada, efetiva e recibo compartilham commit PostgreSQL. Publicada e efetiva são colunas distintas; avançam juntas sem efeito externo. Antes do commit rollback; após commit resultado incerto resolve por replay/consulta de recibo. Revisões e recibos são append-only por trigger; projeção JSON é derivada dos bytes.

Sessões bearer aleatórias de 256 bits vêm exclusivamente de comando administrativo local com acesso ao banco; só SHA-256 é armazenado. Validade absoluta 8 horas, sem renovação implícita; revogação por comando local e DELETE /api/v1/session. Não há senha, cookie, federação ou provedor externo. CLI grava token uma vez em arquivo novo com modo 0600; nunca em stdout. HTTP só loopback; exposição remota exige terminação TLS e revisão operacional fora desta fatia. viewer lê; operator e admin leem/publicam; admin não concede papéis pela API nesta fatia. Grants e recursos são provisionados por operador confiável do banco/CLI. Autenticar antes de consultar projeto; sem grant retorna 404 tanto para projeto existente quanto ausente; viewer publicando recebe 403. Bloquear sessão/grant durante transação impede revogação concorrente atravessar o commit.

Referências repository/commit precisam existir no Git local controlado, estar cadastradas no projeto e não requerer credencial. Só CLI administrativo cadastra repositórios, com caminho canônico, e verifica commit real; API não acessa caminhos arbitrários recebidos. Registro representa snapshot admitido, não garantia de disponibilidade futura. Campos de segredo/credencial continuam proibidos; recursos que dependem deles não são suportados. Não há detecção genérica de segredo em script; AC-01 permanece sem aceite quanto a segredos.

Em erros, requestId é correlação gerada pelo Server; nos recibos é a chave de idempotência enviada pelo cliente. Erros JSON code/message/requestId: 400 envelope/rota malformado; 401 sessão ausente/inválida/expirada/revogada; 403 papel insuficiente; 404 recurso invisível/ausente; 409 base/request ID conflitante; 413 corpo >128 KiB ou YAML >64 KiB; 422 YAML/schema/referência inválidos. Erros internos 500 são genéricos sem dados de entrada. Respostas privadas Cache-Control: no-store. Limites de parser existentes continuam vigentes.

### Contrato T004 — fila e protocolo Server v1

Submissão POST /api/v1/projects/{project}/runs: envelope estrito {requestId, revisionId}, revisão positiva existente (inclusive revisão histórica publicada). Recibo imutável {requestId, runId, revisionId, configHash, commit}. Escopo de repetição identidade/projeto; mesma revisão retorna mesmo recibo, divergência 409; retenção indefinida. Não recebe hash, commit ou configuração do cliente. GET .../run-receipts/{requestId} consulta recibo próprio; viewer consulta GET .../runs e .../runs/{runId}, incluindo tentativas, intenções e recibos. operator/admin submetem e POST .../runs/{runId}/cancel com {}. Terminal retorna {effective:false,state}; em fila cancela imediatamente; assigned/running persiste intenção até confirmação ou perda de lease. Conclusão posterior à intenção resulta cancelled, mesmo se Agent reportar sucesso. Após commit incerto, consultar/repetir antes de executar nova ação.

Credencial Agent aleatória separada é provisionada por CLI local `provision-agent NAME PROJECT FILE`; um Agent pertence a um projeto, Linux, um slot. POST /api/v1/agent/session com bearer de credencial e {protocolVersion:1,platform:"linux",slots:1} cria token de sessão aleatório retornado uma vez, validade absoluta 8h. Sessão nova invalida a anterior; resposta perdida exige nova sessão. Credencial não autentica rotas de usuário ou de trabalho; sessão de usuário não autentica Agent. POST /api/v1/agent/reserve com {} retorna {attempt:null} ou {attempt:...}; replay antes de running retorna a mesma reserva ativa. Antes de executar, reconexão consulta GET /api/v1/agent/attempts/{id}; GET /api/v1/agent/attempts lista histórico da própria identidade, inclusive sessões anteriores e recibos, mas não confere autoridade para mutar tentativas antigas.

POST /api/v1/agent/attempts/{id}/{heartbeat|running|result}: heartbeat/running recebem {fence}; result recebe {fence,outcome,exitCode}, outcome succeeded/failed/timed_out/cancelled/preparation_failed, exitCode inteiro i32 ou null. Sucesso exige exitCode=0; failed exige nonzero; demais null. Preparation_failed somente assigned, demais resultados somente running, salvo confirmação cancelled após intenção em assigned/running. Preparation_failed mapeia run failed; não há retry. Running idempotente; heartbeat tem efeito de renovar para 30s a partir do relógio PostgreSQL, sem ampliar validade da sessão. Cada tentativa tem ID, ordinal 1..2, sessão, fence global crescente, leaseUntil, recibo de reserva e recibo de resultado separado. Replay de resultado exige sessão vigente e fence original, devolve recibo persistido mesmo após expiração do lease; payload distinto 409. Resultado de tentativa expirada sem recibo aceito é 409.

Todas as mutações operacionais usam o mesmo lock transacional PostgreSQL, seguido de relógio `clock_timestamp()` capturado após espera e autenticação. Comparações usam esse instante, inclusive reconciliador. Lease vencido não renova; sessão vencida/substituída perde autoridade imediatamente. Reconciliação periódica e antes de reserva marca tentativa lease_lost, preserva histórico e recibo; volta à fila apenas na primeira perda sem cancelamento. Segunda perda termina failed com causa attempts_exhausted. Cancelamento pendente termina cancelled na reconciliação. Sessão substituída libera tentativa na reconciliação; não espera lease. Terminal nunca volta à fila. Índices únicos parciais protegem trabalho e slot ativos. Não há retry por falha de script, timeout ou preparação. Ausência de despacho não perde trabalho: a reserva é recuperável por consulta, sem afirmar exactly-once externo.

Erros e envelope/no-store seguem REQ-03; 409 autoridade/transição/payload obsoleto; 422 capacidade/protocolo não suportado. Failpoints só em feature de testes: antes de commit rollback/exit; depois de commit desconexão. Agent cliente, execução, logs, artefatos e UI permanecem T005/T006. Trabalhos com credenciais continuam rejeitados pelo schema vigente.

O reconciliador periódico pode ser pausado por EC_TEST_PAUSE_RECONCILER=1 exclusivamente em build test-failpoints; startup/reserva continuam reconciliando. Build operacional ignora essa variável e os headers de falha. A evidência usa isso para provar expiração antes de qualquer reconciliação.

### Contrato T005 — REQ-05 (antes da implementação)

Bootstrap: executável Linux recebe somente caminho de arquivo de configuração local JSON 0600, fora do YAML, contendo endpoint loopback, credentialFile, root e repositories (allowlist de caminhos canônicos). Token nunca entra no argv ou ambiente do script. Um lock de instância sob root impede Agents concorrentes. Sessão nova não recupera autoridade anterior. Journal e spool são arquivos privados sincronizados; falha de escrita impede execução/finalização. Lock herdado bloqueia novo trabalho enquanto descendentes cooperantes sobrevivem; após liberação, a sessão nova consulta o histórico e reconcilia o journal sem mutar tentativa antiga. PID isolado não autoriza matar processo.

Script: /bin/sh -c, cwd checkout próprio por tentativa, env_clear com PATH=/usr/bin:/bin e HOME no workspace. Git local sem rede, hooks, submódulos ou credenciais; checkout detached do SHA completo e HEAD verificado. Running confirmado precede spawn. Processo em grupo próprio; SIGTERM, graça de 2s, SIGKILL e reap. Descendentes que escapem do grupo não são workloads admitidos. Timeout monotônico; heartbeat independente a cada 2s e parada conservadora após 10s sem confirmação. Não há retry local do script.

Rotas Agent adicionais /api/v1/agent/attempts/{id}/{logs|artifact-start|artifact-chunk|artifact-finish|finish}, POST, e GET .../output. Cada mutação contém fence. Logs: {fence,sequence,stream,data}, step implícito 1, sequence global contíguo desde 1, stream stdout/stderr, data hex de bytes brutos (UTF-8 inválido preservado; apresentação deverá escapar controles e usar substituição). Sem ordem causal entre streams; sequência representa ordem de recepção pelo coletor. Máximo 64 KiB/chunk, 16 MiB/tentativa; truncamento explicitado no finish. Confirmação contém sequence e bytes, persistida com payload. Replay idêntico retorna recibo mesmo após término/lease; inclusão exige autoridade ativa. Payload divergente ou lacuna retorna 409. GET output resolve respostas perdidas.

Artefato: start {fence,size,sha256}; chunks {fence,sequence,data}, até 64 KiB, total 16 MiB; finish {fence} verifica tamanho e SHA-256 e publica recibo imutável. Staging fica no mesmo PostgreSQL, evitando autoridade externa de blob. GET output retorna logs, staging e artefato íntegro; usuário GET /api/v1/projects/{project}/runs/{run}/attempts/{attempt}/output exige grant de leitura. Dados são hex, inclusive download. Upload parcial nunca é publicado. Repetição divergente 409. Arquivo ausente, inválido, alterado, ilegível ou excedido é registrado em output.artifactError; não implica sucesso de entrega.

Finish: {fence,outcome,exitCode,output}; output {lastSequence,truncated,artifactError,signal}. Exige sequência final confirmada e, sem artifactError, artefato publicado. Resultado/recibo e confirmações estão na mesma autoridade transacional. failed pode ter exitCode null somente com sinal positivo em output.signal; não inventar exit code. Endpoint result legado permanece compatível com T004 e não declara completude de saída. Sessão vigente e proprietário são exigidos também no replay; novas mutações exigem lease/fence/sessão/estado ativos atomicamente sob guard de orchestration.

Spool: até 16 MiB de bytes, drenagem continua após limite com marcador truncated. Falha de disco é erro explícito, nunca completude. Entrega limitada por autoridade e deadline; retries de transporte repetem somente payload persistido. Reinício cria sessão nova, consulta histórico e não reexecuta para recuperar entrega. Efeitos externos podem repetir sob retry do Server por lease perdido; não há exactly-once nem isolamento.

Limite adicional de spool/ingestão: o Agent agrega leituras parciais em chunks de 32KiB por stream (mais cauda no EOF), limitando arquivos a aproximadamente 514 chunks para 16MiB. O Server rejeita chunks vazios e sequence acima de 2048 por coleção (logs ou partes do artefato), evitando amplificação ilimitada de metadados por mensagens vazias. Rejeição é explícita; nenhum marcador de completude é emitido para entrega rejeitada.

### Extensões HTTP T006 (especificadas antes da implementação)

GET /api/v1/session retorna identity e expires (texto timestamptz); GET /api/v1/projects retorna projects [{project,role,published,effective}] somente dos grants da identidade autenticada. GET /api/v1/projects/{project}/agents retorna agents [{name,revoked,sessionValid}] sem credenciais, tokens ou IDs de sessão. sessionValid é observação da validade da sessão no banco, não heartbeat nem elegibilidade garantida.
POST /api/v1/projects/{project}/validation recebe exatamente {yaml}; viewer também pode validar. Retorna {valid,projection?,diagnostic?}, com code/message/line/column ou field. Usa parser/schema reais, confere project, sem consultar/admitir repositórios nem persistir, executar ou publicar. Referências externas continuam verificadas na publicação. Diagnóstico inválido retorna 200 valid=false; envelope 400, limites 413. Todas as rotas exigem sessão válida (401); projeto invisível 404; mutações vigentes continuam 403 para viewer. Cache-Control no-store. Sem CORS ou credencial Agent no browser.

### Reconstrução de interface — 15/11/2026

A tarefa `login-rebuild` (modelo anterior; `0dd3fc6:sdd/tasks/login-rebuild/spec.md`) substitui a UI existente por login e confirmação de sessão. REQ-06 e AC-06 continuam requisitos da jornada completa e ficam sem implementação de telas operacionais nesta reconstrução; não são removidos nem aprovados por aceite parcial de login. Backend, API e modelos preservados não equivalem à jornada visual.

### Incremento web YAML — 2026-12-02

A task [JORNADA-WEB-20261202](../tasks/JORNADA-WEB-20261202.md) implementa o recorte
home → projeto → configuração YAML → execução. A interface usa os contratos v1 existentes:
texto original da revisão, validação no Server, base explícita e pedido de publicação imutável;
submissão fixa revisão e recebe runId/hash/commit pelo recibo. Resposta incerta mantém o mesmo
requestId e payload até consulta/repetição; conflito preserva rascunho e exige resolução explícita.
Rascunhos e pedidos privados pertencem à sessão e são descartados quando ela termina.

O acompanhamento distingue status observado, tentativa, logs, ausência e erro de consulta.
Artefato só é disponibilizado depois do recibo de upload e da verificação local de sequência,
tamanho e SHA-256. Nenhum estado de UI substitui a autorização do backend.

O aceite específico está nos AC-01 a AC-07 da task. Formulário/Visual, Console de Agents,
cancelamento/retry manual e segredos por referência estão fora deste incremento. O AC-06
agregado desta spec permanece UNVERIFIED; sua implementação parcial e capturas técnicas
não substituem a revisão visual isolada, atualmente bloqueada por pré-requisitos externos.

### Incremento Formulário/YAML — FORMULARIO-PIPELINE-20261202

Os nove campos textuais de ProjectPipeline v1alpha1 são projetados pelo `/validation` do
Server. YAML permanece canônico e modo inicial; abrir ou alternar sem edição preserva texto
e base. Projeto sem revisão pode iniciar campos sem dados ilustrativos de repositório,
commit ou script. Identidade conhecida não substitui validação remota.

Edição de campos prepara um candidato separado. Antes de aplicar, o Server valida o texto e
a UI compara exatamente a projeção recebida aos valores pretendidos. Comparação e confirmação
explícitas permitem revisar a reserialização, inclusive comentários e CRLF; cancelar mantém
a fonte. YAML inválido conserva diagnóstico e última projeção válida distinguíveis, sem
reaplicação implícita. Operações antigas não atravessam troca de texto, base, projeto ou sessão.
Publicação reutiliza o pedido imutável, base e recibos existentes.

Critérios incrementais: AC-01 a AC-05 APPROVED após Chromium/Firefox reais e testes focados; evidências na
[task](../tasks/FORMULARIO-PIPELINE-20261202.md); AC-06 visual UNVERIFIED por falta do mecanismo
qualificado. O AC-06 agregado desta spec continua UNVERIFIED: modo Visual, outros consoles e
parecer visual não estão cobertos por este incremento.

## Limites e questões abertas

- AC-01 mantém a pendência de segredos por referência; não há detecção genérica de segredo em
  script arbitrário (POL-04).
- AC-06 permanece pendente para equivalência dos três modos, consoles fora do recorte e
  parecer visual qualificado; o incremento YAML com execução real está implementado e
  verificado tecnicamente em JORNADA-WEB-20261202. O acesso em [web-access](web-access.md)
  e esse incremento não aprovam a jornada agregada.
- Recorte operacional: Linux e Git locais confiáveis, loopback; sem isolamento hostil,
  exactly-once externo, escala ou administração completa (RQ-03).
