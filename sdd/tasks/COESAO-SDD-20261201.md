# COESAO-SDD-20261201 — Coesão do fluxo AGENTS, SDD e skills

- Data de abertura: 2026-12-01
- Rota: Completa — altera autoridades, seleção e interface de retomada
- Revisão atual: r1
- Impacto de layout: não — governança e CLI, sem layout de produto
- ACs visuais: nenhum
- Spec(s): `sdd/specs/visao-de-retomada.md`, a criar na execução
- Estado: concluída
- Base de governança: `sdd/tasks/COESAO-SDD-20261201/base-r1.json` | SHA-256: `fe138d0632dfa072384dc098aad4e0ef7cee81a7059f3a1f0493ca9429e6d36e`

## 1. Prompt

Pedido original (literal): "Crie o planejamento e implementação das correções"

### 1 - Objetivos

Aplicar as correções propostas para a cadeia AGENTS, SDD e skills e registrar a execução para o mantenedor.

### 2 - Requisitos

- Resolver divergências de precedência, Consulta, spec e convenções do Ec em skills.
- Encurtar a leitura do workflow e alinhar seleção e referências compartilhadas.
- Expor a revisão e os vereditos atuais para retomada.
- Medir o que os registros da rota Local sustentam e preparar a retomada operacional visual.

### 3 - Restrições

- NÃO enfraquecer os gates, a auditoria, o isolamento visual ou a política de autorização.
- Permissões: trabalho local e verificações focadas de governança. Commit, publicação, downloads, chave/API e instalação externa dependem de autorização específica e pré-requisitos.

### 4 - Critérios de Aceitação

- AC-01: autoridades declaram precedência, Consulta, condição de spec e fonte da convenção de commits | método: inspeção comparada e checks | esperado: uma fonte por regra e exceções explícitas
- AC-02: workflow tem menos bytes com gates preservados | método: comparação com a base e testes | esperado: fechamento, reobservação e qualificação continuam exigidos
- AC-03: seleção e referências têm fronteiras explícitas | método: inspeção e casos de logs, segurança e design | esperado: alterações rotineiras não ativam especialidade e pacote visual identifica dependências
- AC-04: visão de retomada lê revisão e vereditos sem escrever | método: testes focados e uso sobre registro real | esperado: revisão, ACs, frescor e pendências da camada ativa são exibidos
- AC-05: diagnóstico e plano operacional visual e da rota Local têm evidência e limites | método: conferência de fontes e host | esperado: resultados medidos, lacunas, responsáveis e condições de retomada registrados

### 5 - Entrega

- Arquivos/saídas: autoridades, guias, skills, visão de retomada, medição e registro da task.
- Regra de conclusão: ACs locais aceitos com evidência atual e fechamento do SDD. Sessão visual real e nova observação de auditoria ficam registradas como pendências operacionais quando faltarem capacidades externas.

## 2. Esclarecimentos

SUPOSIÇÃO: as correções são as oito propostas na conversa, com diagnóstico e avanço autorizado das duas frentes operacionais.

## 3. Especificação

Motivação: a precedência aparente da entrada, a aplicação indiscriminada de prompt/spec, política Ec embutida em método técnico e gatilhos amplos aumentam leitura e produzem decisões divergentes. A retomada exige reunir manualmente revisões, observações vigentes e frescor. As duas frentes operacionais precisam de diagnóstico delimitado pelos registros e capacidades efetivamente observados.

Atores: mantenedor autoriza e provisiona capacidades externas; raiz classifica a rota; planejador/implementador/verificador aplicam o contrato; consumidor humano consulta a visão da task; auditor independente continua externo.

- REQ-01: Declarar a constituição como autoridade normativa local, AGENTS como entrada e fonte de permissões delegadas, demais autoridades por função; explicitar Consulta fora da conversão/registro obrigatório; exigir spec somente para capacidade duradoura de produto ou governança; retirar da skill convenções/políticas Ec, preservando seu conteúdo numa autoridade local identificada.
- REQ-02: Reduzir os bytes de sdd/workflow.md contra a base observada, deslocando detalhes operacionais para procedimentos sob demanda, preservando rotas, etapas, mapa, papéis/âncoras, gates, comandos exigidos, cinco estados, reobservação, isolamento e qualificação visual, inventários, auditoria e autorização.
- REQ-03: Alinhar mapa e descriptions para questões especializadas efetivas, especialmente segurança e diagnóstico/logs; explicar referências internas, compartilhadas e auxiliares sem recursão; declarar dependências do pacote permitido ao revisor visual, com origem/versão e sem acesso às fontes vedadas.
- REQ-04: Expor comando de visão de task somente leitura que use o parser vigente, informe revisão/camada ativa, estado, critérios e observações efetivas com origem, frescor e pendências, sem reescrever registro, executar comandos citados ou conceder aceite.
- REQ-05: Registrar evidências e limites do histórico da rota Local e do estado operacional visual, com responsáveis, pré-requisitos e sequência de retomada; distinguir diagnóstico local de sessão real, registro histórico de ensaio novo e ausência de duração de estimativa de tempo.

- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários normais: Consulta respondida com fontes sem task; mudança transitória com task e sem nova spec justificada; capacidade estável de governança com spec; log local rotineiro sem especialidade; decisão de chunks/replay com cicd-logs; visão rN herda observação não substituída e aponta origem; input alterado aponta AC dependente e retomada.

Cenários rejeitados: AGENTS ou skill contrariar constituição; Consulta usada para editar arquivos; mover texto apagando gate; declarar aprovação só pela visão; visão usar regex independente ou executar comando de input; observação antiga prevalecer sobre nova; ausência de dados gerar duração, ganho, qualificação ou auditoria inventados; indisponibilidade externa reduzir exigência visual.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | ADR-007 registra a correção autorizada de autoridade/Consulta/spec e a extração de política; constituição define precedência e exceções; procedimento de commits é fonte da convenção Ec | Repetir regra em skill/AGENTS/workflow mantém divergência; transformar toda task em spec cria artefato sem capacidade duradoura |
| D-02 | REQ-02 | Workflow mantém contrato resumido, mapa e âncoras; detalhes de abertura/revisão, evidência/fechamento e visual vão a procedimentos vinculados | Mover mapa ou comandos obrigatórios quebra consumidores; cortar garantias reduz gates; duplicar o texto não reduz manutenção |
| D-03 | REQ-03 | Ajustar gatilhos por pergunta técnica e explicitar referências compartilhadas/pacote visual no contrato; método reutilizável fica nas skills | Carregar especialidades por palavra-chave e referências recursivas aumenta contexto sem questão distinta |
| D-04 | REQ-04 | Acrescentar subcomando `view --task <ID> [--root <raiz>] [--json]` em sddtask, usando parse/effective_observations/freshness/evidence_problems/dependents e camadas existentes | Segundo parser cria semântica divergente; `close` como visão confunde integridade/aceite com leitura; UI ou banco são desproporcionais |
| D-05 | REQ-05 | Relatório operacional local com população/fontes/dados ausentes e plano visual por pré-requisito/responsável; atualizar project com estado observado | Prometer ganho de tempo sem medição ou encerrar revisão visual com diagnóstico shell ultrapassa evidência |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | entrada | critérios e escopo |
| `.codex/skills/technical-documentation/SKILL.md` | normas e guias | fontes canônicas |
| `.codex/skills/cli-engineering/SKILL.md` | visão | contrato de saída e efeitos |
| `.codex/skills/software-design/SKILL.md` | apresentação | reutilização do parser |
| `.codex/skills/software-testing/SKILL.md` | verificação | oráculos por risco |
| `.codex/skills/engineering-productivity/SKILL.md` | avaliação | medir sem inferir causalidade |
| `.codex/skills/commit-governance/SKILL.md` | objeto da extração | identificar convenção e método |
| `.codex/skills/application-security/SKILL.md` | gatilho | fronteira especializada |
| `.codex/skills/observability-and-diagnostics/SKILL.md` | gatilho | diagnóstico e log rotineiro |
| `.codex/skills/design-review/SKILL.md` | pacote visual | referências necessárias |
| `.codex/skills/css-layout-engineering/SKILL.md` | seleção | regra local e token compartilhado |
| `.codex/skills/cicd-logs-and-test-results/SKILL.md` | seleção | chunks e retenção |
| `.codex/skills/frontend-testing/SKILL.md` | pacote | captura e evidência |

Skill externa lida pela raiz e implementador documental: `/home/rodrigo/.codex/skills/.system/skill-creator/SKILL.md`, para descrição discriminante e validação de scaffold das skills.

ADR: `docs/decisions/ADR-007-coesao-fluxo-sdd.md`, a criar na execução.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | AGENTS.md, sdd/constitution.md, sdd/procedures/commits.md, .codex/skills/commit-governance/SKILL.md, docs/decisions/ADR-007-coesao-fluxo-sdd.md, sdd/specs/README.md, tools/governance/tests/test_instruction_contracts.py e contrato focado de coesão (DOC) | — | AC-01: inspeção cruzada Consulta/precedência/spec, convenção única e casos de tarefa transitória vs capacidade; unittest focado de contratos | Política Ec extraída sem perda; limites da Consulta e spec consistentes; nenhum stage/commit executado | `technical-documentation` |
| T-02 | D-02 | sdd/workflow.md, sdd/procedures/task-lifecycle.md, sdd/procedures/evidence-and-closure.md, sdd/procedures/visual-review.md; ajustes de links em sdd/specs/fechamento-por-inventario.md e tools/governance/visual-review/README.md (DOC) | T-01 | AC-02: bytes contra base; test_instruction_contracts, test_rule_text_repetition, test_contract_mutations, links/check-ox; fechamento/reobservação/qualificação continuam requeridos | Workflow menor; âncoras e mapa permanecem; detalhes só nos procedimentos; consumidores sem redução de garantias | `technical-documentation` |
| T-03 | D-03 | sdd/workflow.md (mesmo DOC), skills com prescrição local identificada no inventário, especialmente application-security/observability-and-diagnostics/cicd-logs-and-test-results/design-review/design-system/css-layout-engineering; tools/governance/tests/test_skill_map_contract.py e casos de seleção (DOC) | T-02 | AC-03: casos positivo/negativo segurança; log local vs instrumentação diagnóstica vs chunks CI/CD; CSS local vs token compartilhado; referências/pacote visual e links | Catálogo e description concordam; regra de referência explica dependência sem carregar vizinhas automaticamente; pacote visual é fechado e identificável | `technical-documentation` |
| T-04 | D-04 | sdd/tools/sddtask.py, eventual sdd/tools/task_view.py, sdd/tools/tests/test_task_view.py (CLI); sdd/specs/visao-de-retomada.md e documentação do comando no procedimento (DOC) | Contrato D-04 acordado; implementação CLI pode ocorrer em paralelo a T-01–03 | AC-04: CLI real em fixtures r1/r2, herança/substituição/obsoletas/cercas, input atual/alterado/ausente/derivado, AC sem observação, pergunta pendente, JSON/texto, erro; prova de bytes idênticos e nenhuma escrita/check; uso sobre task real | Revisão e origem visíveis, frescor não altera estado registrado, pendências acionáveis, saídas/exit documentados e sem mutação | `cli-engineering` |
| T-05 | D-05 | docs/development/coesao-sdd-operacao.md, sdd/project.md (DOC); insumos e logs sdd/tasks/COESAO-SDD-20261201/ e registro (ORQ) | Fontes da raiz; T-01–04 para referências finais | AC-05: conferir 5 Locais com base populacional e ausências; evidência host visual; fontes e sequência E0–E8/condições; revisão factual independente | Resultado e limites explícitos; responsáveis e pré-requisitos listados; tempos ativos/espera constam ausentes se não registrados; nenhuma qualificação simulada como real | `technical-documentation` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task COESAO-SDD-20261201 --matrix`): exit 0, cinco cadeias REQ → D → T → AC.

Conflitos com POL/GOV/RQ: ambiguidades GOV-02, GOV-04, GOV-09 e GOV-10 resolvidas pelo ADR-007 na execução. Gates e permissões preservados.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-04 | `sdd/tools/sddtask.py`, `sdd/tools/task_view.py`, `sdd/tools/tests/test_task_view.py` | unittest test_task_view.py e test_sddtask.py, CLI view real | 0 | 19 testes da visão e 47 do parser, evidência independente em `verificacao/` |
| T-01 | `AGENTS.md`, `sdd/constitution.md`, `sdd/procedures/commits.md`, `.codex/skills/`, `docs/decisions/ADR-007-coesao-fluxo-sdd.md`, `sdd/specs/README.md` | inspeção independente e contratos de instrução | 0 | convenção extraída e fronteiras explícitas |
| T-02 | `sdd/workflow.md`, `sdd/procedures/`, `sdd/specs/fechamento-por-inventario.md`, `tools/governance/visual-review/README.md`, `tools/governance/tests/test_contract_mutations.py`, `tools/governance/tests/test_rule_text_repetition.py`, `tools/governance/tests/test_complete_recipe.py` | contratos, repetição, mutações, closure, evidence e visual_gate | 0 | workflow 41.186 → 30.609 bytes; detalhes transferidos com gates preservados |
| T-03 | `.codex/skills/`, `sdd/workflow.md`, `sdd/procedures/visual-review.md` | mapa, seleção por casos e validação de skills | 0 | 67 skills; referências compartilhadas identificadas no pacote |
| T-04 documentação | `sdd/specs/visao-de-retomada.md`, `sdd/procedures/task-lifecycle.md` | seis ACs da spec confrontados pelo verificador | 0 | estados APPROVED após observação independente |
| T-05 | `docs/development/coesao-sdd-operacao.md`, `sdd/project.md`, `sdd/tasks/COESAO-SDD-20261201/` | coleta Local, diagnóstico host e sonda independente | 0 | cinco Locais e limites operacionais registrados |

Falhas e tentativas abandonadas: declaração inicial recusada por cinco testes do consumidor da receita e por linhas da seção 7 separadas do cabeçalho por linha vazia; tabela reconciliada antes de repetir. Primeira execução de mutações encontrou dois alvos textuais deslocados pela extração; casos m12/m16 corrigidos e 16 contraprovas passaram. Teste de repetição dependia de coincidência editorial e foi substituído por fixture explícita com sensibilidade conferida. Ajustes do harness CLI e observações preservados no parecer independente.


## 8. Validação

Conferência de impacto de layout: governança Markdown e CLI Python, sem alteração de componente, estilo ou token de produto. Verificador independente confirmou a declaração.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `AGENTS.md` | material | `0ac9b3ad7bc2fd09ee3dab2e231c2f4840668429e0eb4dfd137d75f43f1107b9` |
| I-02 | `sdd/constitution.md` | material | `c8fbc3a50071e0fb8e2fe49493427902a8287bb128b4651a51b09b335e1bf67b` |
| I-03 | `sdd/specs/README.md` | material | `39fa27f830ec90b7893b5387749666c556f66514f0d2c924b1f6cd965a00fe87` |
| I-04 | `sdd/procedures/commits.md` | material | `6ae69a05b352a36269924bf00199217355a813bae7dd07aa62c95f4b7b89eba6` |
| I-05 | `.codex/skills/commit-governance/SKILL.md` | material | `387c0e353726b79addb5a224b40cd665bcdeb0de8c3f2b59c4e1ec7b728026c2` |
| I-06 | `docs/decisions/ADR-007-coesao-fluxo-sdd.md` | material | `a5c55bc05f832e8bf55ab38260b41d722a01cc293222eaf88667366078c82ece` |
| I-07 | `tools/governance/tests/test_instruction_contracts.py` | oráculo | `8d41a4278cecb5ab2b20b4c695343ae971394db451ab6213f0310f9bb9b791a8` |
| I-08 | `sdd/tasks/COESAO-SDD-20261201/verificacao/parecer-final.md` | oráculo | `14eb6695b8598fbc551db54f5ae9f7b080c69ad6089900dfe88cece4f21fbfb4` |
| I-09 | `sdd/workflow.md` | material | `599ec230425998b1fb7c4e47b4a469cf00638c1ecc3e75bab9eaae332867566d` |
| I-10 | `sdd/procedures/task-lifecycle.md` | material | `0f1cc4d4403eda7c3b3e9694e5e2188de97be31f8760674f026d5b411c1e342b` |
| I-11 | `sdd/procedures/evidence-and-closure.md` | material | `cc80466aa23eafabf8a418a4922b853b2fdf606ac7195f15ec1dac8a415c38bb` |
| I-12 | `sdd/procedures/visual-review.md` | material | `4ed15630d829d7127f91e42498c823427f5fd73c4f9483c8dec0d0e6615ab10d` |
| I-13 | `sdd/specs/fechamento-por-inventario.md` | material | `fabe17b30206d16be758da1ebb3bb9cecbf77220d1dca4d14511d02ece82a464` |
| I-14 | `tools/governance/visual-review/README.md` | material | `77f1bfaaf3392e75039bee931504886ba958ed12ec32e32ec0ca57cd0538b37c` |
| I-15 | `tools/governance/tests/test_contract_mutations.py` | oráculo | `dccbf20d53256953c68a41d34b06e6241fd682911cba7bec0aa27c5cc50fc861` |
| I-16 | `tools/governance/tests/test_rule_text_repetition.py` | oráculo | `f949f53d834fc7588ac6fdacce093e02e6097034449931ab7279fb13b0b967ea` |
| I-17 | `sdd/tools/tests/test_closure.py` | oráculo | `9e399f3546e0112f06ebd4e8e2fa5897a033ed67ce279edf85c6ac4aee7cb515` |
| I-18 | `sdd/tools/tests/test_evidence_diagnostics.py` | oráculo | `cc3aa5e90d8f250473f58d077bfb8c7abecae950423732304480402564092a85` |
| I-19 | `sdd/tools/tests/test_visual_gate.py` | oráculo | `5407d60c75000934c434f6ff0cf77ef434a1fe0e24a2257cb8e6a537530b3368` |
| I-20 | `sdd/tasks/COESAO-SDD-20261201/verificacao/documental-probe.py` | oráculo | `76c442a52f43abbf2d9ec16ba5c4b0f1420614ab05c1302d310a48f5eba9217b` |
| I-21 | `.codex/skills/agent-runtime-engineering/SKILL.md` | material | `376e550d1eb85273c40d2d4ce42e0463e39bcbcd4678dabcc2ab96249454f0fa` |
| I-22 | `.codex/skills/ai-engineering/SKILL.md` | material | `9437ecb8926ec7f99533bbf07b8c60fbd00aaa50101069a74cc102687973cd09` |
| I-23 | `.codex/skills/api-testing/SKILL.md` | material | `285b76ca1d258be158804d9a6335258c40fdd46ca76f0b633e0699c47d1dc3ec` |
| I-24 | `.codex/skills/application-security/SKILL.md` | material | `02d993bfd5235d31b2656e59e7803be34eeb74be07ee4bcd95aa71c570f13828` |
| I-25 | `.codex/skills/cicd-agent-runtime/SKILL.md` | material | `f67e9b491e67777514d5d11016db0feed293a6a07f624642d3439c48fff43d18` |
| I-26 | `.codex/skills/cicd-execution-runtime/SKILL.md` | material | `3bfe01eaefdec9170b8352d3c2ff7d1f7fb877646b5d323d932dc9349f79e5b9` |
| I-27 | `.codex/skills/cicd-logs-and-test-results/SKILL.md` | material | `e92518589195dbbda3435968f853f55ca175f7453931020a7753fae341180612` |
| I-28 | `.codex/skills/cicd-scheduler/SKILL.md` | material | `b2e98759f310df2d2c656f83b1200f829b5e264f63bd392dcb32923ad3afaba9` |
| I-29 | `.codex/skills/commit-governance/agents/openai.yaml` | material | `17d58051daf6a6344b8e534a99fe86c812cf7e2464ed92ee8db86dab826a1236` |
| I-30 | `.codex/skills/css-layout-engineering/SKILL.md` | material | `64c3b6426709f402dd65eff6eb2c4dfd8a554853425b9691895950ac2d80a8d6` |
| I-31 | `.codex/skills/database-engineering/SKILL.md` | material | `c918542ced8c8756a05ac1ed38e0b868006a9ae98e382a3835c2faf35e22afa2` |
| I-32 | `.codex/skills/design-review/SKILL.md` | material | `e3227d59c3b9709a5cfafee4cb7f10af2bf3c409719e4ca955b3fa355a5d4954` |
| I-33 | `.codex/skills/design-system/references/layout-core.md` | material | `36567b1474855ca645962cc1efc8d1b55c0efe4b6bd4f024286583987662b268` |
| I-34 | `.codex/skills/distributed-systems/SKILL.md` | material | `8a28417b4002180a7a5e1636b3779fc2fcdd039b638632f7695bb7468de06736` |
| I-35 | `.codex/skills/ec-agent-control-protocol/SKILL.md` | material | `1af9846dc3a19da94141387acab44005bf96d6cc6b3df63eed89c4f423f6998e` |
| I-36 | `.codex/skills/ec-product-contract-test-harness/SKILL.md` | material | `334b44401dfa968faa74f1a97102135bc305217498311d7b2e580b3e805b9138` |
| I-37 | `.codex/skills/engineering-productivity/SKILL.md` | material | `0aea2c001c69c50afcca97cb4d38283c7c65bada3252eaeba9bb6345136d2969` |
| I-38 | `.codex/skills/frontend-testing/SKILL.md` | material | `4a5b68592c13e9d68255f4c07ca432b2e89c9fc7acaba864769cba7d1a5b5d4b` |
| I-39 | `.codex/skills/observability-and-diagnostics/SKILL.md` | material | `e6593a7a38b6a154f03e1a85691de31cb7a2d3e95fdf60fd6c1bd561affae7a1` |
| I-40 | `.codex/skills/performance-engineering/SKILL.md` | material | `377671d212ec2e25757b2ec2dd8dafb95544765d2b69012f06da471811799264` |
| I-41 | `.codex/skills/reliability-engineering/SKILL.md` | material | `fb6c9281000ed891042de1dedb06571b1f10552824df3162c6a8c33adf55488c` |
| I-42 | `.codex/skills/software-evolution/SKILL.md` | material | `543cccbdcdf428c3bb4de5393adab2752137d52e5b211a198fd42962f30b34e3` |
| I-43 | `.codex/skills/workspace-integrity-engineering/SKILL.md` | material | `eabd94de825bb8927216be23a7233350c61b12e83f76b5860e6cb07afd02b422` |
| I-44 | `tools/governance/tests/test_skill_map_contract.py` | oráculo | `e3445ebfd19120006226d20f3a0a4330c2d69910b67bcde429d96c82b453af51` |
| I-45 | `sdd/tools/sddtask.py` | material | `d86742860cdbd9d27c9842eefd8fed02996bac3b1c832ffd528a8e16534b6f2b` |
| I-46 | `sdd/tools/task_view.py` | material | `c20e9ba457d1b7e4712e91912790ce08d16c4419f8b22f22f324f57729fbc5d5` |
| I-47 | `sdd/specs/visao-de-retomada.md` | material | `04ac55dd46ce60199b02124ee8d21065bbf98307a074c68a3f1919c0df51dbf3` |
| I-48 | `sdd/tools/tests/test_task_view.py` | oráculo | `96464aaf4215d7052475ef6fa9778d14108df3450d023827b96d84e5505acc87` |
| I-49 | `sdd/tools/tests/test_sddtask.py` | oráculo | `6da9957bb02955405c23434f749baf8f14d915abe1a1e2aeacb3910b41d0d3fc` |
| I-50 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-probe.py` | oráculo | `e16e32224283a703ea82a15fd4813b815584d7191ff4b50243fd4b9b46341ee6` |
| I-51 | `docs/development/coesao-sdd-operacao.md` | material | `df479a8dd2a620cb51eff0fc5632fda19703f258bc544974920b6290f069a201` |
| I-52 | `sdd/project.md` | material | `0d63045e916ce7e8da29627f406e86642ffd95b1a468d7d67e5d5749acc2a01d` |
| I-53 | `sdd/tasks/COESAO-SDD-20261201/observacao-local.txt` | material | `d8a1aed8fa7a02df833bcce4cd4ed3ddb4fb28dc16d3f0058c42f15f2b09fa7e` |
| I-54 | `sdd/tasks/COESAO-SDD-20261201/observacao-visual.txt` | material | `ce60f43135926c1946b2cc3b98bdf873650143136adb714d9d53aee4c3dd7497` |
| I-55 | `sdd/tasks/COESAO-SDD-20261201/verificacao/kit-readme-status.md.txt` | material | `259525947786c8fc5e39f58b7bc22947fb4d40eac30caadc87914337dd24e9c2` |
| I-56 | `sdd/tasks/COESAO-SDD-20261201/verificacao/kit-plano-etapas.md.txt` | material | `98c4f0ec61d87e7b4fdc75d050f2d5ee73f4f21d726cf5d30817048810d9d8ae` |
| I-57 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac05-probe.py` | oráculo | `2713610a61d65b31fb7967cb84b20bdc254833c47ad155a6a71961eb1a1fc56d` |
| I-58 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/metricas-casos.json` | oráculo | `0df61e157faa432df9315a6c0b895cc5de5031e0a3b1fe744351fc4d3a6235c2` |
| I-59 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac01-contracts.log` | material | `d614e0158cd78c3886497a877b8fc19b1e9a078ddf3311e7d34808545c45b8ad` |
| I-60 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac02-mutations.log` | material | `4298f8a1e27c1a4529327fb66e7697bb957def0b7cb96bdc23d09737d5d1b740` |
| I-61 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac02-repetition.log` | material | `ba32dcfd79043d63f24f94072a1d99345577ae76c3f9dc1058bc7220ca1967ab` |
| I-62 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac02-closure.log` | material | `246a5b6ca2c99df40ef9a4b977776db3e53fe27c1e60cb42091cde5fcc5e5746` |
| I-63 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac02-evidence.log` | material | `3e8d2919d01ea9abd20dd05fd5ca86c575c5c90aeedac8bfaab275a73ff2adfb` |
| I-64 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac02-visual-gate.log` | material | `241900abedeb5f23b048b858ff11e3a0835df68f01606ac061673b0db9c65d44` |
| I-65 | `sdd/tasks/COESAO-SDD-20261201/verificacao/documental-probe.log` | material | `eac92ac6fc4f6a62daab1a9d14a5b66a9d91b9f235e9a6b99924e60c6d5cdc73` |
| I-66 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac03-skill-map.log` | material | `4e55e6eb269280330b3a893c5a22a172b01234d847eebf5d44db4aea374d987c` |
| I-67 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-tests-view.log` | material | `417302628a6f3c49f17dd3e1f3ce2686e32b866bd6364cc1153077b51fbd9a57` |
| I-68 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-tests-parser.log` | material | `bff30b7692078f39875727afcd5f091bbebd82ea1a411bf18c7d71cc3b565529` |
| I-69 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-probe.log` | material | `286b8075e332ee5c9519edfb909dad471c96e08bc19314262fb8db5c7b53b489` |
| I-70 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-strace.log` | material | `63924126bdcabe2449ce1f8ebd1d8b3fe0b790ac9b8e3c465578dbde1ae59982` |
| I-71 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac05-probe.log` | material | `724ae02d1702c6c70fd9c7fcbb3d56574e9a947f7001706b4fb2a31ec7f32400` |
| I-72 | `sdd/procedures/commits.md` | material | `c2895aeacb24dfac25ee96cf778fcc092e66ac8e30edf413eba5e01121b2b905` |
| I-73 | `tools/governance/tests/test_complete_recipe.py` | oráculo | `0f2e29a8a062e851020ce9943e1ff01fc24d36acd7aa19152db2e8d997819a8f` |
| I-74 | `sdd/tasks/COESAO-SDD-20261201/verificacao/parecer-adicional-recipe.md` | oráculo | `c2b8938c37a7c70cc1c6afa3b965f263f85665013cfd4dbabfc44958dee26efc` |
| I-75 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac01-reobservacao-recipe.log` | material | `15680703ce9162f334638cfbb7ccec0d97247bd1ab8a88766c46602f371dfa23` |
| I-76 | `sdd/tasks/COESAO-SDD-20261201/verificacao/ac01-reobservacao-links.log` | material | `604f1ac1f12f25fb075d5e68d6c19aa908693b2aa6eea7c7a957fd709fa643e7` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `2ab9f4b70edac458bb743421f7f9106556a551c4a9751ac2306577b9e39a77b2` | Inspeção semântica e 7 contratos; comandos/exits no parecer; reobservação do consumidor da receita | I-01, I-02, I-03, I-72, I-05, I-06, I-07, I-08, I-59 , I-73, I-74, I-75, I-76 | Precedência, Consulta, condição de spec e convenção única conferidas; 8 testes da receita e 6 links reobservados com exit 0 | APPROVED |
| AC-02 | `32f7cb2d1e38db814bf98d285e9e5bf10ca9979ba0444d88bd434a7698c18407` | Comparação com base, mutações e regressões de fechamento/evidência/visual; comandos/exits no parecer; reobservação do consumidor da receita | I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-08, I-60, I-61, I-62, I-63, I-64, I-65 , I-73, I-74, I-75, I-76 | 41.186 → 30.609 bytes; 103 testes nos cinco grupos de regressão e sensibilidade documental; gates preservados; 8 testes da receita e 6 links reobservados com exit 0 | APPROVED |
| AC-03 | `553a1a3b8593db6b1f7cc8201e542934071cddffdb4fad4693c11022da75b67b` | Sete casos semânticos, 13 testes de mapa e inspeção do pacote; comandos/exits no parecer | I-09, I-12, I-21, I-22, I-23, I-24, I-25, I-26, I-27, I-28, I-05, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-37, I-38, I-39, I-40, I-41, I-42, I-43, I-44, I-08, I-66 | Gatilhos distinguem questões especializadas; seis referências identificadas; links conferidos | APPROVED |
| AC-04 | `25abaa7a2a0b7eb85e2899482e744ba73e8920d48b6d90ec84e0e42d63ef0228` | 19 testes view, 47 parser, sonda independente, CLI real e strace; comandos/exits no parecer | I-45, I-46, I-47, I-10, I-48, I-49, I-50, I-08, I-67, I-68, I-69, I-70 | Revisão e herança conferidas; estado/frescor separados; nenhuma escrita/check/rede observados; seis ACs spec sustentados | APPROVED |
| AC-05 | `93e4f02f246985b1150fd7d6b7c56a063729ec89767116e96b4c660d45a9eefb` | Recontagem, fontes históricas, host e plano externo; comandos/exits no parecer | I-51, I-52, I-53, I-54, I-55, I-56, I-57, I-58, I-08, I-71 | Cinco Locais, 14 ACs, cinco variantes e cinco caminhos ausentes conferidos; E0–E8 dependem de capacidades externas | APPROVED |

Contexto do validador: independente — `/root/coesao/verificacao`, sem histórico de implementação. 189 testes focados distintos e 180 links observados, todos os exits finais 0. Auditoria externa continua pendente.


### Observações substituídas (obsoletas)

Motivo: link explícito da receita no procedimento e atualização do consumidor legado após declaração recusada. A observação adicional conferiu os novos bytes, os digests anteriores permanecem preservados.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `2ab9f4b70edac458bb743421f7f9106556a551c4a9751ac2306577b9e39a77b2` | Inspeção semântica e 7 contratos; comandos/exits no parecer | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-59 | Precedência, Consulta, condição de spec e convenção única conferidas | APPROVED |
| AC-02 | `32f7cb2d1e38db814bf98d285e9e5bf10ca9979ba0444d88bd434a7698c18407` | Comparação com base, mutações e regressões de fechamento/evidência/visual; comandos/exits no parecer | I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-08, I-60, I-61, I-62, I-63, I-64, I-65 | 41.186 → 30.609 bytes; 103 testes nos cinco grupos de regressão e sensibilidade documental; gates preservados | APPROVED |

## 9. Fechamento

- Documentação: ADR-007, procedimentos SDD, specs e relatório operacional atualizados.
- `sdd/project.md`: atualizado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: declaração canônica com os três comandos obrigatórios, seguida de releitura.
- Pendências: auditoria independente externa pelo mantenedor; revisão visual real exige E0 com autorização de API e chave dedicada, implementação/revisão do adaptador, instalação protegida e E8; medição prospectiva da rota Local e caso de execução do perfil normal conforme relatório operacional.
- Final de governança: `sdd/tasks/COESAO-SDD-20261201/final-r1-33f426a5b65a4d538d4dcc4a08bd7ef3.json` | SHA-256: `6052f7704b9196820205b85a4eee5570a7efc6a8d943542be43cb977037c6500`
- Declaração: close --declare --governance em 2026-12-01; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
