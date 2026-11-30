# SDD-ESCOPO-20261130 — Fechamento por inventário normativo de entrada

- Data de abertura: 2026-11-30
- Rota: Completa — muda a decisão do gate de fechamento e sua persistência
- Revisão atual: r2
- Base de governança: `sdd/tasks/SDD-ESCOPO-20261130/base-r1.json` | SHA-256: `7974841909b289dc288570db0332b4e9e8b376568f41fba778ac32c4fbc81872`
- Impacto de layout: não — ferramentas e registros de governança sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): `sdd/specs/fechamento-por-inventario.md`
- Estado: concluída

## 1. Prompt

Pedido original (literal): "efetue o planejamento e execução dos 5 itens". Continuação autorizada: "continue mesmo sem o parecer do f2".

### 1 - Objetivos

Vincular o fechamento à árvore normativa observada desde a abertura da task, preservando trabalho de outros autores e a auditoria externa pendente.

### 2 - Requisitos

- Capturar inventário normativo antes de editar, incluindo arquivos não rastreados.
- Detectar adição, remoção e alteração omitidas da seção 7 e exigir governança.
- Preservar bases e snapshots finais por revisão e a leitura dos registros anteriores.
- Recusar instabilidade durante checks sem sobrescrever o trabalho concorrente.

### 3 - Restrições

- NÃO preparar pacote de auditoria, emitir parecer externo, baixar dependências, publicar ou criar commits.
- Permissões: edição e testes locais offline do escopo; verificação de produto não autorizada.
- Preservar a política D-14, o gate visual, as observações históricas e as mudanças preexistentes.
- Fonte de permissões em AGENTS.md; integridade e evidência em POL-05/POL-06/POL-10 da constituição.

### 4 - Critérios de Aceitação

- AC-01: Abertura captura base normativa antes de editar | método: new e falhas injetadas | esperado: manifesto com tipo, modo e hash; repetição preserva os bytes
- AC-02: Mudança normativa omitida exige governança e reconciliação | método: adicionar, remover e alterar arquivos em fixtures pela CLI close | esperado: exit não zero aponta omissão; declaração exige --governance
- AC-03: Alterações preexistentes e concorrentes são preservadas | método: fixture com 141 alterações anteriores e mutação durante checks | esperado: só delta posterior é atribuído ao intervalo; corrida recusa sem sobrescrever terceiro
- AC-04: Manifestos inválidos e caminhos impróprios são recusados | método: mutar digest, schema, links e simular leitura instável | esperado: diagnóstico e exit não zero sem seguir destino externo
- AC-05: Registros legados e revisões mantêm validade delimitada | método: reler registros existentes e abrir revisão pela CLI | esperado: legado reconhecido por identidade; revisão nova exige base e preserva histórico
- AC-06: Snapshot final vincula o fechamento à árvore observada | método: declarar, reler e alterar norma depois de fechar | esperado: releitura aceita snapshot original, pede retomada de caminho desta revisão e informa mudança alheia
- AC-07: Exit bruto dos checks mantém a decisão D-14 | método: runner falso com outra task em andamento e exit não zero | esperado: declaração recusada e origem identificada
- AC-08: Integração local preserva os gates e a adoção própria | método: matriz, testes focados, validate.py, check-ox.py e runner de governança | esperado: exits zero no checkout efetivo e base pré-implementação preservada

### 5 - Entrega

- Arquivos/saídas: módulo de inventário, integração na CLI e no gate, testes, workflow, template, spec e evidência por AC.
- Regra de conclusão: AC-01 a AC-08 APPROVED ou NOT APPLICABLE com fundamento, evidência atual, etapa 9 e releitura do fechamento com exit 0. Auditoria externa permanece pendente conforme workflow.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Pode seguir sem o parecer externo de F2? | "continue mesmo sem o parecer do f2" | todas |
| Q-2 | Qual base identifica mudanças de uma task em árvore compartilhada? | Inventário com hash das superfícies normativas coletado no início e guardado no registro, conforme correção do usuário | AC-01, AC-03 |

SUPOSIÇÃO: o escopo inicial conserva GOVERNANCE_SURFACES e exclui sdd/tasks. A coleta observada em /tmp foi anterior à primeira edição; o checkout estava limpo em 8b5f0b5. Concorrência posterior exige reconciliação, sem atribuição automática de autor.

## 3. Especificação

Motivação: a guarda atual usa só os caminhos declarados pelo executor, permitindo omissão na tabela.

- REQ-01: Capturar base antes da primeira edição e recuperá-la sem sobrescrever arquivos existentes.
- AC-01 → REQ-01
- REQ-02: Confrontar delta normativo com a seção 7 e exigir os checks de governança.
- AC-02 → REQ-02
- REQ-03: Distinguir bytes de entrada e detectar instabilidade posterior durante o fechamento.
- AC-03 → REQ-03
- REQ-04: Validar integridade, contenção de caminhos e leitura estável dos inventários.
- AC-04 → REQ-04
- REQ-05: Preservar leitura legada e exigir base por nova revisão.
- AC-05 → REQ-05
- REQ-06: Vincular declaração a snapshot final preservado e detectar drift posterior.
- AC-06 → REQ-06
- REQ-07: Manter a política de exit bruto de todos os checks.
- AC-07 → REQ-07
- REQ-08: Documentar o contrato e verificar a integração e a própria adoção.
- AC-08 → REQ-08

Cenários rejeitados: mudança omitida; inventário adulterado; leitura fora da raiz; mutação durante checks; base refeita para absorver divergência; revisão sem nova base.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-04 | Manifesto por revisão com entradas ordenadas tipo/modo/hash e caminhos contidos | Git diff isolado não identifica bytes preexistentes não commitados |
| D-02 | REQ-02, REQ-03, REQ-06 | Delta efetivo confrontado com declaração, snapshots antes/depois dos checks e final preservado | Confiar só na tabela deixa omissões invisíveis |
| D-03 | REQ-05 | Legado delimitado por identidade observada; revisão nova abre base antes de editar | Corte apenas por data permite retroagir identificador |
| D-04 | REQ-07, REQ-08 | Preservar D-14, executar integração e documentar limites de autenticidade e concorrência | Recibo textual e hashes locais não demonstram execução protegida |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | entrada | critérios e escopo |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | inventário e concorrência | base observada e recuperação |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | fechamento | critérios e inputs do veredito |
| `.codex/skills/software-evolution/SKILL.md` | migração | leitura legada e revisão |
| `.codex/skills/software-testing/SKILL.md` | verificação | oráculos e contraprovas |

ADR: NOT APPLICABLE — implementação de POL-05/POL-06 e fechamento existente, preservando políticas vigentes.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | sdd/tools/governance_inventory.py e testes (implementador) | — | AC-01, AC-04: captura, contenção e recuperação | casos rejeitados detectados | `workspace-integrity-engineering` |
| T-02 | D-02 | sdd/tools/closure.py, sddtask.py e testes (implementador) | T-01 | AC-02, AC-03, AC-06: omissão, 141 preexistentes e corridas | gates e snapshots vinculados | `autonomous-verification-engineering` |
| T-03 | D-03 | validador, CLI, legado e testes (implementador) | T-01, T-02 | AC-05: legado e nova revisão | histórico preservado e nova base exigida | `software-evolution` |
| T-04 | D-04 | workflow, template e spec (orquestrador); testes (implementador) | T-01, T-02, T-03 | AC-07, AC-08: D-14, integração e adoção | métodos executados e documentados | `software-testing` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task SDD-ESCOPO-20261130 --matrix`): exit 0 antes da implementação; oito caminhos REQ → D → T → AC.

Conflitos com POL/GOV/RQ: nenhum. Recibo segue registro operacional, sem alegação de autenticação. O ambiente conserva seus limites.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tools/governance_inventory.py`, `sdd/tools/tests/test_governance_inventory.py` | 21 testes focados de inventário; log verificacao/implementacao-focados.log | 0 | captura, caminhos e adoção |
| T-02 | `sdd/tools/closure.py`, `sdd/tools/sddtask.py`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_sddtask.py` | suíte SDD, 186 testes; log verificacao/implementacao-sdd.log | 0 | delta vigente, estabilidade e snapshots |
| T-03 | `sdd/tools/governance_legacy.json`, `sdd/tools/validate.py` | suíte SDD e regressão de fechamento legado em prosa | 0 | identidade congelada; revisão atualizada atomicamente |
| T-04 | `sdd/workflow.md`, `sdd/templates/task.md`, `sdd/specs/fechamento-por-inventario.md`, `sdd/specs/README.md` | matriz de oito REQ; validação independente e três checks efetivos na etapa 8, todos exit 0 | 0 | contrato documentado; project sob responsabilidade da raiz no item 4 |

Base pré-implementação em `sdd/tasks/SDD-ESCOPO-20261130/base-pre-implementacao.json`, 863 entradas, SHA-256 e45131fd5f2f72dd7d79d6fdbc74d4b8aefd492e6254c6243bd4238a70cc4ae7. Coleta em /tmp antes de abrir este registro. Adoção em `base-r1.json` preservou as 863 entradas e acrescentou apenas roots/exclusions do schema v1; a base não foi recapturada.

Falhas e tentativas abandonadas: sete fixtures antigas precisaram capturar bases; revisão inicial apontou declaração histórica usada na camada nova e diretórios sem limite de componente. A inspeção da raiz encontrou migração do legado visual com fechamento em prosa e metadado de revisão desatualizado; ambos ganharam correção e regressão antes do aceite. Nenhuma base foi refeita para absorver divergência.

## 8. Validação

Conferência de impacto de layout: ferramentas Python, workflow e registros sem alteração de interface do produto.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tools/governance_inventory.py` | material | `7c03f9ac5bf82d99df48fbafb45af5c9ac04861ccc75d2e8fe2aa6d88cde91c4` |
| I-02 | `sdd/tools/sddtask.py` | material | `7c67cf6852d593379b4a5de9c581c08d07212321f7bd2c28e1200313ad5a5677` |
| I-03 | `sdd/tools/closure.py` | material | `105f636c1a33adde5326353dbd1cafd191465cdb96c53fcbf1a9f9c435940920` |
| I-04 | `sdd/tools/validate.py` | material | `3befb79fc4fd1d2379548ea6467dbbfab9a9cc6e7a3bf5f1036e682e0b5c082d` |
| I-05 | `sdd/tools/governance_legacy.json` | configuração | `8f120e8c8e5b89b4c44434de9c23fa039bb36de60d956816317a9898eab490ec` |
| I-06 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/independent_probe_initial.py.txt` | oráculo | `a3ea98dd31ea10aff0fd5b8fc974f6e7cf5c457b99f9f4d3ae20157b24ad8286` |
| I-07 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/independent-cli.log` | oráculo | `a75b33e365b2cd3301169ff01c93c3a382449098e1d4410693322a7dfbf1c35a` |
| I-08 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/independent_probe.py.txt` | oráculo | `fc457df31bf83f220c871190ca3edd96589ca7d9a7e95e0096f25820036b6370` |
| I-09 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legacy-migration.log` | oráculo | `3f285cc1cfb18e4fb509172a3da0d72aae8279852973f599e1a9ece1c9c509db` |
| I-10 | `sdd/tools/tests/test_governance_inventory.py` | oráculo | `35c84936c24321ec54413120eef9e0181275b2d9c2fb2ced319123ab3930bedb` |
| I-11 | `sdd/tools/tests/test_closure.py` | oráculo | `79897ac21a8d0ef9058fa10b487f022d061a20b9e3714f7da87f50e7fd7060e9` |
| I-12 | `sdd/tools/tests/test_sddtask.py` | oráculo | `622aa6bc3add740d770aa3139473e414f415e1711e018e91f20e7c6f15499491` |
| I-13 | `sdd/tools/tests/test_validate.py` | oráculo | `91117fcfa626be21e1dbbf0748799e2c23636758603acf7a796a47896ffccac8` |
| I-14 | `sdd/tasks/SDD-ESCOPO-20261130/base-r1.json` | material | `7974841909b289dc288570db0332b4e9e8b376568f41fba778ac32c4fbc81872` |
| I-15 | `sdd/tasks/SDD-ESCOPO-20261130/base-pre-implementacao.json` | material | `e45131fd5f2f72dd7d79d6fdbc74d4b8aefd492e6254c6243bd4238a70cc4ae7` |
| I-16 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/base_adoption.py.txt` | oráculo | `1ba21ae218639efb67192206cb702e4157b0bebb1d06c7c58d5d3aa5cdeb2a8f` |
| I-17 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/base-adoption.log` | oráculo | `cbe27c1f738e0e2dba27865773d024e3695083efe90353a480af3ddbe7e85fe8` |
| I-18 | `sdd/workflow.md` | material | `fe1ab72093952b2684531002c8469a0411358f8442152ad7354880b6451c6d83` |
| I-19 | `sdd/templates/task.md` | material | `d6439af7180b18a95cb31133c20255cd4868290a8dddb5ef75cc90bbb0a9503b` |
| I-20 | `sdd/specs/fechamento-por-inventario.md` | material | `b472407175c2075f168bc4c9a6490874e7635ad4f25dd59655864eccc810f9af` |
| I-21 | `sdd/specs/README.md` | material | `758cea8b7ce0c5c88fe22b70dc3cf977354c6d9b1fcd5e9c889ff6507635c08c` |
| I-22 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/runner-governanca.log` | oráculo | `7a0963173101d5cb8bbf19308b893bec49654d67301af3bd0c53d4c30a55658d` |
| I-23 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/validate.log` | oráculo | `98141862418f3043f6d44c2ad8ca0bc06a099d4e1b80f1d28ad9667ca55c0ee9` |
| I-24 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/check-ox.log` | oráculo | `d0d4150a251c8b8b22833843b794d5d61e9fbc6583fb70f5f81467e7d5127b7b` |
| I-25 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/matriz.log` | oráculo | `27924449847b4777957399df492d0e9c8d0ad617a9581072ee3289503760603b` |
| I-26 | `tools/governance/scripts/check-ox.py` | oráculo | `21341c6e519f575f58ee0f807eb5a18de0239bc12b641abc1a843a1e95465124` |
| I-27 | `tools/governance/scripts/run-tests.py` | oráculo | `614ff9470c1fe02ee23147cc287c113b5344bc27376f17c2b387687f711789c4` |
| I-28 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/relatorio.md` | oráculo | `999990dc9445f70ca6f6e6e562184e7a664ed016b63eb7ac30aa9d010889a9e5` |
| I-29 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/ADOCAO-SDD-20261126.md.txt` | material | `b71bd42ca2050e30a00cebfaa5bb575419939a85b588ad7d8d478d4efd8ba6e7` |
| I-30 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/AUDITORIA-KIT-20261128.md.txt` | material | `8868266ceafe9d5b54846c90f7e23f7af5f92c2eafc0a85d18df9fe224d10d68` |
| I-31 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/GOV-CONTRATO-20261128.md.txt` | material | `daa274efbf5df2c7e027c5bb049c481b72103d2211fd8187afb8d86e43ce90a5` |
| I-32 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/PILOTO-FLUXO-SDD-20261128.md.txt` | material | `53b2eb2280b2467f26ee91ebbbb32f7e7d1e8c51d4d56f4f663f1407be97eaa3` |
| I-33 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/PLANO-FLUXO-SDD-20261128.md.txt` | material | `9806bf6d27485f66da8da47a349f9dd6ec857e9656fe8b2211d73ec3ddbd55a5` |
| I-34 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/REVISOR-VISUAL-20261127.md.txt` | material | `03c072d7cd8fdb61f088517bed1d609cb29b70bc006289013687bc3638886c31` |
| I-35 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/SDD-EVIDENCIA-20261128.md.txt` | material | `9b5472a12108b3284b133a10a47ffbce95ae0f79f4f70f20113c3ded53405e58` |
| I-36 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/SDD-FECHAMENTO-20261128.md.txt` | material | `5d3ec9f05c970d5294e4e5fd2238d88955bb0c78701e7e3559b12ef5e6884bb1` |
| I-37 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/SKILLS-CATALOGO-20261127.md.txt` | material | `a2eac99f6a8ebfbc049c4b2ac09401f9aa4098b0dd453fa588de89c5859da15e` |
| I-38 | `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/SKILLS-TRIAGEM-20261128.md.txt` | material | `7a19f80f72b474e705964d39dced1c9a87ec0ce36bf25cb4a14bf60dce047706` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `40f51b3024ae41882b62d39edac5c4a96ab432b2e3a6df3edbc586a4d50edc13` | CLI new; repetição e falha após salvar base | I-01, I-02, I-06, I-07, I-10, I-13, I-28 | Captura tipo/modo/conteúdo/link; repetição e falha preservam base/registro; órfão identificado | APPROVED |
| AC-02 | `f93d4cbcb3beb0bdff253c8019c296ce13f3448d4bbc446e8d1a2c125485decc` | CLI close em add/remove/change, com e sem governance; limite de diretório | I-01, I-03, I-06, I-07, I-10, I-13, I-28 | Seis omissões recusadas exit 1; reconciliação ainda exige governance; caminho declarado fecha exit 0 | APPROVED |
| AC-03 | `7a4daab08a6c167233e62c401a18d7ff60d24c7459ab9d98dd24376da9f5112c` | Fixture de 141 mudanças anteriores; mutação durante checks e persistência | I-01, I-03, I-06, I-07, I-10, I-11, I-22, I-28 | Delta só posterior; 141 bytes anteriores preservados; corridas recusam e mantêm conteúdo concorrente | APPROVED |
| AC-04 | `542959b7b10fd70a47844ea9e432199847b8d796f6085da3b9e0cd9eef86f290` | CLI e injeção em os.open: digest/schema/traversal/JSON/link/FIFO/scans | I-01, I-04, I-06, I-07, I-10, I-13, I-28 | Seis manifestos inválidos recusados; FIFO não bloqueou, symlink não foi seguido e scan divergente recusou | APPROVED |
| AC-05 | `2ec8414342bd32bf0ee9ec01ca613b06469b6c2f416828e1426035d01d6df1dd` | Migração CLI, identidade de 10 legados, visual r3 para r4, omissão r2 | I-01, I-02, I-04, I-05, I-06, I-07, I-08, I-09, I-13, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-37, I-38 | Identidades exatas reconhecidas; byte extra negado; base/histórico preservados, metadado rN atualizado; r1 não cobre omissão r2 | APPROVED |
| AC-06 | `046c97a06d29a82b22d39ccb55ce5d51a088eb2d5a7e259746410d920a3b2adf` | CLI declarar/reler; mutar norma própria/alheia e input de AC | I-01, I-03, I-06, I-07, I-10, I-11, I-13, I-28 | Snapshot preservado; original exit 0, drift próprio exit 1, alheio INFO exit 0; input alterado ainda falha | APPROVED |
| AC-07 | `a0b124cf9dd4da9953dd0e42d5159e68ce49349f64d5606d9014fb4dfafc08cc` | Checks controlados exits 7/9/11 e controle negativo de mascaramento em cópia | I-03, I-06, I-07, I-11, I-13, I-28 | Todos exits brutos recusam declaração e identificam origem; oráculo detectou defeito deliberado | APPROVED |
| AC-08 | `516e7c8dbc700f57b8698f016359bf5962746d98359044207712546450e20c5c` | Matriz, adoção863, inspeção docs e três checks reais no checkout | I-01, I-02, I-03, I-04, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-27, I-28 | Oito caminhos da matriz; 863 entries idênticas; validate/check-ox exit 0; runner 492 testes, zero falhas/erros, 1 skip de prompt-input por readonly; exit 0 | APPROVED |

Contexto do validador: `/root/inventario_gate/verificador`, perfil `ec_verificador`, contexto novo sem histórico herdado e separado do implementador. Relatório em `verificacao/relatorio.md`; não é o auditor externo. Impacto sem layout confirmado contra o código efetivo. O skip do prompt-input limita a observação do ambiente e não comprova carregamento real de perfis.

## 9. Fechamento

- Documentação: workflow, template, spec e índice atualizados com o contrato de inventário e seus limites.
- `sdd/project.md`: item 4 sob responsabilidade da raiz após esta entrega.
- Inputs da seção 8 alterados no fechamento: nenhum previsto; conferir pelo comando de evidência e pela captura de estabilidade.
- Checks de governança: validate.py, check-ox.py e run-tests.py com exit 0 na árvore efetiva pela verificação independente; a declaração canônica registra os três exits no recibo abaixo.
- Pendências: auditoria externa pelo mantenedor; não preparada nesta task. Parecer de F2 segue pendente por autorização explícita do usuário para prosseguir.
- Final de governança: `sdd/tasks/SDD-ESCOPO-20261130/final-r1-fc9b6090cf5e43d99ce9adedaaf80fef.json` | SHA-256: `fa3c77cd59531a9bbafd9f8ab6befb60565519f97095674bb72873f5c1c78ac2`
- Declaração: close --declare --governance em 2026-11-30; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

## Revisão r2 — 2026-11-30

Motivo: Fixar a fixture de identidade legada após a retomada visual r4.

- Base de governança: `sdd/tasks/SDD-ESCOPO-20261130/base-r2.json` | SHA-256: `b75e1279dfef586503c94e7bbbe69aa65176bd4bed0a7113826500d16ad72cc3`

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-03 | `sdd/tools/tests/test_governance_inventory.py` | suíte focada de inventário | 0 | 21 testes; usar a fixture do corte congelado para reconhecer legado após abrir nova revisão |

A primeira declaração do catálogo encontrou uma falha desse teste após a r4 do registro visual
atualizar o cabeçalho. A correção usa as cópias arquivadas e preserva o teste negativo com
sufixo de revisão. O código do gate e os hashes de corte continuam iguais.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-39 | `sdd/tools/tests/test_governance_inventory.py` | oráculo | `d2c57ea208efe30588a38ecbabf60ae2001ce690cb10e46dfcc2a348f4d1abb2` |
| I-40 | `sdd/tasks/SDD-ESCOPO-20261130/r2/fixture-legada.log` | oráculo | `2abfc90042276f5a52f8f3c990aedf6d3ccf885cebca20cbb59042fea083d4c6` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `40f51b3024ae41882b62d39edac5c4a96ab432b2e3a6df3edbc586a4d50edc13` | CLI new; repetição e falha após salvar base | I-01, I-02, I-06, I-07, I-39, I-13, I-28, I-40 | Captura tipo/modo/conteúdo/link; repetição e falha preservam base/registro; órfão identificado A suíte focada passou com a fixture congelada. | APPROVED |
| AC-02 | `f93d4cbcb3beb0bdff253c8019c296ce13f3448d4bbc446e8d1a2c125485decc` | CLI close em add/remove/change, com e sem governance; limite de diretório | I-01, I-03, I-06, I-07, I-39, I-13, I-28, I-40 | Seis omissões recusadas exit 1; reconciliação ainda exige governance; caminho declarado fecha exit 0 A suíte focada passou com a fixture congelada. | APPROVED |
| AC-03 | `7a4daab08a6c167233e62c401a18d7ff60d24c7459ab9d98dd24376da9f5112c` | Fixture de 141 mudanças anteriores; mutação durante checks e persistência | I-01, I-03, I-06, I-07, I-39, I-11, I-22, I-28, I-40 | Delta só posterior; 141 bytes anteriores preservados; corridas recusam e mantêm conteúdo concorrente A suíte focada passou com a fixture congelada. | APPROVED |
| AC-04 | `542959b7b10fd70a47844ea9e432199847b8d796f6085da3b9e0cd9eef86f290` | CLI e injeção em os.open: digest/schema/traversal/JSON/link/FIFO/scans | I-01, I-04, I-06, I-07, I-39, I-13, I-28, I-40 | Seis manifestos inválidos recusados; FIFO não bloqueou, symlink não foi seguido e scan divergente recusou A suíte focada passou com a fixture congelada. | APPROVED |
| AC-06 | `046c97a06d29a82b22d39ccb55ce5d51a088eb2d5a7e259746410d920a3b2adf` | CLI declarar/reler; mutar norma própria/alheia e input de AC | I-01, I-03, I-06, I-07, I-39, I-11, I-13, I-28, I-40 | Snapshot preservado; original exit 0, drift próprio exit 1, alheio INFO exit 0; input alterado ainda falha A suíte focada passou com a fixture congelada. | APPROVED |
| AC-08 | `516e7c8dbc700f57b8698f016359bf5962746d98359044207712546450e20c5c` | Matriz, adoção863, inspeção docs e três checks reais no checkout | I-01, I-02, I-03, I-04, I-39, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-27, I-28, I-40 | Oito caminhos da matriz; 863 entries idênticas; validate/check-ox exit 0; runner 492 testes, zero falhas/erros, 1 skip de prompt-input por readonly; exit 0 A suíte focada passou com a fixture congelada. | APPROVED |

### 9. Fechamento

- Documentação: a regressão e a correção foram registradas nesta revisão.
- `sdd/project.md`: sem mudança desta revisão.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: declaração canônica da r2.
- Pendências: auditoria externa permanece pendente.
- Final de governança: `sdd/tasks/SDD-ESCOPO-20261130/final-r2-7f6108fc77084eae832cd15c3385d9f5.json` | SHA-256: `2b84a0320bc0e184ed7d52e4773eccd686d603ef5841d8f93c34f04d328c9bbc`
- Declaração: close --declare --governance em 2026-11-30; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
