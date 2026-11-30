# SDD-CATALOGO-20261130 — Consulta e avaliação do catálogo de skills

- Data de abertura: 2026-11-30
- Rota: Local — edição reversível com contrato preservado
- Revisão atual: r1
- Impacto de layout: não — alteração documental de governança
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — apresentação e referências com o contrato preservado
- Estado: concluída
- Base de governança: `sdd/tasks/SDD-CATALOGO-20261130/base-r1.json` | SHA-256: `b484815a76d85683e4533f176d53f197334fb069fb1ff9cc5f3a72557d80e4c2`

## 1. Prompt

Pedido original (literal): "efetue o planejamento e execução dos 5 itens".
Continuação autorizada: "continue mesmo sem o parecer do f2".

### 1 - Objetivos

Facilitar a consulta ao catálogo e observar a seleção com casos inéditos.

### 2 - Requisitos

- Gerar a visão com uma linha por skill da tabela canônica, com área, etapa e gatilho preservados. Referenciar a estrutura atual do projeto na skill de commits.

### 3 - Restrições

- Preservar os estados, permissões, política de auditoria e contrato de seleção.
- Permissões: edição e verificações locais. Auditoria externa, downloads, commit e suíte de produto não incluídos.

### 4 - Critérios de Aceitação

- AC-01: a visão exibe uma linha por skill e preserva as regras | método: comparar a saída da visão com a conversão de referência e rodar as mutações do contrato | esperado: 67 nomes, áreas, etapas e gatilhos idênticos, e testes passam.
- AC-02: a skill de commits referencia a estrutura vigente | método: validação da skill e inspeção da mudança | esperado: referência a project.md e descoberta dinâmica da raiz, com a autorização e a receita existentes preservadas.
- AC-03: escolhas observadas correspondem à referência fixada antes do ensaio | método: comparar seis casos inéditos em contexto novo e observar o perfil normal no caso N3 | esperado: rota, perfil, layout, primária, auxiliares indispensáveis e retomada conferidos, sem divergência.

### 5 - Entrega

- Arquivos/saídas: `tools/governance/scripts/skills-view.py`, `.codex/skills/commit-governance/SKILL.md`, `docs/README.md` e evidências da task.
- Regra de conclusão: os ACs obrigatórios ficam APPROVED, hashes atuais e releitura do fechamento exit 0.

## 2. Esclarecimentos

A execução segue mesmo com o parecer F2 pendente. AC-06 visual continua separado da edição.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | tornar os critérios observáveis | condição de entrega |
| `.codex/skills/technical-documentation/SKILL.md` | catálogo canônico | consulta por área sem duplicar política |
| `.codex/skills/engineering-productivity/SKILL.md` | avaliação de escolha | limites da observação e critérios congelados |

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `tools/governance/scripts/skills-view.py`, `.codex/skills/commit-governance/SKILL.md`, `docs/README.md` | igualdade semântica, suite do mapa, validação da skill e ensaio cego | 0 | resultado observado nos artefatos da etapa 8 |
| T-02 | `sdd/tools/tests/test_governance_inventory.py` | reexecução da suíte focada em sdd/tools | 0 | fixture lega-se ao corte congelado; correção registrada na r2 de SDD-ESCOPO-20261130 |

A primeira declaração detectou a regressão de fixture após a abertura da r4 visual. Este
caminho ocorreu dentro do intervalo do catálogo e consta da seção 7 para delimitar a diferença.
A task SDD-ESCOPO-20261130 r2 registra a correção e sua evidência de 21 testes.

## 8. Validação

Conferência de impacto de layout: não. A edição altera referência e apresentação de documentação de governança. Aplicação e composições renderizadas permanecem fora do escopo.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/workflow.md` | material | `fe1ab72093952b2684531002c8469a0411358f8442152ad7354880b6451c6d83` |
| I-02 | derivado `secao:Skills` de I-01 | material | `90a900613dfb83441f93d45d39b963eedd272d8f3aec1db25e40cc3a27a2d5bf` |
| I-03 | `.codex/skills/commit-governance/SKILL.md` | material | `23f16b86026d0be6ba7e3366d397f848df0aee6ead41c321db379eb07c8edcbc` |
| I-04 | `sdd/tasks/SDD-CATALOGO-20261130/checks.log` | oráculo | `efd706fea28d19fa238e8cb5be5904519fce08dd24ab32452f0cd8057fa47d74` |
| I-05 | `sdd/tasks/SDD-CATALOGO-20261130/casos-catalogo.json` | material | `4a0d22391982d54661d5c3bcb6314b6dc36033c5ccfab6f7292f9bad7ee30706` |
| I-06 | `sdd/tasks/SDD-CATALOGO-20261130/oraculo-catalogo.json` | oráculo | `afb5705a7325138bed9e1f6c2c7c80701a47ef54c55965f079c20f6f2bccf470` |
| I-07 | `sdd/tasks/SDD-CATALOGO-20261130/resposta-cega-catalogo.json` | material | `82c3e4a6f7ad23f0afb388f02cfefd4e8fd49d5deca4f2c9d22ea709248905f9` |
| I-08 | `sdd/tasks/SDD-CATALOGO-20261130/piloto-normal.md.txt` | material | `af1a7b5d0d5c561bde997dec594d3978acbcfa5dd7fef9385c9b692fef48227a` |
| I-09 | `sdd/tasks/SDD-CATALOGO-20261130/comparacao.log` | oráculo | `6d89b997be71f33e7104c7775226fb8d56a0bbcc8d008eaf8bb093767ac7b89f` |
| I-10 | `tools/governance/scripts/skills-view.py` | material | `74a05781286facf24f756aa75c5a0ea453b589cb5474b8d56f1695d1d8e026ea` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `7934b245addee4a8a2b7cb28a3f484218a49f89f6530d7d782c72b1b0b0bd6a3` | conversão semântica e mutações do teste do mapa | I-02, I-04, I-10 | 67 linhas com áreas, etapas e gatilhos idênticos ao início; 13 testes passaram | APPROVED |
| AC-02 | `cfc82497fca3bd161c26d0e8c290d7712fba39a245cfe9de3db7ca45f82a2e8f` | validação da skill e inspeção focada do diff | I-03, I-04 | link para a estrutura vigente; comando de descoberta e regras de autorização preservados | APPROVED |
| AC-03 | `45c742794b13153dd3f2e88ac8408de06f37247050328a2492a9f94f31349dbd` | comparação dos casos versionados e ensaio do orquestrador normal | I-05, I-06, I-07, I-08, I-09 | seis casos sem divergência nos campos avaliados; perfil normal observado no planejamento de N3, sem teste de produto | APPROVED |

## 9. Fechamento

- Documentação: `tools/governance/scripts/skills-view.py`, `.codex/skills/commit-governance/SKILL.md`, `docs/README.md`.
- `sdd/project.md`: sem mudança nesta task. A seção Skills é a referência canônica.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: usar a declaração canônica.
- Pendências: auditoria independente posterior conforme workflow.
- Final de governança: `sdd/tasks/SDD-CATALOGO-20261130/final-r1-18c7fa5b7b0846209a07a0346e609ab3.json` | SHA-256: `b2396ab3a69c72b2eca3a1ce6360207eec21a7a2fa4d190a5287ef24c82b6f98`
- Declaração: close --declare --governance em 2026-11-30; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
