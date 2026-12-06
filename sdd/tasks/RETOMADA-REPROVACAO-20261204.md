# RETOMADA-REPROVACAO-20261204 — Reprovação corrigível retorna à execução

- Data de abertura: 2026-12-04
- Rota: Completa — mudança no gate de fechamento e na recuperação de reprovação
- Revisão atual: r1
- Impacto de layout: não — ferramentas e contrato de governança sem resultado visual
- ACs visuais: nenhum
- Spec(s): `sdd/specs/validacao-independente-codex.md`
- Estado: concluída
- Base de governança: `sdd/tasks/RETOMADA-REPROVACAO-20261204/base-r1.json` | SHA-256: `9058742b1308fd6ca92f5aa8e577a87b4f29994bf1d38de95beeb801ab04f12b`

## 1. Prompt

Pedido original (literal): "Isso -  tratou a reprovação como bloqueio terminal - não deve acontecer jamais"

Contexto autorizado: correção da interrupção de `REPARO-AUTOMACAO-20261204` após AC-02 REJECTED por quatro BLE001 em `closure.py`.

### 1 - Objetivos

Impedir que reprovação corrigível seja tratada como fechamento terminal nas operações governadas pelo SDD e retomar o reparo concreto, preservando evidências e limites de autorização.

### 2 - Requisitos

- Aplicar o retorno à análise e execução já exigido pelo workflow em reprovação corrigível.
- Recusar registro terminal sem condição concreta que impeça a continuação autorizada, com diagnóstico e retomada; distinguir aceite, falha de execução e dependência externa.
- Reparar os quatro BLE001 sem enfraquecer Ruff nem alterar diagnóstico, rollback e preservação concorrente.
- Retomar o caso concreto e reobservar inputs dependentes, preservando observações e hashes anteriores; revalidar a task anterior quando os métodos focados forem viáveis.

### 3 - Restrições

- NÃO baixar ferramentas/bases/dependências, executar suíte completa, commit, push, publicação, alterar credenciais, executar scanner ofensivo ou auditoria externa.
- NÃO reduzir critérios/regras, apagar históricos, renovar hashes antigos ou sobrescrever mudanças concorrentes (POL-05/06 e GOV-05).
- NÃO prometer que o gate controla o término do modelo fora dos comandos SDD; justificativa textual não comprova por si uma dependência externa.
- Permissões: edições locais e checks focados/canônicos de governança; as restrições de AGENTS.md e POL-10 continuam vigentes.

### 4 - Critérios de Aceitação

- AC-01: Fechamento terminal por mera reprovação corrigível é recusado nas novas camadas do SDD, inclusive quando outra pendência tem impedimento externo | método: testes negativos de fechamento e leitura com REJECTED e ausência de impedimento externo | esperado: diagnóstico de retorno à etapa 2 e nenhuma conclusão indevida.
- AC-02: Impedimento externo ou ausência de autorização tem representação verificável pelo gate, com retomada e compatibilidade histórica | método: testes positivos/negativos do contrato e inspeção das autoridades | esperado: estados de aceite preservados, condição vinculada a cada pendência obrigatória, registros históricos preservados e limites do mecanismo explícitos.
- AC-03: Os quatro BLE001 são eliminados preservando o contrato de fechamento | método: Ruff canônico e regressões de diagnóstico, rollback, interrupção e concorrência | esperado: exit 0 e comportamento contratual preservado sem suprimir regra.
- AC-04: O caso concreto retorna à correção e validação com documentação coerente e evidências preservadas | método: inspeção do registro revisado, hashes e verificação independente focada | esperado: AC-02 reobservado após reparo, nenhum bloqueio atribuído à mera reprovação e condições externas remanescentes identificadas.

### 5 - Entrega

- Arquivos/saídas: contrato e gate SDD, regressões, spec viva e registros revisados com evidências atuais.
- Regra de conclusão: a task está concluída quando AC-01…AC-04 estiverem APPROVED ou NOT APPLICABLE justificado, documentação e seção 9 preenchidas e `sddtask.py close --task RETOMADA-REPROVACAO-20261204` sair 0 após declaração com governança. Pendência corrigível exige continuação; somente impedimento externo ou autorização ausente justifica parar trabalho dependente.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: “jamais” exige prevenção operacional e diagnóstico no gate disponível; não afirma controle absoluto sobre o runtime do modelo.

Análise: o workflow vigente já exige retorno à análise. O registro r1 interrompeu por decisão técnica sobre quatro capturas amplas de exceção, sem identificar dependência externa. Isso é corrigível e não constitui bloqueio. A base suja foi capturada antes de editar; mudanças anteriores e seus hashes permanecem preservados. O reforço duradouro do gate é novo escopo e recebe esta task; o reparo anterior será retomado em revisão própria. Riscos: compatibilidade de camadas antigas, fechamento declarado à mão e contrato de rollback. Não há impacto de layout.

## 3. Especificação

Motivação: reprovação foi convertida em bloqueio por decisão técnica, embora houvesse trabalho autorizado. A capacidade duradoura usa a spec de validação independente existente.

- REQ-01: Reprovação corrigível retorna à análise; nenhum impedimento de outro critério encobre pendência corrigível.
- REQ-02: Estado terminal não concluído exige impedimento externo ou autorização ausente por pendência obrigatória, condição, evidência atual e retomada, com compatibilidade histórica delimitada.
- REQ-03: Eliminar quatro BLE001 preservando diagnósticos, exits, rollback, interrupções e proteção concorrente.
- REQ-04: Retomar REPARO r2, preservar observações/hashes e reobservar dependentes; harmonizar autoridades e spec.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04

Cenários rejeitados: bloqueio por mera falha; impedimento de um AC escondendo outro corrigível; justificativa sem evidência atual; renovar hash como reobservação; modificar a camada histórica para obter isenção.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02 | Gate compartilhado por validate e close no texto original da camada vigente; bloqueio válido não vira aceite | Só mensagem permite terminal manual sem condição; novo estado viola GOV-05 |
| D-02 | REQ-02 | Impedimentos estruturados por pendência com tipo, condição, input atual e retomada; legado por identidade e hash congelados | Campo opcional permite escapar; migrar históricos altera evidência |
| D-03 | REQ-03 | Traduzir exceções inesperadas com causa preservada e fazer rollback no handler com propagação de interrupção | Enumerar só erros conhecidos perde proteção; logging/supressão altera contrato ou enfraquece lint |
| D-04 | REQ-04 | Atualizar autoridades e spec com ADR; retomar registros em revisões próprias | Reescrever r1 ou aprovar por relato dispensa independência |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | converter pedido e distinguir limites do gate |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | coordenação e planejamento | condições, evidências e estados independentes |
| `.codex/skills/cli-engineering/SKILL.md` | planejamento | contrato de exits e diagnósticos |
| `.codex/skills/software-testing/SKILL.md` | planejamento | testes negativos e regressões |
| `.codex/skills/technical-documentation/SKILL.md` | coordenação documental | fontes canônicas, limites e documentação verificável |
| `.codex/skills/application-security/SKILL.md` | reobservação pela raiz | equivalência de ocorrências e revisões Bandit por digest |
| `/home/rodrigo/.cache/JetBrains/IntelliJIdea2026.3/ai-agent-extensions/agents/air-views/43fea8c6111d47dc9be6291a63daaf10/codex/4304b47c0aadc29a/.agents/skills/command-monitor/SKILL.md` | operação de checks longos | comandos nativos no sandbox workspace-write |

ADR: `docs/decisions/ADR-009-retomada-de-reprovacao.md`.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-03 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | — | Ruff e regressões de diagnóstico/rollback/interrupção/concorrência (AC-03) | Exit 0 sem supressão e contrato preservado | `software-testing`, `cli-engineering` |
| T-02 | D-01 | `sdd/tools/closure.py`, `sdd/tools/validate.py`, `sdd/tools/terminal_gate.py`, `sdd/tools/sddtask.py`, testes focados em `sdd/tools/tests/` (implementador) | T-01 | Ambos terminais, bloqueio parcial, texto cru antes de candidate, begin-revision e ausência de escrita (AC-01, AC-02) | Falha corrigível exige retorno à análise e bloqueio válido não aprova | `autonomous-verification-engineering`, `cli-engineering` |
| T-03 | D-02 | `sdd/tools/terminal_gate.py`, manifesto legado e testes focados (implementador) | T-02 | Tipo/campos/input/frescor/camada/fence/legado e novo ID/revisão (AC-02) | Isenção só para identidade e bytes congelados | `autonomous-verification-engineering`, `software-testing` |
| T-04 | D-04 | Workflow, procedimentos, template, spec e ADR (implementador); registros, evidências e `sdd/project.md` (coordenação) | T-03 | Inspeção documental, preservação de hashes e nova observação de REPARO r2 (AC-04) | Caso concreto retomado e material atual validado | `technical-documentation` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0 após registrar a skill documental lida; primeira passagem acusou a omissão na tabela.

Conflitos com POL/GOV/RQ: nenhum; ADR explicita aplicação da etapa 8 aos terminais, mantém aceite e autorização separados. O gate valida referências e frescor; texto não autentica realidade externa. Execução sequencial por compartilhamento de closure.py. A rechecagem das revisões Bandit existentes é feita pela raiz em `scripts/config/automation.json`, após comparar ocorrências, porque os reparos alteram hashes usados pela triagem; sem mudar política nem suprimir achados.

Retorno à análise na validação: contraprova independente mostrou que um registro aberto com todos ACs APPROVED e `Pendências: P-01`, sem tabela, ainda declarava conclusão. A obrigação explicitamente listada continua pendente mesmo com tabela ausente; ela deve ser detectada no ramo de conclusão, sem afetar texto histórico livre nem critérios. O plano mantém D-01/D-02 e corrige apenas terminal_gate/test_terminal_gate, com regressão de ausência de tabela e bytes intactos, seguido de nova sessão independente. Não se altera política Bandit nem o contrato de rollback.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01, T-02, T-03 | `sdd/tools/closure.py`, `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/terminal_gate.py`, `sdd/tools/terminal_legacy.json`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_terminal_gate.py`, `sdd/tools/tests/test_validate.py`, `sdd/tools/tests/test_governance_inventory.py` | 14 testes terminal, 51 fechamento, 45 validate, 47 sddtask e 21 inventário; estrutura e diff | 0 | Gate por pendência, corte histórico e abertura atômica com Estado aberta. Quatro BLE001 reformulados sem supressão; rollback e interrupção preservados. |
| T-04 | `sdd/workflow.md`, `sdd/procedures/evidence-and-closure.md`, `sdd/procedures/task-lifecycle.md`, `sdd/templates/task.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/project.md`, `docs/decisions/ADR-009-retomada-de-reprovacao.md`, `sdd/tasks/RETOMADA-REPROVACAO-20261204/`, `sdd/tasks/REPARO-AUTOMACAO-20261204.md`, `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204.md` | Duas sessões neutras para ensaio de omissão/correção, comparação histórica de 57 arquivos | 1 esperado no candidato incompleto; 0 na confirmação e preservação | Revisões r2 retomadas; confirmação com 22 verificações próprias. Nenhum corpo/evidência r1 reescrito. |
| T-02, T-03 | `sdd/tools/terminal_gate.py`, `sdd/tools/tests/test_terminal_gate.py` | Contraprovas P-n sem tabela e listas malformadas, 17 métodos de teste; 51 fechamento e 45 validate | 0 após correção; casos novos falharam antes | Reprovação independente voltou à análise; listas explícitas, inclusive malformadas, impedem conclusão. Evidência da falha preservada em rodada-reprovada-*. |
| T-04 | `scripts/config/automation.json` | Bandit nativo e 40 testes de classificadores/configuração pela raiz | nativo 1; classificador/testes 0 | Rechecagem exigida pelos novos digests; sete ocorrências equivalentes, três hashes/quatro linhas revinculados, 553 demais idênticas; 560 revisadas e nenhuma pendência. |

Falhas e tentativas abandonadas: primeira matriz recusou skill documental ausente da tabela; leitura e registro corrigidos antes de executar. Revisão técnica antecipada identificou diagnóstico pós-escrita, formas alternativas de cabeçalho terminal, ausência de seção 9 e pendência P-n com ACs aprovados; contraprovas cobertas antes da validação independente. Nenhuma reprovação corrigível foi usada para parar. Preparação de pacote de validação incluiu JSON com dados nativos misturados a relatos; a sessão identificou a mistura, ficou restrita a contraprovas e outra sessão foi aberta com fontes e projeções nativas estritas, sem herdar parecer.

## 8. Validação

Conferência de impacto de layout: verificador confrontou ferramentas/autoridades e delta de submission.ts/testes; nenhuma alteração da composição renderizada. AC visual não aplicável.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tools/closure.py` | material | `caf0527140f4d320de1ec09ce184b3b891d928f31e1d8b06f400d6dca458f1f0` |
| I-02 | `sdd/tools/terminal_gate.py` | material | `b67346f5226c69fa885929303336d1c55c3f1d0e082c6085d91bbf32604c2914` |
| I-03 | `sdd/tools/terminal_legacy.json` | configuração | `628e033073a4b801e5e64bce4392e85987a88864de91f399171dae607a2de0e9` |
| I-04 | `sdd/tools/sddtask.py` | material | `ba58b16d7a5f688edb875750c403dab9380f58c0b473aef41163f871e34c252b` |
| I-05 | `sdd/tools/validate.py` | material | `4adbc29132835883262ed48a0a0d0bd9ddb41eb03c17031ee1da36912c1b9709` |
| I-06 | `sdd/workflow.md` | oráculo | `70fa4d793488dac66801f328f698ab27746487a790ada8985411f8371f60d357` |
| I-07 | `sdd/procedures/evidence-and-closure.md` | oráculo | `228d99b40684cecaf88a35662260c47b4161906ae8418c08e4416f55df179739` |
| I-08 | `sdd/procedures/task-lifecycle.md` | oráculo | `2a398caa878c658c2c8b467647e2ea7d02d2cdc57ac183c8f63032d8df226ed3` |
| I-09 | `sdd/templates/task.md` | material | `c53a7f3320512e9bd022a4250240b430f6d4c148fd8aaf51d7ee00eb8966815e` |
| I-10 | `sdd/tools/tests/test_closure.py` | oráculo | `a9ea26024e385fe29b41e022acf4890ff47fff9243724279f798699c7a7bd0b2` |
| I-11 | `sdd/tools/tests/test_terminal_gate.py` | oráculo | `111448b08b495e7f3585b873e995e45e137772df67a81474125e5ed46c6d5314` |
| I-12 | `sdd/tools/tests/test_sddtask.py` | oráculo | `5856a77e4fb02302c41bb9117c6bfc24a8637e1f18edc47b7be87ba24a3332b3` |
| I-13 | `sdd/tools/tests/test_validate.py` | oráculo | `0ce6ccae6c1c9afcb69184273f36701aa8e12558960942a97eebf21a6b3724c3` |
| I-14 | `sdd/tools/tests/test_governance_inventory.py` | oráculo | `d5218cc26c1cf1161a020f60e6c573fa3d1f4c0da6e1e89bd210ba19c0f8d1b8` |
| I-15 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/parecer.md.txt` | material | `d666553f70fcdee68cf6a7f3797a167433411f5b9f3840124bd822ae58bde79a` |
| I-16 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/probes.py.txt` | oráculo | `45dab6c911f0d9049f49906c0274c093aa04ef99c6fa25146205ff2069ee8982` |
| I-17 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/own-probe-results.json` | material | `080a73d3a2e82eea6f8ed78faa82e961ce1c42b4b4f4498d89792d39eeef70b2` |
| I-18 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/ruff.log` | material | `68ff508eb2f9134fe6cf9b5b7df9dc5b3ab9f7de4dda68ba3b4caa0377a6e45e` |
| I-19 | `scripts/config/native/ruff/ruff.toml` | configuração | `6ffd42a07549f6d62e0b092f8697476d5cae5bc2892287223bc22870548ec03d` |
| I-20 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/preservacao-base.json` | material | `84cee5381bd70f3d13361b7bbf8717b70da9838e169eea8dab9a3b858bb00c9b` |
| I-21 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/preservacao-oraculo.py.txt` | oráculo | `2ad83f12df98365e757c818ac0395813341ca6c4cd7609b8c9c9b10ee84d2df0` |
| I-22 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/preservation.stdout` | material | `2d0d6d5741a9f146ace5f32bbda7add19b52251b7c4c8953ea931cfbaa78c408` |
| I-23 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/task-metadata-observed.json` | material | `a4871d3a0460d292bd3acedeec027c9eac03e992904264e8f92381c4f8d02346` |
| I-24 | `docs/decisions/ADR-009-retomada-de-reprovacao.md` | oráculo | `1506c9e7ce7a60eb7dd91acfb60787c99b4cb7d90b969267143fc55cfcb8ba84` |
| I-25 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/sdd-tests.stderr` | material | `abe1eadf6fefb34a7e01bd0c6177d5d04cb837420ad4a44f2323a4d20c7f5027` |
| I-26 | `scripts/config/automation.json` | configuração | `7e6876a05a6e09d9e862f5a4c2c8a646e343bed35a827123826f41e2c34b5718` |
| I-27 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/base-r1.json` | material | `9058742b1308fd6ca92f5aa8e577a87b4f29994bf1d38de95beeb801ab04f12b` |
| I-28 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/rodada-reprovada-pending-without-table.log` | material | `f2bcd632c64352e862007dd9dfd8696757d9c44dcf01a78593bb91d468245b17` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `03d71aba8dcb8acf3f9c801ff5b664bdedf6cf8d92600929d341d9235a75aa55` | Contraprovas próprias de ambos terminais, parcialidade, stale, leitura/declaração e begin-revision | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-27 | Recusa sem escrita e retorno à etapa 2; impedimento de um AC não encobre outro corrigível. | APPROVED |
| AC-02 | `b4788eb1a11b522fcba0f0acdb77633c681eb88d0fb2c2ab3a7586ab1f5a37e5` | Inspeção do contrato e testes próprios de condição/input/camada/legado e pendência explícita | I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-11, I-15, I-16, I-17, I-24, I-27, I-28 | P-n sem tabela e listas malformadas recusados após correção; legado exige identidade/bytes; bloqueio válido não concede conclusão. Referência atual não autentica verdade externa. | APPROVED |
| AC-03 | `779ca4096543ae4554f50cb728af2e86358c8ef5b3f643bff73c7b209da9d900` | Ruff canônico e 236 regressões SDD próprias/repetidas | I-01, I-02, I-04, I-05, I-10, I-11, I-12, I-13, I-14, I-15, I-18, I-19, I-25, I-26 | Ruff exit 0 em 69 fontes estáveis com BLE ativo e --ignore-noqa; regressões exit 0 preservam diagnóstico, rollback, interrupção e concorrência. | APPROVED |
| AC-04 | `87a21407c90b50541c220a2324d9d9818566934f973cade9d8e0ceab50bbb81f` | Comparação real histórica, metadata da r2 e inspeção documental | I-06, I-07, I-08, I-15, I-20, I-21, I-22, I-23, I-24, I-27 | 57 arquivos sem alteração histórica; AC02 REPARO r2 reobservado/gravado APPROVED com 36 inputs frescos; nenhuma reprovação corrigível tratada como condição externa. | APPROVED |

Contexto do validador: sessão `aceite_atual`, perfil ec_verificador, fork_turns="none"; pacote normativo explícito, fontes e projeções nativas sem relatos, pareceres ou históricos de participantes. Executou métodos e contraprovas próprios; comunicação exclusiva com chamador. Conferiu metadata de AC02 após escrita do registro. Independência de contexto/operação; checkout compartilhado não é sandbox. Rodada anterior `aceite_independente` encontrou P-01 sem tabela e retornou à análise; parecer e contraprova preservados em rodada-reprovada-*. A sessão `verificacao_final` identificou pacote com dados/relatos misturados e não concedeu aceite; nova sessão e pacote corrigiram a condição.

Limites: CodeQL reobservado por handler/regressões, sem novo scanner. Lote adicional governança teve 46 testes passando e um skip do prompt-input real por filesystem somente leitura; o skip não é prova positiva. Auditoria externa permanece separada.

## 9. Fechamento

- Documentação: workflow, procedimentos, template, ADR-009 e spec de validação independente atualizados; esta revisão conserva observações históricas e dados nativos.
- `sdd/project.md`: atualizado com retomada e reobservação dos inputs atuais.
- Inputs da seção 8 alterados no fechamento: nenhum; evidence --check --require-all exit 0, sem AC a reobservar. Estado da spec atualizado a partir do parecer, sem alterar os inputs do aceite.
- Checks de governança: executar uma vez por `python3 -B sdd/tools/sddtask.py close --task RETOMADA-REPROVACAO-20261204 --declare --governance`; recibo e log registram os exits brutos. Reler close após declaração.
- Pendências: auditoria externa pelo mantenedor permanece fora da autorização desta rodada. CodeQL não foi reexecutado: handler e regressões atuais foram observados; um teste extra de prompt-input real foi pulado por filesystem somente leitura, sem inferir aprovação desse cenário. Nenhuma pendência corrigível do escopo técnico atual permanece.
- Final de governança: `sdd/tasks/RETOMADA-REPROVACAO-20261204/final-r1-0dbf5692dfa748c3afc8e098522ac9c3.json` | SHA-256: `e95f9c067b69ae152850fcc61af6f58994ca60707432cbfff618204922032910`
- Declaração: close --declare --governance em 2026-12-04; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
