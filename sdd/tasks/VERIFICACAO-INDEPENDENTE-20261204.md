# VERIFICACAO-INDEPENDENTE-20261204 — Validação independente e retorno à análise no Codex

- Data de abertura: 2026-12-04
- Rota: Completa — a mudança altera a independência do aceite e a retomada por reprovação
- Revisão atual: r2
- Impacto de layout: não — governança e perfis do Codex, sem mudança no produto renderizado
- ACs visuais: nenhum
- Spec(s): `sdd/specs/validacao-independente-codex.md`
- Estado: concluída
- Base de governança: `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/base-r1.json` | SHA-256: `e587aa167413b2a64702a041aa7f51783a798f180e42d295f33fe79c3fad6b53`

## 1. Prompt

Pedido original (literal): “Quero fazer uma alteração nos agents. O agent que faz a validação (o fluxo é: prompt -> análise -> planejamento -> execução -> testes -> validação), ele não deve conhecer os outros agentes, para não se "contaminar", ele deve efetuar os testes e análises para saber se a task concluiu 100%  do que foi pedido, e caso não, ele deve "devolver" a task para o agente de análise e retornar todo o fluxo até ter concluido 100%. Esse agent de validação deve ser do codex também.”

### 1 - Objetivos

Dar a toda tarefa com entrega um aceite independente por um verificador do Codex e uma sequência de correção a partir da análise até atender integralmente ao pedido autorizado.

### 2 - Requisitos

- Abrir uma sessão nova do verificador para cada rodada, com pedido literal, permissões, ACs, materiais e base selecionados para verificação, sem conhecer a identidade, o histórico, os pareceres, os planos e os testes relatados pelos agentes envolvidos na entrega.
- Fazer o verificador confrontar o pedido inteiro com a entrega, executar testes próprios ou repetir testes aplicáveis com oráculos independentes e devolver evidência e lacunas por critério, inclusive omissões no próprio plano de aceite.
- Devolver à análise toda pendência corrigível que impeça o aceite, reavaliar o pedido, planejar, executar, testar e validar em outra sessão sem histórico herdado. Fechar só com evidência atual de todos os requisitos aplicáveis e com os gates vigentes satisfeitos.

### 3 - Restrições

- Preservar os cinco estados do SDD, o gate visual e o histórico de evidências, conforme a constituição e o workflow.
- Permissões: alterar governança e configuração dos agentes do Codex no Ec e executar checks focados de governança. Downloads, commit, publicação e verificação completa do Ec exigem autorização explícita (AGENTS.md).

### 4 - Critérios de Aceitação

- AC-01: cada rodada de aceite das rotas com entrega é feita pelo verificador Codex em contexto novo com insumos explícitos | método: inspecionar perfil, configuração e contrato da delegação e observar sessão nova do Codex com conteúdo de rodadas omitido | esperado: o verificador recebe pedido, ACs e materiais de análise, sem histórico herdado, nomes ou relatos dos agentes da entrega no handoff e sem interação com eles.
- AC-02: o verificador avalia todo o pedido e produz evidência independente por requisito | método: validar em sessão Codex uma entrega com omissão em relação ao pedido e depois sua correção | esperado: mesmo com os ACs existentes satisfeitos, a omissão impede o aceite, e o resultado da correção é confirmado por comandos próprios e oráculo do pedido.
- AC-03: pendências corrigíveis retornam à análise e o ciclo inteiro se repete até aceite | método: percorrer o contrato com omissão no aceite, evidência desatualizada e bloqueio externo | esperado: análise, planejamento, execução, testes e nova validação nas duas primeiras situações, sem fechar prematuramente, e retomada registrada quando faltar pré-requisito externo.
- AC-04: as duas rotas registram o contexto da validação nas novas tasks e preservam registros anteriores | método: executar os testes de abertura e elevação do SDD | esperado: criação nas duas rotas inclui o contexto, e a elevação de uma Local preserva contexto e evidências existentes e preenche o campo em legado sem contexto.

### 5 - Entrega

- Arquivos/saídas: contrato SDD da validação Codex, procedimentos e registros associados e configuração do papel quando necessária.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: o papel de análise pode ser exercido pelo orquestrador existente na Completa e pela raiz na Local. A independência solicitada é do contexto e da comunicação do verificador com quem fez a entrega. As regras gerais do projeto e os artefatos necessários continuam acessíveis para executar testes e julgar o resultado.

## 3. Especificação

Motivação: tornar o aceite do Codex independente do contexto usado para produzir a entrega e ligar toda lacuna de aceite à análise do pedido.

- REQ-01: a coordenação entrega um pacote neutro em novo contexto Codex para cada rodada em qualquer rota com entrega.
- REQ-02: o verificador julga o pedido literal, verifica a cobertura dos ACs e produz observações por meio de execução e inspeção independentes.
- REQ-03: o fluxo retoma da análise diante de lacuna corrigível e segue até nova validação ou bloqueio documentado.
- REQ-04: o registro de validação distingue sessões novas e preserva evidência e registros legados.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04

Cenários rejeitados: handoff com histórico ou relato de autoria → abrir outro contexto com pacote neutro. Teste do executor como único oráculo → observar novamente. Omissão com ACs atuais passando → voltar à análise. Falta de capacidade ou autorização → registrar bloqueio e pré-requisito, sem dispensar aceite.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Manter o perfil Codex existente e prescrever sessão nova e pacote neutro para Local e Completa | Usar a raiz para aceite Local perde a independência. Copiar as regras para TOML duplica a autoridade do workflow. |
| D-02 | REQ-02 | Conferir pedido e ACs e executar verificações por observação independente | Rodar só o teste fornecido pelo executor pode ocultar requisitos ausentes. |
| D-03 | REQ-03 | A coordenação transmite o parecer à análise e reinicia o ciclo, mantendo histórico e permissões | Retornar direto ao executor pula a investigação de lacunas no pedido, critérios e plano. |
| D-04 | REQ-04 | Manter a linha de contexto nas novas Locais e conservar a inserção apenas quando ausente ao elevar | Tornar o campo retroativamente obrigatório invalidaria evidências históricas. |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | preservação do pedido literal, guardrails e critérios observáveis |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | etapas 4 e 7 | critérios independentes, pacote, evidência atual e agregação de aceite |
| `.codex/skills/software-testing/SKILL.md` | etapas 5, 7 e 8 | ensaio sensível à omissão e regressão na geração das tasks |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7 | manutenção de contrato canônico e atualização de procedimentos e spec |

ADR: `docs/decisions/ADR-008-validacao-independente-codex.md`

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/workflow.md`, `sdd/procedures/task-lifecycle.md` (implementador) | — | Inspeção do pacote e sessão nova Codex (AC-01) | As duas rotas delegam o aceite ao perfil em contexto novo | `autonomous-verification-engineering` |
| T-02 | D-02 | `sdd/procedures/evidence-and-closure.md` (implementador) | T-01 | Sessões com omissão e correção (AC-02) | Procedimento compara cobertura do pedido e executa verificações independentes | `autonomous-verification-engineering`, `software-testing` |
| T-03 | D-03 | `docs/decisions/ADR-008-validacao-independente-codex.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/specs/README.md`, `sdd/project.md`, `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-01, T-02 | Percurso de reanálise, revisão da evidência e bloqueio, com `test_closure.py` (AC-03) | A decisão, a spec e o diagnóstico do fechamento encaminham à análise | `technical-documentation`, `software-testing` |
| T-04 | D-04 | `sdd/templates/task.md`, `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` (implementador) | — | `python3 -m unittest discover -s sdd/tools/tests -p test_sddtask.py` (AC-04) | Abertura e elevação preservam formato e observações | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0 após ajustar dois termos sinalizados na primeira passagem (exit 1).

Conflitos com POL/GOV/RQ: nenhum. A decisão altera a política operacional do aceite sob GOV-02 e mantém os estados e evidências da GOV-05 e as permissões da POL-10.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/workflow.md`, `sdd/procedures/task-lifecycle.md` | Inspeção das rotas, perfil e abertura de duas sessões Codex | 0 | Ambas as rodadas receberam pacote explícito com `fork_turns="none"`. |
| T-02 | `sdd/procedures/evidence-and-closure.md` | Sonda de normalização com testes próprios dos verificadores | 1 na entrega inicial, 0 na corrigida | A ausência de `ValueError` impediu o aceite mesmo com o AC enumerado passando. |
| T-03 | `docs/decisions/ADR-008-validacao-independente-codex.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/specs/README.md`, `sdd/project.md`, `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `python3 -m unittest discover -s sdd/tools/tests -p test_closure.py` e retorno pela análise, planejamento, execução e testes | 0 | 48 testes passaram após a retomada, incluindo insumos desatualizados com registro aberto ou fechado. A sonda repetiu o fluxo em candidato descartável. |
| T-04 | `sdd/templates/task.md`, `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` | `python3 -m unittest discover -s sdd/tools/tests -p test_sddtask.py` | 0 | 47 testes passaram, incluindo nova Local e elevação com contexto existente ou ausente no legado. |

Falhas e tentativas abandonadas: os três casos de vazio da sonda falharam como previsto no candidato inicial e passaram após a correção. A contagem textual da segunda sonda imprimiu 13 para 12 casos comportamentais, além da assinatura e do hash do candidato. Na primeira passagem de `test_closure.py`, dois testes do formato Local exigiram atualizar o inventário de placeholders e a contagem de linhas. Ambos passaram na repetição.

Retorno à análise na r1: o primeiro parecer encontrou orientação incompleta do fechamento com input desatualizado (exit 1 e registro preservado) e insumos cifrados no log local do Codex. O planejamento manteve pedido e ACs e previu regressões para tasks abertas e fechadas. Antes da correção, os testes de retomada reproduziram cinco falhas esperadas (exit 1). Novas observações com pacotes legíveis foram vinculadas por SHA-256 às duas sessões.

## 8. Validação

Conferência de impacto de layout: a entrega altera o workflow, o registro SDD, diagnósticos do CLI e testes. A sonda exercita uma função Python descartável. O produto renderizado fica fora dessas superfícies.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/workflow.md` | material | `9e6dea7efa2ff206a87dbd9abef0bae22603581cfa19a52e642b5b23e9d24ffb` |
| I-02 | `sdd/procedures/task-lifecycle.md` | material | `acfad0cc0990bec10f295ba4aa5770aa25e6f341943101ef9b5d9a415327f430` |
| I-03 | `.codex/agents/ec_verificador.toml` | configuração | `17e05bbce421e0ff089d50cea19065682db8e43e58807d5a9c1216d4bbf32039` |
| I-04 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-sessoes.json` | oráculo | `48d23b24a566208262de84d7c4737a6ae2ec6be3b7cba6bc6b13eca9ec017f25` |
| I-05 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-entrega-inicial.py.txt` | material | `2518746dd40ab6ca596a0d82cc2bbd33a8e58af328b7c393d92fda45db599fb0` |
| I-06 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-entrega-corrigida.py.txt` | material | `31ed59739584e8d1095f7e1647c35171cb3bac5f91df036e4091ba565e7f751e` |
| I-07 | `sdd/procedures/evidence-and-closure.md` | material | `d6d5cb1c1e77c9b13ee5f21cc262c3352c300440e04b37d8920d349135cfc727` |
| I-08 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-retorno.md.txt` | oráculo | `c2dd4f8aee5e994c139e80d221f472897d49b0a1e39bc8c56096365562b82762` |
| I-09 | `sdd/tools/closure.py` | material | `26f627f3d2edf4068ee0a35fcd8e05a70b98d785fe2faf0cd3078bec4ecd5e87` |
| I-10 | `sdd/tools/tests/test_closure.py` | oráculo | `b7d46d53732df4ce326a8c018bcea8045e890db7da5b4637a37f792b5976fb90` |
| I-11 | `sdd/templates/task.md` | material | `868f72f42d964b27e751292b59f351b76d114c0661db9af1af98d72eec952c15` |
| I-12 | `sdd/tools/sddtask.py` | material | `20cdcc300dd1ff4b1ecfba750dcde0e959224bc86d64b3bb47e38dc0bf0e483d` |
| I-13 | `sdd/tools/tests/test_sddtask.py` | oráculo | `5b0c6cfa22c79295821dd67e3204c396acb7d420a0d912e0203cd5f1e4cef857` |
| I-14 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-pacote-n7.md.txt` | material | `6054508ec3dd4a3b313568ebd3be8894cd8db0d4396ff2359a3bd2e02e84499f` |
| I-15 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-pacote-q8.md.txt` | material | `cbb15774e30112bc36ca31f435871a320c4f4f70e4164dce707d9da561e4c61a` |
| I-16 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-sessoes-pacote.json` | oráculo | `895907ae37e897b7f5f5945534411407ab4fb8d64f74e45617a1cef200e7a0ae` |
| I-17 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/parecer-final.md.txt` | oráculo | `620665db621b825a94fd9f5d771ae534c6f75cf5cc23743e1c835be6b7d1b1fb` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `3a7c43a1854cf20b34ce089fe7b274eb1cedc97c886c647b275ecf208e90b79c` | Inspeção de perfil, contrato, configuração dos processos e verificação independente do SHA-256 dos pacotes | I-01, I-02, I-03, I-14, I-15, I-16, I-17 | Local e Completa exigem sessão nova. Duas sessões Codex do ensaio com `fork_turns="none"` leram pacotes legíveis distintos, vincularam os bytes pelos hashes e fizeram testes sem interação com participantes. | APPROVED |
| AC-02 | `84232f298d4e23dc715311edeb9a9620178c6fe1a4091ed9acda0f0ff6f71d4a` | Comparação do pedido e ACs e reprodução independente de assinatura e comportamento via `python3 -B`, exit 0 no script de contraprova | I-01, I-04, I-05, I-06, I-07, I-14, I-15, I-16, I-17 | A entrega inicial satisfaz o AC enumerado e falha em cinco formas de vazio. A entrega corrigida cumpre formatação, assinatura e exceções no ensaio. A cobertura exigida inclui o pedido além da lista de ACs. | APPROVED |
| AC-03 | `f809587c709d21e4fbd91fc0485a36f135e132cbe2b73fe7d225b1e1f1d7533c` | Inspeção da sequência observada e execução própria de `evidence`, `close` e `close --declare` em fixtures abertas e fechadas, mais testes de regressão | I-01, I-07, I-08, I-09, I-10, I-17 | O ensaio retornou à análise, passou pelo planejamento, execução e testes e recebeu validação em sessão nova. Os oito casos de evidência desatualizada recusaram com exit 1 e conservaram o registro. O fechamento orientou análise e preservação de histórico. O gate de veredito recusou REJECTED mesmo com hashes atuais. O contrato prevê condição de retomada se faltar pré-requisito. | APPROVED |
| AC-04 | `a442604097a75f3ceeb132b7c2ddb68355c7203c7a59c95b058b5bd73df0554f` | `python3 -B -m unittest sdd.tools.tests.test_sddtask sdd.tools.tests.test_closure`, 95 testes e exit 0, e chamadas independentes a `new` e `elevate` | I-11, I-12, I-13, I-17 | As duas rotas incluem o campo. Elevação mantém o contexto existente e insere um único campo em legado sem contexto, preservando critérios, IDs, hashes, observações e revisões. O caso da fixture inicial sem `sdd/tasks/` passou após corrigir sua preparação. | APPROVED |

Contexto do validador: sessão Codex independente `01a240da-3a94-7c23-b299-8f2a1057e5ea` do perfil `ec_verificador`, com `fork_turns="none"`. Recebeu pedido, permissões, critérios, autorizações e materiais do julgamento em pacote explícito. A validação observou todas as obrigações do pedido. A independência é de contexto e comunicação no host com acesso ao checkout compartilhado.

### 8. Validação (obsoletas)

O [primeiro parecer](VERIFICACAO-INDEPENDENTE-20261204/parecer-inicial.md.txt), sessão `01a240d6-19ee-7683-b582-f741f628a3b7`, observou AC-01 e AC-02 INCONCLUSIVE, AC-03 REJECTED e AC-04 APPROVED. Nova evidência de pacote e correção na orientação CLI motivaram outra rodada. Os candidatos, a execução do primeiro piloto e a observação de sua estrutura de registro foram preservados.

## 9. Fechamento

- Documentação: workflow, procedimentos de ciclo e evidência, ADR-008 e spec de validação independente com índice.
- `sdd/project.md`: atualizado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `validate.py --root .`, `check-ox.py`, `run-tests.py`, pelo comando canônico de declaração da etapa 9.
- Pendências: parecer externo de auditoria a cargo do mantenedor, conforme Evidência e retomada.
- Final de governança: `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/final-r1-457581a06f754ba4b2331b7ef7d66def.json` | SHA-256: `58bae713d4afa638effe8edd1ce19bc2beb30a49ff628d374fe1c2c0749bde41`
- Declaração: close --declare --governance em 2026-12-04; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

## Revisão r2 — 2026-12-04

Motivo: Reobservar critérios dependentes dos reparos de lint e do reforço do retorno à análise; preservar pareceres e hashes anteriores

- Base de governança: `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/base-r2.json` | SHA-256: `b4ac3379ff5e60c181d14dcc1d336dd75f1ca6b5c87cae216e9a501123f24eb0`

### 2. Esclarecimentos

Retomada autorizada pelo pedido de não converter reprovação corrigível em bloqueio terminal. Os reparos locais alteraram inputs de AC-03/04; o reforço das autoridades poderá afetar AC-01/02. Reobservar somente dependências alteradas, preservando históricos e sem substituir sessão observada por relato do executor. A capacidade continua a exigir independência de contexto, sem alegar sandbox.

Retorno à análise do ensaio r2: a sessão independente detectou que o AC enumerado passa, mas a obrigação explícita de rejeitar vazio falha em três entradas. O objetivo permanece; o aceite final do ensaio inclui assinatura, transformação positiva e ValueError para vazio, sem enfraquecer o pedido. O candidato corrigido preservado será executado novamente por sessão distinta; a reprovação é resultado esperado da contraprova, não bloqueio da task.

### 4. Plano

Os critérios e requisitos originais permanecem. Reexecutar os métodos focados de fechamento/new/elevate, inspecionar o contrato atual e preservar as sondas e pareceres das sessões reais anteriores como materiais históricos. A implementação normativa é da task `RETOMADA-REPROVACAO-20261204`; esta revisão reconcilia a aceitação da capacidade.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | retomada do escopo | preservar requisitos originais |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | evidência por dependência | reobservar apenas inputs afetados |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01, T-02 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-reprovacao.json`, `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao.py.txt`, `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao.jsonl`, `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao-contexto.json` | Duas sessões Codex novas com pacotes neutros; comandos Python próprios sobre candidatos preservados | 1 esperado no candidato com omissão; 0 no corrigido | Primeira: AC enumerado passa mas três vazios falham; coordenação retorna à análise, completa cobertura e executa nova validação. Segunda: 22 verificações passam. Artefatos brutos da confirmação preservados sem alterações. |
| T-03, T-04 | `sdd/tools/closure.py`, `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/terminal_gate.py`, `sdd/tools/terminal_legacy.json`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_terminal_gate.py`, `sdd/tools/tests/test_validate.py`, `sdd/tools/tests/test_governance_inventory.py`, `sdd/workflow.md`, `sdd/procedures/evidence-and-closure.md`, `sdd/procedures/task-lifecycle.md`, `sdd/templates/task.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/project.md`, `docs/decisions/ADR-009-retomada-de-reprovacao.md` | 14 testes terminal, 51 fechamento, 45 validate, 47 sddtask e 21 inventário | 0 | Delta da task de reforço reconciliado com base r2; retorno à análise, criação/elevação e compatibilidade serão observados por sessão nova. |

### 8. Validação

Conferência de impacto de layout: contratos/ferramentas/ensaios de normalização sem superfície renderizada; diff real confrontado pela sessão atual.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-18 | `sdd/workflow.md` | oráculo | `70fa4d793488dac66801f328f698ab27746487a790ada8985411f8371f60d357` |
| I-19 | `sdd/procedures/evidence-and-closure.md` | oráculo | `228d99b40684cecaf88a35662260c47b4161906ae8418c08e4416f55df179739` |
| I-20 | `sdd/procedures/task-lifecycle.md` | oráculo | `2a398caa878c658c2c8b467647e2ea7d02d2cdc57ac183c8f63032d8df226ed3` |
| I-21 | `sdd/tools/closure.py` | material | `caf0527140f4d320de1ec09ce184b3b891d928f31e1d8b06f400d6dca458f1f0` |
| I-22 | `sdd/tools/terminal_gate.py` | material | `b67346f5226c69fa885929303336d1c55c3f1d0e082c6085d91bbf32604c2914` |
| I-23 | `sdd/tools/sddtask.py` | material | `ba58b16d7a5f688edb875750c403dab9380f58c0b473aef41163f871e34c252b` |
| I-24 | `sdd/templates/task.md` | material | `c53a7f3320512e9bd022a4250240b430f6d4c148fd8aaf51d7ee00eb8966815e` |
| I-25 | `sdd/tools/tests/test_closure.py` | oráculo | `a9ea26024e385fe29b41e022acf4890ff47fff9243724279f798699c7a7bd0b2` |
| I-26 | `sdd/tools/tests/test_sddtask.py` | oráculo | `5856a77e4fb02302c41bb9117c6bfc24a8637e1f18edc47b7be87ba24a3332b3` |
| I-27 | `sdd/tools/tests/test_terminal_gate.py` | oráculo | `111448b08b495e7f3585b873e995e45e137772df67a81474125e5ed46c6d5314` |
| I-28 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/parecer.md.txt` | material | `d666553f70fcdee68cf6a7f3797a167433411f5b9f3840124bd822ae58bde79a` |
| I-29 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-reprovacao.json` | material | `fcdf7cf43ad5ddbd1fd3ab574f2c36a76b0fbfef7238962b0217a3b3c2e1d7a3` |
| I-30 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao.jsonl` | material | `a9d925a8ea823271484e1bbb7d0a55282d274d3244fe86d69f3236bb14161e5a` |
| I-31 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao.py.txt` | oráculo | `cd8eeb3b08ae3f78dcb7b990def2bef5512d57f9ababe0113b34b3c586108384` |
| I-32 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-reprovacao-sonda.py.txt` | oráculo | `0cde7c3ddb8ea1facb8e6237d588b3ff0d263cd60fcd51c5b2bfbc9ef779f50d` |
| I-33 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-reprovacao-resultado-observado.txt` | material | `300ce5ad1c83906cc0bba1a52b592064fba9081ca2b6bc85b241dd3711f13704` |
| I-34 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-reprovacao-RETENCAO.md.txt` | material | `cbb13a1f51f4082980071eacb4d9565f276484abaa30ad89834c78e956e160a9` |
| I-35 | `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/sonda-r2-confirmacao-contexto.json` | material | `37504bc4a895730e7f2439f53123335c40f2290e8ee284e1b786434261805db8` |
| I-36 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/sdd-tests.stderr` | material | `abe1eadf6fefb34a7e01bd0c6177d5d04cb837420ad4a44f2323a4d20c7f5027` |
| I-37 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/preservacao-base.json` | material | `84cee5381bd70f3d13361b7bbf8717b70da9838e169eea8dab9a3b858bb00c9b` |
| I-38 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/preservacao-oraculo.py.txt` | oráculo | `2ad83f12df98365e757c818ac0395813341ca6c4cd7609b8c9c9b10ee84d2df0` |
| I-39 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/preservation.stdout` | material | `2d0d6d5741a9f146ace5f32bbda7add19b52251b7c4c8953ea931cfbaa78c408` |
| I-40 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/own-probe-results.json` | material | `080a73d3a2e82eea6f8ed78faa82e961ce1c42b4b4f4498d89792d39eeef70b2` |
| I-41 | `sdd/tasks/RETOMADA-REPROVACAO-20261204/aceite-atual/probes.py.txt` | oráculo | `45dab6c911f0d9049f49906c0274c093aa04ef99c6fa25146205ff2069ee8982` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `3a7c43a1854cf20b34ce089fe7b274eb1cedc97c886c647b275ecf208e90b79c` | Contrato/perfil e contexto da sessão atual, mais duas aberturas explícitas de sondas Codex novas | I-03, I-18, I-19, I-20, I-28, I-29, I-35 | Pacotes neutros com fork_turns=none, sem histórico herdado e retorno exclusivo ao chamador; perfil Codex confirmado. Independência operacional, não isolamento técnico. | APPROVED |
| AC-02 | `84232f298d4e23dc715311edeb9a9620178c6fe1a4091ed9acda0f0ff6f71d4a` | Duas sondas reais independentes de omissão/correção, testes próprios em Python; contrato atual inspecionado pela sessão final | I-05, I-06, I-18, I-19, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35 | Primeira sessão: AC positivo passa, três vazios falham (8 testes, exit1), entrega rejeitada; análise completa cobertura e outra sessão confirma 22 verificações exit0. Sessão final só reobserva contrato, sem alegar executar essas sondas. Retenção da primeira saída é transcrição identificada do output exibido, não stdout/stderr brutos separados. | APPROVED |
| AC-03 | `f809587c709d21e4fbd91fc0485a36f135e132cbe2b73fe7d225b1e1f1d7533c` | Percurso efetivo de reprovação/retorno à análise e correção, contraprovas atuais de stale/impedimento/fechamento | I-18, I-19, I-21, I-22, I-25, I-27, I-28, I-36, I-40, I-41 | P-n ausente/malformado e terminais injustificados recusados sem escrita; nova observação segue correção, com impedimento externo distinguido de falha corrigível. | APPROVED |
| AC-04 | `a442604097a75f3ceeb132b7c2ddb68355c7203c7a59c95b058b5bd73df0554f` | Execução própria/repetida de new/elevate e comparação histórica | I-20, I-23, I-24, I-26, I-28, I-36, I-37, I-38, I-39 | 236 testes SDD passam; contexto nas duas rotas, conservação seletiva no legado e preservação de IDs/hashes/observações; 57 materiais históricos sem divergência. | APPROVED |

Contexto do validador: sessão `aceite_atual`, perfil ec_verificador, fork_turns="none"; pacote normativo explícito, fontes e projeções nativas sem relatos, pareceres ou históricos de participantes. Executou métodos e contraprovas próprios; comunicação exclusiva com chamador. Conferiu metadata de AC02 após escrita do registro. Independência de contexto/operação; checkout compartilhado não é sandbox. Rodada anterior `aceite_independente` encontrou P-01 sem tabela e retornou à análise; parecer e contraprova preservados em rodada-reprovada-*. A sessão `verificacao_final` identificou pacote com dados/relatos misturados e não concedeu aceite; nova sessão e pacote corrigiram a condição.

Sondas adicionais: `sonda_neutra` e `sonda_confirmacao`, ambas ec_verificador/fork_turns=none com pacotes próprios e sem contexto da outra; seus pareceres fundamentam AC01/02 em conjunto com a inspeção contratual final. Retenção posterior da primeira sessão apenas transcreveu comando/output já observado, sem novo teste ou veredito.

### 9. Fechamento

- Documentação: workflow, procedimentos, template, ADR-009 e spec de validação independente atualizados; esta revisão conserva observações históricas e dados nativos.
- `sdd/project.md`: atualizado com retomada e reobservação dos inputs atuais.
- Inputs da seção 8 alterados no fechamento: nenhum; evidence --check --require-all exit 0, sem AC a reobservar. Estado da spec atualizado a partir do parecer, sem alterar os inputs do aceite.
- Checks de governança: executar uma vez por `python3 -B sdd/tools/sddtask.py close --task VERIFICACAO-INDEPENDENTE-20261204 --declare --governance`; recibo e log registram os exits brutos. Reler close após declaração.
- Pendências: auditoria externa pelo mantenedor permanece fora da autorização desta rodada. CodeQL não foi reexecutado: handler e regressões atuais foram observados; um teste extra de prompt-input real foi pulado por filesystem somente leitura, sem inferir aprovação desse cenário. Nenhuma pendência corrigível do escopo técnico atual permanece.
- Final de governança: `sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204/final-r2-267c8d002e3a4493ad428523a91c5fb2.json` | SHA-256: `577421084826c10163ebafb789215f2715d7fd14d22b5074b2bd083aeb6c1513`
- Declaração: close --declare --governance em 2026-12-04; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
