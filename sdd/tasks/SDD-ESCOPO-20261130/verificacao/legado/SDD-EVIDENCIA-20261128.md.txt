# SDD-EVIDENCIA-20261128 — Evidência proporcional e retomada seletiva

- Data de abertura: 2026-11-28
- Rota: Completa — altera diagnósticos de frescor e regras de evidência; risco material de evidência/gates
- Revisão atual: r3
- Impacto de layout: não — ferramentas, regras e testes de governança, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — governança do processo, sem capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F4 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f4--evidência-proporcional-e-retomada-seletiva),
achados A07 e A08, critérios C07 e C08. Depende de SDD-FECHAMENTO-20261128 (F2) para o contrato de fechamento. Linha de base:
[PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md). Execução por subagentes Claude
em contexto novo (resposta Q-1 do usuário).

### 1 - Objetivos

Dar ao executor e ao auditor diagnósticos que separam o que foi conferido por bytes, o que é
conferível por repetição, o que é só resumo com digest e o que mudou depois do fechamento, e
regras de material mínimo por AC que reduzem volume sem perder detecção.

### 2 - Requisitos

- Diagnósticos distintos para bytes conferidos, saída derivada conferível por repetição,
  resumo com digest sem verificação automática e input alterado após o fechamento.
- Trecho derivado usado como evidência registra dependências e extração determinística, ou
  vira artefato versionado verificável.
- Reabertura localiza só os ACs dependentes do input alterado; observações anteriores
  preservadas.
- Regras de material mínimo por AC com exemplos (escopo por base e diferença, execução de teste
  com comando, resultado, exit e artefato; input compartilhado entre ACs da mesma camada).

### 3 - Restrições

- NÃO alterar observações nem registros históricos; histórico permanece consultável.
- NÃO promover digest sozinho a prova verificada.
- NÃO usar rede, downloads, verificação completa nem commit.
- Permissões: editar `sdd/tools/`, a etapa 8 e a seção de evidência de `sdd/workflow.md`,
  `docs/development/local-artifacts.md` e testes; criar este registro e
  `sdd/tasks/SDD-EVIDENCIA-20261128/`.

### 4 - Critérios de Aceitação

- AC-01: (C07) fixtures alterando input relevante, arquivo alheio ao critério, output derivado e input histórico | método: testes com uma fixture por caso | esperado: quatro diagnósticos distintos; observações anteriores com bytes iguais; nenhum digest sozinho reportado como conferido
- AC-02: (C07) saída derivada com dependências e extração determinística é conferível por repetição | método: teste que altera uma dependência e outro que repete a extração | esperado: repetição igual → conferida; dependência alterada → desatualizada
- AC-03: reabertura lista só os ACs dependentes do input alterado | método: teste com três ACs e um input compartilhado por dois | esperado: exatamente os dois ACs dependentes indicados
- AC-04: (C08) mesmo cenário de controle de escopo com inventários integrais e com base, diferença e oráculo | método: medir arquivos e bytes nas duas formas e injetar uma mudança indevida | esperado: forma reduzida com menos bytes e mudança indevida detectada nas duas formas
- AC-05: regras de material mínimo com exemplos no workflow ou guia de artefatos | método: inspeção e `check-ox.py` | esperado: exemplos de escopo, execução de teste e input compartilhado; links válidos (exit 0)

### 5 - Entrega

- Arquivos/saídas: alterações nas superfícies das permissões, este registro e `sdd/tasks/SDD-EVIDENCIA-20261128/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: as decisões Q-1 a Q-3 de [PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md#2-esclarecimentos) valem para esta task.

SUPOSIÇÃO (decisão do orquestrador sobre o plano, 2026-11-28): no AC-02, “dependência alterada” é alteração do trecho extraído; mudança fora do trecho mantém a derivada conferida com nota no diagnóstico, porque a repetição da extração é o oráculo.

SUPOSIÇÃO (decisão do orquestrador, 2026-11-28): o D-03 (AC decidido sem input conferido falha) endurece o gate em linha com GOV-05 e não reduz obrigação; nenhum registro atual é afetado, sem ADR.

# Rascunho do planejador — SDD-EVIDENCIA-20261128 (seções 3–6, anexo e observações)

Seções 3–6 prontas para colar no registro. Matriz validada numa cópia da árvore (`/tmp/claude-1000/-home-rodrigo-Projetos-ec/2e670fee-dde1-47d2-b3b5-db42be3188e1/scratchpad/f4/root`): exit 0.

## 3. Especificação

Motivação: `freshness` (`sddtask.py`, linhas 436–442) dá o mesmo status `unverifiable` a toda
célula que não é um único caminho entre crases nem link, e `evidence --check` conta essas linhas
como verificações ("0 problema(s) em N verificação(ões)"). O registro não tem forma declarada de
saída derivada que a ferramenta possa repetir. Levantamento com
`python3 -B sdd/tools/sddtask.py evidence --task <ID>` sobre o checkout de 28/11: só
`AUDITORIA-KIT-20261128` tem inputs `unverifiable`, três (`I-02`–`I-04`), todos do tipo
"comando + sha" (`sha256sum` sobre arquivos do kit fora da raiz). Os ACs decididos dessa task
citam esses digests como `oráculo`, e `evidence --check` sai 0. As outras nove tasks têm zero:
REVISOR 73 inputs, ADOCAO 75, SKILLS-CATALOGO 21 e PLANO 4, todos por caminho. Inputs alterados
de task fechada aparecem como `stale`, igual aos de task aberta. A distinção existe só na
tolerância de `validate.py` (`POST_CLOSE_DRIFT`, estendida por F2 a todo estado fechado), e fora
desse contexto I-35 de REVISOR (`sdd/workflow.md`) parece falha corrente (A07). `evidence --check`
lista inputs e não os ACs a reobservar.

A08: `sdd/tasks/REVISOR-VISUAL-20261127/` tem 101 arquivos e 4.941.902 bytes. Os seis maiores,
com 3.975.805 bytes (80,4%), são os inventários integrais de antes e depois do AC-12, o controle
de escopo, em r1, r2 e r3: `arvore-antes.txt`, `arvore-depois.txt`, `r2-arvore-antes.txt`,
`r2-arvore-depois.txt`, `r3-entrada.json` e `r3-arvore-depois.json`, com 2.890 a 2.981 entradas
cada. As três rodadas começaram com HEAD identificado e árvore limpa (`status_before: ""`).
`git diff --name-status` entre os commits das rodadas ocupa de 1.594 a 3.117 bytes. Atores:
escritor do registro, verificador, auditor e mantenedor.

- REQ-01: `evidence` atribui a cada critério e input verificado um diagnóstico distinto: `bytes conferidos`, `repetição conferida`, `digest sem conferência automática`, `alterado após o fechamento`, `bytes divergentes`, `repetição divergente` ou ausente. O resumo conta cada classe. Input `unverifiable` nunca é contado como conferido. AC `APPROVED` ou `REJECTED` sem nenhum input conferido por bytes ou por repetição é problema em `--require-all` e em `close`. `evidence` sem `--write` não altera bytes do registro, e `--write` não altera célula preenchida.
- REQ-02: a célula ``derivado `<extrator>:<argumento>` de I-n`` declara saída derivada de um único input I-n, citado por caminho dentro da raiz. O extrator vem de uma lista fechada implementada em stdlib, sem subprocesso: `linhas`, `secao` e `json`. `--write` grava o sha256 da extração, e o check repete a extração sobre os bytes atuais de I-n: saída igual → `repeated`; saída diferente ou trecho ausente → `stale`; sintaxe, extrator ou dependência inválidos → `malformed`, sem executar nada. A tolerância pós-fechamento e a reprovação de `.local/` em `validate.py` valem também para a dependência.
- REQ-03: uma função única de `sddtask.py` dá, para cada critério ou input divergente, exatamente os ACs vigentes que o citam, diretamente ou por uma saída derivada. `evidence` e `close` usam essa função. A reobservação entra em revisão `rN` com novos `I-n`, e as linhas anteriores ficam com os mesmos bytes.
- REQ-04: o script determinístico `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.py.txt` executa o mesmo controle de escopo de duas formas, em repositório Git temporário: (a) inventários integrais de antes e depois; (b) base por SHA, diferença por `git diff --name-status --no-renames` e `git ls-files --others --exclude-standard`, e lista de permissões como oráculo. Para cada forma, mede arquivos e bytes e registra a detecção de seis casos: sem injeção, rastreado alterado, rastreado removido, modo alterado, não rastreado novo e ignorado novo. Também mede retrospectivamente as três rodadas do AC-12 de REVISOR.
- REQ-05: a etapa 8 do workflow define as três formas da célula, a regra de material mínimo e a indicação dos ACs dependentes. `docs/development/local-artifacts.md` traz exemplos de escopo, execução de teste, input compartilhado, trecho derivado e digest fora da raiz, com o resultado de AC-04. Nenhum trecho de 8 palavras se repete entre arquivos normativos, `--write` aparece só na etapa 8 e os links passam em `check-ox.py`.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados: ``derivado `sh:ls` de I-01`` → `malformed` (extrator fora da lista), sem processo criado; I-n inexistente, derivado de derivado ou o próprio registro como dependência → `malformed`; dependência fora da raiz → `escaping`; symlink ou arquivo ausente → `missing`; dependência acima de 8 MiB → `malformed`; título de `secao:` ausente ou repetido nos bytes atuais, faixa de `linhas:` além do fim ou ponteiro `json:` inexistente → `stale` com diagnóstico de trecho ausente ou ambíguo; `--write` com dependência cujo sha256 registrado difere dos bytes atuais → célula derivada não preenchida, com aviso; célula "saída de `cmd`" com sha256 → `unverifiable`, nunca conferida; AC `APPROVED` cujos inputs são todos `unverifiable` → `--require-all` exit 1; input de task fechada alterado → `stale` com diagnóstico `alterado após o fechamento`, `validate.py` sem falha e `close` da própria task com exit 1 (F2); alteração em arquivo que nenhum input vigente cita → nenhum diagnóstico novo.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | As linhas de `freshness` ganham os campos `diagnosis` e `phase`, e os status atuais ficam como estão: `fresh`, `stale`, `missing`, `unverifiable` etc. O status novo `repeated` é o da derivada conferida. `evidence` acrescenta o diagnóstico ao fim de cada linha e imprime uma linha de contagem por classe antes do resumo, que não muda. | Renomear os status (`unverifiable` → `digest-only`, `stale` pós-fechamento → `post-close`): quebra `POST_CLOSE_DRIFT` de `validate.py`, a regra FAIL de `closure.py` (F2), o teste `test_derived_input_needs_full_sha256` e a contagem de `metricas.py.txt` do piloto. |
| D-02 | REQ-02 | A gramática ``derivado `<extrator>:<argumento>` de I-n`` tem uma dependência por linha, que precisa ser input por caminho. O dicionário fechado `EXTRACTORS` tem três funções puras sobre bytes: `linhas:<a>-<b>`, `secao:<título>` e `json:<ponteiro RFC 6901>`. A dependência pode ter no máximo 8 MiB. Saída igual decide `repeated`, mesmo com mudança da dependência fora do trecho, e o diagnóstico registra essa mudança. | Comando entre crases repetido pelo check: o registro passaria a conceder execução (POL-10). Conferir só o hash das dependências: não repete a extração (AC-02) e invalida todo AC que cita um arquivo grande, como I-35 `sdd/workflow.md`. Apenas versionar a saída como arquivo: é conferida por bytes, mas a ligação com a origem fica sem conferência. |
| D-03 | REQ-01 | `evidence_problems(task, rows, require_all)` passa a ser a fonte única dos problemas de `--require-all` e de `close`. Acrescenta `unobserved` (regra atual) e `no-checked-input`, este para AC `APPROVED` ou `REJECTED` sem nenhum input citado em `fresh` ou `repeated`. Linhas `unverifiable` aparecem em `close` como `observação INFO`. | Só informar: AC decidido apenas com digests continuaria com exit 0, ou seja, o digest seria promovido a prova. Reprovar todo input `unverifiable`: tira contexto útil (AUDITORIA-KIT AC-01 tem log versionado e digests) e reprova o caso legítimo acima de 1 MiB da seção Evidência e retomada. |
| D-04 | REQ-01 | `CLOSED_STATES` passa a viver em `sddtask.py`, e `validate.py` e `closure.py` passam a importá-lo. `freshness` marca `phase="pós-fechamento"` em `stale` ou `missing` de task com `Estado` fechado. `drifted_after_close` e `local_input` resolvem a dependência de uma derivada por `byte_source`. | Status próprio para o pós-fechamento: o `close` da task corrente precisa continuar FAIL (F2). Usar data ou commit do fechamento: o registro não guarda esses dados, e o estado persistido é o que o `close` de F2 já verifica. |
| D-05 | REQ-03 | `dependents(task, rows) -> dict[str, list[str]]` é a função única: AC → linhas divergentes que o sustentam, seguindo derivada → dependência. `evidence` imprime `retomada AC-n ← I-m (<diagnóstico>)` e `ACs a reobservar: …`. Os passos 3 e 7 do `closure.evaluate` de F2 usam essa função no lugar do mapa próprio. | Mapa próprio em cada consumidor: duas regras divergiriam com derivadas. Gerar a revisão `rN` automaticamente: escreveria observações, papel do escritor depois do verificador (etapa 8). |
| D-06 | REQ-04 | Script stdlib em `.py.txt`, executado com `python3 -I -B`. Cria repositórios temporários com 300 arquivos e `git` de argv fixo, sem configuração global e com autor e data fixos, o que dá SHA de base reproduzível. Grava `escopo.json` em ordem determinística, e o verificador repete a execução e compara com `cmp`. A medida retrospectiva usa `git diff --name-status` só leitura entre os commits das rodadas de REVISOR. | Injetar a mudança no checkout real: alteraria trabalho de outras tasks (POL-05). Só a medida retrospectiva: não mostra a detecção. Fixture sem Git: não exercita a base por SHA. |
| D-07 | REQ-05 | A regra fica na etapa 8 do workflow, nos três primeiros itens da lista, reescritos. Os exemplos ficam em `docs/development/local-artifacts.md`, numa seção nova `Material mínimo por AC`. O item Retomada (texto de F2) ganha uma frase. | Exemplos no workflow: aumentam o contrato e o risco de repetição entre normativos. Guia novo: segunda fonte para o mesmo tema (GOV-02). |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | conferir que AC-01…AC-05 têm método e esperado; problemas dos ACs ficam como observação, sem mudar critérios |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | gate por critério e retomada | mapa input → critério, em que só os dependentes ficam desatualizados e uma mudança alheia não invalida (`evidence-provenance.md`); ausência de evidência não vira sucesso; defeito representativo por caso |
| `.codex/skills/software-testing/SKILL.md` | etapas 5, 7 e 8 | uma fixture por partição de AC-01 e AC-02, oráculo independente da implementação (bytes do registro e contagem esperada), injeção de defeito e limpeza |
| `.codex/skills/tool-output-engineering/SKILL.md` | saída de `evidence` | preservar status e exit, acrescentar diagnóstico sem perder campo, contagem por classe declarada e medição de bytes com método nomeado em AC-04 |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | controle de escopo e caminhos | base identificada por hash e estado de entrada (sujos e não rastreados), Git sem garantia de bytes não commitados, contenção de caminho e symlink da dependência |
| `.codex/skills/application-security/SKILL.md` | registro como entrada não confiável | extratores como API segura e limitada: lista fechada, sem interpretador, regex nem subprocesso, limite de tamanho e falha fechada (`malformed`) |
| `.codex/skills/cli-engineering/SKILL.md` | interface de `evidence` | campos novos só ao fim da linha, resumo e exit estáveis, diagnóstico de uso no stderr |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7, guia e workflow | uma explicação canônica com links, exemplos com efeito e limite, conferência de âncoras |

ADR: NOT APPLICABLE — nenhuma regra POL, GOV ou RQ muda. As decisões aplicam GOV-03 e GOV-05 (só dependentes reobservados; digest calculado fora da ferramenta não conta como input conferido) dentro do contrato da etapa 8 (GOV-02).

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-04 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/closure.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | — | AC-01: fixture de input histórico, com task `concluída` e `bloqueada` e input alterado; suíte `sdd/tools/tests` e `tools/governance/tests` sem regressão | `T.CLOSED_STATES` é a única definição; as linhas `stale` de task fechada trazem `phase="pós-fechamento"`; `validate.task_errors == []` nesse caso e FAIL em task `aberta` | `software-testing` |
| T-02 | D-01 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | T-01 | AC-01: fixtures de input relevante alterado, arquivo alheio alterado e input histórico; sha256 do registro igual antes e depois de `evidence`, `--check`, `--check --require-all` e `--write` sem célula vazia | cada caso imprime o diagnóstico esperado (`bytes divergentes`; nenhum novo, com `bytes conferidos`; `alterado após o fechamento`), a linha de contagem por classe aparece e o resumo e o exit não mudam | `tool-output-engineering` |
| T-03 | D-02 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | T-02 | AC-02: repetição sem mudança → `repeated`; dependência alterada dentro do trecho → `stale`; alterada fora do trecho → `repeated` com nota; um caso por cenário rejeitado de extrator e dependência; `--write` com dependência divergente; nenhum `subprocess` ou `os.system` chamado (patch que falha se chamado) | os três extratores com caso positivo e negativo; `--write` grava o sha256 da extração; `validate.py` tolera derivada pós-fechamento e reprova dependência em `.local/` | `application-security`, `software-testing` |
| T-04 | D-03 | `sdd/tools/sddtask.py`, `sdd/tools/closure.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | T-03 | AC-01: output derivado alterado (derivada divergente e célula de digest); AC `APPROVED` só com digests → `--require-all` exit 1 e `close` FAIL; digest com input por caminho → exit 0; os testes de `test_closure.py` (F2) passam sem mudança | `evidence_problems` é usada por `evidence` e `close`; nenhum caminho reporta `unverifiable` como conferido; as quatro fixtures de AC-01 dão quatro diagnósticos distintos | `autonomous-verification-engineering` |
| T-05 | D-05 | `sdd/tools/sddtask.py`, `sdd/tools/closure.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | T-04 | AC-03: fixture com três critérios (A, B, C), I-02 citado por A e B e I-03 por C; alterar I-02 em task aberta e em task concluída; variante com I-02 como dependência de uma derivada citada por B; revisão `r2` com novos `I-n` para A e B | a lista de reobservação tem exatamente A e B, em `evidence` e no alvo do `close`; depois da revisão, `--check --require-all` exit 0 e as linhas anteriores com os mesmos bytes | `autonomous-verification-engineering` |
| T-06 | D-06 | `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.py.txt`, `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.json` (implementador) | — | AC-04: duas execuções com saída idêntica (`cmp`); casos sem injeção, rastreado alterado, removido, modo, não rastreado e ignorado; retrospectiva de REVISOR | a forma reduzida tem menos bytes em todos os casos; as duas formas detectam os quatro casos rastreados ou não rastreados e nenhuma acusa o caso sem injeção; só a integral detecta o ignorado, como limite declarado | `workspace-integrity-engineering` |
| T-07 | D-07 | `sdd/workflow.md`, `docs/development/local-artifacts.md` (implementador) | T-05, T-06 | AC-05: inspeção; `check-ox.py`; `tools/governance/tests/test_rule_text_repetition.py` e `test_instruction_contracts.py` | etapa 8 com as três formas e a regra de material mínimo; guia com exemplos de escopo, execução de teste, input compartilhado, trecho derivado e digest, e os números de `escopo.json`; nenhuma linha FAIL de link, repetição ou `--write` | `technical-documentation` |
| T-08 | D-02 | `sdd/tools/sddtask.py` (só o extrator `linhas`), `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | T-03 | AC-02: teste de regressão com `\f`, `\v`, `\x85` e U+2028 dentro de uma linha | `linhas:` divide só em `\n`, igual a editor e Git; teste falha com `splitlines` e passa com a correção | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. D-02 atende POL-10, porque o registro só escolhe uma função fixa e seus argumentos, sem comando. D-03 e D-05 aplicam GOV-05 e GOV-03.

## 7. Execução

Implementador: subagente Claude em contexto novo, depois da integração de SDD-FECHAMENTO-20261128 e
da fase 2 de SKILLS-TRIAGEM-20261128 no workflow; logs em `sdd/tasks/SDD-EVIDENCIA-20261128/execucao/`.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tools/sddtask.py`, `validate.py`, `closure.py` | `test_single_definition`, `test_historical_input_changed` | 0 | `CLOSED_STATES` só em `sddtask.py`; `stale`/`missing` de task fechada com fase pós-fechamento |
| T-02 | `sdd/tools/sddtask.py` | `InputDiagnosisTests` (7) | 0 | campos `diagnosis` e `phase`; linhas `retomada AC ← I`, `ACs a reobservar:`, `classes:`; resumo e exit preservados |
| T-03 | `sdd/tools/sddtask.py`, `validate.py` | `DerivedOutputTests` (9) | 0 | forma derivada com extratores `linhas`, `secao`, `json` em stdlib, sem processo |
| T-04 | `sdd/tools/sddtask.py`, `closure.py` | testes de F2 inalterados e novos | 0 | `evidence_problems` fonte única; status `no-checked-input`; digest e dependência fora do trecho como INFO no `close` |
| T-05 | `sdd/tools/sddtask.py`, `closure.py` | `ResumeTests` (4) | 0 | `dependents` em `evidence` e `close`, inclusive para outra task |
| T-06 | `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.py.txt`, `escopo.json` | `python3 -I -B …/escopo.py.txt --repo .` duas vezes e `cmp` | 0; 0 | 300 arquivos: integral 2 arquivos e 81.847–82.117 bytes; base e diferença 1 arquivo e 111–127 bytes; ambas detectam alterado, removido, modo e não rastreado novo; só a integral detecta ignorado novo (limite declarado) |
| T-07 | `docs/development/local-artifacts.md`, `sdd/workflow.md` (etapa 8 e Retomada) | `check-ox.py`; `test_rule_text_repetition` (4); `test_instruction_contracts` (7) | 0 | seção “Material mínimo por AC” no guia |
| T-08 | `sdd/tools/sddtask.py` (`_extract_lines`), `sdd/tools/tests/test_evidence_diagnostics.py` | `test_lines_split_only_on_newline`; o mesmo teste contra o `sddtask.py` anterior | 0; 1 (9 falhas, uma por caractere) | correção pedida pelo verificador: `linhas:` divide só em `\n`, CRLF preservado no fim da linha; logs `correcao/t08-*.log` |

Rodada de correção (T-08), por outro subagente em contexto novo, depois da etapa 8; diff das
ferramentas em `correcao/tools.diff`; os ACs dependentes foram reobservados na etapa 8.

Contraprovas (`execucao/contraprovas.log`, cópias no scratchpad): oito sabotagens — `dependents`
devolvendo todos os ACs, digest contado como conferido, sem marca pós-fechamento, derivada sem
repetição, hash do arquivo inteiro, diagnóstico único, `validate.py` sem `byte_source`, extrator
com processo — cada uma com exit 1 nos testes de diagnóstico (1 a 22 falhas).

Checks no fim: suíte `sdd/tools/tests` 134 testes, exit 0; `validate.py --root .` 0; `check-ox.py`
0; `run-tests.py` 0 com 440 testes. Registros reais (`execucao/evidence-reais-final.log`, bytes dos
registros iguais antes e depois): ADOCAO, SKILLS-CATALOGO e REVISOR com inputs “alterado após o
fechamento” e os ACs a reobservar listados; AUDITORIA-KIT com 3 digests sem conferência.

Falhas e tentativas abandonadas: desvios — `no-checked-input` não dispara quando o input já é
problema; `freshness` recebe o estado gravado (`closed=`) para não marcar pós-fechamento em task
aberta; na retomada, a dependência só indica o AC de uma derivada divergente; diferença de r2
medida em 3.013 bytes.

Documentação: `sdd/workflow.md` e `docs/development/local-artifacts.md`. `sdd/project.md`: sem
impacto — governança local, sem capacidade nem escopo novo.

## 8. Validação

Conferência de impacto de layout (verificador): consideradas as ferramentas Python de `sdd/tools/`,
os testes, `sdd/workflow.md` e o guia Markdown; nenhuma superfície renderizada, CSS, Vue ou
token. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tools/sddtask.py` | material | `e6c6fbee0b3159cc6a535fa4485bc6c319bbf300d817c1a76198b3f4dfa0f069` |
| I-02 | `sdd/tools/closure.py` | material | `4b337857a657f6e37c2037c2a3c7f488395b52b9b78bc06539c71478e27041a5` |
| I-03 | `sdd/tools/validate.py` | material | `533bdd0bffa465b71464dfbaf18acf00e3fffcd7ad2cb034dadd455b10d97187` |
| I-04 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac01.log` | oráculo | `02f4c57d5d7d74231d0a6c21aefcab153366c3af35199cbf9436828574d44f5b` |
| I-05 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac01b.log` | oráculo | `3da5c30512c8cc517900ed6dadd7a451605d2234e10035d665edd379451d1cf0` |
| I-06 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/contraprovas-verif.log` | oráculo | `c7b9705896a2dba84ed9d62c889f5a0e4d2a05daa972d282209c2c1b77ebf77c` |
| I-07 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac02.log` | oráculo | `6b9ae53b2b0a06f5cc7f0abff0f2d2f62d0f9914798c4fe759b7f89a96a09830` |
| I-08 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac03.log` | oráculo | `155535c25f14244d2bb135d33ff2de446cff1f933a0417d9b0f2fd2879f744fc` |
| I-09 | `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.py.txt` | material | `6b245d3aaf3d60ff8d7cd474eb839fc0da6e7da694e0aa643b79b3c63a0d8349` |
| I-10 | `sdd/tasks/SDD-EVIDENCIA-20261128/escopo.json` | material | `5f251b4f62d29feb66d68e4e83945c6e7c90c424e4c912f16086c97b8df0c13e` |
| I-11 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac04-run.log` | oráculo | `eec2666f5dc75c11ba92044c6d1a3bb353a043b94f2000f4fa68a3d14809d97c` |
| I-12 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac04-mutacoes.log` | oráculo | `0aae3a9a8ae42a99fdaa0150133b5f05dd19276845dce98c774a00294e4674ed` |
| I-13 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac04-retro.log` | oráculo | `38f1ac66199e2b8eb8ab76f5a63f66c5ce911646ab01f441ad85d9093b0e62a4` |
| I-14 | `docs/development/local-artifacts.md` | material | `13dd776aa874dc6ff1d1c0ef5648b2a52c9f692980befb706c3e0196b6c37f30` |
| I-15 | `sdd/workflow.md` | material | `07e67a29bfbf936a79aec0ea3c8422de948c02c128bb8486dc666640913a3665` |
| I-16 | `tools/governance/scripts/check-ox.py` | oráculo | `21341c6e519f575f58ee0f807eb5a18de0239bc12b641abc1a843a1e95465124` |
| I-17 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/checkox.log` | oráculo | `091f8516e6ca8aca6e0442437c6ca8d9f46bdf31720c804facec3674d4040de2` |
| I-18 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/ac05-exemplos.log` | oráculo | `845cc0d03614bb5123b8ad4947414382cc3e04e57e90296acde49f830e5ff3c0` |
| I-19 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao/revisor-independente.log` | oráculo | |
| I-20 | `sdd/tools/sddtask.py` | material | `5bb22680053a2e17dcc76f6da77f2df10816ad5878dd175d011866c558ff4e1a` |
| I-21 | `sdd/tools/closure.py` | material | `018396885cbc859b72cce09ca45189feab0b4311092e258168b1de5f00e68318` |
| I-22 | `sdd/workflow.md` | material | `1221b178d3af86dccfe219f9051a63c68d860aa7eba479dc2324a435e3f39bcd` |
| I-23 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-ac01.log` | oráculo | `b69148d5544e0fa113e7ed9908db99737c26aba6446182ec131f2bc3a4efc4ff` |
| I-24 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-ac01b.log` | oráculo | `31dc677bf4410d18b70a42545c304c5aec14eea4994a06a501a7df416cd6e338` |
| I-25 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-ac02.log` | oráculo | `e2ae2702533797e87fd6aa495071eac6df3475443df817a0b21f665d8c559a55` |
| I-26 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-linhas.log` | oráculo | `d7c2600fa7401baeb75ee6965e6a62076c505a6f1214f254b66c50962b4b4151` |
| I-27 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-linhas-bordas.log` | oráculo | `472e7e315f3801bdabbda4ade7073ce2e84e49eeea4ddc0adb005962ee9c47f6` |
| I-28 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-ac03.log` | oráculo | `e05d81a3d7263693d0cc73195d91de0fc941b5dd6a74f6c279462685f7626868` |
| I-29 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-ac05-exemplos.log` | oráculo | `1c0b7f345d6b2c93d014cb7aa613d8a7a63ab7c858c27ddf7d6f7adee0170586` |
| I-30 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-check-ox-copia.log` | oráculo | `1d2c0ab366a46c36445c57e9310aea34144977b95f4566c5402ef8d2d57e3b03` |
| I-31 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-suite-sdd-tools.log` | oráculo | `ede3f85ea85c0bd8312779a48c4695787ff8f8bfa2d73737aa11acde1633af50` |
| I-32 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-r2/r2-ev-secao-separadores.log` | oráculo | `79ab1d0e811ee1cf58665cd6d8d3fda9b3c87f4ec119f929393ee2711926f82e` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-04 | `5b152cb472948f584a67351a88f21aa2d581b0e9b238e294b05f34d0fb8d336b` | leitura de `escopo.py.txt`; duas execuções com `cmp` contra o versionado; status e index do checkout antes e depois; duas mutações e extensão de casos em cópia; retrospectiva por `git show`/`wc -c` | I-09, I-10, I-11, I-12, I-13 | execuções idênticas ao versionado; checkout inalterado; integral 2 arquivos 81.847–82.117 bytes, reduzida 1 arquivo 111–127 bytes; ambas detectam alterado, removido, modo e não rastreado sem falso positivo; mutações provam a detecção; retrospectiva confere 3.975.805 bytes contra diferenças de 3.117, 3.013 e 1.594 | APPROVED |
| AC-01 | `d67e81fa284c1e8ab257a08be29987658b6b5458f450faf826fd175b784723fc` | reobservação após T-08 e T-11: `fx.py`, `ac01.py`, `ac01b.py` reexecutados | I-03, I-20, I-21, I-23, I-24, I-31 | idêntico ao anterior salvo os textos de retomada corrigidos; quatro diagnósticos distintos; registros com bytes iguais; digest sozinho nunca conferido | APPROVED |
| AC-02 | `5865f789b91fcfd35719c699ce7bd08e0908d33a6317ce0aaa98b6049840186e` | `ac02.py` com audit hook; caso próprio `linhas.py` com \f, \v, \x85, U+2028/2029, \r solto, \x1c–\x1e, CRLF e última linha sem LF em 13 faixas e bordas de fim de arquivo, contra `sed -n` | I-20, I-25, I-26, I-27, I-32 | ac02 idêntico ao anterior, nenhum processo criado; toda faixa igual byte a byte a `sed -n a,bp`; faixa além do fim dá erro; `--write` grava o sha da saída do sed; mudança fora do trecho conferida com nota, logo depois do U+2028 divergente | APPROVED |
| AC-03 | `8e118484637e7af780841f9085e8c33b702a32c08bc1ed28c668261687237a19` | `ac03.py` reexecutado | I-20, I-21, I-28 | exatamente AC-01 e AC-02 nos três casos; r2 sai 0 com a seção 8 intacta | APPROVED |
| AC-05 | `371db7706b12be22a7ac5768022631a0c73a9fbba994f17e3ac94b3efb0208e3` | exemplos do guia pelos extratores atuais com hook; `check-ox.py` em cópia com hashes renovados | I-14, I-22, I-29, I-30 | declarações do guia válidas; `secao:8. Validar` com 2960 bytes como antes; `json:` extrai; `linhas:30-31` igual a `sed`; âncoras existem; cópia exit 0 | APPROVED |

Diagnóstico do registro real REVISOR-VISUAL-20261127 conferido por parser independente (I-19):
I-35, I-48, I-49 e I-105 alterados após o fechamento, dependentes AC-02, 04, 08, 09, 10, 11, 13,
22 e 23; bytes do registro iguais antes e depois.

Lacunas registradas pelo verificador: `linhas:` usa `str.splitlines`, que também quebra em
`\f`, `\v`, `\x1c`–`\x1e`, `\x85`, U+2028 e U+2029, então o trecho pode divergir do que
editor e Git mostram (defeito, tratado na revisão desta task); o resumo
“N problema(s) em M verificação(ões)” ainda conta `unverifiable` e `unreferenced`; `classes:` não
conta `malformed`, `escaping` nem `duplicate`; `escopo.json` declara só o ignorado novo como limite,
mas modo 644→600 também escapa à forma reduzida (o guia cobre); `validate.py` não aplica
`no-checked-input`.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação.

Reobservação de AC-01, AC-02, AC-03 e AC-05 por outro subagente em contexto novo (verificador independente), depois da rodada de correção T-08 desta task e T-11/T-12 de SDD-FECHAMENTO-20261128. Lacuna nova (não reprova): `_extract_section` ainda usa `splitlines` e acha um título depois de U+2028, \f ou \x85 no meio da linha (I-32).

### Observações substituídas na reobservação de 2026-11-28 (obsoletas)

Motivo: I-01 (`sddtask.py`), I-02 (`closure.py`) e I-15 (`sdd/workflow.md`) mudaram na rodada de correção; observações substituídas pelas de I-20–I-32.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d67e81fa284c1e8ab257a08be29987658b6b5458f450faf826fd175b784723fc` | CLI real em raiz temporária, uma fixture por caso: input relevante, arquivo alheio, trecho derivado, input histórico de task concluída, ACs só com digest; `evidence`, `--check`, `--require-all`, `--write`, `close`, `validate.py`; mutante “digest conta como conferido” | I-01, I-02, I-03, I-04, I-05, I-06 | diagnósticos distintos: bytes divergentes; nenhum para o alheio; repetição divergente; alterado após o fechamento (com `validate.py` 0 e `close` 1); registro com bytes iguais em todos os comandos; célula sem caminho único sempre “digest sem conferência automática”; AC decidido só com digests → `no-checked-input`; mutante detectado | APPROVED |
| AC-02 | `5865f789b91fcfd35719c699ce7bd08e0908d33a6317ce0aaa98b6049840186e` | `evidence` em processo com audit hook que reprova criação de processo; leitura de `EXTRACTORS` e `derived_output`; 13 cenários rejeitados | I-01, I-07 | `secao`, `linhas`, `json` repetidos com sha igual ao calculado à mão; mudança no trecho → repetição divergente; fora do trecho → conferida com nota (SUPOSIÇÃO da seção 2); `secao:$(touch PWNED)` não executa nada; nenhum processo criado | APPROVED |
| AC-03 | `8e118484637e7af780841f9085e8c33b702a32c08bc1ed28c668261687237a19` | três ACs com I-02 compartilhado por dois, nos estados aberta, concluída e via derivada; revisão r2; mutante de `dependents` | I-01, I-02, I-08 | exatamente AC-01 e AC-02 indicados nos três casos; após r2, `--require-all`, `validate` e `close` exit 0 com a seção 8 original intacta; mutante detectado | APPROVED |
| AC-05 | `371db7706b12be22a7ac5768022631a0c73a9fbba994f17e3ac94b3efb0208e3` | inspeção do guia e do workflow; exemplos do guia rodados pelos extratores reais; `check-ox.py` | I-14, I-15, I-16, I-17, I-18 | “Material mínimo por AC” com escopo, execução de teste, input compartilhado, trecho derivado e digest fora da raiz; exemplos extraem; âncoras válidas; `check-ox.py` exit 0 | APPROVED |

## 9. Fechamento

- Documentação: `sdd/workflow.md` (etapa 8 e Retomada) e `docs/development/local-artifacts.md` (Material mínimo por AC).
- `sdd/project.md`: sem mudança — governança local; sem capacidade, escopo ou permissão nova.
- Inputs da seção 8 alterados no fechamento: I-01 (`sddtask.py`), I-02 (`closure.py`) e I-15 (`sdd/workflow.md`) mudaram na rodada de correção; AC-01, AC-02, AC-03 e AC-05 reobservados (I-20–I-32).
- Checks de governança: `python3 -B sdd/tools/validate.py --root .` exit 0, `python3 -B tools/governance/scripts/check-ox.py` exit 0 e `python3 -B tools/governance/scripts/run-tests.py` exit 0 (444 testes), na raiz do checkout efetivo (log em `sdd/tasks/GOV-CONTRATO-20261128/fechamento-checks.txt`); `evidence --check --require-all` exit 0; `close --declare --governance` e `close` registrados na resposta da sessão.
- Pendências: auditoria independente → toda task fechada aguarda parecer externo → o mantenedor prepara o pacote pelo kit e encaminha a cópia `.review.md` da task; commit → sem pedido explícito nesta sessão → pedir e seguir `commit-governance` depois do parecer; `_extract_section` → ainda usa `splitlines` e acha título depois de U+2028, `\f` ou `\x85` no meio da linha → aplicar a mesma regra de T-08 numa task de continuação; resumo de `evidence` → “N problema(s) em M verificação(ões)” conta `unverifiable`/`unreferenced` e `classes:` não conta `malformed`, `escaping`, `duplicate` → ajuste de relatório; `escopo.json` → declara só o ignorado novo como limite, mas modo 644→600 também escapa à forma reduzida (o guia cobre) → corrigir a declaração do limite; inventário integral do AC-12 de REVISOR-VISUAL-20261127 → a forma reduzida só vale lá se o AC for revisto em F6 → decisão na retomada de F6.
- Estado final: concluída

## Revisão r2 — 2026-11-28

Motivo: revisão do usuário em 2026-11-28 (texto colado na sessão) reproduziu que o extrator
`secao:` reconhece como título um `# Segundo` depois de U+2028 no meio de uma linha física e
corta a seção ali, enquanto `linhas:` já divide só em `\n` (T-08). Mesmo escopo do REQ-02;
plano r2 redigido pelo orquestrador; implementação e verificação em contextos novos distintos.

### 1. Prompt

- AC-06: `secao:` usa a mesma fronteira de linha de `linhas:` | método: teste com U+2028, U+2029, `\x85`, `\f`, `\v` e `\x1c`–`\x1e` antes de `#` no meio de uma linha física, comparado com a leitura por `\n`; contraprova contra o código anterior | esperado: nenhum título reconhecido no meio de linha física; trecho igual ao obtido dividindo os bytes só em `\n`; teste falha no código anterior

### 3. Especificação

- REQ-06: Os extratores `linhas:` e `secao:` dividem a dependência só em `\n`, de modo que o trecho com hash é o que editor e Git mostram.
- AC-06 → REQ-06

Cenários rejeitados: `texto\u2028# Segundo` numa linha física → não é título; seção continua até o próximo título real.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-08 | REQ-06 | `_extract_section` divide os bytes decodificados com a mesma função de linha de `_extract_lines` (só `\n`, CRLF preservado no fim da linha) antes de procurar títulos ATX | Normalizar separadores Unicode para `\n`, descartado porque mudaria os bytes do trecho |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/software-testing/SKILL.md` | regressão e contraprova | teste que falha no código anterior e passa no corrigido, com oráculo por leitura byte a byte |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-09 | D-08 | `sdd/tools/sddtask.py` (`_extract_section`), `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | — | AC-06: separadores antes de `#` no meio de linha física; contraprova contra o código anterior | trecho igual à divisão por `\n`; teste falha no anterior | `software-testing` |

### 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-09 | `sdd/tools/sddtask.py` (`_physical_lines`, usado por `_extract_lines` e `_extract_section`), `sdd/tools/tests/test_evidence_diagnostics.py` | `test_section_heading_only_at_physical_line_start` (8 separadores); mesmo teste no código anterior (`sdd/tasks/SDD-EVIDENCIA-20261128/execucao-r2/contraprova-sddtask-antigo.log`) | 0; 1 (8 variantes cortam em `# Segundo`) | implementador r2 em contexto novo; suíte `sdd/tools/tests` 148 testes exit 0 |

Falhas e tentativas abandonadas: nenhuma.


### 8. Validação

Conferência de impacto de layout (verificador): ferramentas Python de `sdd/tools`, testes, `sdd/workflow.md` (só a etapa 9 mudou) e o guia Markdown; nenhuma superfície renderizada. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-33 | `sdd/tools/sddtask.py` | material | `f8127161434d041b4cb95090cf063c7062047525ea76ca2c5c8e9c1ccb0df31d` |
| I-34 | `sdd/tools/closure.py` | material | `bd3083ca0200a5ecb4579633c8479b692260e77fe8aa9bacbdaa65c040780980` |
| I-35 | `sdd/workflow.md` | material | `91f99e5ce16b06173d4a345b6b6edd02ef65efd0ef232b771665419077e22ef1` |
| I-36 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ev-ac01.log` | oráculo | `2e49b75d1521e2473f9769bb75fb3434823b4b792c3a0e3746312435be17dac0` |
| I-37 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ev-ac01b.log` | oráculo | `c4ffc8ed6f8a57a83f5317c5cef218e36eb5199e50391760841e01850b60f6d2` |
| I-38 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/mut-ac01-digest.log` | oráculo | `a21552cb389c99390e71d9b3c170d1f736feebe604a1a3c905d11433c7feb03c` |
| I-39 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ev-ac02.log` | oráculo | `65ff41d22f867a5530d2dc9f567f2bb10a5d0ab41d468ee05596bc9fbfd53bee` |
| I-40 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ev-linhas.log` | oráculo | `4b9ba7422620174d07ae64ee3bbf5575acd81606a8c682fee30adb5c289b759d` |
| I-41 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ev-ac03.log` | oráculo | `986fddca34891ba062e74015bf87f9dd5d7b8e063869d390e33019a0d419f304` |
| I-42 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/mut-ac03-dependents.log` | oráculo | `bca10087a6e9f066dd76b1478498c338aefde227879fe77671185db4a4798b0c` |
| I-43 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ac05-exemplos.log` | oráculo | `be8a5e86508e8f96146282ea8e9d79dad8ebf1f460ae5f3a0be161ec1640c5a6` |
| I-44 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/check-ox-classificacao-copia.log` | oráculo | `db21dd239c15be1b8839164ef871f8477acc000db8fda6e6ae617714cc113b2d` |
| I-45 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ac06-atual.log` | oráculo | `2bbb9fc45e05692a47fca80c260882411b7f26c307fbf44b392ad2ee2de5fbc8` |
| I-46 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ac06-anterior.log` | oráculo | `a844edfb95c59c93db69a85114682fc0f4c2e3ca33a8164cfa1a32bfeda627cb` |
| I-47 | `sdd/tools/tests/test_evidence_diagnostics.py` | material | `beb87a97715208dd672bd59902b5d413417a33925f04b9a0ef3e868b7035fc52` |
| I-48 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2/ac06-teste-impl-anterior.log` | oráculo | `5758003985ea88c2edc99a8b2c40db0c82f9d59c4ccb18bc2a194f51ee0e27c3` |
| I-49 | `sdd/tools/closure.py` | material | `99296d1b1e6210d04b1725475bb2a5060cc360372202ede1d58795dbfa6342de` |
| I-50 | `sdd/workflow.md` | material | `cea4cac116c8008352510bd6aa2b8dbe478a4be3e9875bea0a2992774ecd03a8` |
| I-51 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ev-ac01.log` | oráculo | `2e49b75d1521e2473f9769bb75fb3434823b4b792c3a0e3746312435be17dac0` |
| I-52 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ev-ac01b.log` | oráculo | `c4ffc8ed6f8a57a83f5317c5cef218e36eb5199e50391760841e01850b60f6d2` |
| I-53 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/mut-ac01-digest.log` | oráculo | `e28cf5078d6c3721490c86ec6ad6912be4f1c409f26bdb9dc3e89ec482a4aa4a` |
| I-54 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ev-ac02.log` | oráculo | `65ff41d22f867a5530d2dc9f567f2bb10a5d0ab41d468ee05596bc9fbfd53bee` |
| I-55 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ev-linhas.log` | oráculo | `4b9ba7422620174d07ae64ee3bbf5575acd81606a8c682fee30adb5c289b759d` |
| I-56 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ev-ac03.log` | oráculo | `986fddca34891ba062e74015bf87f9dd5d7b8e063869d390e33019a0d419f304` |
| I-57 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/mut-ac03-dependents.log` | oráculo | `6bc5ab0440973d82477410454d1ca6d280370fdd76cba0e5f4449c2014c4081a` |
| I-58 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ac05-exemplos.log` | oráculo | `45a21ffdc646c35a8b65226ab665c8cbe2eaa874aa4a72097205e6ca6966fb19` |
| I-59 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/check-ox-classificacao-copia.log` | oráculo | `3ec96cc413fe60e4bf291d199f952c9240a23abbf27b0280ce7eb241dc41778d` |
| I-60 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ac06-atual.log` | oráculo | `cc83835c4df53030e73a3e724423b5a23424d6a1d7c47c545949c1f8d6586ebf` |
| I-61 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/ac06-anterior.log` | oráculo | `e68f0865626c0a5c306a48264e14a77f3d87b5ee6b54af1f17e84a886f64e3f7` |
| I-62 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/suite-sdd-tools.log` | oráculo | `9cf399ddd20cb93168ca85aedc102876c4598cc0b9743faba26420b38afd7dd9` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d67e81fa284c1e8ab257a08be29987658b6b5458f450faf826fd175b784723fc` | `ac01.py` e `ac01b.py` reexecutados; mutante próprio com digest contado como conferido sobre o `closure.py` atual | I-03, I-33, I-49, I-51, I-52, I-53 | saída igual à anterior; quatro diagnósticos distintos; registro com bytes iguais; mutante detectado | APPROVED |
| AC-02 | `5865f789b91fcfd35719c699ce7bd08e0908d33a6317ce0aaa98b6049840186e` | `ac02.py` com audit hook e `linhas.py` reexecutados | I-33, I-54, I-55 | iguais aos anteriores; nenhum processo; `linhas:` igual a `sed -n` | APPROVED |
| AC-03 | `8e118484637e7af780841f9085e8c33b702a32c08bc1ed28c668261687237a19` | `ac03.py` reexecutado; mutante próprio de `dependents` | I-33, I-49, I-56, I-57 | exatamente AC-01 e AC-02 nos três casos; r2 sai 0 com a seção 8 intacta; mutante detectado | APPROVED |
| AC-05 | `371db7706b12be22a7ac5768022631a0c73a9fbba994f17e3ac94b3efb0208e3` | exemplos do guia com o workflow atual; etapa 8 anterior × atual; `check-ox.py` em cópia com hashes renovados | I-14, I-50, I-58, I-59 | etapa 8 igual byte a byte; exemplos extraem como antes; nenhum processo; cópia exit 0 | APPROVED |
| AC-06 | `43daebbeb3421bb5290fd668da3259009c8422f5838d7aa0d6169b806be3ea9f` | caso próprio com 9 separadores no `sddtask.py` atual e contraprova no anterior; suíte `sdd/tools/tests` | I-33, I-47, I-60, I-61, I-62 | atual: trecho igual à divisão por LF; anterior: divergência (exit 1); 159 testes OK | APPROVED |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|

Lacunas registradas pelo verificador (não reprovam): `_atx` remove espaço Unicode do título com
`.strip()` (CommonMark só remove espaço e tab); `unfenced` usa `lstrip()`, então linha iniciada por
espaço Unicode e `<!--` abre comentário e esconde o título seguinte.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r2.

Segunda rodada da r2: nova observação por outro subagente em contexto novo, depois que SDD-FECHAMENTO-20261128 alterou de novo `closure.py` e os passos 2–4 de `### 9. Fechar`; logs em `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r2b/`.

#### Observações substituídas na segunda rodada da r2 (obsoletas)

Motivo: `sdd/tools/closure.py` e `sdd/workflow.md` mudaram na segunda rodada da r2 de SDD-FECHAMENTO-20261128.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d67e81fa284c1e8ab257a08be29987658b6b5458f450faf826fd175b784723fc` | `ac01.py` e `ac01b.py` reexecutados; mutante próprio com digest contado como conferido | I-03, I-33, I-34, I-36, I-37, I-38 | saída igual à anterior; quatro diagnósticos distintos; registro com bytes iguais; mutante detectado | APPROVED |
| AC-02 | `5865f789b91fcfd35719c699ce7bd08e0908d33a6317ce0aaa98b6049840186e` | `ac02.py` com audit hook e `linhas.py` reexecutados | I-33, I-39, I-40 | idênticos aos anteriores; nenhum processo; `linhas:` igual a `sed -n` | APPROVED |
| AC-03 | `8e118484637e7af780841f9085e8c33b702a32c08bc1ed28c668261687237a19` | `ac03.py` reexecutado; mutante próprio de `dependents` | I-33, I-34, I-41, I-42 | exatamente AC-01 e AC-02 nos três casos; r2 sai 0 com a seção 8 intacta; mutante detectado | APPROVED |
| AC-05 | `371db7706b12be22a7ac5768022631a0c73a9fbba994f17e3ac94b3efb0208e3` | exemplos do guia pelos extratores atuais com hook; etapa 8 anterior × atual; `check-ox.py` em cópia com hashes renovados | I-14, I-35, I-43, I-44 | etapa 8 igual byte a byte; exemplos extraem como antes; nenhum processo; cópia exit 0 | APPROVED |
| AC-06 | `43daebbeb3421bb5290fd668da3259009c8422f5838d7aa0d6169b806be3ea9f` | caso próprio: U+2028, U+2029, `\x85`, `\f`, `\v`, `\x1c`–`\x1e` e `\r` solto antes de títulos no meio de linha física; oráculo por divisão dos bytes só em `\n` e `grep -n`; `--write`/`--check`; contraprova no `sddtask.py` anterior | I-33, I-45, I-46, I-47, I-48 | atual: os 9 separadores dão trecho igual à divisão por LF; título no meio de linha não reconhecido; mudança depois do U+2028 divergente; anterior: corta no separador e deixa passar a mudança; teste do implementador 0 no atual, 8 falhas no anterior | APPROVED |

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da última observação.
- Pendências: AC-06 novo e AC-01, AC-02, AC-03, AC-05 reobservados; lacunas: `_atx` remove espaço Unicode com `.strip()` e `unfenced` usa `lstrip()` (reconhecimento de títulos) → task de continuação; demais pendências da r1 mantidas, exceto `_extract_section`, corrigido (T-09); auditoria independente → aguarda parecer externo.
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
| I-63 | `sdd/tools/sddtask.py` | material | `1418bd792a3cfe2383550e5394e307b4f455a481d6c4d13f64d5d47c189ffdae` |
| I-64 | `sdd/tools/closure.py` | material | `34f98c2c0496442b9eb087423525cd70b43a5c1fbea888274027cbf93c221f18` |
| I-65 | `sdd/workflow.md` | material | `6b995a984f3ea90b8140ee0678d5a170ea5e3d58c0d0080aa8331751bd1a575a` |
| I-66 | `sdd/tools/tests/test_evidence_diagnostics.py` | material | `cc3aa5e90d8f250473f58d077bfb8c7abecae950423732304480402564092a85` |
| I-67 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-ac01.log` | oráculo | `2e49b75d1521e2473f9769bb75fb3434823b4b792c3a0e3746312435be17dac0` |
| I-68 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-ac01b.log` | oráculo | `c4ffc8ed6f8a57a83f5317c5cef218e36eb5199e50391760841e01850b60f6d2` |
| I-69 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-ac01-unreadable.log` | oráculo | `3c2ff70c74d6094f66c266431233c1caf2d0b262755277f992e05540cb88433c` |
| I-70 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/mut-ac01-digest.log` | oráculo | `27a5449faf4a8714e2f5347762286d0cb4913f217ed74c2323785e3d46458a2b` |
| I-71 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-ac02.log` | oráculo | `65ff41d22f867a5530d2dc9f567f2bb10a5d0ab41d468ee05596bc9fbfd53bee` |
| I-72 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-linhas.log` | oráculo | `4b9ba7422620174d07ae64ee3bbf5575acd81606a8c682fee30adb5c289b759d` |
| I-73 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ev-ac03.log` | oráculo | `986fddca34891ba062e74015bf87f9dd5d7b8e063869d390e33019a0d419f304` |
| I-74 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/mut-ac03-dependents.log` | oráculo | `13597f7e570d67990bc2b9612b398b22b5c8647dc29bff6f48ddd2675c2f34ee` |
| I-75 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ac05-exemplos.log` | oráculo | `ebbb47473d846ef687c40996f5b47644140a33b057eee1115bc2e449545f8598` |
| I-76 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/check-ox-classificacao-copia.log` | oráculo | `84a554848ed7736ccfd21b618c2edbb22efc24c2c305cabc3cf8bafcb14d65e7` |
| I-77 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ac06-atual.log` | oráculo | `bbadb01bcc54ccf273c30f31e4a87b07d00d866cb17435bab49b45876fd650c7` |
| I-78 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ac06-mutante.log` | oráculo | `2870dad7f4bff4e97ec1f5245df16fd09c00dc897881bfe4f4a6cdfd4809076b` |
| I-79 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/ac06-teste-impl-mutante.log` | oráculo | `f3c7175b28d0e1a3b56ddb6eb5473d5054fbd1a22275561534bd23208bec1093` |
| I-80 | `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/suite-sdd-tools.log` | oráculo | `e53f8a9eb323a3379fc606a081a51b6725472cb55d9bbdc3e9db5e49b5cf198f` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d67e81fa284c1e8ab257a08be29987658b6b5458f450faf826fd175b784723fc` | `ac01.py`, `ac01b.py` reexecutados; `ac01u.py` novo com cinco inputs, um com permissão 000, aberta e concluída; mutante com digest contado como conferido | I-03, I-63, I-64, I-67, I-68, I-69, I-70 | saída igual à anterior; cinco diagnósticos distintos com `unreadable` (bytes divergentes, conferidos, repetição divergente, digest sem conferência, leitura falhou); stale de concluída como “alterado após o fechamento”; `close` da própria task sai 1 com falha de observação; registro com bytes iguais; mutante detectado | APPROVED |
| AC-02 | `5865f789b91fcfd35719c699ce7bd08e0908d33a6317ce0aaa98b6049840186e` | `ac02.py` com audit hook e `linhas.py` contra `sed -n` | I-63, I-71, I-72 | iguais aos anteriores; nenhum processo criado | APPROVED |
| AC-03 | `8e118484637e7af780841f9085e8c33b702a32c08bc1ed28c668261687237a19` | `ac03.py`; mutante de `dependents` sem a derivada | I-63, I-64, I-73, I-74 | exatamente AC-01 e AC-02 nos três casos; r2 sai 0 com a seção 8 intacta; mutante detectado | APPROVED |
| AC-05 | `371db7706b12be22a7ac5768022631a0c73a9fbba994f17e3ac94b3efb0208e3` | `ac05.py` com o workflow anterior reconstruído; `check-ox.py` em cópia com hashes renovados | I-14, I-65, I-75, I-76 | etapa 8 igual byte a byte; etapa 9 difere só pela frase r3; exemplos extraem; nenhum processo; cópia exit 0 | APPROVED |
| AC-06 | `43daebbeb3421bb5290fd668da3259009c8422f5838d7aa0d6169b806be3ea9f` | `ac06.py` com nove separadores no `sddtask.py` atual e num mutante com `str.splitlines`; teste do implementador no mutante; suíte | I-63, I-66, I-77, I-78, I-79, I-80 | atual igual à divisão por LF; mutante diverge nos 9; teste do implementador com 8 falhas no mutante; 165 testes OK | APPROVED |

Logs em `sdd/tasks/SDD-EVIDENCIA-20261128/verificacao-revisao-r3/`. Lacuna registrada pelo verificador: numa cópia, `close --declare --governance` aceitou o registro só com os hashes antigos renovados, sem reobservação; a ferramenta não distingue renovação de hash de observação nova (pendência de SDD-FECHAMENTO-20261128).

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r3. Workflow anterior reconstruído retirando só a frase r3 do passo 4 (sha256 igual ao input registrado antes); contraprovas de código por mutantes próprios.

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum depois da observação r3.
- Pendências: as da r1 e da r2, mais a lacuna registrada na r3 (renovação de hash não se distingue de observação nova); auditoria independente → aguarda parecer externo.
- Declaração: close --declare --governance em 2026-11-28; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

