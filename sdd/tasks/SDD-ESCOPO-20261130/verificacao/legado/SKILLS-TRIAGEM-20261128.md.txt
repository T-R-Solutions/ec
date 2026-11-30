# SKILLS-TRIAGEM-20261128 — Triagem e seleção de skills por assunto

- Data de abertura: 2026-11-28
- Rota: Completa — altera a triagem (escolha de rota e perfil) e gatilhos do catálogo; risco material de gates
- Revisão atual: r3
- Impacto de layout: não — ferramentas, regras e testes de governança, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — governança do processo, sem capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F3 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f3--triagem-e-skills-por-assunto),
achados A05 e A06 (parte de triagem), critérios C05 e C06. Depende de GOV-CONTRATO-20261128 (F1) para as guardas; escrita em `sdd/workflow.md` sequencial com F2. Linha de base:
[PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md). Execução por subagentes Claude
em contexto novo (resposta Q-1 do usuário).

### 1 - Objetivos

Dar à raiz uma triagem que separa risco, complexidade e capacidade, com exemplos do Ec, e um
catálogo de skills sem formulações que sugiram dispensa do SDD e com fronteiras explícitas
entre métodos próximos.

### 2 - Requisitos

- Inventário das ocorrências de formulações ambíguas (incluindo “sem SDD”) em
  `.codex/skills/`, com as confirmadas corrigidas e cada `SKILL.md` focado em método.
- Gatilhos e fronteiras explícitos no mapa de skills para os pares ambíguos nos casos de
  seleção; uma fonte para seleção por etapa.
- Triagem distingue risco da mudança (rota), complexidade da execução (esforço) e capacidade
  disponível (bloqueio), com exemplos do Ec para Consulta, Local, `Completa` normal,
  `Completa` de risco material, elevação durante a execução, layout e verificador indisponível.
- Bloqueio de revisão visual informa cedo o pré-requisito ausente e libera o trabalho
  independente.
- Casos de seleção com expectativa predefinida e revisada por contexto independente.

### 3 - Restrições

- NÃO adicionar nem remover skills, nem alterar modelo e esforço nos TOMLs.
- NÃO colocar política do projeto dentro de `SKILL.md` (GOV-04).
- NÃO usar rede, downloads, verificação completa nem commit.
- Permissões: editar `.codex/skills/*/SKILL.md` e referências, as seções Skills, Agentes e
  Triagem de `sdd/workflow.md`, testes em `tools/governance/tests/`; criar este registro e
  `sdd/tasks/SKILLS-TRIAGEM-20261128/`.

### 4 - Critérios de Aceitação

- AC-01: (C05) inventário das formulações que sugerem dispensa do SDD, antes e depois | método: busca versionada sobre `.codex/skills/` com comando e saída registrados | esperado: todas as ocorrências confirmadas corrigidas; as mantidas com motivo
- AC-02: (C05) inventário de skills e mapa de etapas preservados, cada skill com indicação técnica de uso | método: comparação antes/depois de nomes, etapas efetivas e gatilhos | esperado: mesmos nomes e etapas; gatilhos alterados listados com justificativa; `check-ox.py` exit 0
- AC-03: triagem separa risco/rota, complexidade/esforço e capacidade/bloqueio, com os sete exemplos do Ec | método: inspeção de `sdd/workflow.md` | esperado: três critérios distintos e sete exemplos enumerados; valores de modelo e esforço só nos TOMLs (teste de F1 exit 0)
- AC-04: bloqueio de revisão visual informa o pré-requisito ausente antes da etapa 1 e mantém o trabalho independente | método: inspeção do workflow e exemplo de layout | esperado: pré-requisito e retomada nomeados no exemplo
- AC-05: (C06) casos de seleção cobrindo protocolo Agent/Server, ciclo do Agent, scheduler, processo de execução, mudança de autorização, token de layout compartilhado e refatoração Vue sem impacto renderizado | método: expectativa escrita antes, revisada por contexto independente, e seleção feita por outro contexto só com o workflow e o catálogo | esperado: para os 7 casos, rota, perfil, skill primária, auxiliares e retomada registrados; divergências tratadas

### 5 - Entrega

- Arquivos/saídas: alterações nas superfícies das permissões, este registro e `sdd/tasks/SKILLS-TRIAGEM-20261128/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: as decisões Q-1 a Q-3 de [PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md#2-esclarecimentos) valem para esta task.

<!-- Rascunho do planejador para SKILLS-TRIAGEM-20261128 (F3). Seções 3–6 prontas para colar no registro; o Anexo e as Observações NÃO entram nas seções 4–5 (tabelas extras quebram o parser). -->

## 3. Especificação

Motivação: o catálogo de skills e a triagem deixam decisões à interpretação do agente. 40 `SKILL.md` terminam com “A skill funciona sem SDD”, e outras 69 ocorrências em `SKILL.md` e referências dizem que o SDD é opcional. As duas formas podem ser lidas como dispensa do fluxo. Pares de skills próximos (protocolo × ciclo do Agent, scheduler × persistência, execução × supervisão, autorização × segurança, token × CSS, Vue × design) não têm fronteira escrita no mapa. A triagem junta risco, esforço e disponibilidade do ambiente sem separá-los. Atores: raiz (triagem e seleção), orquestrador, implementador, verificador, revisor visual e mantenedor. Cenário normal: a raiz classifica o pedido pelos três eixos e escolhe a primária pelo mapa. Quando falta capacidade, a raiz informa o bloqueio na primeira resposta e segue o trabalho independente. Spec viva: NOT APPLICABLE, porque a mudança é de governança e não toca capacidade do produto (ADR-004).

- REQ-01: inventário reproduzível, antes e depois, das formulações de `.codex/skills/` que sugerem dispensa do SDD. Cada ocorrência é classificada: as confirmadas são corrigidas por texto padrão sem política do Ec (GOV-04) e as mantidas registram o motivo. Um teste permanente impede a volta das formas corrigidas.
- REQ-02: os 67 nomes, as etapas efetivas, os gatilhos do mapa e o frontmatter `name`/`description` ficam preservados. Só mudam gatilhos de pares ambíguos observados nos casos de seleção, e cada mudança é listada com justificativa. O mapa continua sendo a única fonte de seleção por etapa, agrupado por área. `check-ox.py` passa.
- REQ-03: a triagem separa três eixos. O risco da mudança decide a rota e, na Completa, o perfil do orquestrador. A complexidade da execução decide o perfil do implementador por item, sem rebaixar rota nem perfil. A capacidade disponível decide o bloqueio e a retomada. A triagem traz os sete exemplos do Ec. Modelo e esforço ficam só nos TOMLs.
- REQ-04: com impacto de layout e sem qualificação vigente do mecanismo, a raiz anota “aceite visual bloqueado” antes da etapa 1. Ela também informa ao usuário, na mesma resposta, o pré-requisito ausente e a retomada. Etapas 1–7, verificação técnica e ACs não visuais seguem.
- REQ-05: sete casos de seleção (protocolo Agent/Server, ciclo do Agent, scheduler, processo de execução, autorização, token de layout, refatoração Vue sem impacto). A expectativa é escrita antes da mudança e revisada por contexto independente. Outro contexto, que recebe só o pedido, os fatos do ambiente, o workflow e o catálogo, faz a seleção antes e depois da mudança. A comparação é determinística e cada divergência é tratada.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados:

- `SKILL.md` ou referência com “sem SDD”, “Optional SDD mapping” ou variante inglesa → classe `CORRIGIR-*` no inventário depois; o teste do mapa falha.
- Linha do inventário sem classe → `inventario.py` sai com 1.
- Etapa alterada, nome a mais ou a menos, gatilho vazio, gatilho alterado sem justificativa ou justificativa sem alteração → `catalogo.py comparar` sai com 1.
- `name` do frontmatter diferente do diretório ou `description` vazia → o teste do mapa falha.
- Triagem que repete um valor de modelo ou esforço dos TOMLs → o teste de F1 falha.
- Complexidade usada para rebaixar rota ou perfil escolhido pelo risco → texto da triagem proíbe; inspeção do AC-03 rejeita.
- Layout sem qualificação marcado NOT APPLICABLE ou bloqueio informado só no fechamento → AC-04 rejeitado.
- Seletor que teve acesso a `casos.json`, ao plano ou à rodada anterior → rodada inválida, repetida em contexto novo.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02 | `inventario.py` versionado, que usa `re` do Python sobre todos os arquivos UTF-8 de `.codex/skills/` e tem regras de classe com motivo. `substituir.py` aplica 9 pares exatos antigo→novo e falha se a contagem de arquivos diverge de 40, 1, 1, 1, 1, 1, 1, 60 e 3. O texto novo remete ao fluxo e ao registro do projeto, sem citar o Ec. `description` e corpo técnico ficam intocados | `grep` do host: neste shell `grep` é um wrapper do ugrep, que recusou uma expressão (“exceeds complexity limits”), e o resultado dependeria da ferramenta. Apagar o parágrafo perderia “auxiliares só para questão distinta” e “não amplia a autorização”. Citar `sdd/workflow.md` na skill poria política do Ec na skill (GOV-04) |
| D-02 | REQ-01, REQ-02 | Oráculo `catalogo.py` sem importar `check-ox.py` ou `sddtask.py`. Ele extrai antes e compara depois nomes, etapas expandidas por skill, gatilhos e frontmatter, usando a lista `gatilhos-alterados.json`. Um teste permanente `tools/governance/tests/test_skill_map_contract.py` cobre a árvore real e mutações. Fronteiras candidatas F-1…F-8 só entram para pares que divergiram na rodada antes ou que a revisão marcou como ambíguos. O mapa continua sendo a tabela agrupada por área com coluna Etapa | Só `check-ox.py` confere igualdade de nomes, não etapas nem gatilhos. Uma tabela nova por etapa criaria segunda fonte. Reescrever todos os gatilhos mudaria contratos sem evidência de ambiguidade |
| D-03 | REQ-03 | A `### Triagem` ganha a tabela de três eixos (pergunta → decide), a linha “item com dificuldade registrada” e uma lista de sete exemplos do Ec. A regra “risco material → `ec_orquestrador_alta`” fica preservada. Perfis aparecem só pelo nome. Nenhum valor de modelo ou esforço sai dos TOMLs | Escolher o perfil do orquestrador pela complexidade reduziria a obrigação numa Completa de risco material e baixa complexidade. Isso exige decisão própria e ADR, fora do escopo. Exemplos em `sdd/project.md` ou numa skill duplicariam o contrato (GOV-02) |
| D-04 | REQ-04 | O parágrafo de layout da `### Triagem` passa a exigir aviso ao usuário na mesma resposta, antes da etapa 1. O aviso nomeia o pré-requisito ausente e liga ao procedimento de retomada do mecanismo. O exemplo 6 nomeia pré-requisito e retomada. `### Papel revisor visual` fica intacto | Uma consulta de prontidão nova pertence a F6. Editar o Papel revisor visual mexeria no trecho da task REVISOR-VISUAL-20261127 sem necessidade. Avisar só no fechamento atrasa a decisão do mantenedor |
| D-05 | REQ-05 | `casos.json` com expectativa por caso: rota, risco, impacto, perfis, primária, auxiliares aceitas com motivo, primárias rejeitadas, bloqueio e retomada. Um revisor independente responde em `revisao-casos.md`. Seletores em contexto novo produzem `selecao-antes.json` (workflow vigente) e `selecao-depois.json` (workflow alterado). `comparar-casos.py` compara as duas rodadas com regras fixas, e cada divergência é classificada (expectativa, mapa ou seletor) | Avaliação feita pelo implementador seria circular. Uma rodada só depois não mostra se as fronteiras mudaram a seleção. Comparação manual livre não é reproduzível |

Contrato compartilhado com F1/F2: este trabalho escreve só em `## Skills` e `### Triagem` de `sdd/workflow.md` e em `.codex/skills/`. A escrita no workflow acontece depois que F2 integrar a sua. Antes de editar, registrar o sha256 da base observada; antes de gravar, conferir que ela não mudou. Formato do mapa preservado: `Skill | Área | Etapa | Usar quando`, nomes em crases separados por `<br>`, cada gatilho no formato `` `nome`: texto ``, sem `|` nem `<br>` dentro do texto.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2; pedidos realistas dos casos | Pedidos dos casos sem termos vagos e com escopo e guardrails explícitos. Questões pendentes ficam rotuladas em vez de inventadas |
| `.codex/skills/technical-documentation/SKILL.md` | planejador; itens de texto (skills e workflow) | Uma explicação canônica com links em vez de instruções duplicadas. Histórico preservado. Texto padrão que remete ao fluxo do destino |
| `.codex/skills/engineering-productivity/SKILL.md` | planejador; avaliação da seleção (C06) | Objetivo → sinal → medida: divergência por campo e por caso. Linha de base antes da mudança. Sem inferir efeito causal além dos 7 casos observados |
| `.codex/skills/software-testing/SKILL.md` | planejador; oráculos e testes de T-02, T-06, T-09, T-10 | Oráculo independente do parser de produção. Mutação controlada em cópia temporária. Distinção entre teste pulado, falho e passado |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | planejador; base observada e escrita sequencial com F2 | Cada edição presa a hash de base. Conflito em vez de sobrescrita. Avaliação de seleção registra identidade, inputs, resposta observada e oráculo |
| `.codex/skills/cicd-scheduler/SKILL.md` | planejador; expectativa S-03 e padrão do parágrafo final | Primária da reserva atômica e do fencing; PostgreSQL como mecanismo auxiliar. Confirma o parágrafo “funciona sem SDD” |
| `.codex/skills/cicd-agent-runtime/SKILL.md` | planejador; expectativa S-02 | Ciclo e capacidades locais; mensagens do protocolo pertencem a outra skill (fronteira F-2/F-3) |
| `.codex/skills/ec-agent-control-protocol/SKILL.md` | planejador; expectativa S-01 | Negociação de versão, sessão e recibos; “Skip scheduling policy and local process execution” |

ADR: NOT APPLICABLE — nenhuma skill é adicionada ou removida e nenhuma regra POL/GOV/RQ muda. A regra risco material → perfil alto fica preservada. O aviso precoce detalha a regra vigente “antes da etapa 1” do workflow (GOV-02).

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/tasks/SKILLS-TRIAGEM-20261128/inventario.py`, `inventario-antes.txt` (implementador) | — | AC-01: `python3 -I sdd/tasks/SKILLS-TRIAGEM-20261128/inventario.py . > …/inventario-antes.txt` antes de qualquer edição, exit 0 | Inventário antes versionado, com 0 `NAO-CLASSIFICADO` e classes `CORRIGIR-*` com 40, 6, 60 e 3 arquivos (contagem do planejador). Divergência é reportada antes de T-03 | `software-testing`, `workspace-integrity-engineering` |
| T-02 | D-02 | `sdd/tasks/SKILLS-TRIAGEM-20261128/catalogo.py`, `catalogo-antes.json`, `test_catalogo.py` (implementador) | — | AC-02: `catalogo.py extrair` antes de qualquer edição. `comparar` sobre a própria base sai com 0 e 67 skills. Em cópias temporárias, `test_catalogo.py` muta etapa, gatilho sem justificativa, `description`, `name` e justificativa sem alteração, e cada mutação sai com 1 | Base extraída antes da primeira edição. Etapas conferidas contra `sdd/tasks/SKILLS-CATALOGO-20261127/catalogo-antes.json`, com 0 diferenças | `software-testing`, `workspace-integrity-engineering` |
| T-03 | D-01 | Os 109 arquivos `CORRIGIR-*` de `.codex/skills/` listados em `inventario-antes.txt`; `sdd/tasks/SKILLS-TRIAGEM-20261128/substituir.py`, `inventario-depois.txt` (implementador) | T-01, T-02 | AC-01, AC-02: `substituir.py .` sai com 0 e as contagens batem; inventário depois tem 0 linhas `CORRIGIR-*` e linhas `MANTER-*` idênticas às de antes; `catalogo.py comparar` sai com 0; diff de `.codex/skills/` só nos 109 arquivos | Nenhuma formulação confirmada restante, `description` e corpo técnico intactos e as 130 linhas `MANTER-*` com o motivo registrado | `technical-documentation`, `workspace-integrity-engineering` |
| T-04 | D-05 | `sdd/tasks/SKILLS-TRIAGEM-20261128/casos.json` (orquestrador; copia a proposta do anexo) | — (antes de T-06–T-08) | AC-05: o JSON é carregado sem erro; cada um dos 7 casos tem todos os campos; os nomes de skill existem em `.codex/skills/` | Expectativa r1 versionada, com sha256 na seção 7, antes de qualquer edição do workflow | `prompt`, `software-testing` |
| T-05 | D-05 | `sdd/tasks/SKILLS-TRIAGEM-20261128/revisao-casos.md`, `selecao-antes.json` (orquestrador grava os bytes literais das respostas dos contextos novos e anota o sha256 na seção 7) | T-04 | AC-05: um revisor em contexto novo recebe `casos.json`, o workflow e o catálogo e devolve aceite ou correção por campo. Outro contexto novo recebe só pedido, fatos do ambiente, workflow vigente e catálogo, e devolve o JSON do esquema do anexo | Correções aceitas viram `casos.json` r2, com r1 preservada. Identidade do contexto, inputs com sha256 e resposta registrados. Rodada antes feita sobre o workflow anterior a T-06 | `workspace-integrity-engineering`, `engineering-productivity` |
| T-06 | D-02 | `sdd/workflow.md`, só a seção `## Skills`; `sdd/tasks/SKILLS-TRIAGEM-20261128/gatilhos-alterados.json`; `tools/governance/tests/test_skill_map_contract.py` (implementador) | T-02, T-03, T-05; escrita de F2 no workflow já integrada | AC-01, AC-02: `catalogo.py comparar catalogo-antes.json . gatilhos-alterados.json` sai com 0; o teste novo passa na árvore real e falha em cópias com “sem SDD” plantado, `name` divergente, gatilho vazio e etapa inválida; `check-ox.py --root .` sai com 0 | Fronteiras aplicadas só aos pares com divergência ou ambiguidade registrada em T-05. Cada uma tem caso, observação e texto antes/depois. Nenhuma etapa muda. Base do workflow conferida por hash | `technical-documentation`, `software-testing` |
| T-07 | D-03 | `sdd/workflow.md`, só `### Triagem`: eixos, situações e exemplos 1–5 e 7 (implementador) | T-06 (mesmo arquivo, sequencial) | AC-03: inspeção dos três eixos e dos sete exemplos enumerados; teste de F1 de modelo e esforço só nos TOMLs sai com 0; varredura dos valores lidos dos TOMLs no workflow tem 0 ocorrências | Três eixos distintos. “Complexidade não rebaixa” escrito. Sete exemplos numerados. Nomes de perfil iguais aos TOMLs instalados | `technical-documentation` |
| T-08 | D-04 | `sdd/workflow.md`, só o parágrafo de layout e o exemplo 6 de `### Triagem` (implementador) | T-07 | AC-04: inspeção de que o exemplo 6 e o parágrafo nomeiam o pré-requisito ausente e a retomada, exigem aviso na mesma resposta antes da etapa 1 e mantêm o trabalho independente; `check-ox.py` valida o link da âncora | `### Papel revisor visual` idêntico à base (sha256 do trecho) e exemplo 6 coerente com S-06 | `technical-documentation` |
| T-09 | D-05 | `sdd/tasks/SKILLS-TRIAGEM-20261128/selecao-depois.json` e `comparacao.txt` (orquestrador; o seletor é contexto novo, distinto do da rodada antes), `comparar-casos.py` (implementador) | T-06, T-07, T-08 | AC-05: `comparar-casos.py casos.json selecao-antes.json selecao-depois.json` sai com 0 quando toda divergência da rodada depois tem tratamento registrado, e com 1 numa expectativa mutada | Para os 7 casos: rota, perfil, primária, auxiliares e retomada comparados; divergências classificadas em expectativa, mapa ou seletor, com ação e sem nova edição de gatilho após a rodada depois | `engineering-productivity`, `software-testing` |
| T-10 | D-02 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-final.log` (implementador) | T-03, T-06, T-07, T-08, T-09 | AC-01, AC-02: ao final, `inventario.py .`, `catalogo.py comparar` com a lista de gatilhos, `check-ox.py --root .`, `python3 tools/governance/scripts/run-tests.py` e `skill-quick-validate.py`, cada um com exit registrado | Todos os exits registrados. Falhas alheias, como registros abertos de outras tasks, são separadas e reportadas ao orquestrador | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. GOV-04 é respeitada: o texto novo das skills remete ao fluxo do destino sem regra do Ec. GOV-02 é respeitada: a triagem e os exemplos ficam só no workflow e os valores de modelo e esforço ficam só nos TOMLs. A regra de perfil por risco material fica preservada; não há ADR.

## 7. Execução

Implementador da fase 1 (T-01–T-03, script de T-09): subagente Claude em contexto novo; logs em
`sdd/tasks/SKILLS-TRIAGEM-20261128/execucao/`. T-04, T-05 e a seleção de T-09: orquestrador,
com revisor e seletores em contextos novos distintos.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `inventario.py`, `inventario-antes.txt` | `python3 -I …/inventario.py .`; contraprovas em cópia (3 frases plantadas, uma linha MANTER removida, controle) | 0; 1, 1, 1, 1, 0 | base conferida: `git diff --stat 0d9faef -- .codex/skills` vazio; 247 linhas, 0 não classificadas; igual ao inventário de `git archive 0d9faef` |
| T-02 | `catalogo.py`, `catalogo-antes.json`, `test_catalogo.py` | `catalogo.py extrair`/`comparar`; `python3 -B -m unittest discover -s sdd/tasks/SKILLS-TRIAGEM-20261128 -p test_catalogo.py` | 0; 0 | 67 skills; 15 testes (10 mutações saem 1, 3 controles 0); cruzamento com SKILLS-CATALOGO-20261127 sem diferença |
| T-03 | 110 arquivos de 46 skills em `.codex/skills/`; `substituir.py`, `inventario-depois.txt` | `substituir.py .`; `inventario.py . --comparar inventario-antes.txt`; `catalogo.py comparar`; reversão byte a byte; `skill-quick-validate.py` nas 46 skills; `check-ox.py`; `test_rule_text_repetition.py`; `test_check_ox.py` | 0 em todos | `110 files changed, 197 insertions(+), 197 deletions(-)`; 0 linhas CORRIGIR depois; 134 linhas MANTER idênticas; `name`/`description`, etapas e gatilhos inalterados |
| T-04 | `casos.json` (r1) | carga do JSON e campos dos 7 casos | 0 | sha256 `145da9244f2fe983bc47354421c76bb9775a93d97b3ec51968eab315af1159f5`, gravado antes de qualquer edição do workflow |
| T-05 | `revisao-casos.md.txt`, `casos-r2.json`, `selecao-antes.json` | revisão por contexto novo (workflow de `0d9faef`); seleção às cegas por outro contexto novo com `pedidos.json` sem expectativa | — | revisão: S-01, S-03, S-04, S-07 aceitos; S-02, S-05, S-06 corrigidos (perguntas GOV-09 e impacto de layout real); r2 sha256 `c72083b4bdcd6357597055ebee2bcd35dc0c3fa8b10f208776326eb8b7d4cdec`; seleção antes sha256 `fe37b24e60b1efa5984d466289943268e6b90142f2fbd30e4ace95ba8ff7317a` |
| T-09 (script) | `comparar-casos.py` | testes em cópia temporária: tratamento que cobre, expectativa mutada (3), tratamento incompleto, obsoleto, sem marca visual, malformado | 0; 1; 1; 1; 1; 2 | sobre r2 × seleção antes, sem tratamento: exit 1 com 9 divergências (bloqueio/retomada em S-01, S-03, S-04, S-05; auxiliar fora das aceitas em S-02 e S-05) |
| T-06 | `sdd/workflow.md` (`## Skills`), `gatilhos-alterados.json`, `tools/governance/tests/test_skill_map_contract.py` | `catalogo.py comparar catalogo-antes.json . gatilhos-alterados.json`; variantes sem lista, entrada faltante, justificativa sem alteração; `python3 -B -m unittest tools/governance/tests/test_skill_map_contract.py -v`; cópias com uma mutação cada | 0; 1, 1, 1; 0; controle 0, mutações 1 | 2 gatilhos alterados (`cicd-agent-runtime` por S-02, `css-layout-engineering` por S-06); etapas inalteradas; 13 testes; logs `execucao/fase2-*` |
| T-07 | `sdd/workflow.md` (`### Triagem`) | testes de governança (106), `check-ox.py`, `validate.py --root .` | 0; 0; 0 | eixos risco → rota e orquestrador, complexidade → implementador por item, capacidade → bloqueio; sete exemplos; linha de risco material preservada; nenhum valor de modelo ou esforço |
| T-08 | `sdd/workflow.md` (parágrafo de layout e exemplo 6 de `### Triagem`) | sha256 de `### Papel revisor visual` antes e depois; `check-ox.py` (âncora `README.md#autoridade-e-retomada-real`) | igual; 0 | `d3f5d9f6a2940c5e77550cdfb9c25f790c185e3deaf6e307ac89675005f442d1` nos dois; aviso na mesma resposta antes da etapa 1; trabalho independente mantido |
| T-09 | `selecao-depois.json`, `tratamento.txt`, `comparacao.txt` | seleção às cegas por contexto novo sobre cópia congelada das regras (workflow sha256 `6581dec5…`); `python3 -I comparar-casos.py casos-r2.json selecao-antes.json selecao-depois.json --tratamento tratamento.txt` | 0 | antes 9 divergências, depois 8: S-02 deixou a auxiliar fora das aceitas e S-06 passou à primária `design-system` (gatilhos alterados); as 8 restantes (perguntas GOV-09 em S-01, S-03, S-04, S-05 e auxiliar `http-api-contracts` em S-05) tratadas como lacuna da expectativa |

Falhas e tentativas abandonadas: desvio aceito pelo orquestrador — a regra
`optional bridge|bridge is optional` encontrou `cicd-release-and-deployment/references/implementation-details.md:51`
com o mesmo sentido do banner; corrigido como CORRIGIR-REF-PONTE (110 arquivos em vez de 109).
Classe nova MANTER-SDD-EXIGIDO para a frase que afirma o fluxo (“unsafe without SDD review”).
Fase 2 (T-06–T-08) por outro subagente em contexto novo, depois da integração de SDD-FECHAMENTO-20261128. Desvio: no teste permanente, “gatilho sem justificativa” virou gatilho vazio ou ausente; a justificativa de gatilho alterado é conferida por `catalogo.py comparar` desta task, para não amarrar mudanças futuras do mapa à base desta task.

## 8. Validação

Conferência de impacto de layout (verificador): consideradas `.codex/skills/` (110 arquivos `.md`,
só texto), `sdd/workflow.md` e um teste Python; `git diff 0d9faef -- application` vazio. Sem
superfície renderizada; “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac01-grep-atual.txt` | material | `c0ea4e7c246e3171b4ee95a233f965b5d511270924c447d80ac59d4f9facd9cb` |
| I-02 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac01-test-skill-map.log` | oráculo | `b641001fb73ef7aaa5b41915876ed8fcff0e1fad00da7311c1b176b4b03e63fb` |
| I-03 | `sdd/tasks/SKILLS-TRIAGEM-20261128/inventario-depois.txt` | material | `5fd22bd0249fbae3a04771918c326fdcd747410faec9c35626f377bf75a406fa` |
| I-04 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac01-mutacoes-guarda.log` | oráculo | `9b9cd532857880b35a6669d2a30d2b9356b17b448e356a880b7bef55899b9dab` |
| I-05 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac02-comparacao-propria.log` | oráculo | `b908aa0b66a6348a8d0909e7f5f120e7282f59020591b5c7339d877051a75ba6` |
| I-06 | `sdd/tasks/SKILLS-TRIAGEM-20261128/gatilhos-alterados.json` | configuração | `d8742ff9aced91e93c3aacd700547b4a37dc4af288615db7d376397fd44f0e13` |
| I-07 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac02-check-ox.log` | oráculo | `d0d4150a251c8b8b22833843b794d5d61e9fbc6583fb70f5f81467e7d5127b7b` |
| I-08 | `sdd/workflow.md` | material | `07e67a29bfbf936a79aec0ea3c8422de948c02c128bb8486dc666640913a3665` |
| I-09 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac03-test-instruction-contracts.log` | oráculo | `2eaa7f3270092d55d40ad3a8dc8b8fc6303b3e0e98352279a47201cd7ffb2883` |
| I-10 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac03-triagem.diff` | material | `6ccc376dd55deb35e778ffdcb088a4f68463c79933b952eb4a3264f62dd4cedd` |
| I-11 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/revvis-atual.md.txt` | material | `d3f5d9f6a2940c5e77550cdfb9c25f790c185e3deaf6e307ac89675005f442d1` |
| I-12 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/revvis-base.md.txt` | oráculo | `d3f5d9f6a2940c5e77550cdfb9c25f790c185e3deaf6e307ac89675005f442d1` |
| I-13 | `sdd/tasks/SKILLS-TRIAGEM-20261128/casos-r2.json` | oráculo | `c72083b4bdcd6357597055ebee2bcd35dc0c3fa8b10f208776326eb8b7d4cdec` |
| I-14 | `sdd/tasks/SKILLS-TRIAGEM-20261128/selecao-antes.json` | material | `fe37b24e60b1efa5984d466289943268e6b90142f2fbd30e4ace95ba8ff7317a` |
| I-15 | `sdd/tasks/SKILLS-TRIAGEM-20261128/selecao-depois.json` | material | `659f2e0bab76c530eff7324427f3ec5c2f2ecd3ad2f0bf5f9ff25562a7fbe6c9` |
| I-16 | `sdd/tasks/SKILLS-TRIAGEM-20261128/tratamento.txt` | configuração | `3ec899228614dc3ae3e756927d565374139e4942dcd2467f96390e577ae6e11a` |
| I-17 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao/ac05-comparar-casos.log` | oráculo | `a737bed3829af1fdf87a60f20dceded219417772fce0de363b75d43f2d97e8e2` |
| I-18 | `sdd/tasks/SKILLS-TRIAGEM-20261128/revisao-casos.md.txt` | configuração | `420360e782df550d097485177d29124c4da25a51b5bd10f8181a5eef98d68740` |
| I-19 | `sdd/workflow.md` | material | `1221b178d3af86dccfe219f9051a63c68d860aa7eba479dc2324a435e3f39bcd` |
| I-20 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-ac02-comparacao-propria.txt` | oráculo | `d43b7427e9415620dc438551745b1667bd9fc662e9730953046272f2e239d7f0` |
| I-21 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-ac02-catalogo-comparar.txt` | oráculo | `2a1b4e833a2aa6f84c8f48de049709a7c5dbbdfbc9296cfa04e89d0bf0911579` |
| I-22 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-run-test_skill_map_contract.txt` | oráculo | `35a82c6b7afa998a1b36465768d765ceb96d2c5e8ce46f2e5a614355530fce93` |
| I-23 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-check-ox-copia-base-registros.txt` | oráculo | `a90b175bac2a5144fa70928d9b12974a7830ffb8255117cc51599e2155157cfb` |
| I-24 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-secoes-cmp.txt` | oráculo | `89d45e9ab7163de74b7b93effa399ed80edb3d0baec2a2145eac2023bc15cfea` |
| I-25 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-triagem.diff` | material | `6ccc376dd55deb35e778ffdcb088a4f68463c79933b952eb4a3264f62dd4cedd` |
| I-26 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-run-test_instruction_contracts.txt` | oráculo | `64c6f172f48feaebd1e52b74a30c6fe860dce067b3273d16346ccda1d719abdd` |
| I-27 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/r2-ac03-valores-toml.txt` | oráculo | `c055434b11dc2b7269e777d097cb82fa089495aef0b35103e52decad16bdda29` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `fdb4a21d9f0d8b6525c714186c35574b30860c7335606b1c147c319aae88ac03` | GNU grep próprio, PT e EN, na base e na árvore atual; diff das skills; leitura de 12 arquivos alterados; inventário reexecutado; reversão de 5 arquivos para a base contra o teste | I-01, I-02, I-03, I-04 | base 202 ocorrências, atual 94; nenhuma restante sugere dispensa do fluxo (domínio técnico, proveniência, “unsafe without SDD review” afirma o fluxo); diff só com os 9 pares do texto padrão (197+/197−); amostra só com método (GOV-04); teste 13/13; reversão faz falhar; inventário igual ao registrado | APPROVED |
| AC-05 | `3db5b3c11318e952c3cd036a7b092098886f1683b35b167961386e59afaf3bde` | leitura de r1, r2, revisão e seleções; diff r1→r2 contra a revisão; reexecução de `comparar-casos.py` com tratamento; 5 mutações próprias; fatos das perguntas GOV-09 conferidos no código | I-13, I-14, I-15, I-16, I-17, I-18 | 7 casos; r2 aplica exatamente a revisão; seletores sem acesso à expectativa (escolhas fora dela); exit 0 com saída igual a `comparacao.txt`, mutações exit 1; as 8 divergências tratadas são perguntas GOV-09 fundadas em fatos e uma auxiliar legítima; rota, perfil e primária dos 7 casos conformes | APPROVED |
| AC-02 | `f9c0b135b9e62c83de63460d85c63dd08591644b56ff7e58b13c8032da23661a` | reobservação após a correção do passo 3 da etapa 9: `ac02_comparar.py` base × atual; `catalogo.py comparar` com lista real, vazia, sem css e antes × base; `extrair` do atual × workflow anterior à correção; `test_skill_map_contract.py`; `check-ox.py` em cópia com só os hashes stale renovados | I-06, I-19, I-20, I-21, I-22, I-23 | 67 = 67 skills, frontmatter idêntico; só 2 gatilhos mudaram, diferenças iguais às da observação anterior (cmp 0); `comparar` 0/1/1/0; `extrair` igual ao anterior; 13/13; cópia PASS exit 0 (raiz real só com falhas stale, renovadas nesta gravação) | APPROVED |
| AC-03 | `a4b573bb143ccd963c9c9b6417a513631c5666a33b2d06bccb9e2ea6fe636ae2` | `cmp` de `## Skills` e `### Triagem` antes × depois da correção; diff de Triagem base × atual contra o observado antes; `test_instruction_contracts.py`; busca dos valores de modelo e esforço dos TOMLs | I-19, I-24, I-25, I-26, I-27 | seções iguais byte a byte; diff de Triagem igual ao anterior (cmp 0); 7/7 ok; 0 ocorrências dos 5 valores | APPROVED |
| AC-04 | `a57be59e14843d67e07d77e084cc5dfc3b1a3d967f3fb09ac140de7afc0a6677` | `cmp` de `### Papel revisor visual` antes × depois e contra o registrado; parágrafo de layout e exemplo 6 dentro de `### Triagem`, igual byte a byte | I-11, I-12, I-19, I-24 | papel do revisor idêntico (cmp 0 nos três confrontos); Triagem inalterada pela correção | APPROVED |

Lacunas registradas pelo verificador (não reprovam): a guarda de `test_skill_map_contract.py`
detecta só as formas corrigidas (variantes como “O SDD é opcional” passam); os exemplos 3, 4 e 6
da Triagem reproduzem S-02, S-01 e S-06, então a rodada depois não é independente dos casos;
o comparador não detecta sub-seleção de auxiliares (S-03, S-04, S-05 perderam auxiliares aceitas);
`tratamento.txt` anuncia uma r3 da expectativa que não foi criada, e a expectativa de bloqueio null
de S-01, S-03 e S-04 foi tratada depois de ver o resultado; o snapshot do seletor incluía
`application/` além das fontes listadas no REQ-05.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação.

Reobservação de AC-02, AC-03 e AC-04 por outro subagente em contexto novo (verificador independente), depois da rodada de correção de SDD-FECHAMENTO-20261128 (T-12) que alterou só o passo 3 de `### 9. Fechar`; logs em `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-r2/`.

### Observações substituídas na reobservação de 2026-11-28 (obsoletas)

Motivo: I-08 (`sdd/workflow.md`) mudou na correção T-12 de SDD-FECHAMENTO-20261128; observações substituídas pelas de I-19.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `f9c0b135b9e62c83de63460d85c63dd08591644b56ff7e58b13c8032da23661a` | script próprio base × atual (diretórios, frontmatter byte a byte, área, etapa, gatilho); `catalogo.py comparar` com lista real, vazia e incompleta; `check-ox.py` | I-05, I-06, I-07, I-08 | 67 skills nos dois lados, frontmatter idêntico, etapas e áreas iguais; só 2 gatilhos mudaram e batem com a lista justificada; lista vazia ou incompleta sai 1; `check-ox.py` exit 0 | APPROVED |
| AC-03 | `a4b573bb143ccd963c9c9b6417a513631c5666a33b2d06bccb9e2ea6fe636ae2` | leitura e diff de `### Triagem` contra a base; `test_instruction_contracts.py`; busca dos valores de modelo e esforço lidos dos TOMLs | I-08, I-09, I-10 | três eixos distintos; “complexidade não rebaixa”; sete exemplos numerados; linha de risco material idêntica à base; 7 testes passam; 0 ocorrências dos 5 valores dos TOMLs no workflow | APPROVED |
| AC-04 | `a57be59e14843d67e07d77e084cc5dfc3b1a3d967f3fb09ac140de7afc0a6677` | leitura do parágrafo de layout e do exemplo 6; `cmp` de `### Papel revisor visual` entre base e atual | I-08, I-11, I-12 | aviso na mesma resposta antes da etapa 1; pré-requisito ausente e retomada nomeados com link existente; trabalho independente mantido; papel do revisor idêntico | APPROVED |

## 9. Fechamento

- Documentação: `sdd/workflow.md` (`## Skills` e `### Triagem`) e 110 arquivos em `.codex/skills/`.
- `sdd/project.md`: sem mudança — governança local; sem capacidade, escopo ou permissão nova.
- Inputs da seção 8 alterados no fechamento: I-08 (`sdd/workflow.md`) mudou na correção T-12 de SDD-FECHAMENTO-20261128; AC-02, AC-03 e AC-04 reobservados (I-19–I-27).
- Checks de governança: `python3 -B sdd/tools/validate.py --root .` exit 0, `python3 -B tools/governance/scripts/check-ox.py` exit 0 e `python3 -B tools/governance/scripts/run-tests.py` exit 0 (444 testes), na raiz do checkout efetivo (log em `sdd/tasks/GOV-CONTRATO-20261128/fechamento-checks.txt`); `evidence --check --require-all` exit 0; `close --declare --governance` e `close` registrados na resposta da sessão.
- Pendências: auditoria independente → toda task fechada aguarda parecer externo → o mantenedor prepara o pacote pelo kit e encaminha a cópia `.review.md` da task; commit → sem pedido explícito nesta sessão → pedir e seguir `commit-governance` depois do parecer; guarda de `test_skill_map_contract.py` → detecta só as formas corrigidas (“O SDD é opcional” passa) → ampliar os padrões numa task de continuação; expectativa dos casos → `tratamento.txt` anuncia uma r3 não criada e aceitou perguntas GOV-09 depois do resultado; exemplos 3, 4 e 6 da Triagem reproduzem S-02, S-01 e S-06; o comparador não detecta sub-seleção de auxiliares → nova rodada com casos fora dos sete e expectativa r3 revisada antes; GOV-04 → `commit-governance` e seções “Aplicação no Ec” trazem fatos do Ec dentro de skills → decisão do mantenedor (ADR se mudar).
- Estado final: concluída

## Revisão r2 — 2026-11-28

Motivo: a revisão r2 de SDD-FECHAMENTO-20261128 (achados do usuário em 2026-11-28) reescreveu os
passos 2–4 de `### 9. Fechar`; `sdd/workflow.md` é input dos ACs abaixo, que ficam a reobservar
(GOV-03). Sem mudança de critério, plano ou implementação desta task.

### 8. Validação

Conferência de impacto de layout (verificador): ferramentas Python de `sdd/tools`, testes, `sdd/workflow.md` (só a etapa 9 mudou) e o guia Markdown; nenhuma superfície renderizada. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-28 | `sdd/workflow.md` | material | `91f99e5ce16b06173d4a345b6b6edd02ef65efd0ef232b771665419077e22ef1` |
| I-29 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/sk-ac02-catalogo-comparar.log` | oráculo | `aae18ecd6fb6fbe3918b9bcb0a06fe2e1493da4a3f44a6ba29661456cd486762` |
| I-30 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/sk-ac02-comparacao-propria.log` | oráculo | `4745ee0a4294f72798fadb64e089e3268f47c92989a348bba4f1116217ec3140` |
| I-31 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/run-test_skill_map_contract.log` | oráculo | `bcdfc46099751be118c0ba774f81fd8f9c2898635a0e388fb2608aa55bd3430b` |
| I-32 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/check-ox-classificacao-copia.log` | oráculo | `db21dd239c15be1b8839164ef871f8477acc000db8fda6e6ae617714cc113b2d` |
| I-33 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/sk-secoes-cmp.log` | oráculo | `0d24dd2dd9f7b64833b83cb5194b3686ddab14417a1d901c8cbcc5546561abce` |
| I-34 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/triagem.diff` | material | `6ccc376dd55deb35e778ffdcb088a4f68463c79933b952eb4a3264f62dd4cedd` |
| I-35 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/run-test_instruction_contracts.log` | oráculo | `5bdc3bfbd37dbc7e2b966499a8565b1552d7aa655daebc13634c34d0313ef38c` |
| I-36 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/sk-ac03-valores-toml.log` | oráculo | `f133d4492ab9116d67006c7cf7edecd79c1953c31812f309b50b838584720b7b` |
| I-37 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2/sk-ac03-ac04-inspecao.log` | oráculo | `1af8affd5c03408ace0d760481677a1d5fd7378109a7e261058ab643135979c0` |
| I-38 | `sdd/workflow.md` | material | `cea4cac116c8008352510bd6aa2b8dbe478a4be3e9875bea0a2992774ecd03a8` |
| I-39 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/sk-secoes-cmp.log` | oráculo | `aed69d3a30a8ca34ed06c4ffec97e3751091453809dba2be8f805c224ae94d3e` |
| I-40 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/sk-ac02-catalogo-comparar.log` | oráculo | `1cf7abc0cf00f52b961fd55ec78bc85f58c742f582d54294722ea7efb455802a` |
| I-41 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/sk-ac02-comparacao-propria.log` | oráculo | `4709dcc7906417ca642dc926ed0404aca2187cf27be2564d39e2170366feac41` |
| I-42 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/run-test_skill_map_contract.log` | oráculo | `16872253d58223a8f30721069ecf1baa865ce5dd92ed30b25b23152533ae5f55` |
| I-43 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/check-ox-classificacao-copia.log` | oráculo | `3ec96cc413fe60e4bf291d199f952c9240a23abbf27b0280ce7eb241dc41778d` |
| I-44 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/sk-ac03-valores-toml.log` | oráculo | `f133d4492ab9116d67006c7cf7edecd79c1953c31812f309b50b838584720b7b` |
| I-45 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/sk-ac03-ac04-inspecao.log` | oráculo | `7d7378a34acc9b61acf5fa4de0232fcc2b4133f6eb3d7699f0b93dfdf43dd3dc` |
| I-46 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/run-test_instruction_contracts.log` | oráculo | `c2e9dd6804b554d9bb9797ec8ffbb8190f4ecee8ae261a3b1606e11ab4bd7a81` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `f9c0b135b9e62c83de63460d85c63dd08591644b56ff7e58b13c8032da23661a` | `cmp` de `## Skills` anterior × atual; `catalogo.py comparar` com contraprovas; `ac02_comparar.py`; `test_skill_map_contract.py`; `check-ox.py` em cópia | I-06, I-38, I-39, I-40, I-41, I-42, I-43 | seção igual byte a byte; 0 diferenças; listas vazia e sem css saem 1; 67 skills iguais; 13/13; cópia exit 0 | APPROVED |
| AC-03 | `a4b573bb143ccd963c9c9b6417a513631c5666a33b2d06bccb9e2ea6fe636ae2` | `cmp` de `### Triagem`; valores dos TOMLs no workflow; `test_instruction_contracts.py` | I-38, I-39, I-44, I-45, I-46 | igual byte a byte; três critérios e sete exemplos; 0 ocorrências; 7/7 | APPROVED |
| AC-04 | `a57be59e14843d67e07d77e084cc5dfc3b1a3d967f3fb09ac140de7afc0a6677` | `cmp` de `### Papel revisor visual` anterior × atual e base × atual; inspeção do exemplo 6 | I-11, I-12, I-38, I-39, I-45 | igual byte a byte; exemplo 6 nomeia pré-requisito e retomada | APPROVED |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r2.

Segunda rodada da r2: nova observação por outro subagente em contexto novo, depois que SDD-FECHAMENTO-20261128 alterou de novo `closure.py` e os passos 2–4 de `### 9. Fechar`; logs em `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r2b/`.

#### Observações substituídas na segunda rodada da r2 (obsoletas)

Motivo: `sdd/tools/closure.py` e `sdd/workflow.md` mudaram na segunda rodada da r2 de SDD-FECHAMENTO-20261128.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `f9c0b135b9e62c83de63460d85c63dd08591644b56ff7e58b13c8032da23661a` | `catalogo.py comparar` (lista real, vazia, sem css, antes × base); `extrair` atual × anterior; `ac02_comparar.py`; `test_skill_map_contract.py`; `check-ox.py` em cópia | I-06, I-28, I-29, I-30, I-31, I-32 | `comparar` 0/1/1/0; `extrair` igual ao anterior; 67 = 67 skills; diferenças iguais às anteriores; 13/13; cópia exit 0 | APPROVED |
| AC-03 | `a4b573bb143ccd963c9c9b6417a513631c5666a33b2d06bccb9e2ea6fe636ae2` | `cmp` de `## Skills` e `### Triagem` anterior × atual; diff de Triagem base × atual; `test_instruction_contracts.py`; valores dos TOMLs | I-28, I-33, I-34, I-35, I-36 | seções iguais byte a byte (único hunk na etapa 9); diff de Triagem igual ao anterior; 7/7; 0 ocorrências | APPROVED |
| AC-04 | `a57be59e14843d67e07d77e084cc5dfc3b1a3d967f3fb09ac140de7afc0a6677` | `cmp` de `### Papel revisor visual` anterior × atual, base × atual e contra os registrados; leitura do exemplo 6 | I-11, I-12, I-28, I-33, I-37 | cmp 0 nos quatro confrontos; exemplo 6 nomeia pré-requisito e retomada | APPROVED |

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da última observação.
- Pendências: AC-02, AC-03 e AC-04 reobservados duas vezes na r2 (só a etapa 9 do workflow mudou); pendências da r1 mantidas; auditoria independente → aguarda parecer externo.
- Declaração: close --declare --governance em 2026-11-28; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

## Revisão r3 — 2026-11-28

Motivo: a revisão r3 de SDD-FECHAMENTO-20261128 (pedido do usuário em 2026-11-28) alterou
`sdd/tools/sddtask.py` e `sdd/tools/closure.py` (input ilegível vira diagnóstico) e o passo 4 de
`### 9. Fechar` (limite do recibo); os ACs que citam esses arquivos ficam a reobservar (GOV-03).
Sem mudança de critério, plano ou implementação desta task.

### 8. Validação

Conferência de impacto de layout (verificador): a r3 de SDD-FECHAMENTO-20261128 tocou só ferramentas Python, testes e o passo 4 de `sdd/workflow.md`; nenhuma superfície renderizada. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-47 | `sdd/workflow.md` | material | `6b995a984f3ea90b8140ee0678d5a170ea5e3d58c0d0080aa8331751bd1a575a` |
| I-48 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/sk-ac02-catalogo-comparar.log` | oráculo | `060dd1b6b9e88d60beec4930b562cb75b010e8e31f59bdedefa0b9a00c042418` |
| I-49 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/sk-ac02-comparacao-propria.log` | oráculo | `7767d122265362b498047663b12e9e94db7251a4f1d6832e2be60e00dca10d5a` |
| I-50 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/sk-secoes-cmp.log` | oráculo | `557ae0429d6ab2e80a3b2febc87b8182bfd09b20acae3284814fb5ccacba3f45` |
| I-51 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/run-test_skill_map_contract.log` | oráculo | `0928cf1766c2429a89191c218a9ac997719e0ff42fbde8c8e9f38b391e72d64d` |
| I-52 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/sk-ac03-valores-toml.log` | oráculo | `f133d4492ab9116d67006c7cf7edecd79c1953c31812f309b50b838584720b7b` |
| I-53 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/sk-ac03-ac04-inspecao.log` | oráculo | `304ad3de91b553cb446ea364f0d3be46c284d0893d22cd64bbe256b8170db1bb` |
| I-54 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/run-test_instruction_contracts.log` | oráculo | `03a9a5e2aa954cc6706c1b135875f15c5550bb35420d27cb6b46955dda4d0834` |
| I-55 | `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/check-ox-classificacao-copia.log` | oráculo | `84a554848ed7736ccfd21b618c2edbb22efc24c2c305cabc3cf8bafcb14d65e7` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `f9c0b135b9e62c83de63460d85c63dd08591644b56ff7e58b13c8032da23661a` | `catalogo.py comparar` (real, vazio, sem css, base) e `extrair`; `ac02_comparar.py`; `test_skill_map_contract.py`; `check-ox.py` em cópia | I-06, I-47, I-48, I-49, I-50, I-51, I-55 | 0/1/1/0; extração igual à anterior; 67 skills, só os 2 gatilhos justificados diferem; `## Skills` igual byte a byte; 13 OK; cópia exit 0 | APPROVED |
| AC-03 | `a4b573bb143ccd963c9c9b6417a513631c5666a33b2d06bccb9e2ea6fe636ae2` | `cmp` de `### Triagem`; valores dos TOMLs no workflow; `test_instruction_contracts.py` | I-47, I-50, I-52, I-53, I-54 | igual byte a byte; três critérios e sete exemplos; 0 ocorrências; 7 OK | APPROVED |
| AC-04 | `a57be59e14843d67e07d77e084cc5dfc3b1a3d967f3fb09ac140de7afc0a6677` | `cmp` de `### Papel revisor visual` anterior e base contra o atual; inspeção do exemplo 6 | I-11, I-12, I-47, I-50, I-53 | cmp 0 nos dois sentidos; pré-requisito e retomada nomeados | APPROVED |

Logs em `sdd/tasks/SKILLS-TRIAGEM-20261128/verificacao-revisao-r3/`. Lacuna registrada pelo verificador: numa cópia, `close --declare --governance` aceitou o registro só com os hashes antigos renovados, sem reobservação; a ferramenta não distingue renovação de hash de observação nova (pendência de SDD-FECHAMENTO-20261128).

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r3. Workflow anterior reconstruído retirando só a frase r3 do passo 4 (sha256 igual ao input registrado antes); contraprovas de código por mutantes próprios.

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da observação r3.
- Pendências: as da r1 e da r2, mais a lacuna registrada na r3 (renovação de hash não se distingue de observação nova); auditoria independente → aguarda parecer externo.
- Declaração: close --declare --governance em 2026-11-28; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

