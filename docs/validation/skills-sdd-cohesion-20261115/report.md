# Coesão de skills e SDD — 15/11/2026

## Escopo e método

Pedido: analisar completamente skills e SDD, identificar duplicação e contradição
e refatorar para coesão. O inventário inicial contém 785 arquivos: 600 de skills
(67 entradas, 67 metadados e 466 referências), 68 pontes/índice, 9 templates,
38 arquivos de features, 64 de tarefas, 1 validador e 5 entradas SDD.
A nova tarefa desta revisão não pertence à contagem inicial.

Leitura semântica por responsabilidades e busca estrutural são evidências distintas.
A [matriz de cobertura](coverage.json) identifica cada caminho e hash inicial.
Dois leitores cobriram semanticamente as 67 entradas, 67 metadados e 466
referências: união de 600 arquivos sem lacunas, com oito referências lidas por
ambos. O SDD foi percorrido por autoridades, contratos, seções, estados e
substituições; JSON recebeu inspeção estrutural. Não se afirma revalidação de
cada evento de runtime narrado em registros históricos. Fontes
externas citadas foram tratadas como proveniência preservada; esta revisão não
revalida integralmente todos os livros, artigos, URLs ou versões de APIs.

## Mapa de manutenção

| Responsabilidade | Fonte responsável | Consumidores |
| --- | --- | --- |
| Autoridades de produto e precedência | docs/constitution.md e normas vinculadas | SDD, skills e guias |
| Estado implementado e pendências | sdd/project.md e registros vinculados | índices e planejamento |
| Rotas, artefatos e retomada | sdd/workflow.md | templates e tarefas |
| Seleção e contribuição de métodos | sdd/chain/README.md; cada SKILL.md | pontes e planos |
| Perfis, delegação e independência | docs/development/codex-agents.md | coordenadores e especialistas |
| Execução, estabilização e aceite | docs/development/task-verification.md | workflow, evidence, templates e agentes |
| Formatos, estados e vínculos de evidência | sdd/evidence.md | validadores e registros |
| Retenção e recuperação | docs/development/local-state.md | runner e métodos de integridade |
| Precedência e composição visual | design-system/references/layout-core.md | quatro skills visuais via guia |
| Identidade, conteúdo e proveniência | config/governance/profile.json | instalador e auditor |

## Achados e refatoração

| ID | Achado | Decisão e resultado esperado |
| --- | --- | --- |
| F-01 | Sequência de encerramento repetida em workflow, evidence, templates e codex-agents | Uma sequência operacional em task-verification; consumidores apontam para ela. Papéis e independência continuam em codex-agents. |
| F-02 | design-system anuncia composição no frontmatter, mas corpo e workflow só tratam componentes | Explicitar duas rotas: núcleo de composição e evolução de componentes; ponte acompanha sem copiar o núcleo. |
| F-03 | workspace-integrity condiciona backups em alguns passos, mas exige retenção/journal incondicional em outros | Harmonizar entrada e referência: identidade de inputs, preservação no lugar e retenção permitida pelo consumidor. |
| F-04 | Ordem de métodos visuais repetida em quatro pontes | Pontes encaminham ao guia; núcleo mantém decisão metodológica e guia permite descoberta. |
| F-05 | Tarefas históricas ainda dizem para aguardar pedido de commit/pergunta como próxima execução | Avisos de retomada apontam à política vigente; relatos e resultados antigos permanecem intactos. |
| F-06 | Índice SDD só apresenta uma tarefa; project combina data global antiga com incremento recente | Índice cobre tarefas existentes sem reproduzir aprovação; estado usa datas dos registros vinculados. |
| F-07 | Guias repetem retenção, contagens envelhecidas ou afirmações de ausência de testes/produto sem recorte próximo | Encaminhar retenção/inventário e marcar observações históricas explicitamente. |
| F-08 | Referências e duas entradas encaminham a postgresql/http-api-contract-engineering, identidades ausentes | Encaminhar a database-engineering/http-api-contracts; preservar separação de scheduler e persistência. |
| F-09 | Referências descrevem scripts/fixtures como incluídos ou comandos executáveis, mas instalação só contém Markdown/YAML | Identificar relatos de origem e exigir descoberta de comandos reais; preservar cenários e limites sem prometer executáveis. |
| F-10 | Exemplo de redirect contém literal de barra invertida inválido; nomes de script/ponte e palavras foram corrompidos em adaptação anterior | Corrigir exemplo e encaminhamentos; remover nomes de executáveis inexistentes e manter intenção dos métodos. |
| F-11 | Fonte única do oráculo frontend é ambígua diante das autoridades; perda de último administrador aparece sem condição clara | Explicitar contratos e precedência; condicionar invariantes administrativas à política real. |
| F-12 | Harness exige zero efeitos após negação, mas outra referência permite auditoria; repete estados do workflow | Proibir efeitos protegidos e permitir eventos previstos; vocabulário/vínculos seguem contrato do consumidor. |
| F-13 | Oráculo negativo plugin envia implementação de regra de lint a api-testing sem pergunta de fronteira | Encaminhar à competência de linguagem/design e SDK existente. |
| F-14 | Referência README mantém cópia de normas e classifica PostgreSQL como planejado | Consultar constituição/estado vigente; não manter outra autoridade de produto nem números de capacidade. |

## Localizadores e consumidores dos achados

Caminhos abaixo partem da raiz; os hashes anteriores estão no inventário.
Nos pacotes, o prefixo é `.codex/skills/`. As descrições registram a observação
original; números de linha podem mudar com a refatoração.

| Achado | Arquivos/seções observados | Consumidor afetado |
| --- | --- | --- |
| F-01 | `sdd/workflow.md` encerramento; `sdd/evidence.md` catálogo; `sdd/templates/README.md` passos; `sdd/templates/plan.md` estabilização; `docs/development/codex-agents.md` responsabilidades | coordenador, validador e novos planos |
| F-02 | `design-system/SKILL.md` Scope/Workflow; `sdd/chain/design-system.md` contribuição | composição de tela e evolução de componentes |
| F-03 | `workspace-integrity-engineering/SKILL.md` passo 2; `references/file-operations.md` recuperação | operações de escrita/mesclagem e política de retenção |
| F-04 | `sdd/chain/{design-system,design-review,css-layout-engineering,frontend-testing}.md` parágrafo de núcleo | descoberta e manutenção da precedência |
| F-05 | `sdd/features/local-state/tasks.md` T005; `sdd/features/scripts-verification/{spec,plan,tasks}.md` seções datadas | retomada de execução, sem renovar critérios antigos |
| F-06 | `sdd/tasks/README.md` tabela; `sdd/project.md` data introdutória | navegação e identificação do estado |
| F-07 | `docs/development/{local-state,skill-installation,skills-analysis,frontend-design-skills}.md` estado/retenção/histórico | leitores de guias operacionais |
| F-08 | `ec-agent-control-protocol/references/routing-and-test-oracles.md` S27; `ec-agent-pool-console/references/routing-and-test-oracles.md` S18; `ec-project-hierarchy-management/references/routing-and-test-oracles.md` SEL-10; `frontend-state-and-cache/references/routing-and-selection-oracles.md` Negative; `typescript-engineering/references/routing-and-selection-oracles.md` S13; `performance-engineering/SKILL.md` e `software-testing/SKILL.md` Adjacent | seleção de HTTP/persistência sem nomes inexistentes |
| F-09 | `cli-engineering/references/integration-and-evidence.md`; `css-layout-engineering/references/browser-verification-and-oracles.md`; `ec-effective-permissions/references/routing-and-test-oracles.md`; `ec-product-contract-test-harness/references/{execution-evidence-and-fault-injection,harness-architecture-and-adapters}.md`; `frontend-form-engineering/references/tests-and-evidence-oracles.md` | disponibilidade de fixtures e distinção de origem/execução |
| F-09 (continuação) | `frontend-state-and-cache/references/testing-and-evidence-oracles.md`; `frontend-routing/references/route-testing-and-evidence.md`; `identity-federation/references/id-token-validation-and-jose.md`; `http-api-contracts/references/{openapi-and-schema-evolution,testing-and-evidence-matrix}.md`; `internationalization/references/testing-matrix-and-oracles.md`; `typescript-engineering/references/verification-and-diagnostic-oracles.md`; `web-accessibility/references/testing-oracles-and-assistive-technology.md`; `web-realtime-streaming/references/testing-transport-and-browser-matrix.md` | autores de testes e planejadores de ferramentas |
| F-10 | `frontend-routing/references/safe-redirects-and-url-security.md` raw.includes; `frontend-form-engineering/references/implementation-details.md` passo 12; nomes run_project workflow nas quatro refs CLI/harness/form/TS; resíduos specificationifications em integrações/plugins e project contract contract em schemas/canvas/pessoas/manifests | exemplos, navegação e precisão editorial |
| F-11 | `frontend-testing/references/acceptance-oracles-and-traceability.md` Procedure; `ec-effective-permissions/references/implementation-details.md` passo 6 | fonte do oráculo e política last-admin; esta última era ambiguidade, não contradição comprovada |
| F-12 | `ec-product-contract-test-harness/references/implementation-details.md` passos 5/8; `execution-evidence-and-fault-injection.md` reporting; `harness-architecture-and-adapters.md` record | integração de autorização e registros de evidência |
| F-13 | `plugin-protocol-engineering/references/evaluation-cases.md` negative/review oracle | seleção de competência para regra de lint |
| F-14 | `readme-lifecycle-engineering/references/ec-consumer-boundaries.md` Authority | onboarding/README sobre estado vigente do produto |

## Alcance da alteração

A correção aplicada alcança 38 arquivos em 29 skills; mantém as 67 identidades
e o núcleo de precedência visual. As demais skills foram analisadas e conservadas
quando seus métodos, fronteiras e repetições tinham finalidade legítima.
Metadados de descoberta não mudam nesta refatoração; o perfil recebe somente
hashes atuais dos pacotes alterados e a referência desta manutenção.

## Repetições preservadas e limites

Os nomes/path/bridge_version nas pontes e identidade/descrição em metadados são
contratos dos consumidores. Encaminhamentos locais em cada skill mantêm sua
utilidade isolada; semelhança de texto não justifica criar dependência global
obrigatória. Métodos adjacentes conservam donos distintos: scheduler, protocolo,
runtime, processo; schema, projeção e publicação; autenticação e autorização;
CSS, composição, acessibilidade e teste.

Não foram consolidados critérios de features nem eliminadas evidências antigas.
Avisos de retomada não tornam observações antigas atuais; hashes anteriores não
serão renovados. A precedência de layout solicitada é preservada.

## Verificação

Análise e cenários independentes concluídos nos arquivos aplicados. Quick-validate
passou nas 67 skills. O teste focado conferiu 41 JSON históricos intactos,
cobertura dos 785 caminhos e índice com dez tarefas. O exemplo de redirect passou
na verificação sintática e em casos de permissão/recusa após remover somente as
duas anotações TypeScript para execução JS; isso não é typecheck TS nem certificação
da allowlist. Tentativas de node --check diretamente no .ts rejeitaram as anotações,
limitação registrada no log de diagnóstico.

Auditor instalado: PASS, 67 skills e 600 arquivos íntegros, sem erros. Perfil e
38 arquivos alterados em 29 skills foram reconciliados com as fontes originais
preservadas. A revisão independente examina os bytes finais e mantém seus limites.
O aceite final é condicionado ao runner docs completo e à entrada canônica
accept-task; o recibo e a decisão são externos aos inputs para evitar ciclo de hashes.
Não se infere aceite agregado das features relacionadas.
