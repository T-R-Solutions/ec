# Workflow do Ec

Contrato de execução do Ec (GOV-02). Os procedimentos vinculados detalham sua operação
sob demanda, subordinados aos gates e papéis abaixo; as skills ensinam o método técnico. Permissões: POL-10 e
[AGENTS.md](../AGENTS.md#permissões-que-exigem-pedido-explícito).

## Rotas

Nas rotas com registro, toda etapa é contabilizada; a rota muda o método, não sua existência. Etapa que não se
aplica aparece como `NOT APPLICABLE — <motivo em uma linha>`, salvo as que a tabela declara
inferidas da rota, que ficam sem seção.

| Rota | Quando | Registro |
|---|---|---|
| **Consulta** | Pergunta, explicação, diagnóstico ou status, sem alterar arquivos do projeto | Sem task, conversão de prompt ou spec obrigatória; skills só quando a pergunta exige método. Resposta com fontes e limites |
| **Local** | Objetivo e aceite claros, superfície e consumidores conhecidos, mudança reversível, sem risco material | Seções 1, 2, 4 (só **Skills lidas**), 7, 8 e 9. Etapas 3, 5 e 6 inferidas da rota. Contexto do verificador explícito nas novas tasks. Registros anteriores sem esse campo ou com essas seções em `NOT APPLICABLE — rota Local` continuam válidos |
| **Completa** | Decisão material em aberto, mudança de contrato/autorização, dados persistidos, concorrência, migração, compatibilidade ou recuperação incerta | Todas as seções |

Risco material é o que pode alterar autorização, evidência/gates, integridade, concorrência,
migração, compatibilidade ou recuperação; tamanho do diff não classifica e incerteza relevante
conta como risco. Risco novo reclassifica para a rota Completa. Em registro aberto,
`python3 sdd/tools/sddtask.py elevate --task <ID> --reason "<motivo>"` troca a rota e insere, do
template, as seções 3, 5 e 6, a tabela de decisões e o contexto do validador, sem alterar IDs,
critérios, observações nem hashes; as etapas 3–6 são cumpridas antes de seguir. Registro fechado
não é elevado: a correção segue [Evidência e retomada](#evidência-e-retomada).

## Identificação e revisões

A abertura e cada revisão usam a base observada antes da edição, com preservação das camadas e
manifestos. Comandos `new`, `begin-revision` e `elevate`, nomenclatura, recuperação de órfãos e
exemplos: [ciclo da task](procedures/task-lifecycle.md). A consulta `sddtask.py view --task <ID>`
mostra revisão, origem, frescor e pendências sem modificar o registro nem aprovar critérios.

## Etapas

Consulta termina após entrada e triagem, com resposta fundamentada e limites. Nas rotas
com registro, as etapas 1–9 seguem as seções correspondentes; não avance sem o gate.
Os blocos organizam a leitura e preservam cada condição individual. Coordenação é a raiz
na Local e o orquestrador na Completa. A análise da etapa 2 cabe a essa coordenação.

| Bloco (papel) | Etapa | Gate |
|---|---|---|
| A. Entender (raiz, com análise pela coordenação) | 0. Entrada | escopo autorizado identificado no pedido ou em `project.md` |
| | 1. Prompt | cinco divisões, regra de conclusão, AC com método e esperado ou `PENDENTE: Q-n` |
| | 2. Esclarecer e analisar | nenhum AC `PENDENTE` usado pela etapa seguinte e análise do pedido antes de especificar ou planejar |
| B. Planejar (planejador) | 3. Especificar | todo AC liga-se a um REQ; todo REQ tem AC |
| | 4. Planejar | todo REQ tem decisão; nenhuma decisão viola a constituição |
| | 5. Itens | todo item tem teste, condição de pronto e skill; todo D é coberto |
| | 6. Coerência | matriz sem falha (exit 0) |
| C. Executar (implementador) | 7. Executar | teste de cada item passando, ou falha registrada; documentação atualizada |
| D. Validar (verificador observa; escritor do registro grava) | 8. Validar | todo AC com estado; evidência atual para todos (exit 0) |
| E. Fechar (raiz ou orquestrador) | 9. Fechar | regra de conclusão cumprida |

### 0. Entrada

Ler [constitution.md](constitution.md) e [project.md](project.md); conferir `git status` (POL-05).
Outras fontes só quando a task as toca. Todo registro novo declara no cabeçalho
`Impacto de layout: sim — <superfícies>` ou `não — <motivo>`. A exceção fechada abrange apenas
`ADOCAO-SDD-20261126` e `SKILLS-CATALOGO-20261127`; data ou ID retroativo não concede isenção.
Quando sim, o cabeçalho lista `ACs visuais: AC-n`, existentes na seção 1.

### 1. Prompt

Converter o pedido, com a skill `prompt`, nas cinco divisões do template:

1. `1 - Objetivos`: resultado pretendido, público e insumos.
2. `2 - Requisitos`: comportamento e entregáveis concretos.
3. `3 - Restrições`: guardrails — o que **não** fazer, escopo, permissões, o que preservar.
4. `4 - Critérios de Aceitação`: uma linha por critério,
   `- AC-01: <condição observável> | método: <comando ou inspeção> | esperado: <resultado>`.
5. `5 - Entrega`: arquivos/saídas e a regra de conclusão do template.

Toda task que cria ou altera layout inclui ao menos um AC visual obrigatório, vinculado às
superfícies e estados afetados, à regra visual aplicável e ao método de observação do resultado
renderizado pelo [revisor visual](#papel-revisor-visual). Se o impacto visual for descoberto
durante a execução, atualizar os critérios antes da etapa 8.

Substituições obrigatórias de termos subjetivos (GOV-09):

| Proibido | Escreva em vez disso |
|---|---|
| bonito, elegante, moderno, limpo | aderência a seção nomeada do `DESIGN.md` do frontend ou das regras de telas; contraste ≥ valor; tokens usados |
| sem erros, robusto, estável | quais testes/checks, com exit 0; quais casos de erro são cobertos |
| rápido, performático, leve | operação, cenário, métrica, unidade e limite (ex.: p95 < 200 ms em N itens) |
| completo, tudo, exaustivo | lista enumerada do que entra |
| simples, intuitivo, fácil | número de passos/cliques, atalho de teclado, estado vazio/erro definidos |
| adequado, correto, bom | o oráculo que decide (teste, spec, comando) |

Não invente números. Métrica, método ou esperado essencial e desconhecido vira AC provisório,
`- AC-02: <condição> | PENDENTE: Q-1`, com a pergunta na seção 2.

### 2. Esclarecer

Perguntas da GOV-09: 1 a 3 por rodada, com opções quando útil, registradas com a resposta.
Lacuna menor vira `SUPOSIÇÃO:` rotulada. Cada resposta reescreve o AC pendente na forma completa.
O trabalho que não depende de AC pendente segue. A etapa 8 nunca começa com AC pendente.
Após esclarecer e antes de especificar ou planejar, analisar o pedido inteiro, sua cobertura
pelos ACs, os materiais, as restrições e as lacunas. A análise cabe ao orquestrador na Completa
e à raiz na Local, sem criar outra etapa numerada.

### 3. Especificar (o quê e por quê)

Registrar motivação, atores, cenários normais e rejeitados, requisitos `REQ-n` e ligar cada AC
a um REQ (`- AC-01 → REQ-01`). Spec viva (GOV-10) somente para capacidade duradoura de produto ou governança: criar ou
atualizar `sdd/specs/<capacidade>.md` ([template](templates/spec.md)), com vínculo à task e
estado dos critérios. Mudança transitória registra na task por que não exige spec nova;
se afetar capacidade existente, atualiza sua spec.

### 4. Planejar (decisões técnicas)

Arquitetura, modelo de dados, módulos e interfaces, bibliotecas e versões. Cada decisão `D-n`:
escolha, alternativa descartada e motivo, REQ atendido.

### 5. Quebrar em itens de trabalho

Cada item `T-n`: decisão atendida, arquivos e seu dono (um por arquivo), dependências, teste que o
verifica (cita os AC), condição de pronto e skill (nome do catálogo entre crases ou
`nenhuma: <motivo>`). Cada item pode ser implementado e testado sozinho.

### 6. Verificar coerência

`python3 sdd/tools/validate.py --root . --task <ID> --matrix` deriva a matriz `REQ → D → T → AC`
das seções 3–5 e falha em órfão, item sem teste ou decisão que não atende o REQ do AC testado.
A seção 6 registra o exit e os conflitos com POL/GOV/RQ; a matriz não é redigida à mão.

### 7. Executar

Implementar item a item, na ordem das dependências, com a skill do item. Registrar por item:
arquivos alterados, teste executado, exit code, falhas e tentativas abandonadas. O último item
atualiza a documentação afetada e `sdd/project.md`, ou registra o motivo de não impacto.

### 8. Validar

1. A coordenação delega cada rodada ao verificador Codex conforme o
   [contrato de independência](#papel-verificador). Ele confronta o pedido inteiro com a entrega
   e a cobertura dos ACs, executa verificações próprias, confronta impacto declarado e mudança
   real, registra superfícies e fundamento, observa cada AC e devolve método, inputs com papel, resultado,
   estado, comandos, exits e lacunas. Layout descoberto exige corrigir declaração e ACs antes
   do aceite, com qualificação e parecer do [revisor visual](#papel-revisor-visual).
   AC de layout aplicável não pode ser dispensado por NOT APPLICABLE.
2. O escritor registra as observações e executa
   `python3 sdd/tools/sddtask.py evidence --task <ID>` com `--write`, depois com
   `--check --require-all`. A coordenação avalia os inputs e hashes pelo gate vigente.
   A gravação só preenche hashes vazios, sem renovar digest antigo. Lacuna corrigível,
   inclusive omissão no aceite, reprovação ou evidência inválida/desatualizada, retorna à análise
   da etapa 2 antes de planejar, executar, testar e delegar nova validação. O ciclo reavalia
   cobertura e causas sem diluir aceite nem reabrir o escopo autorizado. Preserva observações
   ainda válidas e reobserva dependentes dos inputs alterados. A falta de pré-requisito externo ou
   de autorização impede somente o trabalho dependente: registrar condição e retomada por
   pendência e continuar as correções autorizadas independentes. Reprovação corrigível nunca
   justifica interrupção terminal, mesmo quando outra pendência tem impedimento real.
   A repetição sem mudança não substitui o pré-requisito. Operação: [evidência e fechamento](procedures/evidence-and-closure.md#8-validar).

Estados: APPROVED, REJECTED, UNVERIFIED, INCONCLUSIVE e NOT APPLICABLE (GOV-05).
Os dois primeiros exigem material e oráculo, ou justificativa de ausência de oráculo separado;
NOT APPLICABLE exige motivo. Papéis de inputs, derivados sem execução, retenção e sequência
operacional: [evidência e fechamento](procedures/evidence-and-closure.md).

### 9. Fechar

1. Conferir que o parecer da sessão independente e a evidência confirmada cobrem todo o
   pedido autorizado, sem lacuna aplicável. ACs aprovados isoladamente não bastam. Conferir
   documentação e `project.md` na etapa 7. O delta da árvore normativa contra a base
   precisa estar inteiro em `Arquivos alterados` da camada vigente; omissão recusa declaração.
2. Mudança em autoridades, perfis, skills, templates ou checks exige os três comandos, uma vez,
   por `close --declare --governance`, na raiz do checkout efetivo:
   `python3 sdd/tools/validate.py --root .`, `python3 tools/governance/scripts/check-ox.py` e
   `python3 tools/governance/scripts/run-tests.py`. Qualquer exit bruto não zero bloqueia,
   inclusive falha originada em outra task. Fixtures ou cópias não substituem esse checkout.
3. Preencher seção 9, salvo `Estado final`, e concluir os hashes na [etapa 8](#8-validar).
   Executar `python3 sdd/tools/sddtask.py close --task <ID> --declare`, com `--governance` no
   caso do passo 2. O comando verifica antes de gravar os estados e o recibo dos checks.
   Instabilidade normativa, omissão ou falta de base fora do legado impedem a declaração.
4. `python3 sdd/tools/sddtask.py close --task <ID>` relê sem repetir checks; exige recibo de
   governança quando aplicável. A saída separa estrutura, observação e veredito, com alvo e
   retomada de cada falha. Só exit 0 cumpre a regra da divisão `5 - Entrega`. AC obrigatório
   sem APPROVED/NOT APPLICABLE justificado impede conclusão e exige o ciclo da etapa 8.
   Registrar **incompleta** ou **bloqueada** só quando cada pendência obrigatória restante
   tem dependência externa ou autorização ausente, condição, input atual conferível e retomada.
   `validate`, `close` (sobre o texto original, antes do candidato) e `begin-revision` aplicam
   o mesmo gate terminal. A representação e a compatibilidade histórica congelada estão no
   [procedimento](procedures/evidence-and-closure.md#interrupção-terminal). Nenhum bloqueio concede aceite.

Capturas da árvore antes/depois, snapshot final, conflito concorrente, reversão, exits 1/2,
recibo sem autenticação e retomada seguem o
[procedimento de fechamento](procedures/evidence-and-closure.md#9-fechar).
A resposta informa resultado, checks executados, limitações e auditoria externa pendente.

## Evidência e retomada

Cada observação conserva seus inputs e hashes; substituições preservam a anterior. Retomada de
task fechada abre revisão e reobserva somente dependentes dos inputs alterados, antes de repetir
o fechamento. Artefatos citados ficam versionados e cópias mantêm os bytes originais.
[Retenção, revisões e auditoria independente](procedures/evidence-and-closure.md#evidência-e-retomada)
explicam formatos, limites, pacote do mantenedor, parecer externo, resposta ACEITA/CONTESTADA,
máximo de duas reauditorias e condição de auditoria anterior a commit/tag.

## Skills

Catálogo e mapa etapa → skill da GOV-04, com as skills em `.codex/skills/<nome>/SKILL.md`. Esta
tabela é a única fonte de seleção por etapa; o `SKILL.md` traz o método.

- Uma skill primária por assunto; auxiliares só para questão distinta, sem carregamento recursivo.
- Assuntos próximos: a primária é a dona do que muda; a vizinha que o gatilho nomeia não entra
  como auxiliar para o que a primária já cobre.
- Referência interna é detalhe da primária; leia somente o trecho exigido pelo caso. Referência
  compartilhada nomeada (como `layout-core.md`) é dependência de método, sem selecionar a skill
  vizinha inteira. Não percorra listas de referências recursivamente.
- Skill auxiliar requer pergunta especializada distinta e registro próprio em **Skills lidas**;
  ler referência compartilhada não conta como usar sua skill hospedeira. No pacote visual, a
  coordenação entrega cópias identificadas dessas dependências ([procedimento](procedures/visual-review.md#fechamento-do-pacote-permitido)).
- Skill indisponível: registrar a lacuna; o AC dependente fica UNVERIFIED.

| Skill | Área | Etapa | Usar quando |
|---|---|---|---|
| `prompt` | Prompt | 1–2 | `prompt`: Toda task com registro; criar ou revisar um prompt |
| `domain-modeling` | Domínio | 3 | `domain-modeling`: Conceitos, invariantes ou estados de domínio novos |
| `software-architecture`<br>`software-design`<br>`database-engineering`<br>`software-evolution` | Estrutura e persistência | 4 | `software-architecture`: Alternativa estrutural, fronteira entre Server, Agent e frontend, migração<br>`software-design`: Responsabilidades, APIs internas, acoplamento<br>`database-engineering`: Esquema PostgreSQL, persistência, migração de dados<br>`software-evolution`: Mudança de contrato, migração ou rollout com Server e Agents em versões distintas |
| `rust`<br>`http-api-contracts`<br>`cli-engineering`<br>`software-delivery` | Código e interfaces | 4, 7; exceções: `http-api-contracts`: 4 | `rust`: Código Rust do Server, do Agent ou dos contratos<br>`http-api-contracts`: Recursos, métodos, representações, erros e compatibilidade da API HTTP<br>`cli-engineering`: Comandos administrativos, saída para máquina, exit codes e retries<br>`software-delivery`: Build, pipeline, empacotamento e release do próprio Ec |
| `software-testing`<br>`property-based-testing`<br>`ec-product-contract-test-harness`<br>`api-testing` | Contratos e testes | 5, 7, 8; exceções: `property-based-testing`: 5, 7; `api-testing`: 5, 8 | `software-testing`: Caminho feliz e infeliz, oráculos, sensibilidade do teste<br>`property-based-testing`: Entradas geradas, testes metamórficos ou de máquina de estados<br>`ec-product-contract-test-harness`: Harness entre camadas para configuração, autorização, revisão e execução<br>`api-testing`: Contratos HTTP testáveis, autorização e compatibilidade consumidor/provedor |
| `ec-declarative-resource-schemas`<br>`ec-semantic-configuration-projections`<br>`ec-configuration-publication`<br>`ec-project-hierarchy-management` | Configuração e hierarquia | 4, 7 | `ec-declarative-resource-schemas`: Schema YAML, limites do parser, validação e diagnósticos<br>`ec-semantic-configuration-projections`: Projeções YAML/Formulário/Visual sem perda e sincronização de rascunho<br>`ec-configuration-publication`: Publicação, revisões imutáveis, conflitos e reconciliação<br>`ec-project-hierarchy-management`: Árvore de projetos, herança e mutações de hierarquia |
| `ec-effective-permissions`<br>`ec-people-and-access-administration`<br>`identity-federation` | Identidade e acesso | 4, 7 | `ec-effective-permissions`: Autorização efetiva, grants herdados, proveniência e delegação<br>`ec-people-and-access-administration`: Usuários, times, grupos e administração de papéis<br>`identity-federation`: Sessão, OIDC/OAuth e interoperabilidade com provedores de identidade |
| `cicd-pipeline-graph`<br>`cicd-scheduler` | Grafo e alocação | 4, 7 | `cicd-pipeline-graph`: Validação do grafo de dependências, ciclos, ordem determinística<br>`cicd-scheduler`: Elegibilidade, fila, reservas de capacidade, leases e recuperação |
| `cicd-agent-runtime`<br>`ec-agent-control-protocol`<br>`cicd-execution-runtime`<br>`agent-runtime-engineering` | Agent e execução | 4, 7 | `cicd-agent-runtime`: Ciclo de vida do Agent, capacidades anunciadas com origem e frescor, capacidade local; o modelo dessas observações é desta skill, sem `domain-modeling`<br>`ec-agent-control-protocol`: Autenticação Agent/Server, negociação de versão, heartbeats, leases e recibos<br>`cicd-execution-runtime`: Execução de etapas, drenagem de saída, prazos, cancelamento e isolamento<br>`agent-runtime-engineering`: Supervisão de processos, ordem de eventos e retomada quando as skills CI/CD deixam questão distinta |
| `cicd-logs-and-test-results`<br>`cicd-artifacts-and-retention`<br>`cicd-build-cache` | Logs, artefatos e cache | 4, 7 | `cicd-logs-and-test-results`: Contrato de chunks de log CI/CD, replay, redação entre chunks ou relatórios de teste; mensagem de log local não basta<br>`cicd-artifacts-and-retention`: Ingestão, integridade, proveniência e retenção de artefatos<br>`cicd-build-cache`: Chaves, escopos de confiança, integridade e despejo de cache de build |
| `cicd-vcs-event-processing`<br>`cicd-release-and-deployment`<br>`ec-environments-and-approvals`<br>`ec-integrations-and-webhooks` | Eventos e promoção | 4, 7 | `cicd-vcs-event-processing`: Webhooks VCS, normalização de eventos, resolução de revisão e triggers<br>`cicd-release-and-deployment`: Promoção de artefatos, gates de rollout e estado de implantação<br>`ec-environments-and-approvals`: Ambientes, pedidos de promoção e gates de aprovação<br>`ec-integrations-and-webhooks`: Administração de conectores, referências de credencial e webhooks |
| `ec-plugin-manifests-and-compatibility`<br>`ec-plugin-isolation-and-lifecycle`<br>`plugin-protocol-engineering` | Plugins | 4, 7 | `ec-plugin-manifests-and-compatibility`: Manifests de plugin, contratos de extensão e compatibilidade<br>`ec-plugin-isolation-and-lifecycle`: Confiança de artefato de plugin, isolamento, capacidades e ciclo de vida<br>`plugin-protocol-engineering`: Protocolo host-plugin versionado e negociação de capacidades |
| `ec-run-execution-operations`<br>`ec-agent-pool-console`<br>`ec-pipeline-authoring-workspace`<br>`ec-operations-and-administration-console` | Consoles e autoria | 4, 7 | `ec-run-execution-operations`: Estado de run/job/tentativa para o operador, cancelamento, retry e diagnóstico<br>`ec-agent-pool-console`: Administração de Agents e pools e elegibilidade explicável<br>`ec-pipeline-authoring-workspace`: Canvas, inspector e coordenação Formulário/YAML do pipeline<br>`ec-operations-and-administration-console`: Telas de saúde, auditoria, diagnóstico e operações administrativas |
| `vue3-engineering`<br>`typescript-engineering`<br>`frontend-routing`<br>`frontend-state-and-cache` | Frontend e estado | 4, 7 | `vue3-engineering`: Componentes e composables Vue 3, reatividade e limpeza de ciclo de vida<br>`typescript-engineering`: Tipos, fronteiras, APIs públicas e configuração do compilador TypeScript<br>`frontend-routing`: URL, navegação, histórico e guards do Vue Router<br>`frontend-state-and-cache`: Dono do estado, cache de consultas remotas, invalidação e otimismo |
| `frontend-form-engineering`<br>`web-realtime-streaming`<br>`internationalization` | Formulários e comunicação | 4, 7 | `frontend-form-engineering`: Estado, validação, envio e recuperação de formulários<br>`web-realtime-streaming`: SSE/WebSocket no navegador, replay e buffer limitado<br>`internationalization`: Locale, recursos de mensagem, formatação, plural e bidi |
| `design-system`<br>`design-review`<br>`css-layout-engineering`<br>`information-architecture` | Design e navegação | 4, 7; exceções: `design-review`: 4, 8; `information-architecture`: 4 | `design-system`: Direção visual de tela, tokens e componentes compartilhados (núcleo em `references/layout-core.md`)<br>`design-review`: Crítica de fluxo e superfície visual (RQ-01); método do revisor visual<br>`css-layout-engineering`: Tamanho, Grid/Flexbox, responsividade, overflow e reflow de regras locais; valor ou consumo de token compartilhado é `design-system`<br>`information-architecture`: Navegação, taxonomia, rótulos e busca |
| `frontend-testing`<br>`web-accessibility` | Qualidade do frontend | 4, 7, 8; exceções: `frontend-testing`: 5, 7, 8 | `frontend-testing`: Testes unitários, de componente, de navegador e ponta a ponta; capturas visuais<br>`web-accessibility`: Semântica, teclado, foco, percepção e tecnologia assistiva (RQ-01) |
| `application-security`<br>`reliability-engineering`<br>`distributed-systems` | Segurança e falhas | 4; exceções: `application-security`: 4, 7, 8 | `application-security`: Decisão ou verificação de fronteira/controle de segurança, ameaça ou vulnerabilidade; presença de credencial, permissão ou entrada por si só não basta<br>`reliability-engineering`: Falhas, retries limitados, degradação, retomada<br>`distributed-systems`: Processos com falhas independentes, ordenação, replay; HTTP por si só não basta |
| `observability-and-diagnostics`<br>`performance-engineering` | Diagnóstico e desempenho | 4, 7; exceções: `performance-engineering`: 4, 8 | `observability-and-diagnostics`: Questão diagnóstica por sinais correlacionados, contexto ausente ou instrumentação; editar log rotineiro ou corrigir defeito local direto não basta<br>`performance-engineering`: Desempenho medido |
| `workspace-integrity-engineering`<br>`autonomous-verification-engineering`<br>`tool-output-engineering` | Integridade e evidência | 4, 7 | `workspace-integrity-engineering`: Workspaces com vários autores, precondições de conteúdo, conflitos e recuperação<br>`autonomous-verification-engineering`: Gates de aceite por critério com oráculos independentes<br>`tool-output-engineering`: Saída de ferramentas e parsers do runner, preservando bytes e exit |
| `ai-engineering`<br>`engineering-productivity` | IA e produtividade | 4, 7; exceções: `engineering-productivity`: 4, 8 | `ai-engineering`: Só para recurso de IA explicitamente aprovado<br>`engineering-productivity`: Avaliação de fluxo humano com baseline; não performance de jobs |
| `technical-documentation`<br>`readme-lifecycle-engineering` | Documentação | 7 | `technical-documentation`: Documentação afetada além do registro<br>`readme-lifecycle-engineering`: README de entrada |
| `commit-governance` | Commits e tags | fora do fluxo | `commit-governance`: Pedido explícito de commit ou tag; método Git com convenção local em [commits](procedures/commits.md) |

Casos de seleção (a pergunta especializada decide, não a palavra encontrada):

- Corrigir rótulo de senha ou mapear campo já validado: Sem `application-security` por isso só; regras seguras continuam aplicáveis.
- Verificar bypass de autorização entre projetos: `application-security`: fronteira e negação efetiva.
- Corrigir texto de log local ou defeito com causa direta conhecida: Sem `observability-and-diagnostics`/`cicd-logs-and-test-results` por isso só.
- Investigar tentativas sumidas com sinais divergentes: `observability-and-diagnostics`: correlação e observação discriminante.
- Definir duplicatas/gaps e redação entre chunks CI/CD: `cicd-logs-and-test-results`: contrato do fluxo de log.
- Corrigir mínimo intrínseco de uma Grid local: `css-layout-engineering`; compartilhar método não exige carregar `design-system` inteiro.
- Alterar altura por token consumido em telas distintas: `design-system`: contrato compartilhado e impacto visual.

Fora do perfil: `agent-usage-accounting`, `code-context-engineering`,
`code-knowledge-graph-engineering` e `iced-engineering` não são instaladas.

## Agentes

Perfis em `.codex/config.toml` (raiz) e `.codex/agents/ec_*.toml`, separados do Ec Agent do produto
e carregados por sessão nova `codex --strict-config`. Modelo e esforço vivem só nos TOML;
cada perfil aponta para o seu papel abaixo.

| Papel | Perfil | Alternativa e quando |
|---|---|---|
| Raiz (controlador) | sessão raiz | — |
| Orquestrador | `ec_orquestrador_normal` | `ec_orquestrador_alta` ([Triagem](#triagem)) |
| Planejador | `ec_planejador` | — |
| Implementador | `ec_implementador` | `ec_implementador_extra_alto` ([Papel implementador](#papel-implementador)) |
| Verificador | `ec_verificador` | — |
| Revisor visual | Subagente em ambiente restrito ([papel](#papel-revisor-visual)) | Selecionar o mecanismo que comprove a restrição de acesso antes da delegação |

### Triagem

Feita pela raiz antes da etapa 1, em três eixos que não se compensam: complexidade não rebaixa
a rota nem o perfil que o risco escolheu, e falta de capacidade não muda a rota; só bloqueia o
trabalho que depende dela.

| Eixo | Pergunta | Decide |
|---|---|---|
| Risco da mudança | Ambiguidade, alcance, reversibilidade, dependências, verificabilidade; há risco material ([Rotas](#rotas))? | Rota; na Completa, o perfil do orquestrador |
| Complexidade da execução | O item exige comparar alternativas, sustentar invariante difícil ou depurar falha intermitente? | Perfil do implementador, item a item |
| Capacidade disponível | Há contexto independente, vaga, perfil carregável, ferramenta, skill e mecanismo visual qualificado? | Bloqueio do trabalho dependente e condição de retomada |

| Situação | Quem executa |
|---|---|
| Rota Consulta | A raiz, diretamente, com fontes e limites |
| Rota Local | A raiz analisa, planeja e executa no escopo autorizado e `ec_verificador` faz o aceite independente |
| Rota Completa sem risco material | `ec_orquestrador_normal` |
| Risco material | `ec_orquestrador_alta` |
| Item com dificuldade registrada | `ec_implementador_extra_alto` só nesse item; os demais com `ec_implementador` ([papel](#papel-implementador)) |
| Contexto independente indisponível | Concluir análise e plano; bloquear a execução dependente e registrar a condição de retomada |

Em qualquer rota com criação ou alteração de layout, a raiz ou o orquestrador também delega
a revisão ao [revisor visual](#papel-revisor-visual). A rota Local mantém essa exigência.
Antes da etapa 1, com declaração “sim”, conferir a qualificação vigente do mecanismo.
Sem qualificação, anotar no início do registro “aceite visual bloqueado” e avisar o usuário
na mesma resposta, antes da etapa 1, nomeando o pré-requisito ausente (autoridade protegida,
adaptador de sessão real ou ensaios reais) e a retomada
([procedimento](../tools/governance/visual-review/README.md#autoridade-e-retomada-real)).
O trabalho independente continua: etapas 1–7, verificação técnica e ACs não visuais. O
diagnóstico shell isolado não substitui a fase da sessão real.

Exemplos de Consulta, Local, elevação, layout e indisponibilidade estão no
[ciclo da task](procedures/task-lifecycle.md#exemplos-de-triagem).

### Delegação

- Vagas: a raiz mais `max_concurrent_threads_per_session` de `.codex/config.toml`, contando o
  orquestrador; limite menor do host prevalece. Com 1 vaga, implementar e verificar em sequência,
  cada um em contexto novo.
- Toda delegação recebe por escrito: ID da task, pedido e permissões, itens `T-n` com a skill,
  arquivos de que é dono, critérios, fatos e hipóteses, resultado esperado. Não depender de
  histórico implícito. O verificador é a exceção ao repasse de itens e fatos da execução:
  recebe somente o pacote neutro definido em seu [papel](#papel-verificador). O revisor visual
  recebe os insumos permitidos pelo seu
  [papel](#papel-revisor-visual), em contexto novo sem histórico da implementação.
- Paralelizar só itens com escrita disjunta. O orquestrador (ou a raiz, na rota Local) é o único
  escritor de `sdd/tasks/<ID>.md`.
- Especialistas não subdelegam. O mesmo perfil não torna independente um contexto que implementou.
  Não finalizar com trabalho delegado ativo.

### Papel orquestrador

Recebe a triagem, exerce a análise da etapa 2 e coordena as etapas 3–9 até aceite ou bloqueio:
atribui itens e arquivos, integra os retornos (etapa 8, passo 2), reavalia a rota e escolhe o
perfil do implementador. Não
cria outro orquestrador nem simula troca de modelo; para trocar de perfil (ex.: risco material
novo no perfil normal), devolve à raiz um resumo de continuidade.

### Papel planejador

Etapas 3–6: lê autoridades, contratos, consumidores e as skills do assunto; devolve REQ, decisões
com alternativas, itens com donos, dependências, testes e skill, e a saída da etapa 6. Não edita
código nem decide política nova.

### Papel implementador

Etapa 7: edita só os arquivos atribuídos (POL-05) e devolve arquivos, comandos, exits e
pendências. Não altera critérios nem evidência. Item que exige esforço extra alto volta com a
evidência da dificuldade e um resumo de continuidade; o orquestrador usa o perfil extra alto só no
item cuja dificuldade registrou.

### Papel verificador

O perfil Codex `ec_verificador` faz a etapa 8 (passo 1) nas rotas Local e Completa. Cada
rodada abre outro subagente com `fork_turns="none"`, sem reutilizar sessão nem herdar históricos.
Conhecimento genérico do projeto e dos papéis é permitido. As identidades, interações e relatos
dos participantes da entrega não integram o contexto. Se o ambiente os injeta, é necessário
outro contexto adequado antes do aceite, com bloqueio e retomada quando indisponível.

A coordenação fornece um pacote neutro: pedido literal, permissões e restrições, ACs e REQs
aplicáveis, autoridades, base identificada e materiais/oráculos necessários para inspeção e
testes. Não inclui registro integral, nomes ou identidades dos agentes da entrega, conversas,
históricos de sessões, planos, decisões de implementação, relatos de testes ou pareceres de
rodadas anteriores. A preparação operacional está no [ciclo da task](procedures/task-lifecycle.md#pacote-e-sessão-de-validação).

O verificador examina a entrega real (consumidores, invariantes, segurança e falhas) com
`software-testing` e as skills pertinentes. Confronta o pedido inteiro e a cobertura dos ACs:
ACs satisfeitos não compensam requisito omitido. Executa testes próprios ou repete os
aplicáveis, escolhendo oráculos pelo pedido e contratos, sem tomar relato de execução como
prova. Devolve cobertura, observações por critério, comandos, exits, lacunas e limites somente
ao chamador, que encaminha pendências à análise na [etapa 8](#8-validar). Não conversa com
outros agentes, não consulta suas sessões/históricos nem edita implementação, critérios,
entradas do gate ou registro. A coordenação é a escritora do registro.

Essa independência é operacional e de contexto: checkout compartilhado e ferramentas
disponíveis não são sandbox nem comprovam isolamento de acesso. O relato registra o contexto
e os limites observados e não alega a restrição técnica exigida do revisor visual. Os gates de
layout permanecem no papel próprio abaixo.

### Papel revisor visual

Subagente em contexto independente na etapa 8 de toda criação ou alteração de layout,
inclusive Local, com `design-review`. Antes da delegação, a coordenação comprova restrição de
checkout, código, diffs, decisões e históricos de implementação/sessões, por arquivos,
ferramentas, rede e pontes. Instrução textual, contexto vazio e checkout somente leitura não
comprovam isolamento. Sem mecanismo qualificado, aceite visual bloqueado e trabalho independente
continua. Autoridade protegida é provisionada pelo mantenedor, fora do controle do executor.

A qualificação exige positivos e negativos nas fases shell e sessão real, com mesmo cliente,
ferramentas e configuração; qualquer alteração invalida a qualificação. Parecer e recibo da
sessão real vinculam os mesmos ACs e inputs. Hash coincidente ou chave escolhida pelo executor
não prova procedência. O revisor só recebe o pacote permitido e emite parecer; não edita código,
critérios nem registro. O pacote inclui dependências de método compartilhadas com origem e versão,
resolvidas antes da sessão, sem acesso a fontes vedadas.

Média/Alta/Crítica ou violação obrigatória rejeita o AC; ausência de evidência é UNVERIFIED,
conflito/insuficiência é INCONCLUSIVE. APPROVED exige observação atual suficiente sem bloqueante;
NOT APPLICABLE tem motivo e não dispensa layout aplicável. Corrigir e reobservar até aceite ou
bloqueio; mudança de input invalida parecer dependente. Todos os ACs visuais obrigatórios exigem
APPROVED ou NOT APPLICABLE justificado antes de fechar.

Ensaios exigidos, allowlist do pacote, referências compartilhadas, materiais, qualificação,
assinatura, recibo e encaminhamento: [procedimento visual](procedures/visual-review.md).
A instalação e a sessão protegida seguem o [guia do mecanismo](../tools/governance/visual-review/README.md).
