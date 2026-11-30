# GOV-CONTRATO-20261128 — Contrato executável das instruções, perfis e fontes canônicas

- Data de abertura: 2026-11-28
- Rota: Completa — altera gates de governança (etapa 9 e suíte de checks); risco material de evidência/gates
- Revisão atual: r3
- Impacto de layout: não — testes e regras de governança, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — governança do processo, sem capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F1 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f1--proteger-instruções-perfis-e-fontes-canônicas),
achados A01 e A02, critérios C01 e C02. Linha de base: [PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md).
Execução por subagentes Claude em contexto novo; perfis Codex não são carregados nesta sessão
(resposta Q-1 do usuário).

### 1 - Objetivos

Dar ao mantenedor uma suíte que falhe quando as ligações entre `AGENTS.md`, `.codex/config.toml`,
`.codex/agents/*.toml`, papéis e âncoras do workflow, templates e parser divergirem, e uma
etapa 9 que exija o checker de governança sobre o checkout efetivo quando a governança muda.

### 2 - Requisitos

- Portar para o Ec, com fixtures próprias, as asserções de `test_instruction_routes.py` do Ox
  (`f38a31c`) aplicáveis: TOMLs válidos, nomes de perfil exatos, âncoras existentes, modelo e
  esforço só nos TOMLs, ligação de `AGENTS.md` à triagem, ordem `--write` antes de
  `--check --require-all` na etapa 8, tabelas do template reconhecidas pelo parser e receita
  de `verificação completa` sem segundo dono.
- Testes por mutação em cópias temporárias: catálogo, link, âncora, TOML/nome de perfil,
  ordem de escrita e conferência, tabela obrigatória substituída.
- Teste de carregamento das instruções pelo Codex CLI instalado, sem chamada de modelo.
- Etapa 9 do workflow exige `check-ox.py` sobre o checkout efetivo quando a task muda
  autoridades, catálogo, perfis, templates ou checks; `run-tests.py` reporta exit e escopo.

### 3 - Restrições

- NÃO alterar regras de rota, perfis (modelo e esforço), catálogo, estados de evidência nem
  a receita da verificação completa e suas permissões.
- NÃO congelar redação: asserções por estrutura (campos, âncoras, posições), não por frase.
- NÃO usar rede, downloads, verificação completa nem chamada de modelo; Codex CLI só em
  subcomando local de renderização.
- Permissões: editar `tools/governance/`, `sdd/tools/tests/` e o trecho de fechamento de
  `sdd/workflow.md`; criar este registro e `sdd/tasks/GOV-CONTRATO-20261128/`.

### 4 - Critérios de Aceitação

- AC-01: (C01) mutações isoladas em cópia temporária quebrando catálogo de skills, link local, âncora e TOML ou nome de perfil | método: rodar os testes novos; reverter a asserção de cada caso e observar a falha | esperado: cada mutação é rejeitada pelo check responsável (exit 1 ou falha do teste) e a cópia sem mutação passa
- AC-02: (C01) etapa 9 exige `check-ox.py` no checkout efetivo para mudança de governança e há execução registrada sobre a árvore real | método: inspeção de `sdd/workflow.md` e do log versionado da execução | esperado: regra na etapa 9 com o escopo das superfícies; log com exit 0 do checker na raiz real
- AC-03: (C02) inversão de `--write`/`--check --require-all` na etapa 8 e substituição de tabela obrigatória do template por outra incompatível | método: testes por mutação em cópia temporária | esperado: a suíte falha em cada regressão e passa na cópia sem mutação
- AC-04: (C02) ligação entre `AGENTS.md`, `config.toml`, perfis, papéis e âncoras | método: testes estruturais e teste de carregamento via `codex debug prompt-input` | esperado: testes passam no checkout; o prompt renderizado contém `AGENTS.md` e as instruções da raiz; sem CLI, o teste é pulado com motivo
- AC-05: runner de governança seleciona os testes novos e reporta exit e escopo | método: `run-tests.py` e inspeção da saída | esperado: os testes novos executados; exit 0; escopo (grupos e contagem) reportado
- AC-06: receita e permissões de `verificação completa` preservadas | método: `git diff` de `AGENTS.md` e teste que lê a receita como argv | esperado: `AGENTS.md` sem mudança; teste confirma `TOOLBOX_BIN` absoluto, `TOOLBOX_SELINUX_LABEL=shared` e `scripts/automate.sh run --scope complete`

### 5 - Entrega

- Arquivos/saídas: testes e fixtures em `tools/governance/tests/`, ajustes em
  `tools/governance/scripts/run-tests.py` se necessários, trecho da etapa 9 de
  `sdd/workflow.md`, este registro e `sdd/tasks/GOV-CONTRATO-20261128/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: as decisões Q-1 a Q-3 de [PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md#2-esclarecimentos) valem para esta task.

SUPOSIÇÃO: `codex debug prompt-input` (codex-cli 0.171.0) renderiza o prompt localmente; não há prova de ausência de rede nesse subcomando, por isso o teste não depende dele para passar (pula quando indisponível).

## 3. Especificação

Motivação: os achados A01 e A02 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f1--proteger-instruções-perfis-e-fontes-canônicas)
mostram que as ligações entre `AGENTS.md`, `.codex/config.toml`, `.codex/agents/*.toml`, papéis e
âncoras do workflow, template e parser podem divergir sem que nenhum teste falhe. Os testes do
`check-ox.py` usam apenas fixtures sintéticas, e a etapa 9 não nomeia o checker. Atores: o
mantenedor e a raiz/orquestrador que fecham tasks de governança. Também entra o Codex CLI
instalado, que carrega as instruções. Cenário normal: no checkout íntegro, a suíte e o
`check-ox.py` passam; numa cópia com uma ligação quebrada, o check responsável aponta a
quebra exata.

- REQ-01: Numa cópia temporária do checkout efetivo, cada mutação isolada do C01 é rejeitada pelo check responsável: entrada de catálogo de skills, link local, âncora, TOML inválido ou nome de perfil divergente. O check responsável é `skill_errors`, `link_errors` ou a CLI do `check-ox.py` (exit 1), ou uma função de contrato. A mesma cópia sem mutação não produz o erro esperado.
- REQ-02: A etapa 9 de `sdd/workflow.md` exige `check-ox.py`, além de `validate.py --root .` e `run-tests.py`, na raiz do checkout efetivo quando a task muda autoridades, perfis e skills, templates ou checks. Um teste de contrato falha se a etapa 9 deixar de citar os três comandos. Há uma execução registrada do checker sobre a árvore real.
- REQ-03: A suíte verifica, por estrutura, três pontos: a etapa 8 cita `--write` antes de `--check --require-all`; `--write` só aparece na etapa 8 entre os arquivos normativos e TOMLs; toda linha com `validate.py` e `--task` tem `--matrix`. Verifica também que as tabelas do template de task são as que `sddtask.parse` e `validate.STAGE_TABLES` leem. A inversão da sequência e a substituição de tabela obrigatória, feitas em cópia, fazem a suíte falhar.
- REQ-04: Testes estruturais no checkout confirmam seis pontos. Os TOMLs são válidos. `name` é igual ao nome do arquivo e há campos obrigatórios. As âncoras citadas por `config.toml` e pelos perfis existem no workflow. Os perfis `ec_*` da seção Agentes são exatamente os instalados. Modelo e esforço só aparecem nos TOMLs, e os perfis não têm comando. `AGENTS.md` liga o workflow e `#triagem`. Não há trecho de 8 palavras repetido entre arquivos normativos, com links e código inline tratados como referência. O teste de carregamento via `codex debug prompt-input` roda num namespace sem rede e confirma que o prompt renderizado contém `AGENTS.md`, as `developer_instructions` da raiz, os perfis (com modelo e esforço de cada TOML) e o catálogo instalado. Sem CLI ou sem namespace, o teste é pulado com motivo.
- REQ-05: `run-tests.py` descobre os testes novos e imprime, ao final, o escopo e o resultado. O escopo traz o grupo, a contagem por diretório descoberto, os selecionados por grupo fast/integration e os testes pulados com motivo. O resultado traz executados, falhas, erros e o exit.
- REQ-06: A receita da `verificação completa` lida como argv (shlex do bloco `bash` da seção de `AGENTS.md`) tem env exatamente `TOOLBOX_BIN` (absoluto) e `TOOLBOX_SELINUX_LABEL=shared`, e argv `bash scripts/automate.sh run --scope complete`. O comando tem um único dono: nenhum outro arquivo normativo, TOML ou `commit-governance` contém `automate.sh run`, e o ramo **Sim** da skill aponta para `AGENTS.md`, para a seção da receita e para `scripts/README.md`. `AGENTS.md` não muda.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06

Cenários rejeitados:

- Skill nova em `.codex/skills/` sem linha no catálogo: `skill_errors` e a CLI reportam `Skill not mapped …: <nome>`, com exit 1.
- Link de `AGENTS.md` para `sdd/workflow.md#triagem-x`, ou heading `### Triagem` renomeado: `link_errors` reporta `Broken/escaping link: AGENTS.md: …`.
- TOML de perfil com sintaxe inválida: o erro `TOML inválido` é reportado e os demais checks não abortam.
- `name` ≠ arquivo, ou perfil renomeado sem atualizar a seção Agentes: há erro de nome.
- Âncora inexistente em `developer_instructions`: há erro de âncora.
- Comando (`*.py`, `--flag`, `python3`) num perfil: há erro de procedimento fora do workflow.
- Valor de modelo ou de esforço num arquivo normativo: há erro de fonte única.
- Etapa 8 com `--check --require-all` antes de `--write`, ou `--write` fora da etapa 8: há erro.
- Template com a tabela `Item`, `Input` ou `SKILL.md` substituída, ou sem a coluna `Skill`: há erro.
- Etapa 9 sem `check-ox.py`: há erro.
- Frase de 8 palavras copiada entre arquivos normativos: falha que pede revisão editorial, mas a repetição de um link ou de um título de coluna não falha.
- Receita sem `TOOLBOX_BIN`, com `TOOLBOX_BIN` relativo, ou copiada para outro arquivo normativo: há erro.
- Codex CLI ausente, `unshare -rn` indisponível, timeout ou exit ≠ 0: o teste é pulado com o motivo, nunca aprovado em silêncio.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-02 | Reescrever só o item 2 de `### 9. Fechar`. O item passa a listar as superfícies (autoridades, perfis e skills, templates, checks) e a exigir `check-ox.py` com `validate.py --root .` e `run-tests.py` na raiz do checkout efetivo. O log do checker na árvore real fica em `sdd/tasks/GOV-CONTRATO-20261128/` | Etapa ou item novo, descartado porque aumenta o contrato além do mínimo (GOV-02). Confiar no `RealRepositoryTests`, que já roda o checker dentro do `run-tests.py`, descartado porque a regra continuaria implícita (A02) |
| D-02 | REQ-02, REQ-03, REQ-04 | Portar as asserções do Ox como funções `*_errors(root) -> list[str]` parametrizadas pela raiz, em `tools/governance/tests/test_instruction_contracts.py`. Testes rápidos exigem `[]` no checkout real. Âncoras via `anchors()` do `check-ox.py`. Tabelas do template comparadas a `validate.STAGE_TABLES` e ao parser real | `assert` direto sobre `ROOT`, como no Ox, descartado porque não é reutilizável em cópias mutadas. Mover os contratos para o `check-ox.py`, descartado porque amplia o checker de GOV-01/catálogo e muda o log do AC-02. O regex de âncora do Ox, descartado porque seria uma segunda regra de slug, divergente em acentos e duplicatas |
| D-03 | REQ-01, REQ-03, REQ-04 | Mutações em cópia temporária do checkout efetivo (`governance_support.governance_files(ROOT)`; medido: 3014 arquivos, 0,4 s, `copytree` de 0,2 s por teste), uma cópia íntegra por classe e cópia nova por teste, classe `integration = True`. Asserção diferencial para os checks do `check-ox.py`: erros da cópia mutada menos os da íntegra são exatamente o esperado. Asserção `[]` → erro esperado para as funções de contrato. Os testes aceitam `CHECK_OX_SUBJECT` e `INSTRUCTION_CONTRACTS_SUBJECT` para a contraprova | Fixtures sintéticas, descartadas porque já existem em `test_check_ox.py` e não provam o checkout real (A02). Exigir exit 0 da CLI na cópia íntegra, descartado porque hoje ela sai 1 por registros de tasks em preenchimento (medido: 60 linhas FAIL na cópia, todas `SDD: sdd/tasks/…`) |
| D-04 | REQ-04 | Rodar `unshare -rn <codex> debug prompt-input "<texto>"` com cwd na raiz (medido: exit 0, 97 KB, JSON com 7 itens, sem rede por construção) e conferir os valores lidos dos TOMLs, de `AGENTS.md` e de `.codex/skills/`. O teste pula com motivo quando o binário falta, `unshare -rn true` falha, há timeout ou exit ≠ 0. Classe `integration = True` | Chamar o CLI sem namespace, descartado porque não prova a ausência de rede (restrição 3). Falhar em exit ≠ 0, descartado por pedido explícito de pular e porque a validade dos TOMLs já está em D-02. `--strict-config`, descartado porque `codex debug` não o aceita |
| D-05 | REQ-04 | Shingles de 8 palavras sobre o conjunto normativo do Ox (seis Markdown e TOMLs: comentários, `description`, `developer_instructions`). Links viram só o texto e código inline vira um token. Falha dura com mensagem de revisão editorial, sem lista de exceções. Medido no Ec atual: 8 shingles brutos, 0 normalizados | Ox bruto, descartado porque reprova hoje 8 referências legítimas (link para as regras de telas entre constituição e workflow; títulos `AC visual \| …` entre template e workflow). Relatório não bloqueante, descartado porque não tem oráculo observável nem contraprova |
| D-06 | REQ-06 | Receita lida por `shlex` do bloco `bash` da seção `## Verificação completa` de `AGENTS.md`, com env e argv conferidos. Único dono conferido nos arquivos normativos, nos TOMLs e em `commit-governance`. O ramo **Sim** cita `AGENTS.md`, `scripts/README.md` e o título da seção da receita. Fica em `test_complete_recipe.py`, com mutações em cópia pequena | Portar a asserção `CARGO_HOME`, descartado porque não existe no Ec. Portar o teste plan-only, descartado porque o Ec não tem `--scope full --plan` e `scripts/tests/test_shell.py` já cobre `automate.sh plan`. Portar as frases da escolha pré-commit, descartado porque congela redação (restrição 2) |
| D-07 | REQ-05 | `run-tests.py` ganha a função pura `scope_report(group, by_dir, selected, result, exit_code)`, impressa em stderr depois do unittest, e o JSON de `--timings` ganha `directories`. A função é testada com resultado simulado | Usar o `Ran N tests`/`OK` do unittest, descartado porque não traz exit, diretórios nem grupos. Relatório obrigatório em arquivo, descartado porque muda a interface do runner |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2: conferir premissas e critérios antes do plano | AC conferidos como condição + método + esperado. As observações registram a premissa falsa de exit 0 imediato (AC-02/AC-05) e a lacuna de AC para a repetição textual |
| `.codex/skills/software-testing/SKILL.md` | etapas 5 e 7: casos, oráculo e sensibilidade | Oráculo independente da implementação (parser, `STAGE_TABLES`, TOMLs). Cópia isolada para mutação dirigida. Skip nunca vira aprovação. Asserção do resultado inteiro (diferença exata) |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | etapas 4 e 7: gate de fechamento da etapa 9 e evidência | Autorização, execução e aceite separados. Defeito representativo rejeitado pelo oráculo (contraprova por `*_SUBJECT`). Log com comando, exit e árvore observada para o AC-02 |
| `.codex/skills/tool-output-engineering/SKILL.md` | etapas 4 e 7: relatório do runner | Preservar a saída bruta do unittest, acrescentar um resumo sem perda (pulados com motivo, falhas, exit) e não confundir falha de descoberta com sucesso |

ADR: NOT APPLICABLE — nenhuma decisão muda política. D-01 explicita na etapa 9 um check que já existe; D-05 aplica a regra "uma regra vive num único documento" da constituição.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/workflow.md`, só o item 2 de `### 9. Fechar` (implementador) | — | AC-02: inspeção do diff e `stage9_errors` de T-02 | O diff toca só esse item. `validate.py --root . --structure-only` sai com exit 0 | `autonomous-verification-engineering` |
| T-02 | D-02 | `tools/governance/tests/test_instruction_contracts.py` (implementador) | T-01 | AC-02, AC-03, AC-04: `python3 -B -m unittest discover -s tools/governance/tests -p test_instruction_contracts.py` | Todas as funções retornam `[]` no checkout real. Exit 0 | `software-testing` |
| T-03 | D-03 | `tools/governance/tests/test_contract_mutations.py` (implementador) | T-02 | AC-01, AC-03, AC-04: `python3 -B -m unittest discover -s tools/governance/tests -p test_contract_mutations.py` | Cada mutação M-01…M-16 do anexo dá o erro esperado e a cópia íntegra não. Exit 0. Contraprova com `*_SUBJECT` sabotado sai com exit 1 | `software-testing` |
| T-04 | D-04 | `tools/governance/tests/test_codex_prompt_input.py` (implementador) | — | AC-04: `python3 -B -m unittest -v` do arquivo | No host atual: `ok`, sem `skipped`, exit 0. Com `EC_CODEX_BIN=/nao/existe`: `skipped` com motivo | `software-testing` |
| T-05 | D-05 | `tools/governance/tests/test_rule_text_repetition.py` (implementador) | — | AC-04: unittest do arquivo | Checkout real sem trecho repetido. Fixture com frase copiada falha e fixture com link ou coluna repetidos passa. Exit 0 | `software-testing` |
| T-06 | D-06 | `tools/governance/tests/test_complete_recipe.py` (implementador) | — | AC-06: unittest do arquivo e `git diff --exit-code -- AGENTS.md` | O checkout real passa. As mutações R-01…R-04 dão erro. `AGENTS.md` sem diff | `software-testing` |
| T-07 | D-07 | `tools/governance/scripts/run-tests.py`, `tools/governance/tests/test_run_tests_report.py` (implementador) | T-02, T-03, T-04, T-05, T-06 | AC-05: unittest de `test_run_tests_report.py` e `python3 -B tools/governance/scripts/run-tests.py` | O relatório lista grupo, contagens por diretório, fast/integration, pulados com motivo e `exit=<n>`. A saída verbosa contém os testes de T-02…T-06 | `tool-output-engineering` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. A mudança na etapa 9 fica no trecho permitido (GOV-02). `AGENTS.md`, os perfis, o catálogo e a receita não mudam (GOV-03, GOV-04).

## 7. Execução

Implementador: subagente Claude em contexto novo; logs em `sdd/tasks/GOV-CONTRATO-20261128/execucao/`.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/workflow.md` (item 2 de `### 9. Fechar`) | `python3 -B sdd/tools/validate.py --root . --structure-only` | 0 | diff restrito ao item; sem `--write`/`--task` e sem trecho repetido de 8 palavras |
| T-02 | `tools/governance/tests/test_instruction_contracts.py` | `python3 -B -m unittest discover -s tools/governance/tests -p test_instruction_contracts.py` | 0 | 7 testes ok; `ROOT` semeável para cópias |
| T-03 | `tools/governance/tests/test_contract_mutations.py` | idem com `-p test_contract_mutations.py` | 0 | M-01…M-16 ok (~6 s); contraprovas com `CHECK_OX_SUBJECT` (só M-01, M-02 falham) e `INSTRUCTION_CONTRACTS_SUBJECT` (só M-12, M-13 falham), ambas exit 1 |
| T-04 | `tools/governance/tests/test_codex_prompt_input.py` | `python3 -B -m unittest -v` do arquivo; variantes `EC_CODEX_BIN` | 0 | `ok` com codex-cli 0.171.0 sob `unshare -rn`; `/nao/existe` → skipped com motivo; falso vazio e sem perfil → exit 1; falso com exit 3 → skipped |
| T-05 | `tools/governance/tests/test_rule_text_repetition.py` | unittest do arquivo | 0 | 4 testes ok; 8 repetições brutas, 0 após normalizar links e código |
| T-06 | `tools/governance/tests/test_complete_recipe.py` | unittest do arquivo; `git diff --exit-code -- AGENTS.md` | 0; 0 | 5 testes ok, R-01…R-04 rejeitadas |
| T-07 | `tools/governance/scripts/run-tests.py`, `tools/governance/tests/test_run_tests_report.py` | unittest do arquivo; `python3 -B tools/governance/scripts/run-tests.py` | 0; 1 | relatório: 379 descobertos (fast 361, integration 18); 3 falhas, todas de registros de outras tasks (ver abaixo) |

Falhas e tentativas abandonadas: o runner completo saiu 1 por `RealRepositoryTests` e
`test_real_task_record_passes` em `SDD-EVIDENCIA-20261128` (registro aberto, seções 3–6 por
preencher) e em `REVISOR-VISUAL-20261127` (task `bloqueada` cujos inputs I-35 `sdd/workflow.md`
e I-105 `run-tests.py` mudaram com T-01 e T-07; a tolerância a drift pós-fechamento cobre só
`concluída`). Tratamento: SDD-FECHAMENTO-20261128 D-07 estende a tolerância a estados fechados;
a etapa 8 desta task roda depois de F2–F4. Alvo inicial do M-09 (`#papel-implementador"`)
não existia; corrigido para `#papel-implementador."`. Desvios: esforço do M-11 lido do
primeiro perfil; `PYTHONPATH` na CLI sabotada; só `scripts/tests` pode faltar no runner. O
Codex CLI grava em `~/.codex` (logs, snapshots) durante T-04, fora do repositório.

Documentação afetada: a etapa 9 do workflow (T-01). `sdd/project.md` sem impacto: governança
local, sem mudança de capacidade ou escopo.

## 8. Validação

Conferência de impacto de layout (verificador): consideradas os testes Python, `run-tests.py` e o
item 2 de `### 9. Fechar`; nenhuma é superfície renderizada do produto e `AGENTS.md`, perfis e
templates não mudaram. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `tools/governance/scripts/check-ox.py` | oráculo | `21341c6e519f575f58ee0f807eb5a18de0239bc12b641abc1a843a1e95465124` |
| I-02 | `tools/governance/tests/test_contract_mutations.py` | material | `1395fd554e9e53243195f11d9a767a2474f0488c39389ac90aeae7943652bac9` |
| I-03 | `tools/governance/tests/test_instruction_contracts.py` | material | `8d41a4278cecb5ab2b20b4c695343ae971394db451ab6213f0310f9bb9b791a8` |
| I-04 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac01-ac03-mutacoes-proprias.txt` | oráculo | `7d09bb3e920fd60ef218b51979ddf542d1e22bb24dec9a7669494d3d457df394` |
| I-05 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac01-ac03-neutralizacao.txt` | oráculo | `5866b44bf9104bec3e8188774af3b4ba40126ad8ce9e317c325dd1e8894b5452` |
| I-06 | `sdd/workflow.md` | material | `07e67a29bfbf936a79aec0ea3c8422de948c02c128bb8486dc666640913a3665` |
| I-07 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac02-check-ox-real.txt` | oráculo | `e274641cb87a334a8c109e06b938485483ab1a2d81142c5c072bd34747576ab3` |
| I-08 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac02-ac03-etapas-proprias.txt` | oráculo | `0b7e1c2745a7c1c3d3d090656e5bb1f02bcdc2ef1e0249ea45a02aec12672db4` |
| I-09 | `sdd/templates/task.md` | configuração | `7e9a9ca0e41c4f59253d0cac983168616cac22b99b7bff1d4ede40f66ce4cd19` |
| I-10 | `tools/governance/tests/test_codex_prompt_input.py` | material | `ea00008f32c22a3a93857515381e1d1e048d2980cc91ba1be36662762e45f23c` |
| I-11 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/run-test_codex_prompt_input.txt` | oráculo | `944e426af1d2d1621a90950d130af60328e75ca2e0792b5a3a9de46a64934d7f` |
| I-12 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac04-contraprova-sem-agents.txt` | oráculo | `b18c63c420f457997b9f6b7a7381f8361c25bb8d946c405671d3958528427f48` |
| I-13 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac04-contraprova-esforco-trocado.txt` | oráculo | `a406755f8b0f95d2e96f6492326681600e913e8697ad9187fab7b993fcc87104` |
| I-14 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac04-contraprova-skill-faltando.txt` | oráculo | `323160171a2e17cf9f389f94d67ea23089e45cc8b9ee246fc9513fbe3013ea8d` |
| I-15 | `tools/governance/scripts/run-tests.py` | material | `614ff9470c1fe02ee23147cc287c113b5344bc27376f17c2b387687f711789c4` |
| I-16 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac05-run-tests.txt` | oráculo | `ed16a15fe95737d87bee534fffdb03464a4593afcaba5944839a7674f4531fd6` |
| I-17 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac05-runner-contraprova.txt` | oráculo | `31374bb941f74f17e3cea398d78ab465088a1cf679a52f2ddfc87c573dbd0c92` |
| I-18 | `AGENTS.md` | material | `6b5fa77e90efdf74b9f8561cbe8275044c1a2e7b86e144c868dd8f8af69ec89b` |
| I-19 | `tools/governance/tests/test_complete_recipe.py` | material | `7c84e2659f3cdf706a5ed5d70b5d1e6876ac4ccd03862231c444dbd90283dbe4` |
| I-20 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac06-git-diff-agents.txt` | oráculo | `813ccc61af190d4ba38f003af1cc6943fe8efe4afde3544714e0a344ad9560cc` |
| I-21 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/ac06-receita-mutacoes-proprias.txt` | oráculo | `0c302cd2cbb73a9902674787d2e52d39a21ab931d98e49d5f905744c0ad18329` |
| I-22 | `tools/governance/tests/test_rule_text_repetition.py` | material | `dd3ade6d5ba302e6a888049d6f8156d047b15f345d4cc4e89704fe76a4c22fad` |
| I-23 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao/run-test_rule_text_repetition.txt` | oráculo | `5af7844c313abe2f1eebe31dbd507461f0992ad69fac29966f2dc61cdcf880db` |
| I-24 | `sdd/workflow.md` | material | `1221b178d3af86dccfe219f9051a63c68d860aa7eba479dc2324a435e3f39bcd` |
| I-25 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-check-ox-real-classificacao.txt` | oráculo | `4c602f449d068c3722672cd6f24532eede8f1c223f6eba964e4bdbbd9ea8d0f8` |
| I-26 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-check-ox-copia-base-registros.txt` | oráculo | `a90b175bac2a5144fa70928d9b12974a7830ffb8255117cc51599e2155157cfb` |
| I-27 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-wf-precorr-vs-atual.diff` | material | `af7cc31a308444e4d0da2ec16c7d063bed4d3e1a519f418d0b387895069e9db7` |
| I-28 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-etapas-proprias.txt` | oráculo | `ae8c31a92dd60af52941651879fac73b5639a5866d2b39eaecc62620a502f7f2` |
| I-29 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-mutacoes-proprias.txt` | oráculo | `f8c48b961e381d6167e54961744c810040767b11d9925184092b26ca5b18b1cc` |
| I-30 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-run-test_contract_mutations.txt` | oráculo | `f23a559f1ea2f9e57c1f16f23c2047ef1cc99f3b034e9af922e005d1140e54a2` |
| I-31 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/r2-run-test_instruction_contracts.txt` | oráculo | `64c6f172f48feaebd1e52b74a30c6fe860dce067b3273d16346ccda1d719abdd` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `892fa8d8f2afa95edb59cc34b4077e00a3c50160b2c7701b3791e821a6b279c2` | 13 mutações próprias em cópia do checkout (catálogo, link, âncora, TOML, `name`, perfil renomeado, instruções vazias) e neutralização de `skill_errors`, `link_errors` e das 7 funções de contrato via `*_SUBJECT` | I-01, I-02, I-03, I-04, I-05 | cópia íntegra: `check-ox.py` exit 0 e contratos `[]`; catálogo e link: CLI exit 1 com FAIL exato; âncora de perfil e TOML/nome: rejeitados por `profile_route_errors`/`toml_errors` (a CLI não cobre, por desenho); cada neutralização derruba 1–4 testes (exit 1) | APPROVED |
| AC-04 | `9aa32c807e77275eae40261ea2b69f0d6c5ed22c528741ff2ce7f61886c85ae8` | teste do Codex; render próprio com `unshare -rn codex debug prompt-input` conferido por script independente; 3 saídas falsas via `EC_CODEX_BIN`; binário ausente | I-10, I-11, I-12, I-13, I-14, I-18, I-22, I-23 | teste `ok`, sem skip; prompt contém `AGENTS.md`, instruções da raiz, 6 perfis com modelo e esforço dos TOMLs e 67 skills; sem AGENTS, esforço trocado ou skill faltando → exit 1; ausente → skipped com motivo; repetição de 8 palavras: 4 testes ok | APPROVED |
| AC-05 | `50c05b548a3a67907f3e10d32f717beb17a9d760632c121eb952ee276a9f9717` | `run-tests.py` na raiz real; árvore-fixture própria com falha, skip, integration e `scripts/tests` ausente; `sdd/tools/tests` removido | I-15, I-16, I-17 | 440 executados, 0 falhas, exit 0; relatório com grupos, contagem por diretório (106, 134, 200), fast 422 e integration 18; 38 testes novos `ok`; na fixture Falha e Pulado com motivo, `ausente` e exit 1 | APPROVED |
| AC-06 | `acb1917ee085f6a5fa021dd20b3e5e69c0f062a4370c84266d7e8c985faf9364` | `git diff --exit-code 0d9faef -- AGENTS.md`; `test_complete_recipe.py`; 7 mutações próprias da receita | I-18, I-19, I-20, I-21 | diff exit 0; env `TOOLBOX_BIN` absoluto e `TOOLBOX_SELINUX_LABEL=shared`, argv `bash scripts/automate.sh run --scope complete`; as 7 mutações rejeitadas | APPROVED |
| AC-02 | `3248b146a69bb5f62ee256fd1570d7986e6964db9f892e71b2fe4bf46179818d` | reobservação após a correção do passo 3 da etapa 9: `patch -R` do diff da correção reproduz o workflow observado antes (só o passo 3 mudou); `check-ox.py` na raiz real com classificação das falhas; `check-ox.py --root` em cópias sem os registros novos, com seus diretórios de evidência e com só os hashes stale renovados; `etapas_proprias.py` reexecutado | I-01, I-24, I-25, I-26, I-27, I-28 | raiz real: exit 1 com 20 FAIL, todos `SDD: … stale` de `sdd/workflow.md`, `sddtask.py`, `closure.py` (hashes anteriores à correção, renovados nesta gravação); cópias (a2) e (b) PASS exit 0; item 2 da etapa 9 igual byte a byte; `stage9_errors` rejeita a falta de cada comando; exit 0 na raiz real conferido no fechamento (seção 9) | APPROVED |
| AC-03 | `42adbd24d2364e546add7cb0d5d427b03c3b301aa4cac0962ee21f32a0bc275b` | `mutacoes_proprias.py` e `etapas_proprias.py` reexecutados contra o workflow atual; `test_contract_mutations.py` e `test_instruction_contracts.py` | I-09, I-24, I-29, I-28, I-30, I-31 | cópia íntegra com contratos `[]`; sequência invertida, `--task` sem `--matrix`, `--write` fora da etapa 8, etapa 8 sem `--write`, tabela Item sem Skill e tabela AC trocada dão o erro esperado; 16/16 e 7/7 ok | APPROVED |

Lacunas registradas pelo verificador (não reprovam): exit ≠ 0 do Codex CLI vira skip
(`test_codex_prompt_input.py:68`), então config rejeitado pelo CLI só falha via `toml_errors`;
âncora inexistente duplicada no diagnóstico quando aparece em `description` e
`developer_instructions`; a CLI do `check-ox.py` não confere TOML nem âncoras de perfil, que
dependem de `run-tests.py` (a etapa 9 exige os dois); o roster depende do formato do codex-cli
0.171.0. O render bruto do prompt (97 KB) não foi versionado por conter ambiente local; os
logs das contraprovas o substituem.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação.

Reobservação de AC-02 e AC-03 por outro subagente em contexto novo (verificador independente), depois da rodada de correção de SDD-FECHAMENTO-20261128 (T-12) que alterou só o passo 3 de `### 9. Fechar`; logs em `sdd/tasks/GOV-CONTRATO-20261128/verificacao-r2/`.

### Observações substituídas na reobservação de 2026-11-28 (obsoletas)

Motivo: I-06 (`sdd/workflow.md`) mudou na correção T-12 de SDD-FECHAMENTO-20261128; observações substituídas pelas de I-24.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `3248b146a69bb5f62ee256fd1570d7986e6964db9f892e71b2fe4bf46179818d` | `check-ox.py` na raiz real; leitura de `### 9. Fechar` contra a base; mutações próprias removendo `run-tests.py` e `validate.py --root .` da etapa 9 | I-06, I-07, I-08 | `PASS`, exit 0 na árvore real; item 2 lista as superfícies e os três comandos na raiz do checkout efetivo; `stage9_errors` rejeita a falta de cada comando | APPROVED |
| AC-03 | `42adbd24d2364e546add7cb0d5d427b03c3b301aa4cac0962ee21f32a0bc275b` | mutações próprias: sequência invertida, etapa 8 sem `--write`, `--write` na constituição e num TOML, `validate.py --task` sem `--matrix`, tabela Item sem Skill, tabela AC trocada | I-04, I-06, I-08, I-09 | cada mutação dá o erro esperado; cópia íntegra `[]` | APPROVED |

## 9. Fechamento

- Documentação: `sdd/workflow.md` (item 2 de `### 9. Fechar`).
- `sdd/project.md`: sem mudança — governança local; sem capacidade, escopo ou permissão nova.
- Inputs da seção 8 alterados no fechamento: I-06 (`sdd/workflow.md`) mudou na correção T-12 de SDD-FECHAMENTO-20261128; AC-02 e AC-03 reobservados (I-24–I-31).
- Checks de governança: `python3 -B sdd/tools/validate.py --root .` exit 0, `python3 -B tools/governance/scripts/check-ox.py` exit 0 e `python3 -B tools/governance/scripts/run-tests.py` exit 0 (444 testes), na raiz do checkout efetivo (log em `sdd/tasks/GOV-CONTRATO-20261128/fechamento-checks.txt`); `evidence --check --require-all` exit 0; `close --declare --governance` e `close` registrados na resposta da sessão.
- Pendências: auditoria independente → toda task fechada aguarda parecer externo → o mantenedor prepara o pacote pelo kit e encaminha a cópia `.review.md` da task; commit → sem pedido explícito nesta sessão → pedir e seguir `commit-governance` depois do parecer; exit ≠ 0 do Codex CLI vira skip em `test_codex_prompt_input.py` → config rejeitado pelo CLI só falha via `toml_errors` → decidir se o teste deve falhar em vez de pular; a CLI do `check-ox.py` não confere TOML nem âncoras de perfil → esses contratos só rodam via `run-tests.py` → manter os dois comandos na etapa 9 ou integrá-los ao checker; C13 (perfil Codex carregado em execução real) → fora desta task → PILOTO-FLUXO-SDD-20261128 AC-03.
- Estado final: concluída

## Revisão r2 — 2026-11-28

Motivo: a revisão r2 de SDD-FECHAMENTO-20261128 (achados do usuário em 2026-11-28) reescreveu os
passos 2–4 de `### 9. Fechar`; `sdd/workflow.md` é input dos ACs abaixo, que ficam a reobservar
(GOV-03). Sem mudança de critério, plano ou implementação desta task.

### 8. Validação

Conferência de impacto de layout (verificador): ferramentas Python de `sdd/tools`, testes, `sdd/workflow.md` (só a etapa 9 mudou) e o guia Markdown; nenhuma superfície renderizada. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-32 | `sdd/workflow.md` | material | `91f99e5ce16b06173d4a345b6b6edd02ef65efd0ef232b771665419077e22ef1` |
| I-33 | `sdd/tools/closure.py` | material | `bd3083ca0200a5ecb4579633c8479b692260e77fe8aa9bacbdaa65c040780980` |
| I-34 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/check-ox-real.log` | oráculo | `c4da80e6931b158bb4185d407b5869d1baffe607273553e6b3f243762f77ad99` |
| I-35 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/check-ox-classificacao-copia.log` | oráculo | `db21dd239c15be1b8839164ef871f8477acc000db8fda6e6ae617714cc113b2d` |
| I-36 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/gov-ac02-fechamento-governanca.log` | oráculo | `058114613573a9532c707c158d576fbb50b13ed61c100f0f9f54382c2a1122c9` |
| I-37 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/gov-etapas-proprias.log` | oráculo | `e62aa616ab3fe5ff90496b2396e187dc0c04c437ad39e809838b9d6d739c4fd3` |
| I-38 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/gov-mutacoes-proprias.log` | oráculo | `998dc60aa50304951ce7adf0c5a83d5853444d3d3fe86d0716c00a9bfd8168b3` |
| I-39 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/run-test_contract_mutations.log` | oráculo | `e9f4ed5c5b9b93cc3820f7f32e3b6ffdfedac855e41107be5123d7856bf5a0c0` |
| I-40 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/run-test_instruction_contracts.log` | oráculo | `5bdc3bfbd37dbc7e2b966499a8565b1552d7aa655daebc13634c34d0313ef38c` |
| I-41 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2/wf-anterior-vs-atual.diff` | material | `358ffe52ccb6b295e77488c2f4207109267ca81e948da42d3914e9410c178bbb` |
| I-42 | `sdd/workflow.md` | material | `cea4cac116c8008352510bd6aa2b8dbe478a4be3e9875bea0a2992774ecd03a8` |
| I-43 | `sdd/tools/closure.py` | material | `99296d1b1e6210d04b1725475bb2a5060cc360372202ede1d58795dbfa6342de` |
| I-44 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/check-ox-real.log` | oráculo | `6565e9b9d7d5f4947d1a6db2c6d8e836a1da5cbe1524bf0788b9203efdd30c0f` |
| I-45 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/check-ox-classificacao-copia.log` | oráculo | `3ec96cc413fe60e4bf291d199f952c9240a23abbf27b0280ce7eb241dc41778d` |
| I-46 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/gov-ac02-fechamento-governanca.log` | oráculo | `47a71b058a1d0956da1296aab3323e7829e116729215e8066016d7cbcab6d1e5` |
| I-47 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/gov-ac02-declare-copia.log` | oráculo | `a704d8c4533a3863788d32754a32e465244b06bce00bb3104172dac0d0b32750` |
| I-48 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/gov-etapas-proprias.log` | oráculo | `d8fe7c9a9ab62ce827a21f4791bde99d73a1e2870351fdfe4c03287a276dc419` |
| I-49 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/gov-mutacoes-proprias.log` | oráculo | `c49f4180c98f9f750bf1b5d482abc5f8bf6963809e882fbfc9da5f046f02d0fb` |
| I-50 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/run-test_contract_mutations.log` | oráculo | `c541c7b179c44a5d76b2cc18c7dfe5e9c3c1a7d1df64c129c2c1687065b1357a` |
| I-51 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/run-test_instruction_contracts.log` | oráculo | `c2e9dd6804b554d9bb9797ec8ffbb8190f4ecee8ae261a3b1606e11ab4bd7a81` |
| I-52 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/wf-anterior-vs-atual.diff` | material | `ed3e940cca4c7c987ac6b8846cdc52ed87673ce14f971b5c161f7353b9e04426` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `3248b146a69bb5f62ee256fd1570d7986e6964db9f892e71b2fe4bf46179818d` | etapa 9 anterior × atual; `check-ox.py` na raiz real com classificação; cópia com hashes stale renovados; `closure.evaluate` com runner falso em 8 cenários contra o atual e o anterior; `close --declare --governance` pela CLI numa cópia | I-01, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-52 | passo 2 exige `check-ox.py` na raiz do checkout efetivo, rodado por `close --declare --governance`; raiz real exit 1 só por 19 inputs stale dos quatro registros abertos; cópia PASS exit 0; regra atual 8/8, a anterior aceitava exit 1 só por linhas de registro; a CLI recusa com check exit 1 sem gravar nada | APPROVED |
| AC-03 | `42adbd24d2364e546add7cb0d5d427b03c3b301aa4cac0962ee21f32a0bc275b` | `mutacoes_proprias.py` e `etapas_proprias.py` (adaptado ao texto novo) contra o workflow atual; `test_contract_mutations.py`; `test_instruction_contracts.py` | I-09, I-42, I-48, I-49, I-50, I-51 | mutações de etapa 8 e template dão o erro esperado; íntegra sem erro; 16/16 e 7/7 | APPROVED |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|

Lacuna registrada pelo verificador: `stage9_errors` só confere os nomes dos comandos; retirar “na
raiz do checkout efetivo” ou tornar `--governance` opcional no texto não é detectado pelo teste
(coberto por inspeção e pelo código de `closure.py`).

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r2.

Segunda rodada da r2: nova observação por outro subagente em contexto novo, depois que SDD-FECHAMENTO-20261128 alterou de novo `closure.py` e os passos 2–4 de `### 9. Fechar`; logs em `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r2b/`. Lacuna: `stage9_errors` não detecta a remoção de “na raiz do checkout efetivo”, `--governance` opcional nem “exit ≠ 0 não impede” (inspeção).

#### Observações substituídas na segunda rodada da r2 (obsoletas)

Motivo: `sdd/tools/closure.py` e `sdd/workflow.md` mudaram na segunda rodada da r2 de SDD-FECHAMENTO-20261128.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `3248b146a69bb5f62ee256fd1570d7986e6964db9f892e71b2fe4bf46179818d` | inspeção de `### 9. Fechar` anterior × atual; `check-ox.py` na raiz real com classificação; cópia com só os hashes stale renovados; contraprova de `closure.evaluate` com runner falso (8 cenários); `etapas_proprias.py` | I-01, I-32, I-33, I-34, I-35, I-36, I-37, I-41 | passo 2 exige `check-ox.py` na raiz do checkout efetivo, executado por `close --declare --governance`; sem `--governance` a declaração é recusada; o runner roda o checker com `--root` na raiz; raiz real exit 1 só por 21 inputs stale dos registros abertos em r2; cópia PASS exit 0; `stage9_errors` rejeita a falta de cada comando | APPROVED |
| AC-03 | `42adbd24d2364e546add7cb0d5d427b03c3b301aa4cac0962ee21f32a0bc275b` | `mutacoes_proprias.py` e `etapas_proprias.py` contra o workflow atual; `test_contract_mutations.py`; `test_instruction_contracts.py` | I-09, I-32, I-37, I-38, I-39, I-40 | saída igual à anterior; as seis mutações de etapa 8 e template dão o erro esperado; 16/16 e 7/7 | APPROVED |

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da última observação.
- Pendências: AC-02 e AC-03 reobservados duas vezes na r2 (passos 2–4 da etapa 9 reescritos por SDD-FECHAMENTO-20261128 r2); pendências da r1 mantidas; lacuna nova: `stage9_errors` não detecta remoção de “na raiz do checkout efetivo”, `--governance` opcional nem “exit ≠ 0 não impede” → ampliar o teste numa task de continuação; auditoria independente → aguarda parecer externo.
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
| I-53 | `sdd/workflow.md` | material | `6b995a984f3ea90b8140ee0678d5a170ea5e3d58c0d0080aa8331751bd1a575a` |
| I-54 | `sdd/tools/closure.py` | material | `34f98c2c0496442b9eb087423525cd70b43a5c1fbea888274027cbf93c221f18` |
| I-55 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/gov-ac02-fechamento-governanca.log` | oráculo | `b505de7c9f91a38ba4334092667fb61906be2237fc704d750a01e01ab476fc6d` |
| I-56 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/gov-ac02-declare-copia-r3.log` | oráculo | `ec28f6d61ac1a4355a076cc59b4145e4025724dcdcd9e25a2dbe25a886d38126` |
| I-57 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/check-ox-real.log` | oráculo | `1ab8a7216296a60e39dd5898e89a2b4b3e16badec39f3f0a47fbb9a043bb1b17` |
| I-58 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/check-ox-classificacao-copia.log` | oráculo | `84a554848ed7736ccfd21b618c2edbb22efc24c2c305cabc3cf8bafcb14d65e7` |
| I-59 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/gov-etapas-proprias.log` | oráculo | `e2cdeb909e638bcd0dd9530cfb4cb09c5be3da643c1e7dd4b833325f61433e01` |
| I-60 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/gov-mutacoes-proprias.log` | oráculo | `c23b85ff5deb41f918a0ab13c7d9d10f52c71b2ed2aa9fbd4df1e0ec06ae705e` |
| I-61 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/run-test_contract_mutations.log` | oráculo | `c7331f05e96dbb602354e5b988873a830770a25f77b410754b893eba0ae1036b` |
| I-62 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/run-test_instruction_contracts.log` | oráculo | `03a9a5e2aa954cc6706c1b135875f15c5550bb35420d27cb6b46955dda4d0834` |
| I-63 | `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/wf-r2b-vs-atual.diff` | material | `9d7d19bc474926e31ed8a09a7b0156939bb6b00e1f234ea0436fee56fe7e5739` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `3248b146a69bb5f62ee256fd1570d7986e6964db9f892e71b2fe4bf46179818d` | passo 2 de `### 9. Fechar`; fixture com runner falso; CLI real numa cópia com `run-tests.py` substituído (recusa com check exit 1; aceita com hashes renovados); `check-ox.py` na raiz real classificado | I-01, I-53, I-54, I-55, I-56, I-57, I-58, I-63 | passo 2 mantém superfícies e os três checks na raiz do checkout efetivo via `close --declare --governance`; fixture 8/8; cópia: recusa com bytes iguais, depois exit 0 com recibo no último bloco e releitura 0; raiz real exit 1 só por 30 falhas stale/critério dos quatro registros abertos em r3, sem outra classe; exit 0 na raiz real conferido no fechamento | APPROVED |
| AC-03 | `42adbd24d2364e546add7cb0d5d427b03c3b301aa4cac0962ee21f32a0bc275b` | `etapas_proprias`, `mutacoes_proprias`, `test_contract_mutations`, `test_instruction_contracts` | I-09, I-53, I-59, I-60, I-61, I-62 | cada mutação rejeitada pelo contrato responsável; cópia íntegra sem erro além de stale; 16 e 7 OK | APPROVED |

Logs em `sdd/tasks/GOV-CONTRATO-20261128/verificacao-revisao-r3/`. Lacuna registrada pelo verificador: numa cópia, `close --declare --governance` aceitou o registro só com os hashes antigos renovados, sem reobservação; a ferramenta não distingue renovação de hash de observação nova (pendência de SDD-FECHAMENTO-20261128).

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r3. Workflow anterior reconstruído retirando só a frase r3 do passo 4 (sha256 igual ao input registrado antes); contraprovas de código por mutantes próprios.

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da observação r3.
- Pendências: as da r1 e da r2, mais a lacuna registrada na r3 (renovação de hash não se distingue de observação nova); auditoria independente → aguarda parecer externo.
- Declaração: close --declare --governance em 2026-11-28; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

