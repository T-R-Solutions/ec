# SDD-FECHAMENTO-20261128 — Fechamento por task e formato Local

- Data de abertura: 2026-11-28
- Rota: Completa — altera o gate de fechamento, o template e o parser dos registros; risco material de evidência/gates e compatibilidade
- Revisão atual: r4
- Impacto de layout: não — ferramentas, regras e testes de governança, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — governança do processo, sem capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F2 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f2--fechamento-por-task-e-formato-local),
achados A03, A04 e A07 (parte de fechamento), critérios C03 e C04. Depende de GOV-CONTRATO-20261128 (F1) para as guardas de governança. Linha de base:
[PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md). Execução por subagentes Claude
em contexto novo (resposta Q-1 do usuário).

### 1 - Objetivos

Dar ao mantenedor e aos executores uma entrada de fechamento focada no ID corrente, que só
declara conclusão com todos os ACs aceitos e evidência atual, e um formato Local sem seções
vazias, compatível com os registros existentes e elevável para `Completa`.

### 2 - Requisitos

- Entrada de fechamento por ID que reutiliza `validate.py`, `sddtask.py evidence` e
  `visual_gate.py`, com resultado separado em estrutura, observação atual e veredito dos ACs;
  cada falha aponta o AC ou input e a ação de retomada.
- Escrita de hashes, declaração de fechamento e verificação são passos separados; falha
  intermediária não deixa a task `concluída`; o check final lê o estado persistido.
- Formato Local explícito: escopo, restrições aplicáveis, critérios e regra de conclusão,
  skills consultadas, alteração, observações e estado; etapas inaplicáveis inferidas da rota.
- Elevação Local → `Completa` preservando IDs, revisões, ACs e observações; impacto de
  layout e exigência de parecer preservados na Local.
- Leitura dos registros existentes (formatos anteriores) e do formato `Completa` sem regressão.
- Documentação de abrir, elevar, fechar e retomar no workflow.

### 3 - Restrições

- NÃO alterar os cinco estados, a independência da verificação, o contrato visual assinado
  nem as regras de auditoria externa.
- NÃO reescrever registros históricos; compatibilidade por leitura.
- NÃO usar rede, downloads, verificação completa nem commit.
- Permissões: editar `sdd/tools/`, `sdd/templates/`, as seções de rotas, etapa 9 e
  evidência/retomada de `sdd/workflow.md`, testes em `sdd/tools/tests/` e
  `tools/governance/tests/`; criar este registro e `sdd/tasks/SDD-FECHAMENTO-20261128/`.

### 4 - Critérios de Aceitação

- AC-01: (C03) entrada de fechamento conclui task com todos os ACs aceitos e rejeita AC ausente, `UNVERIFIED`, `REJECTED`, `INCONCLUSIVE`, critério pendente, input desatualizado e layout sem prova; aceita `NOT APPLICABLE` com motivo | método: testes com fixtures, um caso por condição | esperado: exit 0 só no caso aceito; cada rejeição com exit 1 e o AC ou input indicado
- AC-02: (C03) diagnóstico separa estrutura, observação atual e veredito e distingue drift de input de outra task histórica de falha da task corrente | método: teste com fixture de duas tasks, uma histórica com input alterado | esperado: a task corrente fecha; a histórica aparece como retomada sem falhar o fechamento da corrente
- AC-03: (C03) escrita de hashes, declaração de fechamento e verificação separadas; falha intermediária não deixa `Estado: concluída` | método: teste que injeta falha entre os passos e relê o arquivo | esperado: arquivo persistido sem `concluída`; check final lê o estado do disco
- AC-04: (C04) Local nova gerada, preenchida, validada e fechada sem seções vazias | método: teste de ponta a ponta com `sddtask.py new` em raiz temporária | esperado: registro Local sem seção `NOT APPLICABLE — rota Local` vazia e fechamento com exit 0
- AC-05: (C04) elevação Local → `Completa` preserva IDs, revisões, ACs e observações | método: teste de elevação em fixture com observações | esperado: mesmos IDs AC/I e hashes antes e depois; registro elevado valida
- AC-06: (C04) registros existentes e formato `Completa` continuam lidos | método: `validate.py --root .` e `sddtask.py evidence --check` sobre as tasks atuais antes e depois | esperado: mesmos resultados por task da linha de base, salvo diferenças justificadas
- AC-07: (C04) Local com impacto de layout continua exigindo parecer | método: teste com fixture Local `Impacto de layout: sim` sem recibo | esperado: fechamento rejeitado com indicação do AC visual
- AC-08: workflow documenta abrir, elevar, fechar e retomar, apontando para a entrada de fechamento | método: inspeção de `sdd/workflow.md` e `check-ox.py` | esperado: procedimento numa fonte única; links e âncoras válidos (exit 0)

### 5 - Entrega

- Arquivos/saídas: alterações nas superfícies das permissões, este registro e `sdd/tasks/SDD-FECHAMENTO-20261128/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: as decisões Q-1 a Q-3 de [PILOTO-FLUXO-SDD-20261128](PILOTO-FLUXO-SDD-20261128.md#2-esclarecimentos) valem para esta task.

# Rascunho do planejador — SDD-FECHAMENTO-20261128 (seções 3–6, anexo e observações)

Seções 3–6 prontas para colar no registro. Matriz validada numa cópia da árvore (ver seção 6).

## 3. Especificação

Motivação: o passo 9.3 do workflow aceita o fechamento com `evidence --check --require-all`,
que só exige uma observação com hash de critério atual por AC (`sddtask.py`, linhas 679–682) e
não lê o estado. Contraprova em raiz temporária: AC `UNVERIFIED`, `REJECTED` ou `INCONCLUSIVE`
com hashes atuais sai com exit 0, com e sem `--require-all` (A03). `validate.py` só confere os
estados depois de `Estado: concluída` já gravado, e o passo 9.2 só o exige quando a governança
muda. A rota Local gera 94 linhas, 24 marcadores e 3 seções `NOT APPLICABLE — rota Local` (A04).
Uma edição em `sdd/workflow.md`, `sdd/tools/validate.py` ou `sdd/tools/sddtask.py` deixa
stale os inputs de `REVISOR-VISUAL-20261127` (`bloqueada`). Como a tolerância de drift
pós-fechamento vale só para `concluída`, `validate.py` falha nessa task. Contraprova: 1 byte em
`workflow.md` produz 5 falhas `etapa 8` (A07, parte de fechamento). Atores: executor e escritor do
registro (etapa 9), verificador e auditor (leem o diagnóstico), mantenedor.

- REQ-01: `sddtask.py close --task <ID>` declara a task fechável só com estrutura válida, observação atual (critério e inputs referenciados) e todo AC em `APPROVED` ou `NOT APPLICABLE` com motivo; rejeita AC ausente, `UNVERIFIED`, `REJECTED`, `INCONCLUSIVE`, critério `PENDENTE`, input desatualizado e layout sem prova, nomeando o AC ou o input.
- REQ-02: a saída agrupa as linhas em `estrutura`, `observação` e `veredito`, cada uma com alvo e retomada; drift e erros de outra task aparecem no bloco `outra task` e só bloqueiam quando a regressão atinge um registro fechado em `--governance`.
- REQ-03: hashes (`evidence --write`), declaração (`close --declare`) e verificação (`close`) são fases separadas; a declaração avalia o texto candidato antes de gravar, grava de forma atômica com precondição de bytes e reverte se a reverificação do disco falha; nenhuma falha intermediária deixa `Estado: concluída`.
- REQ-04: `sddtask.py new --route Local` gera registro com as seções 1, 2, 4 (só Skills lidas), 7, 8 e 9, sem seção `NOT APPLICABLE — rota Local` e sem a linha `Contexto do validador`; `validate.py` exige as seções por rota.
- REQ-05: `sddtask.py elevate --task <ID> --reason <motivo>` muda um registro Local aberto para `Completa`, insere as seções 3, 5 e 6 e a tabela de decisões do template e preserva byte a byte as demais linhas (IDs AC e I, critérios, observações, hashes e revisões).
- REQ-06: os registros existentes (Local com seções NA, `ADOCAO-SDD-20261126` e `SKILLS-CATALOGO-20261127` sem cabeçalho de layout, Completa com revisões) continuam lidos com os resultados por task da linha de base; o drift pós-fechamento tolerado por `validate.py` vale para todo estado fechado (`concluída`, `incompleta`, `bloqueada`).
- REQ-07: em qualquer rota, AC visual sem `APPROVED` assinado pelo contrato de `visual_gate.py` impede o fechamento e nomeia o AC visual.
- REQ-08: o workflow documenta abrir (sem mudança), elevar (Rotas), fechar (etapa 9) e retomar (Evidência e retomada) apontando para `close`, cada comando descrito num único lugar.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06
- AC-07 → REQ-07
- AC-08 → REQ-08

Cenários rejeitados: AC sem observação vigente → `veredito FAIL AC-n`, exit 1; AC `UNVERIFIED`, `REJECTED` ou `INCONCLUSIVE` com hashes atuais → `veredito FAIL AC-n <estado>`, exit 1; `NOT APPLICABLE` sem motivo → `veredito FAIL`; critério `PENDENTE: Q-n` → `veredito FAIL AC-n pendente de Q-n`; input referenciado alterado → `observação FAIL AC-n→I-n stale`, também em task já concluída; célula de hash vazia → `observação FAIL`, retomada `evidence --write`, e o `close` não grava hashes; `Impacto de layout: sim` com AC visual `APPROVED` sem vínculo, recibo ou assinatura válida → `observação FAIL AC-n` do gate visual; AC visual `NOT APPLICABLE` → rejeitado; registro persistido com estado diferente de `concluída` → `estrutura FAIL`, retomada `close --declare`; `--declare` com falha → arquivo intacto; reverificação falha depois da gravação → bytes anteriores restaurados se o disco ainda contém o candidato, senão conflito sem sobrescrita (POL-05); seção 7 cita `AGENTS.md`, `sdd/` fora de `sdd/tasks/`, `.codex/` ou `tools/governance/` sem `--governance` → `estrutura FAIL`; `elevate` em registro não aberto ou não Local → exit 2 sem escrita; registro Local sem seção 4 ou sem a linha de `prompt` → rejeitado como hoje.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-03 | Subcomando `sddtask.py close --task <ID>`, com `--check` (padrão, somente leitura) ou `--declare` e o opcional `--governance`, e lógica no módulo novo `sdd/tools/closure.py`, importado sob demanda como `visual_gate`. Hashes continuam em `evidence --write`. `parse` e `validate.task_errors` recebem `text=None` opcional para avaliar um candidato sem gravá-lo. | Script separado `close.py`: segunda entrada a documentar para o mesmo registro. Opção em `validate.py`: o contrato dele é somente leitura. Fazer `evidence --check --require-all` reprovar estados: a etapa 8 usa linhas `UNVERIFIED` legítimas antes do fechamento e a linha de base de AC-06 mudaria. |
| D-02 | REQ-01, REQ-02, REQ-07 | `closure.evaluate` devolve achados `(bloco, nível, alvo, mensagem, retomada)`. `estrutura` vem de `validate.task_errors`, classificada pelo prefixo `etapa N:` ou `gate visual:`, e mensagem não reconhecida vale como estrutura. `observação` vem de `freshness` com a regra de `--require-all`, sem tolerar drift na task corrente, e inclui os erros `gate visual: AC-n:`. `veredito` lista uma linha por AC. Exit 0 só sem FAIL. | Refatorar `validate.py` para achados estruturados: diff maior num arquivo que `check-ox.py` e os testes de F1 consomem como `list[str]`. Exigir só `validate.py` com `concluída`: obriga gravar o estado antes de saber se cabe. |
| D-03 | REQ-02 | Bloco `outra task`: drift de input ou critério em registro fechado (`concluída`, `incompleta`, `bloqueada`) é INFO com a retomada daquela task. Com `--governance`, erro de `validate.py` num registro fechado é FAIL (regressão de leitura do histórico) e, em registro `aberta`, INFO. As linhas `SDD: sdd/tasks/<X>.md` de `check-ox.py` são substituídas por essa classificação por task, e as demais linhas e o exit de `run-tests.py` são FAIL. | Exigir o exit bruto de `check-ox.py`: hoje sai 1 com 61 falhas de tasks abertas em paralelo e bloquearia toda task. Ignorar as outras tasks: esconderia regressão do parser sobre registros históricos. |
| D-04 | REQ-03 | `--declare`: lê os bytes B0, monta o candidato com `Estado: concluída` e o último `Estado final: concluída` e o avalia com `text=` (inclusive `--governance`). Com FAIL, sai sem escrever. Em seguida confere B0 no disco, grava um temporário oculto no mesmo diretório, faz `os.replace`, reavalia lendo o disco e, se falhar, restaura B0 quando o disco ainda tem o candidato ou reporta conflito. | Gravar, verificar e reverter: abre uma janela com `concluída` não verificada. Lock de arquivo: o repositório não tem convenção de lock, e a precondição por bytes cobre o escritor único (POL-05). |
| D-05 | REQ-04, REQ-06 | Template único (`sdd/templates/task.md` sem mudança). `new_record` da rota Local omite as seções 3, 5 e 6 e a linha `Contexto do validador:` e mantém a assinatura `new_record(template, tid, route, title, opened)` usada por `metricas.py.txt`. `validate.py` exige 1–9 na Completa e 1, 2, 4, 7, 8 e 9 na Local. Seção 3, 5 ou 6 presente continua aceita (registros antigos com NA). | Template Local separado: duas fontes das mesmas tabelas, e o teste de F1 lê só `task.md`. Manter as seções NA: A04 permanece. |
| D-06 | REQ-05 | `sddtask.py elevate` só para Rota Local e `Estado: aberta`. Insere as seções 3, 5 e 6 do template Completa antes da próxima seção existente e substitui o corpo NA legado. Na seção 4, insere a tabela `Decisão` antes de `Skills lidas:` e a linha `ADR:` depois dela, troca a linha `Rota` e preserva as demais linhas. Precondição de bytes e `os.replace`. | Edição manual documentada: não é reproduzível em teste. Elevar registro fechado: a correção pós-fechamento já tem o procedimento de revisão `rN`. |
| D-07 | REQ-06 | Compatibilidade por leitura: `POST_CLOSE_DRIFT` aplica-se a `Estado` iniciado por `concluída`, `incompleta` ou `bloqueada`. `test_real_task_record_passes` valida só registros não `aberta`, pois os abertos são conferidos pelo próprio `close`. Saída por task de `validate.py --task` e `evidence --check [--require-all]` é capturada antes e depois para as quatro tasks fechadas. | Reescrever os registros históricos: proibido pela restrição. Manter a tolerância só em `concluída`: toda edição de `workflow.md`, `validate.py` ou `sddtask.py` (F1–F4) reprova `REVISOR-VISUAL-20261127`. |
| D-08 | REQ-07 | Nenhuma exceção por rota no gate visual. `close` reusa `visual_gate.task_errors` via `validate.task_errors`, e o veredito rejeita AC visual que não esteja `APPROVED`. | Gate visual próprio do `close`: duplicaria o contrato assinado, que precisa ser único para `validate.py` e `evidence`. |
| D-09 | REQ-08 | Texto mínimo em três trechos do workflow (Rotas, etapa 9 e Evidência e retomada), cada comando descrito num só lugar. A etapa 9 parte do texto já integrado por F1. | Guia novo em `docs/development/`: segunda fonte do contrato (GOV-02). |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | conferir que AC-01…AC-08 têm método e esperado e que a regra de conclusão é verificável; nenhuma mudança de AC proposta |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | gate de aceite por critério | autorização, execução e aceite como controles separados; ausência de evidência e skip não viram sucesso; mapa input → AC para retomada só dos dependentes; defeito representativo por condição |
| `.codex/skills/software-testing/SKILL.md` | etapas 5, 7 e 8 | um caso por partição de AC-01 com oráculo independente (contraprova de `evidence`), injeção de falha antes e depois da troca, cópia temporária e limpeza |
| `.codex/skills/cli-engineering/SKILL.md` | interface do `close` e do `elevate` | modo padrão somente leitura, escrita explícita, exit 0/1/2 estáveis, diagnóstico de uso no stderr, sem inferir sucesso por texto |
| `.codex/skills/software-evolution/SKILL.md` | compatibilidade dos formatos | caracterizar a leitura atual antes de mudar, matriz formato antigo/novo, estados intermediários (Local antiga, Local nova e elevada) e retorno pelo parser anterior |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | gravação do estado e da elevação | precondição por hash dos bytes lidos, troca atômica de um arquivo, falha antes e depois da troca, nunca restaurar sobre trabalho mais novo |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7, workflow | uma explicação canônica com links, comandos com efeitos e recuperação, conferência de links e âncoras |

ADR: NOT APPLICABLE — nenhuma regra POL/GOV/RQ muda. O formato Local é representação do contrato do workflow (GOV-02) e mantém a tabela Skills lidas (GOV-04), o registro único (GOV-10), os cinco estados (GOV-05) e o parecer visual. A entrada `close` reforça o fechamento, e a tolerância de drift estende ao estado fechado `bloqueada` a regra de retomada já vigente para `concluída`.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-07 | `sdd/tasks/SDD-FECHAMENTO-20261128/compat.py.txt`, `compat-antes.txt` (implementador) | — | AC-06: captura por task antes de qualquer edição | `compat-antes.txt` registra para ADOCAO, SKILLS-CATALOGO, REVISOR-VISUAL e PLANO-FLUXO o exit e as linhas FAIL de `validate.py --task` e o exit e os problemas de `evidence --check` com e sem `--require-all`; ADOCAO 5 e SKILLS-CATALOGO 3 stale, como na linha de base | `software-evolution` |
| T-02 | D-01 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py` (implementador) | T-01 | AC-01, AC-03: suíte `sdd/tools/tests` existente sem regressão; `close` com ID inválido ou inexistente sai 2 | `parse(path, text=None)` e `task_errors(..., text=None)` com padrão idêntico ao atual; subcomando `close` registrado e delegando a `closure.py` | `cli-engineering` |
| T-03 | D-02 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-02 | AC-01: um caso por condição (aceito, NA com motivo, NA sem motivo, ausente, UNVERIFIED, REJECTED, INCONCLUSIVE, PENDENTE, input stale, layout sem prova) e contraprova de `evidence --check --require-all` exit 0 nos três estados; AC-02: blocos, alvo e retomada | exit 0 só no caso aceito; cada rejeição exit 1 com o AC ou input na linha FAIL | `autonomous-verification-engineering`, `software-testing` |
| T-04 | D-03 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-03 | AC-02: fixture com task histórica concluída e input alterado e task corrente válida; `--governance` com runner injetado; guarda da seção 7 | corrente fecha com exit 0 e linha `outra task INFO` da histórica; `close` da histórica sai 1; governança ausente com seção 7 de governança gera FAIL | `autonomous-verification-engineering`, `software-testing` |
| T-05 | D-04 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-03 | AC-03: falha injetada na troca, na reverificação e por escrita concorrente; `close` lê o disco depois de edição externa | nos três casos de falha o arquivo não contém `Estado: concluída` e os bytes concorrentes são preservados; declaração válida seguida de `close` sai 0 | `workspace-integrity-engineering`, `software-testing` |
| T-06 | D-05 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/tests/test_sddtask.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-05 | AC-04: `new --route Local` em raiz temporária, preenchimento, `evidence --write`, `close --declare` e `close`; AC-06: Local antiga com seções NA continua válida | registro Local sem `NOT APPLICABLE — rota Local`, com até 80 linhas e até 23 marcadores, fechado com exit 0 | `software-evolution`, `software-testing` |
| T-07 | D-06 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` (implementador) | T-06 | AC-05: elevação de Local nova e de Local antiga com observações e hashes gravados | mesmos IDs AC e I, hashes e linhas das seções 1, 2, 7, 8 e 9 antes e depois; com 3–5 preenchidas, `validate.py --matrix` exit 0; registro não aberto sai 2 sem escrita | `software-evolution`, `workspace-integrity-engineering` |
| T-08 | D-08 | `sdd/tools/tests/test_closure.py` (implementador) | T-05, T-06 | AC-07: Local com `Impacto de layout: sim` e AC visual APPROVED sem recibo, UNVERIFIED e NOT APPLICABLE; contraprova com fixture assinada de `test_visual_gate.py` | os três casos saem 1 com o AC visual na linha FAIL; a fixture assinada sai 0 | `software-testing` |
| T-09 | D-07 | `sdd/tools/validate.py`, `sdd/tools/tests/test_validate.py`, `sdd/tasks/SDD-FECHAMENTO-20261128/compat-depois.txt` (implementador) | T-02, T-03, T-04, T-05, T-06, T-07, T-08 | AC-06: `POST_CLOSE_DRIFT` em estados fechados testado com `bloqueada` e `incompleta`, `aberta` continua reprovando; registros reais não abertos validam; diff entre `compat-antes.txt` e `compat-depois.txt` | diff vazio salvo diferenças listadas com causa (input histórico alterado por esta task, por exemplo `sdd/workflow.md` em PLANO-FLUXO) | `software-evolution`, `software-testing` |
| T-10 | D-09 | `sdd/workflow.md` (implementador) | T-05, T-07, T-09 | AC-08: inspeção dos três trechos e `check-ox.py` | Rotas, etapa 9 e Evidência e retomada descrevem `elevate`, `close --declare`, `close` e a retomada, cada um uma vez; links e âncoras sem FAIL em `check-ox.py` | `technical-documentation` |
| T-11 | D-04 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-05 | AC-03: teste de regressão das mensagens de retomada | retomada de task fechada aponta `## Revisão rN`; falha corrigível sugere corrigir antes de marcar à mão; testes exit 0 | `autonomous-verification-engineering` |
| T-12 | D-09 | `sdd/workflow.md`, só o passo 3 de `### 9. Fechar` (implementador) | T-10, T-11 | AC-08: inspeção do passo 3 contra `closure.py`; testes de governança e `check-ox.py` | passo 3 descreve só o que o código garante: falha antes da troca e releitura reprovada deixam o arquivo como estava; conflito depois da troca e falha dupla deixam `concluída` e o `close` seguinte sai 1 | `technical-documentation` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. D-07 estende a tolerância de drift pós-fechamento aos estados fechados `incompleta` e `bloqueada`. `evidence --check` e `close` continuam apontando a retomada (GOV-03 e GOV-05), e a observação anterior é preservada.

## 7. Execução

Implementador: subagente Claude em contexto novo; logs em `sdd/tasks/SDD-FECHAMENTO-20261128/execucao/`
e no próprio diretório da task (`compat-*`).

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tasks/SDD-FECHAMENTO-20261128/compat.py.txt`, `compat-antes.txt` | `python3 -I -B compat.py.txt --root <base>` | 0 | base: `git archive 0d9faef` com os registros não rastreados (sha256 em `execucao/overlay-sha.txt`); ADOCAO 5 e SKILLS-CATALOGO 3 stale, como na linha de base |
| T-02 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py` | suíte `sdd/tools/tests`; `close` com `../x` e ID inexistente; `--check` com `--declare` | 0; 2; 2 | `parse(path, text=None)`, `task_errors(..., text=None)`, `close`, `elevate`, troca atômica |
| D-07 (antecipado) | `sdd/tools/validate.py`, `sdd/tools/tests/test_validate.py` | `validate.py --task REVISOR-VISUAL-20261127` | 1 → 0 | tolerância a drift pós-fechamento para `concluída`, `incompleta` e `bloqueada`; teste do registro real só em registros não `aberta` |
| T-03, T-04, T-05, T-08 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `python3 -B -m unittest discover -s sdd/tools/tests -t sdd/tools/tests` | 0 | 21 testes: um por condição do AC-01, blocos, drift histórico, `--governance` injetado, falhas na troca, na releitura e concorrente, gate visual na Local |
| T-06 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/tests/test_sddtask.py`, `test_closure.py` | ponta a ponta `new` → `evidence --write` → `close --declare` → `close` | 0 | Local nova: 80 linhas, 23 marcadores, 0 seções NA (linha de base 94, 24, 3); `metricas.py.txt` do piloto continua exit 0 |
| T-07 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` | `ElevateCommandTests` (3) | 0 | Local nova e antiga com NA; IDs e hashes preservados; insere `Contexto do validador` |
| T-09 | `sdd/tools/validate.py`, `test_validate.py`, `compat-depois.txt`, `compat-diff.txt` | `compat.py.txt` na árvore final | 0 | exits do validate iguais nas 5 tasks; só evidence muda, por input histórico alterado depois do fechamento |
| T-10 | `sdd/workflow.md` (Rotas, etapa 9 itens 3–4 e regra de conclusão, Evidência e retomada) | testes de governança (93); `check-ox.py` | 0; 0 | item 2 da etapa 9 de GOV-CONTRATO-20261128 intacto |
| T-11 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `DiagnosticTests` (3 novos); os mesmos testes contra o `closure.py` anterior | 0; 1 | correção pedida pelo verificador: retomada de task fechada aponta `## Revisão rN` (também para `missing`); falha corrigível sugere corrigir antes de marcar à mão; exits e declaração inalterados; logs `correcao/t11-*.log` |
| T-12 | `sdd/workflow.md` (passo 3 de `### 9. Fechar`) | testes de governança com `TMPDIR` fora do `/tmp` | 0 (exceto registros com input stale) | frase passa a dizer o que o código garante: falha até a troca ou na releitura deixa o arquivo como estava; conflito depois da troca ou reversão falha podem deixar `concluída` e o passo 4 sai 1; diff em `correcao/workflow.diff` |

Rodada de correção (T-11, T-12), por outro subagente em contexto novo, depois da etapa 8: os exits
1 restantes no fim dela vieram só dos hashes registrados antes da correção (20 FAIL `stale` em
quatro registros, `correcao/exits.txt`); os ACs dependentes foram reobservados na etapa 8.

Contraprovas (`execucao/contraprovas.txt`, cópias de `sdd/` no scratchpad): 8 mutações —
veredito não decidido aceito, releitura sem reversão, sem precondição de bytes, drift
histórico como falha, gate visual removido, Local com NA, `elevate` alterando hash, D-07
desfeito — cada uma faz falhar os testes correspondentes; controle com 32 testes OK.

Checks no fim da execução: `validate.py --root .` 0 (10 tasks); `check-ox.py` 0;
`run-tests.py` 0 com 405 testes (`execucao/run-tests-resumo.txt`). `close --task
PLANO-FLUXO-SDD-20261128` sai 1: I-02 (`sdd/workflow.md`) mudou depois do fechamento dessa
Local concluída (retomada da task histórica, não falha desta).

Falhas e tentativas abandonadas: o compat com `-I` quebrava no `import visual_gate` de
`sddtask.py evidence`; corrigido com `_tool_module`. `compat-antes` rodou numa cópia de
`base-wt` com os registros não rastreados, porque a worktree não os contém. Tensão
registrada: o item 2 da etapa 9 exige exit bruto dos três checks; `close --governance`
classifica falhas de outras tasks, mas não dispensa esse passo.

Documentação: `sdd/workflow.md` (T-10). `sdd/project.md`: sem impacto — governança local,
sem capacidade nem escopo novo.

## 8. Validação

Conferência de impacto de layout (verificador): consideradas as ferramentas Python de `sdd/tools/`,
os testes, `sdd/templates/task.md` e `sdd/workflow.md`; nenhuma é superfície renderizada do produto
nem configuração do revisor visual. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tools/closure.py` | material | `4b337857a657f6e37c2037c2a3c7f488395b52b9b78bc06539c71478e27041a5` |
| I-02 | `sdd/tools/sddtask.py` | material | `e6c6fbee0b3159cc6a535fa4485bc6c319bbf300d817c1a76198b3f4dfa0f069` |
| I-03 | `sdd/tools/validate.py` | material | `533bdd0bffa465b71464dfbaf18acf00e3fffcd7ad2cb034dadd455b10d97187` |
| I-04 | `sdd/tools/visual_gate.py` | oráculo | `370ffeaae8e5f13baebe2532b213772fb61d20400fa37d0baa7e094964dc062c` |
| I-05 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac01-casos.log` | oráculo | `dd203550e21b6bce46ae631a2ad216198197ee3c6a0f7d85285c4b1419b34329` |
| I-06 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac01-concluida-stale.log` | oráculo | `2c2b47daa64c6d20be44f2625b36f8dfabdfb5bac5b0befc80bec2f2ccb130e7` |
| I-07 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac02-duas-tasks.log` | oráculo | `7b348c8a95dfeed7b4e0c9867c1d4db3752d8184376b330e0f29c867e11e3f56` |
| I-08 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac02-governance.log` | oráculo | `20d679ebbb6f115b6f00aee8549be17ae06d89e3dfdff75b37f68f73f6b4cc80` |
| I-09 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac03-injecao.log` | oráculo | `d047fb1ad35c19347f14d6560fdbb52352b3e7b0242c73ad025fc8092daf9a73` |
| I-10 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac04-ponta-a-ponta.log` | oráculo | `a2327072fb4e8058b9dc89f2d09e678ec7e2c0ed9b35aeae8db6cf0cf637e5dd` |
| I-11 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac04-gerado.md.txt` | material | `b8b0b0038fcc1da9a9ffeb7585c6e66f324c89007378c6786e3567951b61f01a` |
| I-12 | `sdd/templates/task.md` | configuração | `7e9a9ca0e41c4f59253d0cac983168616cac22b99b7bff1d4ede40f66ce4cd19` |
| I-13 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac05-elevacao.log` | oráculo | `047474793a8516bee0fe2bd745d4b054e0097cbf7feaeee82eea99da6f800447` |
| I-14 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac05-elevado-valida.log` | oráculo | `94a32eef6d40e0b7f44b15f879dd7031884c36823f03c34e551dfd51cbdb450d` |
| I-15 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac06-A-base.log` | oráculo | `8cf3eb123d588c947615567f5cb1a1e6cc6a2671aedc83e198b9d18688c295a8` |
| I-16 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac06-B-atual.log` | material | `a7951adb5fe8524f185cf64a57194d8209696f596b677a32b3fb49067b570a0d` |
| I-17 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac06-C-bytesatuais-ferramentasbase.log` | oráculo | `04509402d53d08a860391da540e522fdc0c521f0b4e1e8543ad8476b5e42db2c` |
| I-18 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/ac07-layout-variantes.log` | oráculo | `71d4e15bf38a202e4b667d43e6c842c89e92501571df20766db884dddbfdf030` |
| I-19 | `sdd/workflow.md` | material | `07e67a29bfbf936a79aec0ea3c8422de948c02c128bb8486dc666640913a3665` |
| I-20 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/check-ox.log` | oráculo | `9049ee1342e7d75dd6f9abff1b3c03134df836789a26e1a2c37eb8434f8f8caf` |
| I-21 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/mutacoes.log` | oráculo | `6452205974143902b5ff6d988fb37fe0e6d5632d5efcf683cf4821bf1250db72` |
| I-22 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao/d07-tolerancia.log` | oráculo | |
| I-23 | `sdd/tools/closure.py` | material | `018396885cbc859b72cce09ca45189feab0b4311092e258168b1de5f00e68318` |
| I-24 | `sdd/tools/sddtask.py` | material | `5bb22680053a2e17dcc76f6da77f2df10816ad5878dd175d011866c558ff4e1a` |
| I-25 | `sdd/workflow.md` | material | `1221b178d3af86dccfe219f9051a63c68d860aa7eba479dc2324a435e3f39bcd` |
| I-26 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac01-casos.log` | oráculo | `382c80e8b58ce5882f3315dd1d05b5435394f05bafe74b16be25f0140fb75170` |
| I-27 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac01-concluida-stale.log` | oráculo | `226ce198199898eb02d3c3055ccbdc43ef2dbd1c4a4119b5f5faf1fe4f536883` |
| I-28 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac01-fechada-missing-criterio.log` | oráculo | `50fed31ba8b29188c4de882f8566588bf95c8615faa93af55d1a7312cc5989a4` |
| I-29 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-mutacoes.log` | oráculo | `fc7c112d8302c273d37cdee557955e25927adef4250fdcfcb7a164ffd05c52f9` |
| I-30 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-mutacoes-correcao.log` | oráculo | `3d30f80606e79ea9c2013b5507a8bb2fb34c1dfee3ac08f69fec7cf6cc073d4a` |
| I-31 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac02-duas-tasks.log` | oráculo | `17e3f1eee57cfbcd26bdc0872253992397405b204db49d9ba30e702f78266962` |
| I-32 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac02-governance.log` | oráculo | `4a80886679fdf334843a2efaef38b06c46bba64a6aa33fd1d22a8ab487dbcf16` |
| I-33 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-retomada-r2.log` | oráculo | `2185ada5f5131023b06c0dff52dc964a128dfcaffc5e8b8e3a5cea6121601154` |
| I-34 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac03-injecao.log` | oráculo | `69fa86e68210ac93f421f157818f2b58e66827d4ffd9180dae60898aa3da52a6` |
| I-35 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac03-passo4-extra.log` | oráculo | `18a1fa1ab1174455f120d7826b4b9943bdb3efb4030b12f4789d906aaaaaa6b3` |
| I-36 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac04-ponta-a-ponta.log` | oráculo | `7b8b878ebe1c1fad6b01814905bf6aa312693448adf5e0fadc94eaef4f2fc006` |
| I-37 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac05-elevacao.log` | oráculo | `70d987909464953aa20ef88c82af881ef715eb6ad49ad8fb32161e78e1ed0377` |
| I-38 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac05-elevado-valida.log` | oráculo | `5f52eeaf83f594cf63060d44f26e356e5372eb605d6c25703390e88903b089b8` |
| I-39 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac07-layout-variantes.log` | oráculo | `e685b04b13e8cc1f6a4e9817db001561ec7672eb4fc8dcd28373d8eed71e039a` |
| I-40 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-workflow-delta.diff` | material | `af7cc31a308444e4d0da2ec16c7d063bed4d3e1a519f418d0b387895069e9db7` |
| I-41 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac08-inspecao.log` | oráculo | `55998b4f2128582673bfd0b4f1b5e8568f8a898cd73926dd977a6eb9e086854a` |
| I-42 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-check-ox-copia.log` | oráculo | `1d2c0ab366a46c36445c57e9310aea34144977b95f4566c5402ef8d2d57e3b03` |
| I-43 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-suite-sdd-tools.log` | oráculo | `ede3f85ea85c0bd8312779a48c4695787ff8f8bfa2d73737aa11acde1633af50` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-06 | `a9503ec0d9987d70c2d267d6272b6951fcb316782d6334a8d8c291d3d118def7` | `validate --task` e `evidence` das quatro tasks em base, atual e bytes atuais com ferramentas da base | I-15, I-16, I-17 | `validate` 0 nas quatro em base e atual; `evidence`: ADOCAO 5→6, SKILLS 3→4, REVISOR 0→4, PLANO 0→1, todos arquivos modificados depois do fechamento (drift justificado); com os mesmos bytes, stale coincidem salvo as próprias ferramentas | APPROVED |
| AC-01 | `d250c0c296c1472cfc9c47b7974fd6687441776b4f8e348cdc2bd419bd3de837` | reobservação após T-11/T-12: `ac01.sh` com 11 casos sobre as ferramentas atuais e extras (concluída com input stale, missing, critério alterado; aberta com missing); `mutar.py` (M1–M10) e `mutar-correcao.py` (C1–C6) | I-03, I-04, I-23, I-24, I-26, I-27, I-28, I-29, I-30, I-43 | log igual ao anterior salvo o texto de retomada; aprovado e NA com motivo saem 0, nove casos saem 1 com o alvo e bytes intactos; task fechada aponta `## Revisão rN`, aberta `(obsoletas)`; cada mutação derruba o teste específico; 138 testes ok | APPROVED |
| AC-02 | `968cf1c9f55b8210005792354e19f3dc34a9012b28372ccf5b6d7ca8c3f9d44d` | `ac02.sh` com histórica concluída, bloqueada, aberta e corrente; `gov_runner.py`; retomada seguida numa `## Revisão r2` | I-23, I-31, I-32, I-33 | corrente fecha 0/0 com duas `outra task INFO`; históricas e aberta saem 1; com `--governance`, histórica sem seção 7 dá `outra task FAIL` e `SDD:` é filtrada; a revisão r2 leva `close` e `validate` a 0 | APPROVED |
| AC-03 | `6e5abdebb743aeae3928d0a836ac941ccc3c1835af9c454c858a1096f7f1c5ad` | `ac03.py` (6 injeções) e `ac03extra.py` (registro removido após a troca; conflito com drift), com o passo 4 sobre cada disco; confronto de cada afirmação do novo passo 3 da etapa 9 | I-23, I-24, I-25, I-34, I-35 | falha até a troca deixa `aberta` sem temporários; releitura reprovada reverte; conflito depois da troca e reversão falha deixam `concluída` e o passo 4 sai 1, como o texto afirma; registro removido depois da troca faz o passo 4 sair 2 (lacuna) | APPROVED |
| AC-04 | `2d869d4bcf5cfd521b4280e187486b3a895cb897b5cb585fb1a37f42b72cb841` | `ac04.sh` ponta a ponta; Local sem seção 4 | I-24, I-12, I-36 | saída idêntica à anterior: 80 linhas, 23 marcadores, 0 NA; fecha 0/0; Local sem seção 4 rejeitada com bytes intactos | APPROVED |
| AC-05 | `f6cd9ddd5c0f391594f0ca08cbf94f3e02b48dea00f152e05f9afb6f955333a3` | `ac05.py` em Local nova, antiga com NA, com r2, e cópias de PILOTO e PLANO; seções 3–6 preenchidas, `--matrix` e `--declare` | I-24, I-37, I-38 | AC, I, hashes e revisões idênticos; só Rota e NA mudam; elevado valida e fecha 0; elevação repetida e de concluída saem 2 sem escrita | APPROVED |
| AC-07 | `02fbb1057897b243200075977a59cbce18cdbd6d343071e3c5205f5c70193831` | cinco variantes de layout por `gen.py` e testes de layout da suíte | I-04, I-23, I-39, I-43 | APPROVED sem recibo, UNVERIFIED e NA rejeitados nomeando o AC visual; “sim” com “nenhum” ou sem superfície falha no cabeçalho; disco `aberta`; caso assinado passa | APPROVED |
| AC-08 | `176ff317b1a39d0be508fde359d4f75f69eeaecae23775f28808e0bb13b614f0` | delta do workflow contra o diff da correção; grep dos comandos; `check-ox.py` real, por partes e em cópia com hashes renovados | I-25, I-40, I-41, I-42 | delta igual ao anexo; `new`, `elevate`, `close --declare` e `close` descritos uma vez; real com falhas só `stale` destas tasks (renovadas nesta gravação), cópia exit 0 | APPROVED |

Lacunas registradas pelo verificador (não reprovam): (1) D-07 — `drifted_after_close`
(`validate.py`) aceita qualquer hash completo em task fechada, então uma task aberta com input
stale marcada à mão `incompleta` ou `bloqueada` passa em `validate.py` e `check-ox.py`
(I-22); `close` e `evidence --check` continuam saindo 1 e o rótulo “alterado após o fechamento”
pode ser falso; o mesmo já valia na base para `concluída` escrita à mão. (2) O passo 3 da etapa 9
afirma que qualquer falha deixa o arquivo como estava, mas conflito depois da troca e falha
dupla deixam `concluída` no disco. (3) Janela sem lock entre precondição e troca (escolha do
D-04). (4) Mensagem de retomada de task fechada manda mover para “(obsoletas)” em vez de abrir
revisão rN. (5) `close --check` sugere marcar à mão para falha corrigível. (6) A guarda de
`--governance` só vê os arquivos da coluna da seção 7.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação.

Reobservação de AC-01–AC-05, AC-07 e AC-08 por outro subagente em contexto novo (verificador independente), depois da rodada de correção T-11/T-12; AC-06 conferido sem mudança por task (`sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-r2/r2-ac06-impacto.log`). Lacunas novas (não reprovam): a retomada nova diz “cada falha acima”, mas a linha sai antes das falhas de observação e veredito; registro removido depois da troca faz o passo 4 sair 2 em vez de 1; o passo 4 da etapa 9 ainda diz “sem exit 0, marcar à mão” sem a ressalva de corrigir antes; a linha `estrutura INFO declaração recusada` sai com retomada vazia.

### Observações substituídas na reobservação de 2026-11-28 (obsoletas)

Motivo: I-01 (`closure.py`), I-02 (`sddtask.py`) e I-19 (`sdd/workflow.md`) mudaram na rodada de correção T-11/T-12 e em T-08 de SDD-EVIDENCIA-20261128; observações substituídas pelas de I-23–I-43.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d250c0c296c1472cfc9c47b7974fd6687441776b4f8e348cdc2bd419bd3de837` | fixtures próprias, uma raiz por condição, com `close`, `close --declare` e `evidence --check --require-all`; 10 mutações próprias do código | I-01, I-02, I-03, I-04, I-05, I-06, I-21 | só aprovado e NA com motivo saem 0; NA sem motivo, AC ausente, UNVERIFIED, REJECTED, INCONCLUSIVE, PENDENTE, input stale, critério stale e layout sem prova saem 1 com o AC ou input na linha FAIL e o arquivo intacto; A03 coberto (`evidence` sai 0 nos três estados não decididos, `close` rejeita); cada mutação derruba o teste específico | APPROVED |
| AC-02 | `968cf1c9f55b8210005792354e19f3dc34a9012b28372ccf5b6d7ca8c3f9d44d` | raiz com task histórica concluída e bloqueada com input alterado, uma aberta e a corrente; `--governance` com runner injetado | I-01, I-07, I-08 | corrente fecha com exit 0 e duas linhas `outra task INFO`; `close` das históricas sai 1; com `--governance`, histórica sem seção 7 dá `outra task FAIL` e a linha `SDD:` é filtrada | APPROVED |
| AC-03 | `6e5abdebb743aeae3928d0a836ac941ccc3c1835af9c454c858a1096f7f1c5ad` | seis injeções de falha com releitura do disco | I-01, I-02, I-09 | sem escrita, edição concorrente antes da troca, `os.replace` falhando e releitura reprovada: disco `aberta`, sem temporários; conflito depois da troca e falha dupla deixam `concluída` no disco (sem reversão por POL-05), e o `close` seguinte lê o disco e sai 1 | APPROVED |
| AC-04 | `2d869d4bcf5cfd521b4280e187486b3a895cb897b5cb585fb1a37f42b72cb841` | `new --route Local`, preenchimento, `evidence --write`, `close --declare`, `close` em raiz temporária | I-02, I-10, I-11, I-12 | 80 linhas, 23 marcadores, 0 seções NA, só seções 1, 2, 4, 7, 8, 9; fecha 0/0 e `validate` 0; Local sem seção 4 rejeitada | APPROVED |
| AC-05 | `f6cd9ddd5c0f391594f0ca08cbf94f3e02b48dea00f152e05f9afb6f955333a3` | `elevate` em Local nova, antiga com NA, com revisão r2, e cópias de PILOTO e PLANO | I-02, I-13, I-14 | linhas de AC e I, hashes e revisões idênticos; só Rota e NA mudam; `evidence --check` igual; elevado valida e fecha; elevação repetida e de concluída saem 2 sem escrita | APPROVED |
| AC-07 | `02fbb1057897b243200075977a59cbce18cdbd6d343071e3c5205f5c70193831` | fixtures Local com `Impacto de layout: sim` | I-01, I-04, I-18 | APPROVED sem recibo, UNVERIFIED e NOT APPLICABLE rejeitados com o AC visual; “sim” com “ACs visuais: nenhum” falha no cabeçalho; disco `aberta`; caso assinado passa | APPROVED |
| AC-08 | `176ff317b1a39d0be508fde359d4f75f69eeaecae23775f28808e0bb13b614f0` | inspeção do diff do workflow e grep dos comandos; `check-ox.py` | I-19, I-20 | `new`, `elevate`, `close --declare`, `close` e retomada descritos uma vez cada; `check-ox.py` exit 0 | APPROVED |

## 9. Fechamento

- Documentação: `sdd/workflow.md` (Rotas, etapa 9, Evidência e retomada).
- `sdd/project.md`: sem mudança — governança local; sem capacidade, escopo ou permissão nova.
- Inputs da seção 8 alterados no fechamento: I-01 (`closure.py`), I-02 (`sddtask.py`) e I-19 (`sdd/workflow.md`) mudaram na rodada de correção T-11/T-12 e em T-08 de SDD-EVIDENCIA-20261128; AC-01–AC-05, AC-07 e AC-08 reobservados (I-23–I-43); AC-06 conferido sem mudança.
- Checks de governança: `python3 -B sdd/tools/validate.py --root .` exit 0, `python3 -B tools/governance/scripts/check-ox.py` exit 0 e `python3 -B tools/governance/scripts/run-tests.py` exit 0 (444 testes), na raiz do checkout efetivo (log em `sdd/tasks/GOV-CONTRATO-20261128/fechamento-checks.txt`); `evidence --check --require-all` exit 0; `close --declare --governance` e `close` registrados na resposta da sessão.
- Pendências: auditoria independente → toda task fechada aguarda parecer externo → o mantenedor prepara o pacote pelo kit e encaminha a cópia `.review.md` da task; commit → sem pedido explícito nesta sessão → pedir e seguir `commit-governance` depois do parecer; D-07 → `drifted_after_close` aceita qualquer hash completo em task fechada, então task aberta com input stale marcada à mão `incompleta`/`bloqueada` passa em `validate.py` (o `close` e `evidence --check` continuam saindo 1) → decidir se a tolerância deve exigir prova do fechamento anterior; mensagens do `close` → “cada falha acima” sai antes das falhas; registro removido depois da troca faz o passo 4 sair 2; linha `declaração recusada` com retomada vazia → task de continuação; passo 4 da etapa 9 → ainda diz “sem exit 0, marcar à mão” sem a ressalva de corrigir antes → alinhar o texto numa task de continuação; filtro GOV-09 → reprova “Completa” (nome da rota) e “verificação completa” fora de crases na etapa 1 → decisão do mantenedor sobre termos isentos; registros históricos ADOCAO-SDD-20261126, SKILLS-CATALOGO-20261127, REVISOR-VISUAL-20261127 e PLANO-FLUXO-SDD-20261128 → inputs alterados depois do fechamento por F1–F4 (retomada, não falha) → reobservar em revisão rN quando forem retomados.
- Estado final: concluída

## Revisão r2 — 2026-11-28

Motivo: revisão do usuário em 2026-11-28 (texto colado na sessão) apontou no fechamento três
defeitos do mesmo escopo: (1) exceção durante a releitura depois da troca deixa `concluída` sem
verificação; (2) `close --task <ID>` documentado no passo 4 sai 1 nas tasks de governança porque
exige `--governance`, e os checks rodam até três vezes na etapa 9; (3) a troca atômica muda o
modo do registro (0600 → 0644), também em `elevate`. Plano r2 redigido pelo orquestrador a partir
desses achados; implementação e verificação em contextos novos distintos.

### 1. Prompt

- AC-09: exceção durante a releitura que sucede a troca (input ilegível, registro removido, erro de decodificação ou do parser) não deixa `Estado: concluída` sem verificação | método: testes que injetam cada exceção depois da troca e releem o disco | esperado: com o disco ainda igual aos bytes gravados, reversão aos bytes anteriores e exit 1; registro removido ou alterado por outro autor, exit 1 com conflito e nada mais gravado; nenhum caso sai 0 nem termina em traceback
- AC-10: etapa 9 roda os checks de governança uma vez e a releitura confere só o estado persistido | método: runner injetado contando execuções num fechamento `close --declare --governance` seguido de `close --task <ID>`; execução literal dos comandos documentados nas quatro tasks de F1–F4 da árvore real | esperado: `validate.py --root .`, `check-ox.py` e `run-tests.py` executados exatamente uma vez, pela declaração, com exit bruto de cada um na saída; `close --task <ID>` sem opção sai 0 nas quatro tasks concluídas; declaração sem `--governance` em task de governança continua recusada
- AC-11: gravação preserva o modo do registro | método: testes com registro 0600 e 0640 em `close --declare`, na reversão e em `elevate` | esperado: modo igual antes e depois em todos os casos
- AC-12: registro de governança `concluída` sem declaração por `close --declare --governance` não passa | método: fixture marcada à mão; `close --task` e `close --declare` sem `--governance`; fluxo normal seguido do passo 4 | esperado: exit 1 nos dois primeiros com indicação de `close --declare --governance`; o declarado pelo fluxo normal passa no passo 4 sem executar checks
- AC-13: passos 2–4 da etapa 9 só afirmam o que o código faz | método: confronto de cada afirmação com injeções (exit ≠ 0 de cada check, registro ilegível depois da troca, exceção com reversão falha, bloco `outra task` no passo 4) | esperado: nenhuma afirmação contradita; exit ≠ 0 de qualquer dos três checks recusa a declaração
- AC-14: interrupção na releitura e erro do parser no passo 4 não deixam traceback nem `concluída` não verificada | método: `KeyboardInterrupt` injetado na releitura; exceção do parser no passo 4; mutação que aplica o modo depois da troca | esperado: reversão antes de propagar a interrupção; passo 4 exit 2 com diagnóstico; a suíte detecta a mutação

### 3. Especificação

- REQ-09: Depois da troca, qualquer exceção na releitura conta como releitura reprovada: o fechamento reverte quando o disco ainda tem os bytes gravados, preserva versão alheia (POL-05) e sai com código diferente de 0 e diagnóstico.
- REQ-10: Os checks de governança da etapa 9 rodam uma vez, em `close --declare --governance`, que mostra o exit bruto de cada comando; a releitura `close --task <ID>` não exige `--governance` para registro já `concluída` e confere estrutura, observação e veredito do persistido; o workflow descreve essa sequência numa fonte única.
- REQ-11: A troca atômica preserva o modo de permissão do arquivo substituído.
- REQ-12: A declaração com `--governance` grava no registro um recibo com o exit de cada check; a releitura de registro de governança `concluída` exige esse recibo, e a declaração sem `--governance` é recusada também quando o registro já está `concluída`.
- REQ-13: A declaração usa o exit bruto dos três checks; o texto dos passos 2–4 descreve só comportamento observável.
- REQ-14: Interrupção na releitura reverte antes de propagar; erro inesperado no passo 4 sai 2 com diagnóstico; a suíte cobre o modo do temporário no momento da troca.
- AC-09 → REQ-09
- AC-10 → REQ-10
- AC-11 → REQ-11
- AC-12 → REQ-12
- AC-13 → REQ-13
- AC-14 → REQ-14

Cenários rejeitados: releitura que lança `OSError` → reversão e exit 1, nunca `concluída` com exit 0 ou traceback; registro apagado depois da troca → exit 1 com conflito, nada recriado; `close --declare` sem `--governance` em task que altera governança → recusado; registro 0600 → continua 0600 depois de `--declare`, da reversão e de `elevate`.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-10 | REQ-09 | Envolver a releitura de `declare` em `try/except Exception`: a exceção vira achado `estrutura FAIL` e segue o caminho já existente da releitura reprovada (reverter se o disco tem os bytes gravados; conflito sem reversão caso contrário, incluindo registro ausente) | Capturar só `OSError`, descartado porque erro de decodificação ou do parser também deixaria `concluída` |
| D-11 | REQ-10 | `GOVERNANCE_COMMANDS` passa a incluir `validate.py --root {root}`; `--governance` imprime comando e exit bruto de cada um; a guarda de governança vale só para a declaração e para registro ainda não `concluída`; o passo 2 da etapa 9 passa a ser cumprido por `close --declare --governance` e o passo 4 relê sem repetir checks | Manter a guarda na releitura e só documentar `--governance` no passo 4, descartado porque repete a suíte; cache do resultado da suíte, descartado porque o resultado guardado não acompanha a árvore |
| D-12 | REQ-11 | `atomic_replace` copia o modo do arquivo existente para o temporário (`os.chmod` com `stat.S_IMODE`) antes de `os.replace`; arquivo novo mantém o padrão | `shutil.copymode` depois da troca, descartado porque deixa uma janela com o modo errado |
| D-13 | REQ-12 | `--declare --governance` acrescenta ao candidato, no último bloco de fechamento, uma linha `- Declaração:` com data e exit de `validate.py`, `check-ox.py` e `run-tests.py`; `close --task` de registro de governança `concluída` falha sem essa linha; a guarda de `--governance` vale para toda declaração | Recibo fora do registro, descartado porque o fechamento não teria input versionado; voltar a rodar a suíte na releitura, descartado pelo achado 2 |
| D-14 | REQ-13 | Recusar a declaração com exit ≠ 0 de qualquer dos três checks; as linhas `FAIL:` de outros registros continuam classificadas na saída só como diagnóstico; reescrever os passos 2–4 sem afirmação não observada | Classificar por task e aceitar exit 1, descartado porque `run-tests.py` já exige o exit bruto do `check-ox.py` e a ressalva não teria efeito |
| D-15 | REQ-14 | Releitura com `except BaseException`: trata a falha e propaga interrupções depois da reversão; `check` captura `Exception` com exit 2; teste que mede o modo do temporário no instante de `os.replace` | Capturar só `Exception`, descartado porque Ctrl-C deixaria `concluída` não verificada |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | troca atômica, conflito e falha depois da substituição | exercitar falha antes e depois da troca; nunca restaurar a base sobre trabalho alheio; distinguir atomicidade de durabilidade |
| `.codex/skills/reliability-engineering/SKILL.md` | falha parcial na releitura | tratar falha parcial e retorno a estado conhecido; teste determinístico de injeção |
| `.codex/skills/software-testing/SKILL.md` | testes de regressão e contraprova | teste que falha no código anterior e passa no corrigido |
| `.codex/skills/technical-documentation/SKILL.md` | passos 2–4 da etapa 9 | descrever só o comportamento observável, numa fonte |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-13 | D-10 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | — | AC-09: injeções de `OSError`, `UnicodeDecodeError`, exceção do parser e registro removido depois da troca | os quatro casos saem 1 sem `concluída` não verificada; testes falham no código anterior | `reliability-engineering` |
| T-14 | D-11 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-13 | AC-10: runner injetado conta uma execução de cada comando; releitura sem opção de task de governança concluída sai 0; declaração sem `--governance` recusada | contagem igual a 1 por comando; exits brutos na saída | `software-testing` |
| T-15 | D-11 | `sdd/workflow.md`, só os passos 2–4 de `### 9. Fechar` (implementador) | T-14 | AC-10: testes de governança (etapa 9 cita os três comandos; sem repetição de 8 palavras) e execução literal de `close --task <ID>` nas quatro tasks de F1–F4 | passos descrevem uma execução dos checks e a releitura do persistido; testes exit 0 | `technical-documentation` |
| T-16 | D-12 | `sdd/tools/sddtask.py` (`atomic_replace`), `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_sddtask.py` (implementador) | — | AC-11: registro 0600 e 0640 em `--declare`, reversão e `elevate` | modo preservado; testes falham no código anterior | `workspace-integrity-engineering` |
| T-17 | D-13 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-14 | AC-12: marcação à mão, declaração sem `--governance` em registro `concluída`, fluxo normal com recibo | exit 1 nos dois primeiros; passo 4 exit 0 só com recibo; testes falham no código anterior | `autonomous-verification-engineering` |
| T-18 | D-14 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` (implementador) | T-17 | AC-13: runner com exit 1 de cada check, inclusive só por linha de outro registro | declaração recusada nos três | `software-testing` |
| T-19 | D-14 | `sdd/workflow.md`, só os passos 2–4 de `### 9. Fechar` (implementador) | T-17, T-18, T-20 | AC-13: confronto das afirmações com as injeções; testes de governança | nenhuma afirmação contradita; testes exit 0 | `technical-documentation` |
| T-20 | D-15 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_sddtask.py` (implementador) | T-13, T-16 | AC-14: `KeyboardInterrupt` na releitura, erro do parser no passo 4, mutação do modo depois da troca | reversão antes de propagar; exit 2 com diagnóstico; mutação detectada | `reliability-engineering` |

### 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. D-11 mantém os três checks da etapa 9 (GOV-02) e muda só quantas vezes rodam.

### 7. Execução

Implementador r2: subagente Claude em contexto novo; logs em `sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/`. Contraprovas numa cópia do
checkout com `closure.py` e `sddtask.py` anteriores (`sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/contraprova-closure-antigo.log`).

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-13 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `RecheckExceptionTests` (PermissionError, UnicodeDecodeError, erro do parser, registro removido); mesmos testes no código anterior | 0; erro com traceback nos 4 | releitura em `try/except Exception` vira releitura reprovada; reverte se o disco tem os bytes gravados; registro ausente ou alterado → conflito sem recriar, exit 1 |
| T-14 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `GovernanceOnceTests` (runner injetado conta 1 execução por comando em `--declare --governance` + `close` direto e pela CLI); declaração sem `--governance` | 0; código anterior falha nos 3 | `GOVERNANCE_COMMANDS` com `validate.py --root`; linha INFO com comando e exit bruto; guarda de governança fora da releitura de registro `concluída`. Desvio aceito: linhas `FAIL:` de outros `sdd/tasks/*.md` continuam julgadas por task (D-03), não pelo exit bruto |
| T-15 | `sdd/workflow.md` (passos 2–4 de `### 9. Fechar`) | testes de governança; `close --task` literal em GOV-CONTRATO e SKILLS-TRIAGEM; cópia com o workflow anterior | 0; 1 e 1; 0 e 0 | checks uma vez pelo passo 3 com `--governance`; passo 4 relê sem repetir; exit 1 no real só por input `sdd/workflow.md` alterado depois do fechamento dessas tasks (reobservado nas revisões r2 delas) |
| T-16 | `sdd/tools/sddtask.py` (`atomic_replace`), `test_closure.py`, `test_sddtask.py` | `ModeTests` (0600, 0640 em `--declare` e reversão), `test_elevate_preserves_mode`; código anterior | 0; 1 (0644) | `os.fchmod` no temporário com o modo do arquivo existente antes de `os.replace` (variante de D-12 sem depender do caminho) |

Checks no fim: `sdd/tools/tests` 148 testes exit 0; `validate.py --root .` e `check-ox.py` exit 1 só
por 16 inputs `stale` dos registros que citam os bytes anteriores (`sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/final-validate.log`).

Primeira verificação independente da r2 (logs em `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2-rodada1/`)
encontrou: D1 — `run-tests.py` exige o exit bruto do `check-ox.py`, então a ressalva por linhas de
outros registros não tinha efeito; D2 — registro de governança marcado `concluída` à mão passava em
`close --task` e `close --declare` sem `--governance`; D3 — o passo 3 afirmava reversão e exit do
passo 4 que o código não garante. Segunda rodada (itens T-17–T-20), outro implementador em contexto novo:

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-17 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `ReceiptTests` (marcação à mão, fluxo normal, bloco de revisão, substituição, recibo removido, recibo com exit 1); código anterior | 0; marcação à mão saía 0 | `--declare --governance` grava `- Declaração:` com os três exits antes da última `- Estado final:`; releitura de registro de governança `concluída` exige o recibo; guarda de `--governance` em toda declaração |
| T-18 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py` | `test_any_nonzero_exit_refuses` (um caso por check); dois testes antigos ajustados | 0 | exit ≠ 0 de qualquer check recusa; linhas de outros registros viram INFO com a origem |
| T-20 | `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_sddtask.py` | interrupção na releitura, erro do parser no passo 4 e na CLI, registro ilegível depois da troca, reversão falha, modo no instante de `os.replace`; mutação N10 | 0; N10 com 4 falhas | `except BaseException` com reversão antes de propagar; `check` sai 2 com `erro inesperado`; logs `sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/mutacao-n10.log` |
| T-19 | `sdd/workflow.md` (passos 2–4 de `### 9. Fechar`) | testes de governança | 0 (exceto registros com input stale) | texto restrito ao comportamento observado; diff em `sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/workflow-rodada2.diff` |

Contraprova geral com o `closure.py` anterior: 7 falhas e 5 erros (`sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r2/contraprova-closure-anterior.log`).
Checks: `sdd/tools/tests` 159 testes exit 0; `validate.py` e `check-ox.py` exit 1 só por 19 inputs
stale dos registros abertos. Efeito conhecido: registros de governança fechados antes do recibo
(ex.: ADOCAO-SDD-20261126) passam a mostrar “sem recibo” em `close --task`, que já saía 1 por
input alterado depois do fechamento; retomada por `--declare --governance` em revisão rN.

Falhas e tentativas abandonadas: nenhuma além das contraprovas.


### 8. Validação

Conferência de impacto de layout (verificador): `sdd/tools/*.py`, testes, `sdd/workflow.md` e template; nenhuma superfície renderizada nem configuração do revisor visual. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-44 | `sdd/tools/closure.py` | material | `99296d1b1e6210d04b1725475bb2a5060cc360372202ede1d58795dbfa6342de` |
| I-45 | `sdd/tools/sddtask.py` | material | `f8127161434d041b4cb95090cf063c7062047525ea76ca2c5c8e9c1ccb0df31d` |
| I-46 | `sdd/workflow.md` | material | `cea4cac116c8008352510bd6aa2b8dbe478a4be3e9875bea0a2992774ecd03a8` |
| I-47 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac09-injecoes.log` | oráculo | `8df1fdf055abfb84ea8bc8b0b514bf03cfd9e40c64dc1372348755cba04dcf0a` |
| I-48 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac03-injecao.log` | oráculo | `f8a4636154d3ae271bc52ac66f31901146c2adf93eb110152102955da921b591` |
| I-49 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac03-extra.log` | oráculo | `f1b216414d9800b4318a353307d805ca018189e29c81bf0458bcab39877943e4` |
| I-50 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac12-recibo-e-exits.log` | oráculo | `07f613d4d276249d3f33c8a625ed9e2eb57ca15365d40735dc4c1fe4ec0efced` |
| I-51 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac10-literal-copia-renovada.log` | oráculo | `8cc454aa374a986fc2b8314679333d1677654e6c8753da99e15b950279ea60a0` |
| I-52 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/mutacoes-r2b.log` | oráculo | `dfc8f050d619a3cbb125ff2f1ea2581a6da755bf03e557fac9d12ee807ccbc66` |
| I-53 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac10-quatro-tasks.log` | material | `19c2f35c379ff54be1be5d4e7f25b1b235919c3c5ccdb98a8c1986cea60d948e` |
| I-54 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac11-modo.log` | oráculo | `3dd90d994a6fcaef23876ccd8eeed588ff1dab236459f42027e68ea21dda1b1e` |
| I-55 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/contraprova-d1-d2-closure-rodada1.log` | oráculo | `1fb4798c5b3b3753e2a3b9313cf3278a581fb29bfb2b9dae781e1763eb96dcca` |
| I-56 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac13-confronto.txt` | oráculo | `3efcd8bbe68d9f22ec27d3ff9bda5309fcf8cb044360a4bf6175a6bd7aae99be` |
| I-57 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac14-cli.log` | oráculo | `dd3bf237e243700035cc0406e1799acadf16039dbe36319e76d5bfe0b2b81916` |
| I-58 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac01-casos.log` | oráculo | `b67f93b57982132207fb360b94a294a6591da750cf927b67c08ff8204a3937ce` |
| I-59 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac02-duas-tasks.log` | oráculo | `8c4bc6aba17793637a477ba9d9cf962d2f101a4012ba19def96c6ce3434ad643` |
| I-60 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac02-governance.log` | oráculo | `584d54e0b5718d3ec88b70b21ce034e074a5bed5cdcd3bffbf4b95beffef20e1` |
| I-61 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac04-ponta-a-ponta.log` | oráculo | `2742cb471b926e3d5be582a16fd8955d7f256d605ad5c34ad1bd1d25908f98d9` |
| I-62 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac05-elevacao.log` | oráculo | `4484c340465b43b7c47fb45a12495b2094423d440844d207d209bfe65ab64177` |
| I-63 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac07-layout-variantes.log` | oráculo | `2d267ac586ac307d31e0c22078d8a260bd59dab4f268ef8682ca283dbd6e34ab` |
| I-64 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/suite-sdd-tools.log` | oráculo | `b03190ef39f9c19e96f0b043593843de8f4725baa27e00e49d4e640c4a82885d` |
| I-65 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/ac08-inspecao.log` | oráculo | `04adf23aa21ebfd0fb6cc50f6be3fa05cd618f73dd33b845ad6eecb68312478d` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-09 | `fd016c0755914e86cf3fa4df53a60c00de1756e6854b9f0dfeb4d5e39a445e28` | 14 injeções próprias depois da troca, passo 4 em subprocesso | I-04, I-44, I-45, I-47, I-48, I-49 | exceções de input, decodificação, parser e outras: disco revertido, exit 1; registro 000, com bytes inválidos, removido ou alterado: conflito, exit 1, nada recriado; nenhum exit 0 nem traceback | APPROVED |
| AC-10 | `8370a5b3505c959d700a72a074ff73c0f546663cada0ef6a672e1821e0b20cdc` | runner injetado; passos 2–4 literais sob strace numa cópia com hashes renovados; mutações; tentativa de reconstruir o fechamento das quatro tasks de F1–F4 | I-44, I-46, I-50, I-51, I-52, I-53 | cada check roda 1 vez na declaração e 0 no passo 4; exit bruto na saída; declaração sem `--governance` recusada; fixture de governança: passo 4 exit 0; a execução sobre as quatro tasks não terminou (log incompleto, processo interrompido) | UNVERIFIED |
| AC-11 | `cb0c4aefa55d504453644e24bacfeda02d36c4213aca97202235c8202a2f0dad` | CLI com umask 022 e modo medido no instante de `os.replace`; mutação “modo depois da troca” | I-45, I-52, I-54 | 0600, 0640, 0444 e 0755 preservados em declaração, reversão e `elevate`, inclusive no temporário na troca; mutação detectada por 2 testes | APPROVED |
| AC-12 | `a325517abf35d06f27ba3957d53d6506ccc833feaa69f5dc63f4e2f75f414ef4` | marcação à mão, recibos forjados com exit ≠ 0 ou fora do formato, recibo em bloco anterior, fluxo normal; contraprova com o `closure.py` da primeira rodada | I-44, I-50, I-55 | sem recibo ou com recibo inválido: `close --task` e `close --declare` sem `--governance` saem 1 com bytes intactos; recibo gravado antes da última `- Estado final:`; passo 4 do fluxo normal sai 0 sem checks; D1 e D2 da primeira rodada não se reproduzem | APPROVED |
| AC-13 | `69f33b66e97584965a1df45a7dc0918fdde5a4f4857992ad30913e385981bad5` | confronto frase a frase dos passos 2–4 com 8 casos de exit e injeções | I-46, I-50, I-56, I-57 | 16 afirmações confirmadas; uma contradita: o passo 4 diz que `outra task` não muda o exit, mas input ilegível (chmod 000) de outro registro fechado faz `close --task` e `--declare` da task corrente saírem 2 sem linha `outra task` (`_other_tasks` → `freshness` lê bytes sem tratar `OSError`) | REJECTED |
| AC-14 | `3897fc79aca8e7cceda47b2669e24f831b80207a78b04d497a6d9361e585594c` | SIGINT real na releitura; erro do parser injetado no passo 4; 3 mutações | I-44, I-47, I-52, I-57 | reversão antes de propagar a interrupção (rc -2 depois do relatório); passo 4 com erro do parser sai 2 com `erro inesperado`, sem traceback; mutações detectadas | APPROVED |
| AC-01 | `d250c0c296c1472cfc9c47b7974fd6687441776b4f8e348cdc2bd419bd3de837` | 11 casos reexecutados e contraprova de `evidence --require-all` | I-44, I-45, I-58 | só aprovado e NA com motivo saem 0; nove casos saem 1 com o alvo e bytes intactos; A03 coberto | APPROVED |
| AC-02 | `968cf1c9f55b8210005792354e19f3dc34a9012b28372ccf5b6d7ca8c3f9d44d` | duas tasks e runner com `--governance` | I-44, I-59, I-60 | corrente fecha com duas `outra task INFO`; históricas saem 1; histórica sem seção 7 dá `outra task FAIL` | APPROVED |
| AC-03 | `6e5abdebb743aeae3928d0a836ac941ccc3c1835af9c454c858a1096f7f1c5ad` | `ac03.py` e `ac03extra.py` | I-44, I-45, I-48, I-49 | falha até a troca deixa `aberta`; releitura reprovada reverte; conflito ou falha dupla deixam `concluída`, como o passo 3 diz | APPROVED |
| AC-04 | `2d869d4bcf5cfd521b4280e187486b3a895cb897b5cb585fb1a37f42b72cb841` | ponta a ponta com linha de base `git archive 0d9faef` | I-45, I-12, I-61 | 80 linhas, 23 marcadores, 0 NA (base 94/24/3); fecha 0/0 | APPROVED |
| AC-05 | `f6cd9ddd5c0f391594f0ca08cbf94f3e02b48dea00f152e05f9afb6f955333a3` | `elevate` em fixture com hashes, Local nova e cópia de PLANO | I-45, I-62 | AC, I, SHA e revisões idênticos; registro fechado sai 2 sem escrita; elevado valida e fecha 0 | APPROVED |
| AC-07 | `02fbb1057897b243200075977a59cbce18cdbd6d343071e3c5205f5c70193831` | quatro variantes de layout e teste assinado da suíte | I-04, I-44, I-63, I-64 | APPROVED sem recibo, UNVERIFIED, NA e “sim” com “nenhum” saem 1 nomeando o AC ou o cabeçalho; caso assinado passa; 159 testes | APPROVED |
| AC-08 | `176ff317b1a39d0be508fde359d4f75f69eeaecae23775f28808e0bb13b614f0` | grep dos comandos; `check-ox.py` real e em cópia renovada | I-46, I-65 | cada comando descrito num lugar; real só com falhas stale deste registro; cópia exit 0 | APPROVED |

Verificação da segunda rodada da r2 por subagente Claude em contexto novo (independente); logs em `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r2b/`. AC-06 não afetado (`validate.py` sem mudança; saídas por task idênticas). Defeitos residuais registrados pelo verificador: recibo forjado com 0/0/0 e marcação à mão passam em `close --task`; mutação “recibo aceito de qualquer bloco” sobrevive à suíte (código correto, falta teste); Ctrl-C durante os checks dá traceback sem escrita e segundo Ctrl-C na reversão deixa `concluída` não verificada; troca não preserva ACL nem xattr; registro 0444 é sobrescrito; `governance_paths` só lê a coluna “Arquivos alterados”; registro removido durante a avaliação dá traceback.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r2.

### 9. Fechamento

- Documentação: `sdd/workflow.md` (passos 2–4 de `### 9. Fechar`).
- Inputs da seção 8 alterados no fechamento: nenhum depois da última observação.
- Checks de governança: `validate.py --root .` e `check-ox.py` exit 0 na raiz real depois da gravação desta seção 8; as três outras tasks de governança (GOV-CONTRATO, SKILLS-TRIAGEM, SDD-EVIDENCIA) fechadas por `close --declare --governance` com recibo de três exits 0 e relidas por `close --task` literal com exit 0 (observação do orquestrador em `sdd/tasks/SDD-FECHAMENTO-20261128/fechamento-r2-tres-tasks.txt`, não substitui a do verificador no AC-10).
- Pendências: AC-13 REJECTED → input ilegível de outro registro fechado faz o `close` da task corrente sair 2 (`_other_tasks` → `freshness` lê bytes sem tratar `OSError`), contra o passo 4 → tratar a leitura como aviso `outra task` com a origem, testar com chmod 000 e reobservar AC-13; AC-10 UNVERIFIED → a parte “`close --task` sai 0 nas quatro tasks” não terminou na verificação independente → reobservar depois de fechar esta task (as outras três já saem 0); defeitos residuais da seção 8 (recibo textual forjável, teste do recibo em bloco anterior, Ctrl-C durante os checks e duplo Ctrl-C na reversão, ACL/xattr, registro 0444, coluna única de `governance_paths`, registro removido durante a avaliação) → task de continuação; auditoria independente → aguarda parecer externo.
- Estado final: incompleta

## Revisão r3 — 2026-11-28

Motivo: o usuário (mantenedor), em 2026-11-28, confirmou a r2 incompleta e pediu uma r3 com três
pontos: corrigir o AC-13 (input ilegível de outra task deve virar aviso `outra task`, e o da
própria task continuar impedindo o fechamento); desfazer a dependência circular do AC-10,
dividindo a prova entre antes e depois da declaração; e definir o alcance do AC-12, com o recibo
tratado como registro operacional, limite explícito e teste que rejeite recibo de bloco anterior.
Plano r3 redigido pelo orquestrador; implementação e verificação em contextos novos distintos.

### 1. Prompt

- AC-10: os checks de governança rodam uma vez, na declaração, e a releitura confere o persistido | método: antes da declaração desta task, runner injetado num fluxo de fixture `close --declare --governance` seguido de `close --task`; `close --task` literal nas três tasks de governança já fechadas (GOV-CONTRATO-20261128, SKILLS-TRIAGEM-20261128, SDD-EVIDENCIA-20261128) | esperado: cada check executado uma vez na declaração e nenhuma na releitura da fixture; exit bruto na saída; declaração sem `--governance` recusada; exit 0 nas três tasks fechadas; a confirmação nas quatro tasks reais fica no passo 4 da etapa 9 desta task, depois da declaração
- AC-12: recibo `- Declaração:` como registro operacional da declaração | método: fixtures de registro de governança `concluída` sem recibo, com exit ≠ 0, fora do formato e com recibo só num bloco anterior; fluxo normal; leitura do passo 4 do workflow | esperado: os quatro primeiros saem 1 em `close --task` e em `close --declare` sem `--governance`; o fluxo normal grava o recibo no último bloco e o passo 4 sai 0 sem checks; o workflow declara que o recibo é texto do registro e não prova a execução
- AC-15: input ilegível na releitura separa outra task e task corrente | método: testes com permissão 000 num input de outro registro fechado e num input da própria task | esperado: outro registro → linha `outra task INFO` com o registro e o input, sem mudar o exit; própria task → falha `observação` com o AC e o input, exit 1; nenhum exit 2 nem traceback nesses casos; os três checks da declaração continuam decidindo pelo exit

### 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-4 | O recibo `- Declaração:` comprova a execução dos checks? | Tratar o recibo como registro operacional, com o limite explícito (recibo escrito à mão com formato e exits válidos não é detectado) e esta decisão registrada; procedência verificável fica fora desta task | AC-12, etapa 9 |
| Q-5 | Como observar o AC-10 se a releitura literal desta task só sai 0 depois de ela ser declarada? | Dividir a prova: antes da declaração, fixture e as três tasks já fechadas; depois da declaração legítima, o passo 4 confirma as quatro tasks reais | AC-10, etapa 9 |

### 3. Especificação

- REQ-12: A declaração com `--governance` grava no último bloco de fechamento um recibo com o exit de cada check; a releitura de registro de governança `concluída` exige recibo válido nesse bloco; o recibo é registro operacional, não prova de execução, e o workflow declara esse limite.
- REQ-15: Input ilegível na releitura vira diagnóstico, não exceção: de outro registro, aviso `outra task` com registro e input; da task corrente, falha de observação com AC e input.
- AC-15 → REQ-15

Cenários rejeitados: input de outro registro com permissão 000 → aviso `outra task`, exit inalterado; input da própria task com permissão 000 → falha de observação, exit 1; recibo válido só num bloco anterior → `close --task` sai 1.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-16 | REQ-15 | `freshness` passa a devolver status `unreadable` (problema) com o erro de leitura no diagnóstico, em vez de propagar `OSError`; `closure` mostra o `unreadable` de outro registro como `outra task INFO` e o da task corrente como falha de observação | Capturar só no `closure` por task, descartado porque perde qual input falhou e deixa `evidence --check` com traceback |
| D-17 | REQ-12 | Teste que rejeita recibo só em bloco anterior; frase no passo 4 do workflow com o limite do recibo | Procedência verificável do recibo (assinatura), descartado por decisão Q-4 |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/reliability-engineering/SKILL.md` | falha de leitura parcial na releitura | falha contida no diagnóstico, sem derrubar a avaliação |
| `.codex/skills/software-testing/SKILL.md` | testes dos dois casos e do recibo em bloco anterior | contraprova contra o código anterior |
| `.codex/skills/technical-documentation/SKILL.md` | limite do recibo no passo 4 | afirmar só o observável |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-21 | D-16 | `sdd/tools/sddtask.py` (`freshness`), `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_evidence_diagnostics.py` (implementador) | — | AC-15: permissão 000 em input de outro registro fechado e da própria task; `evidence --check` com input ilegível | outro registro → INFO sem mudar exit; própria → falha de observação e exit 1; sem traceback; testes falham no código anterior | `reliability-engineering` |
| T-22 | D-17 | `sdd/tools/tests/test_closure.py` (implementador) | — | AC-12: recibo válido só num bloco anterior | `close --task` sai 1; teste falha com a mutação “recibo de qualquer bloco” | `software-testing` |
| T-23 | D-17 | `sdd/workflow.md`, só o passo 4 de `### 9. Fechar` (implementador) | T-21 | AC-12: leitura do passo 4; testes de governança | passo 4 declara que o recibo é texto do registro e não prova a execução; testes exit 0 | `technical-documentation` |

### 6. Coerência

Matriz (`validate.py --matrix`): exit 1 — matriz sem órfão nem item sem teste; a única falha é a observação vigente do AC-12 com o critério anterior à r3, reobservada na etapa 8 desta revisão

Conflitos com POL/GOV/RQ: nenhum. O alcance menor do AC-12 é decisão do mantenedor (Q-4), registrada; não há mudança de política.

### 7. Execução

Primeiro implementador r3 interrompido no fim da sessão anterior, depois de gravar o código de
T-21 e os testes de T-21/T-22 (hashes conferidos na retomada); outro implementador em contexto
novo revisou esse trabalho, completou os testes pela CLI, fez T-23 e as contraprovas por mutação
(as cópias do código anterior se perderam com a limpeza do scratchpad). Logs em `sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r3/`.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-21 | `sdd/tools/sddtask.py` (`_path_status`, `derived_output`, `PROBLEM_STATUSES`), `sdd/tools/closure.py`, `sdd/tools/tests/test_closure.py`, `sdd/tools/tests/test_evidence_diagnostics.py` | `UnreadableInputTests` (CLI em processo separado), `test_direct_input`, `test_derived_dependency`; mutações a1, a2, b, c | 0; cada mutação derruba os testes correspondentes | `unreadable` como status de problema; outro registro → `outra task INFO` sem mudar o exit; própria task → falha de observação, exit 1; `evidence --check` sai 1 sem traceback. Com `--governance`, input ilegível de outro registro fechado continua FAIL via `V.task_errors` (D-03; `validate.py` real também sairia 1) |
| T-22 | `sdd/tools/tests/test_closure.py` | `test_valid_receipt_only_in_previous_block_fails_reread`; mutação d (recibo de qualquer bloco) | 0; 1 | a mutação que sobrevivia na r2 agora é detectada |
| T-23 | `sdd/workflow.md` (passo 4 de `### 9. Fechar`) | testes de governança | 105 de 106 ok; a falha é `test_real_repository_passes` pelos inputs stale desta task | frase: “O recibo é texto do registro (registro operacional da declaração) e não prova a execução dos checks.” |

Checks: `sdd/tools/tests` 165 testes exit 0 (`sdd/tasks/SDD-FECHAMENTO-20261128/execucao-r3/suite-sdd-tools-final.log`); `validate.py` e
`check-ox.py` exit 1 só pelas 16 observações desta task com input ou critério anteriores à r3;
`close --task` das três tasks de governança fechadas sai 1 só por inputs alterados depois do
fechamento (reobservados nas revisões r3 delas).

Falhas e tentativas abandonadas: interrupção do primeiro implementador (acima).

### 8. Validação

Conferência de impacto de layout (verificador): `sdd/tools/sddtask.py`, `sdd/tools/closure.py`, testes e passo 4 de `sdd/workflow.md`; nenhuma superfície renderizada nem configuração do revisor visual. “não” mantido.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-66 | `sdd/tools/closure.py` | material | `34f98c2c0496442b9eb087423525cd70b43a5c1fbea888274027cbf93c221f18` |
| I-67 | `sdd/tools/sddtask.py` | material | `1418bd792a3cfe2383550e5394e307b4f455a481d6c4d13f64d5d47c189ffdae` |
| I-68 | `sdd/workflow.md` | material | `6b995a984f3ea90b8140ee0678d5a170ea5e3d58c0d0080aa8331751bd1a575a` |
| I-69 | `sdd/tools/tests/test_closure.py` | material | `9f63af7c3479289cddeb2f6949beda66c93ba72d9eaf317893975f75d17b8c10` |
| I-70 | `sdd/tools/tests/test_evidence_diagnostics.py` | material | `cc3aa5e90d8f250473f58d077bfb8c7abecae950423732304480402564092a85` |
| I-71 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac01-casos.log` | oráculo | `b67f93b57982132207fb360b94a294a6591da750cf927b67c08ff8204a3937ce` |
| I-72 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac02-duas-tasks.log` | oráculo | `e67b00ffff42d9027d308de5b39e0bba1a21b5a9dbe05131e54d95c0330eb52d` |
| I-73 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac02-governance.log` | oráculo | `2cbd33cdfb46a5045285e7cee0f7ceb6a69db7debd27a50af7389e4f97e15163` |
| I-74 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac03-injecao.log` | oráculo | `e34639a5ffa18cecb62e356d0577434242d466167716ed1311786ece77a30304` |
| I-75 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac03-extra.log` | oráculo | `fb7ea18f93772055e2c2cfc9c3f29f3cbba24c258688c373d4676b63f1cce65b` |
| I-76 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac04-ponta-a-ponta.log` | oráculo | `2742cb471b926e3d5be582a16fd8955d7f256d605ad5c34ad1bd1d25908f98d9` |
| I-77 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac05-elevacao.log` | oráculo | `d4a55131c12efa673b54069f62a7552408a9d7026b2d51d1c963eda86697e787` |
| I-78 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac07-layout-variantes.log` | oráculo | `2b8df23623a373ad30004ee33bc78e4a7a3847970b3b63d08a1e4f79b636f720` |
| I-79 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/suite-sdd-tools.log` | oráculo | `96b78f0b27e1039cce3d4778f57e56aaeb6a02dba111732f83e3ef2f89e0d6dd` |
| I-80 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac08-inspecao.log` | oráculo | `43401a3935e40b7d17347f5bbd44c2884468f23727e9f785782a9749ecb0bbe0` |
| I-81 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac08-check-ox-copia.log` | oráculo | `c2dd74df424d1224226a57caac5734525497b531a31dcac0932762da7ae60c1e` |
| I-82 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac09-injecoes.log` | oráculo | `e7ba96007bca474df608a962d0d1efe2cf8ab3e5c3a1701d1b09691ec61e9679` |
| I-83 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac11-modo.log` | oráculo | `19f30c2c4bbf56f4131ff632dec63d464907d869182d40625dc9bfedc86b619c` |
| I-84 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/mutacoes-r2b-reexec.log` | oráculo | `2304899906da6efabe5617b54679d1b6748991f45f0a28d3a342f5887c79b3d9` |
| I-85 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac12.log` | oráculo | `3eee6168ce2ad8de4072c60826664a0c57ff9560550934ad76a0921019a99cc3` |
| I-86 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac12-ac15-extra.log` | oráculo | `7655445b4b23554129f1e50004055d7b20e3e7c2751f85a9ed196230e53097b8` |
| I-87 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/mutacoes-r3.log` | oráculo | `2ce1a861d1f5679bb1877dcfbf32a391a70029492f4229c37492332956314990` |
| I-88 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac13-confronto.txt` | oráculo | `7e27a68a73e5734b4538250fa1f23bf34e6f51061677148f96474ed01d35c0ee` |
| I-89 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac14-cli.log` | oráculo | `1cbfd92e69c077d62fece351ddaa0b9c09251e29342a20b19aa0c037f78f68a1` |
| I-90 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac15-ilegivel.log` | oráculo | `1bcc7e16f178e95311d55676067520e88c18d79c658fa9edb848b235a3ed2eae` |
| I-91 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/ac10-runner.log` | oráculo | `1e25fda535371ce119351818323f3277a2b44e4302c3587395dee510d7edfa11` |
| I-92 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/01-cabecalho-recibo.txt` | oráculo | `0cf9316175a994c03677232c582baf9dff28596e7c1fdd46e57334cd347e75a1` |
| I-93 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/02-close-GOV-CONTRATO-20261128.txt` | oráculo | `5a4de17c3c72ddbc399786c57b0257e169d37d112d9765fdc2553deca96a84be` |
| I-94 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/02-close-SDD-EVIDENCIA-20261128.txt` | oráculo | `a62d9ac13a53fce821dacd8a30235ad083ac81d47b2834f5e5b6653e5a04b9ac` |
| I-95 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/02-close-SKILLS-TRIAGEM-20261128.txt` | oráculo | `0c9ae2261860a267f3469854cb0a26bc0573cb27cadf29c3331c6eed607be8d1` |
| I-96 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/03-strace-GOV-CONTRATO-20261128.txt` | oráculo | `6692aea2a9f2acde5069bc9d083d9bc25502347cb1ef67da1efa7a33da4a87e6` |
| I-97 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/03-strace-SDD-EVIDENCIA-20261128.txt` | oráculo | `bab19b6a87fe7f125c64547a6bf216540a2cac0e096d14013f63595545d4710a` |
| I-98 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/03-strace-SKILLS-TRIAGEM-20261128.txt` | oráculo | `e75f284c161a3fd33951750ed34cb407d308acd6608a5cf6b01eac6532257852` |
| I-99 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/03-strace-resumo.txt` | oráculo | `28d06d1a57eee4ec0dc252fa486112b5f6f58aa11a970d01a29d961628699497` |
| I-100 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/04-wrapper-GOV-CONTRATO-20261128.txt` | oráculo | `39279110dcc8bdd83dbe8be9e7722b5ccf1513a5b524f26422e0804aa4046c68` |
| I-101 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/04-wrapper-SDD-EVIDENCIA-20261128.txt` | oráculo | `1f6a87ddbf760af6bcbdff6061271e74f0b6ade64bdcef626190bcad4cae8be1` |
| I-102 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/04-wrapper-SKILLS-TRIAGEM-20261128.txt` | oráculo | `eb64f75535677c91c38ee0197770e285586156f45739d7e80b2d3e4182776d8f` |
| I-103 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/04-wrapper-resumo.txt` | oráculo | `6981b7cb2a434e4424e1a3a94fd767e19f1f6782729d9f02032b04cd45613484` |
| I-104 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/05-controle-positivo-strace.txt` | oráculo | `6cbdba13a0f5c6c2157cf3472766587395596db6d202ffa5f7b9bfca5e5b168c` |
| I-105 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/06-contraprova-close.txt` | oráculo | `4695b06a6d8a6e5ffca52d6719e9850307d7b5789ac33f7c9a16d4db3f5132d6` |
| I-106 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/06-contraprova-diff.txt` | oráculo | `449517c7b9ad5423fc2b9d1988287abd44750562cb139ce638a548cc266557bc` |
| I-107 | `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3-ac10/07-controle-copia-GOV.txt` | oráculo | `7849c30a4c4dccdb99a8313c7e6c4e7677a2c1631cbe66c6130a58690025ad30` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d250c0c296c1472cfc9c47b7974fd6687441776b4f8e348cdc2bd419bd3de837` | 11 casos pela CLI, um por condição, e `evidence --check --require-all` | I-04, I-66, I-67, I-71 | só aprovado e NA com motivo saem 0; os nove outros saem 1 com AC ou input e bytes intactos | APPROVED |
| AC-02 | `968cf1c9f55b8210005792354e19f3dc34a9012b28372ccf5b6d7ca8c3f9d44d` | históricas concluída e bloqueada com drift, uma aberta e a corrente; runner com `--governance` | I-66, I-67, I-72, I-73 | corrente fecha com duas `outra task INFO`; históricas saem 1 com retomada rN; com `--governance` blocos separados e exit bruto | APPROVED |
| AC-03 | `6e5abdebb743aeae3928d0a836ac941ccc3c1835af9c454c858a1096f7f1c5ad` | injeções antes e depois da troca | I-66, I-67, I-74, I-75 | falha até a troca deixa `aberta`; releitura reprovada reverte; conflito ou falha dupla deixam `concluída`, como o passo 3 diz | APPROVED |
| AC-04 | `2d869d4bcf5cfd521b4280e187486b3a895cb897b5cb585fb1a37f42b72cb841` | ponta a ponta com linha de base `git archive 0d9faef` | I-12, I-67, I-76 | 80 linhas, 23 marcadores, 0 NA (base 94/24/3); declaração e fechamento 0; `validate` 0 | APPROVED |
| AC-05 | `f6cd9ddd5c0f391594f0ca08cbf94f3e02b48dea00f152e05f9afb6f955333a3` | `elevate` em fixture com hashes, Local nova e cópia de PLANO | I-67, I-77 | AC, I, SHA e revisões idênticos; fechada sai 2 sem escrita; elevado passa `--matrix` e fecha 0/0 | APPROVED |
| AC-07 | `02fbb1057897b243200075977a59cbce18cdbd6d343071e3c5205f5c70193831` | quatro variantes de layout e teste assinado da suíte | I-04, I-66, I-78, I-79 | APPROVED sem recibo, UNVERIFIED, NA e “sim” com “nenhum” saem 1 nomeando AC ou cabeçalho; 165 testes | APPROVED |
| AC-08 | `176ff317b1a39d0be508fde359d4f75f69eeaecae23775f28808e0bb13b614f0` | grep dos comandos; `check-ox.py` real e em cópia renovada | I-68, I-80, I-81 | cada comando descrito num lugar; real só com falhas de registros de task; cópia sem falha de link ou âncora | APPROVED |
| AC-09 | `fd016c0755914e86cf3fa4df53a60c00de1756e6854b9f0dfeb4d5e39a445e28` | 14 injeções depois da troca com passo 4 em subprocesso | I-66, I-67, I-82, I-75 | exceções revertem com exit 1; registro 000, inválido, removido ou alterado: conflito exit 1, nada recriado; sem exit 0 indevido nem traceback | APPROVED |
| AC-11 | `cb0c4aefa55d504453644e24bacfeda02d36c4213aca97202235c8202a2f0dad` | umask 022, modo no instante de `os.replace`; mutação | I-67, I-69, I-83, I-84 | 0600, 0640, 0444 e 0755 preservados em declaração, reversão e `elevate`; mutação pega por 4 testes | APPROVED |
| AC-12 | `ece0400b81d9db613e322dfaa508a5416a74b04c8b2dda8b55d9b60f7921bdda` | sem recibo, recibo com exit 1 e 2, fora do formato, só no bloco anterior; fluxo normal; passo 4; mutações | I-66, I-69, I-68, I-85, I-86, I-87 | os quatro casos saem 1 nos dois comandos, com retomada `--declare --governance` e 0 checks; fluxo normal grava o recibo e o passo 4 sai 0; mutação “recibo de qualquer bloco” detectada; passo 4 declara que o recibo não prova a execução; recibo forjado com 0/0/0 passa (limite Q-4) | APPROVED |
| AC-13 | `69f33b66e97584965a1df45a7dc0918fdde5a4f4857992ad30913e385981bad5` | confronto de 17 afirmações dos passos 2–4, inclusive o caso que reprovou na r2 | I-68, I-66, I-88, I-90, I-85, I-82, I-89 | nenhuma afirmação contradita; exit ≠ 0 de qualquer check recusa; o caso da r2 sai `outra task INFO` sem exit 2 nem traceback | APPROVED |
| AC-14 | `3897fc79aca8e7cceda47b2669e24f831b80207a78b04d497a6d9361e585594c` | SIGINT real na releitura; erro do parser nos passos 3 e 4; mutações | I-66, I-67, I-89, I-84 | reversão antes de propagar; passo 4 sai 2 com `erro inesperado`, sem traceback; mutações detectadas | APPROVED |
| AC-15 | `e1b30bf58b962f06fc41608c0a97c78e24bcbc5bda43838f5653adcc49ac7fd8` | permissão 000 pela CLI em cinco cenários (input de outro registro, o registro da outra task, input da própria task aberta e concluída, diretório); `--governance`; mutações | I-67, I-66, I-69, I-70, I-90, I-86, I-87 | outro registro: `outra task INFO` com registro e input, exit inalterado; própria task: falha de observação, exit 1, `evidence --check` 1 sem traceback; nenhum exit 2; com `--governance` os checks decidem; mutações a1, a2, b, c detectadas | APPROVED |
| AC-10 | `765b03f188211eee43ee0b67b1320eba7d3bca9446b84e32cb45e4a8aa9b5691` | parte de fixture antes da declaração (runner injetado, I-91); depois da redeclaração das três tasks de governança fechadas, por outro verificador em contexto novo: cabeçalho e recibo conferidos, `close --task` literal da raiz, `strace -f -e trace=execve` e wrapper que faz falhar qualquer subprocesso, contraprova numa cópia sem o recibo | I-66, I-67, I-91, I-92, I-93, I-94, I-95, I-96, I-97, I-98, I-99, I-100, I-101, I-102, I-103, I-104, I-105, I-106, I-107 | fixture: 1/1/1 execuções na declaração e 0 na releitura, exit bruto na saída, declaração sem `--governance` recusada; as três tasks: `Estado: concluída` com recibo de três exits 0, `close --task` exit 0, nenhum `validate.py`, `check-ox.py` ou `run-tests.py` executado; cópia sem recibo sai 1 apontando `--declare --governance` | APPROVED |

Verificação r3 antes da declaração por subagente Claude em contexto novo; logs em `sdd/tasks/SDD-FECHAMENTO-20261128/verificacao-revisao-r3/`. AC-06 não afetado (saídas por task idênticas às da r2b). AC-10: a parte de fixture foi observada (I-91: 1/1/1 execuções na declaração, 0 na releitura, exit bruto na saída, declaração sem `--governance` recusada); a parte das três tasks fechadas fica para depois da redeclaração delas (Q-5). Lacunas registradas: com `--governance`, input ilegível de outro registro fechado também gera `outra task FAIL` via `V.task_errors` (o `validate.py` real sai 1 no mesmo cenário); a mensagem “corrigir antes cada falha acima” sai antes das falhas; segundo Ctrl-C na reversão deixa `concluída` não verificada com rc -2; Ctrl-C durante os checks dá traceback sem escrita.

Contexto do validador: independente — subagente Claude em contexto novo, sem participação no plano ou na implementação da r3.

### 9. Fechamento

- Documentação: `sdd/workflow.md` (passo 4 de `### 9. Fechar`: limite do recibo).
- Inputs da seção 8 alterados no fechamento: nenhum depois da observação r3.
- Checks de governança: rodados uma vez por `close --declare --governance` desta task (recibo abaixo); confirmação do passo 4 nas quatro tasks de governança em `sdd/tasks/SDD-FECHAMENTO-20261128/passo4-quatro-tasks.txt`, gravado depois da declaração.
- Pendências: recibo é registro operacional e não prova a execução (decisão Q-4; recibo forjado com 0/0/0 passa); renovação de hash não se distingue de observação nova; com `--governance`, input ilegível de outro registro fechado também falha via `V.task_errors`; mensagem “corrigir antes cada falha acima” sai antes das falhas; segundo Ctrl-C na reversão e Ctrl-C durante os checks; ACL/xattr e registro 0444; `governance_paths` lê só a coluna “Arquivos alterados”; `stage9_errors` não detecta remoção de “na raiz do checkout efetivo” → task de continuação; auditoria independente → aguarda parecer externo.
- Declaração: close --declare --governance em 2026-11-28; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída


## Revisão r4 — 2026-11-30

Motivo: Correção dos achados C1 e C2 do parecer externo r1 e reobservação no checkout atual

- Base de governança: `sdd/tasks/SDD-FECHAMENTO-20261128/base-r4.json` | SHA-256: `cbfb4e6afebbc845d8078095d86568228329ffca2782877fce6efe4be9a1506d`


### 1. Prompt

#### 1 - Objetivos

Atender o pedido “faça a correção de tudo” no escopo do parecer externo F2 r1 e da análise apresentada ao mantenedor. Corrigir C1 e C2 e reobservar os critérios no checkout atual.

#### 2 - Requisitos

- C1 ACEITA. Comparar os marcadores do template Local por identidade e multiplicidade. Uma substituição com a mesma contagem deve reprovar.
- C2 ACEITA. Gravar hashes por troca atômica a partir dos bytes observados, preservando o original em falha anterior à troca e recusando conflito detectável.
- Reexecutar os métodos dos critérios afetados, conferir os registros reais e o caminho de governança e atualizar o estado da auditoria em `sdd/project.md`.

#### 3 - Restrições

- Preservar as alterações preexistentes capturadas na base r4, as observações históricas e o parecer publicado.
- Não realizar downloads, commits, push, publicação, reauditoria, verificação completa ou alteração do kit externo.
- Não renovar hashes antigos para aparentar observação nova, reduzir critérios nem tratar testes locais como parecer externo.

#### 4 - Critérios de Aceitação

- AC-10: os checks de governança rodam uma vez na declaração e a releitura confere o persistido da versão observada | método: fixture contando execuções e rejeitando declaração sem governança; releitura das três tasks GOV-CONTRATO, SKILLS-TRIAGEM e SDD-EVIDENCIA no commit auditado `8b5f0b5` e no checkout atual | esperado: 1 execução de cada check na declaração da fixture e 0 na releitura; declaração sem governança recusada; as três tasks saem 0 no commit auditado; no checkout atual divergências posteriores exigem retomada, com 0 subprocessos na releitura; a confirmação real desta revisão ocorre no passo 4 da etapa 9
- AC-16: C1 compara identidade e multiplicidade dos marcadores do template Local | método: teste nominativo e contraprova que substitui um marcador mantendo a contagem | esperado: template vigente passa e substituição reprova
- AC-17: C2 preserva o registro durante escrita de hashes com falha ou conflito detectável | método: testes de escrita parcial, erro de troca, interrupção, edição concorrente, modo e finais de linha, mais CLI de sucesso e erro | esperado: sucesso preenche só células elegíveis; falha antes da troca preserva bytes e modo; conflito preserva edição concorrente; temporário removido; erro CLI com exit não zero e diagnóstico pertinente
- AC-18: resposta ao parecer e documentação correspondem às correções e à versão julgada | método: inspeção do parecer, código, testes e documentos; conferência dos métodos e resultados reobservados dos critérios dependentes | esperado: C1/C2 ACEITA com correção e regressão observadas, estado da auditoria vinculado ao parecer e sua versão, documentação coerente com a implementação e novas observações com seus materiais e oráculos

#### 5 - Entrega

Código, testes, documentação afetada e esta revisão com anexos em `sdd/tasks/SDD-FECHAMENTO-20261128/r4/`. Regra de conclusão permanece a da tarefa, com os ACs obrigatórios APPROVED ou NOT APPLICABLE justificado e fechamento canônico com exit 0.

### 2. Esclarecimentos

SUPOSIÇÃO: “tudo” abrange os achados e lacunas da análise do parecer F2, incluindo a vigência no checkout atual. AC-10 explicita a versão julgada para preservar o diagnóstico de drift posterior em outras tasks. Nova auditoria independente depende da rodada do mantenedor. Checks reais da declaração e sua releitura são gates da etapa 9, após observações da etapa 8, conforme a divisão já adotada em Q-5.

### 3. Especificação

- REQ-16: O teste do template Local verifica a identidade e multiplicidade dos marcadores e detecta substituição de mesma contagem.
- REQ-17: A escrita de hashes usa bytes de uma base observada, troca atômica, preservação de modo e recusa de conflito detectável antes da troca.
- REQ-18: A resposta a C1/C2, a documentação e as observações atuais sustentam o fechamento por versão e os checks reais de governança.
- AC-16 → REQ-16
- AC-17 → REQ-17
- AC-18 → REQ-18

Cenários rejeitados incluem marcador trocado, escrita parcial, troca que falha, interrupção e registro editado entre leitura e troca. Limite de concorrência é a janela entre a última comparação e `os.replace` contra escritor não cooperante.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-18 | REQ-16, REQ-04 | Inventário literal com multiplicidade e contraprova de mesma contagem | Limite numérico conserva a lacuna C1 |
| D-19 | REQ-17, REQ-03, REQ-11, REQ-14 | Uma leitura de bytes alimenta parser e candidato; helper de troca atômica com comparação de base perto da troca | Escrita direta pode truncar; lock global amplia o contrato sem resolver escritor não cooperante |
| D-20 | REQ-18, REQ-08, REQ-10, REQ-13 | Reobservação por versão e novos inputs; atualização documental; fechamento canônico real | Recarimbar hashes antigos elimina a distinção entre histórico e observação atual |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | pedido e escopo r4 | critérios observáveis e conclusão |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | aceite e reobservação | critérios ligados a material e oráculo atual |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | escrita atômica e concorrente | base de bytes, preservação e limites |
| `.codex/skills/software-testing/SKILL.md` | testes e contraprovas pelo planejador e especialistas | falhas injetadas e detecção de regressão |
| `.codex/skills/technical-documentation/SKILL.md` | estado do parecer e documentação pelo responsável | alinhamento entre código e referências |

ADR: NOT APPLICABLE — implementação das políticas vigentes POL-05 e POL-06.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-24 | D-18 | `sdd/tools/tests/test_closure.py` (implementador) | — | AC-16, AC-04 com inventário e troca de mesmo tamanho | original passa e contraprova reprova | `software-testing` |
| T-25 | D-19 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` (implementador) | — | AC-17, AC-03, AC-11, AC-14 com falhas de escrita, interrupção e concorrência | bytes e modo preservados; CLI diagnostica; casos passam | `workspace-integrity-engineering` |
| T-26 | D-20 | `sdd/project.md`, documentação afetada e anexos r4 (implementador e verificador em arquivos disjuntos); registro (orquestrador) | T-24, T-25 | AC-18, AC-08, AC-10, AC-13 com inspeção, reobservação e fechamento | estado documentado e comandos exit 0 | `autonomous-verification-engineering` |

### 6. Coerência

Matriz `python3 -B sdd/tools/validate.py --root . --task SDD-FECHAMENTO-20261128 --matrix` executada antes da implementação, exit 0 com REQ-01 a REQ-18. Na primeira execução o cabeçalho ainda dizia concluída e gerou falhas de estado; corrigido para incompleta nesta revisão. A reobservação está UNVERIFIED até retorno do verificador.

Conflitos com POL/GOV/RQ: nenhum.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-24 | `sdd/tools/tests/test_closure.py` | 47 testes closure; contraprova limite de 23 marcadores | 0 no controle; 1 no mutante | C1 ACEITA. Inventário literal com multiplicidade detecta marcador inesperado e repetição de marcador existente com mesma contagem total |
| T-25 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_sddtask.py` | 47 testes sddtask; contraprovas write_text, sem precondição e sem reparse; suíte SDD 195 testes | 0 controles; 1 em cada mutante; 0 suíte | C2 ACEITA. Snapshot único, troca atômica, comparação imediata antes da troca, modo e EOL preservados; conflito exit 1 e falha de gravação exit 2 |
| T-26 | `sdd/project.md`, `docs/development/local-artifacts.md`, `sdd/tasks/SDD-FECHAMENTO-20261128.md`, `sdd/tasks/SDD-FECHAMENTO-20261128/r4/` | inspeção de documentação e verificação independente registrada abaixo | 0 | Estado do parecer r1 e alcance por versão atualizados; guia descreve atomicidade e janela residual; registro integra respostas e novos inputs |

Implementador em contexto novo `/root/f2/implementacao`. Logs e script de contraprovas em `r4/execucao/`. Planejador em contexto novo `/root/f2/planejamento` examinou responsabilidades, precondição e oráculos antes da implementação. `git diff --check` focado exit 0. Alterações preexistentes permanecem identificadas pela base r4, inclusive inventário de governança e layout de registros de outras tasks.

Falhas e tentativas abandonadas: a primeira matriz acusou cabeçalho concluída com observações UNVERIFIED, corrigido para incompleta antes da implementação. A primeira execução do harness de mutações encontrou temporário retido por mock de `os.replace`; o teste foi corrigido para encaminhar a chamada ao filesystem real. Harness e suíte foram repetidos com exit 0. Os quatro mutantes foram rejeitados por asserções, conforme logs. As cópias mutadas foram descartadas após a coleta.

### 8. Validação

Conferência de impacto de layout pelo verificador independente. Superfícies examinadas são CLI Python, testes e documentação de governança. Nenhum componente, estilo, token ou superfície renderizada foi criado ou alterado. Os casos visuais exercitam o gate em fixtures assinadas. Impacto de layout permanece não.

A observação provisória de triagem UNVERIFIED foi substituída após execução independente. As observações r1–r3 permanecem em suas camadas. Todos os critérios são reobservados nesta revisão com novos inputs. Ambiente e comandos estão no input de configuração; as sondas usam falhas injetadas em cópias descartáveis e a versão histórica identificada.

#### Triagem (obsoletas)

Motivo: observações provisórias substituídas pela execução independente registrada abaixo.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-02 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-03 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-04 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-05 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-06 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-07 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-08 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-09 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-10 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-11 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-12 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-13 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-14 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-15 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-16 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-17 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |
| AC-18 | <64 hex> | Triagem da revisão r4 | — | Reobservação pendente da implementação e verificação independente | UNVERIFIED |

#### Observações atuais

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-108 | `sdd/tools/closure.py` | material | `105f636c1a33adde5326353dbd1cafd191465cdb96c53fcbf1a9f9c435940920` |
| I-109 | `sdd/tools/sddtask.py` | material | `2cf4cc0e67e50f596bf68b832150434540f2db05b69280c4b7e9fc1a75b2e4b7` |
| I-110 | `sdd/tools/validate.py` | material | `3befb79fc4fd1d2379548ea6467dbbfab9a9cc6e7a3bf5f1036e682e0b5c082d` |
| I-111 | `sdd/tools/visual_gate.py` | material | `370ffeaae8e5f13baebe2532b213772fb61d20400fa37d0baa7e094964dc062c` |
| I-112 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/probes.py` | oráculo | `404c22a23021209324800fad7700b9e06d628ae9c4efe6077bada28a4829bf79` |
| I-113 | `sdd/tools/tests/test_closure.py` | oráculo | `9e399f3546e0112f06ebd4e8e2fa5897a033ed67ce279edf85c6ac4aee7cb515` |
| I-114 | `sdd/workflow.md` | oráculo | `fe1ab72093952b2684531002c8469a0411358f8442152ad7354880b6451c6d83` |
| I-115 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/probes.json` | material | `5777ef317380cbba7fd3bf60b1ea295f29214b3e979d76c4912e262a2999847e` |
| I-116 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-closure.log` | material | `8b8441f54428afdbbac6e38256b9dc989d6abf68f1e3c1de493569ed49e7b88f` |
| I-117 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/execucao.json` | configuração | `2f8826d6f99ace59fe7e7fe7b60850f81e9d599f0e8cb68be31e20795ca41297` |
| I-118 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/parecer.md` | oráculo | `dfa9435a37313a96106aa4c9f4a2e1e838e3ea1f6a7b787b38fbdc7d48866800` |
| I-119 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/releitura.py` | oráculo | `304fbf1d0d11a7427236863acd22381448c98b57a94d09a5bd916902e343ad72` |
| I-120 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/releitura-atual.json` | material | `68ed5d5285c1d28ae5f2b017d9151a18f2a6954afd2561c860adc34086b333b2` |
| I-121 | `sdd/templates/task.md` | material | `d6439af7180b18a95cb31133c20255cd4868290a8dddb5ef75cc90bbb0a9503b` |
| I-122 | `sdd/tools/tests/test_sddtask.py` | oráculo | `6da9957bb02955405c23434f749baf8f14d915abe1a1e2aeacb3910b41d0d3fc` |
| I-123 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-sddtask.log` | material | `c0db9104a38dc9327b387c0f4db7be983bdfd121689f73c7bb1881ef74fe6519` |
| I-124 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/evidencias-entrada.json` | material | `d9be0115a84fdc7868685acb6a4d0183f295cda7d10b29abeedd895964325171` |
| I-125 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/evidencias.py` | oráculo | `73f737ea928ef4d86ffcafec5b603c14227f8d872366d019c981843a70b64382` |
| I-126 | `sdd/tools/tests/test_validate.py` | oráculo | `91117fcfa626be21e1dbbf0748799e2c23636758603acf7a796a47896ffccac8` |
| I-127 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/evidencias-pos.json` | material | `51e272f5d416453ac1c7ce4fb04eb1b798825883377d527d921b9a45ab193274` |
| I-128 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-validate.log` | material | `8563662bce9201b67e263d12a069cce7c53c6d55ab79eb016c4015420fc9a8a4` |
| I-129 | `sdd/tools/tests/test_visual_gate.py` | oráculo | `5407d60c75000934c434f6ff0cf77ef434a1fe0e24a2257cb8e6a537530b3368` |
| I-130 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-visual-gate.log` | material | `5f9c3ee2197c7d53d2330e2238bda07c58db3e17aeca222f95b64dbd6dd26b61` |
| I-131 | `sdd/workflow.md` | material | `fe1ab72093952b2684531002c8469a0411358f8442152ad7354880b6451c6d83` |
| I-132 | `docs/development/local-artifacts.md` | material | `2457c0123fb4abe58fda43d34feba89d19e8a858eb2f3b831868440a754889ee` |
| I-133 | `tools/governance/tests/test_check_ox.py` | oráculo | `7e3751cd43921dac79b80225a6a750eb7730972037da38139714fc44743ac275` |
| I-134 | `tools/governance/scripts/check-ox.py` | oráculo | `21341c6e519f575f58ee0f807eb5a18de0239bc12b641abc1a843a1e95465124` |
| I-135 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-check-ox.log` | material | `b13d0ad3211ed9bd8f471f4bc64abdcacbb9e72fa927c5d651f29a4c8bda64eb` |
| I-136 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/releitura-8b5f0b5.json` | material | `8d93a5399b932f4a0de23b744d16cf83779d7ec8c7591f7cf6bcf91f2c02dead` |
| I-137 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/mutacoes.json` | material | `7f29cfed53505a064b9b2dbd92c662f62d92b6cdf793ff10023ace3b89f603ef` |
| I-138 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/mutacoes.py` | oráculo | `7de485cad386d09dc8a36dc89e206dbc93e6d66277c9e18fedfa85e4710271c7` |
| I-139 | `sdd/tools/tests/test_evidence_diagnostics.py` | oráculo | `cc3aa5e90d8f250473f58d077bfb8c7abecae950423732304480402564092a85` |
| I-140 | `sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao/suite-evidence.log` | material | `e76d9f475212bab53ed7ac37bbea32c6a581ff2b4ff26069140590b70d3d332f` |
| I-141 | `sdd/tools/tests/test_closure.py` | material | `9e399f3546e0112f06ebd4e8e2fa5897a033ed67ce279edf85c6ac4aee7cb515` |
| I-142 | `docs/development/local-artifacts.md` | oráculo | `2457c0123fb4abe58fda43d34feba89d19e8a858eb2f3b831868440a754889ee` |
| I-143 | `sdd/tools/tests/test_sddtask.py` | material | `6da9957bb02955405c23434f749baf8f14d915abe1a1e2aeacb3910b41d0d3fc` |
| I-144 | `sdd/project.md` | material | `41a0e692715ab528febf57c7d6e6abb2425b91c40be4130f9c80880bbdd55457` |
| I-145 | `sdd/tasks/SDD-FECHAMENTO-20261128.review.md` | oráculo | `a127818b29c8cc5b155aafc09e32aeeaa59b33f552ccba86e7cc4ea3e947021c` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `d250c0c296c1472cfc9c47b7974fd6687441776b4f8e348cdc2bd419bd3de837` | probes.py verdicts: 10 partições pela entrada de declaração, releitura dos aceitos; suite test_closure.VerdictTests | I-108, I-109, I-110, I-111, I-112, I-113, I-114, I-115, I-116, I-117, I-118 | APPROVED e NOT APPLICABLE com motivo declararam e releram com exit 0. Ausência de observação, NA sem motivo, UNVERIFIED, REJECTED, INCONCLUSIVE, pendência, input stale e layout sem prova deram exit 1, alvo AC indicado e bytes originais intactos. | APPROVED |
| AC-02 | `968cf1c9f55b8210005792354e19f3dc34a9012b28372ccf5b6d7ca8c3f9d44d` | suite test_closure.DiagnosticTests e UnreadableInputTests; releitura de tasks atuais com Popen interditado | I-108, I-109, I-110, I-113, I-119, I-114, I-116, I-120, I-117, I-118 | 47 testes closure exit 0. Diagnósticos separam estrutura/observação/veredito; input alterado em outra task fechada aparece como outra task INFO sem mudar exit da corrente. Na própria task stale impede fechamento. | APPROVED |
| AC-03 | `6e5abdebb743aeae3928d0a836ac941ccc3c1835af9c454c858a1096f7f1c5ad` | suite PersistenceTests e RecheckExceptionTests; probes hashes com fsync/replace e interrupção injetados | I-109, I-108, I-113, I-112, I-114, I-116, I-115, I-117, I-118 | Falha até a troca mantém bytes originais e estado; releitura reprovada com candidato intacto reverte. Check lê o persistido. Conflito ou reversão falha têm a exceção expressa no workflow (exit 1/2 e concluída pode permanecer), sem alegação de transação global. | APPROVED |
| AC-04 | `2d869d4bcf5cfd521b4280e187486b3a895cb897b5cb585fb1a37f42b72cb841` | suite LocalEndToEndTests.test_new_local_end_to_end e NewCommandTests | I-109, I-110, I-121, I-113, I-122, I-114, I-116, I-123, I-117, I-118 | Local gerada tem somente seções 1,2,4,7,8,9 e não contém seção vazia NA de rota. Fluxo preenche, valida, escreve/confere hashes, declara e relê com exit 0. Suites closure47 e sddtask47 exit0. | APPROVED |
| AC-05 | `f6cd9ddd5c0f391594f0ca08cbf94f3e02b48dea00f152e05f9afb6f955333a3` | suite ElevateCommandTests, incluindo preservação de IDs/hashes/observações e recusa de fechada/Completa | I-109, I-110, I-121, I-122, I-114, I-123, I-117, I-118 | ACs, I-n, hashes e observações preservados; inserções de Completa validadas; conflito recusado sem sobrescrita e rota/estado inelegíveis recusados. Suite sddtask47 exit0. | APPROVED |
| AC-06 | `a9503ec0d9987d70c2d267d6272b6951fcb316782d6334a8d8c291d3d118def7` | evidencias.py chama evidence --check por cada task da entrada r4 e V.task_errors; suite test_validate | I-109, I-108, I-110, I-124, I-125, I-126, I-114, I-127, I-128, I-117, I-118 | 13 registros comparados. Todas as avaliações estruturais por task sem erro; 44 testes validate exit0. Diferenças de evidence justificadas em parecer.md: sddtask/testes/project/local-artifacts mudaram. Na própria task a camada r4 ainda UNVERIFIED tem 18 hashes ausentes antes da integração, substituindo o diagnóstico stale r3; o escritor deve registrar as novas observações, gravar os novos hashes e conferir --require-all. Não foram renovados hashes históricos. | APPROVED |
| AC-07 | `02fbb1057897b243200075977a59cbce18cdbd6d343071e3c5205f5c70193831` | suite LocalLayoutTests, SignedLocalLayoutTests e test_visual_gate | I-108, I-110, I-111, I-113, I-129, I-114, I-116, I-130, I-117, I-118 | Local sem recibo/vínculo assinado, UNVERIFIED e NOT APPLICABLE visual rejeitam. Fixture Local com prova assinada válida declara/relê exit0; remoção do vínculo rejeita exit1. Closure47 e visual_gate10 exit0. Trata-se de teste do gate, sem nova superfície visual nesta revisão. | APPROVED |
| AC-08 | `176ff317b1a39d0be508fde359d4f75f69eeaecae23775f28808e0bb13b614f0` | inspeção das seções Identificação/Rotas/etapas8–9/Evidência do workflow e docs; suite check_ox | I-131, I-132, I-133, I-134, I-135, I-117, I-118 | Abrir, elevar, observar, declarar e retomar apontam ao workflow; local-artifacts descreve a escrita e remete à etapa8. Os 22 testes check_ox passaram; test_real_repository_passes executou check-ox.py real uma vez e confirmou exit0/PASS, cobrindo links/âncoras. | APPROVED |
| AC-09 | `fd016c0755914e86cf3fa4df53a60c00de1756e6854b9f0dfeb4d5e39a445e28` | suite RecheckExceptionTests e PersistenceTests | I-108, I-109, I-113, I-114, I-116, I-117, I-118 | OSError/decodificação/parser depois da troca revertem se o candidato ainda está no disco, exit1. Removido/ilegível/alterado é conflito sem recriação/sobrescrita, exit1. Reversão que falha sai2 com diagnóstico. Nenhum caso executado teve aceitação indevida; suite47 exit0. | APPROVED |
| AC-10 | `824a369951cd46c377dadd00f86a1770719429d3d8f5ab859e3b4f7fe4441be1` | probes.py governance fixture; releitura.py atual e extração integral git archive 8b5f0b5 | I-108, I-109, I-112, I-119, I-113, I-114, I-115, I-136, I-120, I-117, I-118 | Fixture: declaração sem governance recusada exit1 sem subprocesso; com governance exit0 e 1 execução de validate/check-ox/run-tests cada; releitura exit0 e zero subprocessos. GOV-CONTRATO, SKILLS-TRIAGEM e SDD-EVIDENCIA: exit0/0/0 no archive histórico; exit1/1/1 por drift atual; em ambas versões zero tentativas Popen. Declaração real r4 reservada à etapa9. | APPROVED |
| AC-11 | `cb0c4aefa55d504453644e24bacfeda02d36c4213aca97202235c8202a2f0dad` | suite ModeTests e ElevateCommandTests; probes de hashes LF/CRLF × quatro modos | I-109, I-108, I-113, I-122, I-112, I-114, I-116, I-123, I-115, I-137, I-117, I-118 | Declaração, reversão e elevação preservam 0600/0640; testes também observaram modo no instante da troca. Hashes preservaram 0600/0640/0444/0755 com bytes exatos e LF/CRLF. Mutação que aplica modo só depois de replace foi rejeitada exit1 por dois subcasos. | APPROVED |
| AC-12 | `ece0400b81d9db613e322dfaa508a5416a74b04c8b2dda8b55d9b60f7921bdda` | suite ReceiptTests; leitura do passo4 workflow; fluxo próprio de governance | I-108, I-131, I-113, I-112, I-116, I-115, I-117, I-118 | Recibo ausente, não zero, malformado ou presente só em bloco anterior rejeita; normal grava no último bloco e relê sem checks. Workflow explicita que recibo é texto e não prova execução. Não se afirma autenticação nem detecção de recibo manual com formato válido. Suite closure47 exit0. | APPROVED |
| AC-13 | `69f33b66e97584965a1df45a7dc0918fdde5a4f4857992ad30913e385981bad5` | confronto estático workflow etapa9 passos2–4 com código e casos de GovernanceOnce/Receipt/RecheckException/UnreadableInput | I-131, I-108, I-109, I-113, I-112, I-116, I-115, I-117, I-118 | Não identifiquei contradição nas afirmações examinadas: check não zero impede declarar, erros próprios bloqueiam, outras tasks são informativas na releitura; conflito não restaura sobre autor concorrente, reversão falha sai2 e pode manter concluída; passo4 não repete checks. Suite closure47 exit0 e probes governance passaram. | APPROVED |
| AC-14 | `3897fc79aca8e7cceda47b2669e24f831b80207a78b04d497a6d9361e585594c` | suite InterruptAndParserTests; mutação isolada do modo no instante de replace | I-108, I-109, I-113, I-122, I-138, I-114, I-116, I-137, I-117, I-118 | KeyboardInterrupt na releitura reverte antes de propagar; erro parser nos passos3/4 sai2 com erro inesperado sem traceback; modo tardio rejeitado por 2 falhas. Não houve ensaio novo de SIGINT real nem queda do host; contrato deste AC exige injeção. | APPROVED |
| AC-15 | `e1b30bf58b962f06fc41608c0a97c78e24bcbc5bda43838f5653adcc49ac7fd8` | suite UnreadableInputTests e test_evidence_diagnostics.UnreadableInputTests sob uid1000 | I-108, I-109, I-110, I-113, I-139, I-114, I-116, I-140, I-117, I-118 | Permissão000 em input de outra task fechada vira outra task INFO e não muda exit; input da própria task gera falha observação/AC/input e exit1 sem traceback. Falhas de leitura do registro alheio viram findings. Suites closure47/evidence26 exit0; processo uid1000. | APPROVED |
| AC-16 | `ae03007bc956d4a10260faa5a5186dfa236ea923cc6c0e9d4b26b0673c58314e` | teste nominativo do inventário e mutacoes.py em cópia descartável | I-141, I-109, I-121, I-138, I-114, I-116, I-137, I-117, I-118 | Inventário literal com Counter passa. Trocar motivo por marcador desconhecido ou uma ocorrência <…> por <condição> conserva contagem e reprova por identidade/multiplicidade. Repor assertLessEqual(23) faz a contraprova falhar por ausência da rejeição. Original restaurado passa. C1 ACEITA com correção e regressão observadas. | APPROVED |
| AC-17 | `5a1d8af4b3116f76cfe49554a4ddce5dedf9faedd8501f0bf0f75b2d25a93666` | probes.py hashes/CLI; suite EvidenceAtomicWriteTests; mutações isoladas direct-write/expected=None | I-109, I-112, I-138, I-122, I-142, I-115, I-123, I-137, I-117, I-118 | Só duas células elegíveis preenchidas; hash anterior e input não referenciado mantidos. LF/CRLF e modos600/640/444/755 preservados. Escrita curta/parcial/fsync/replace/KeyboardInterrupt preservam bytes/modo e removem temporário. Edição concorrente preservada; removido não recriado. CLI real sucesso0; CLI OSError2/conflito1 com stderr pertinente. Mutações de escrita direta (modo444) e precondição ausente (edição concorrente) rejeitadas; restauração passa. C2 ACEITA. | APPROVED |
| AC-18 | `e0c4512b47a50bf930daafb9fdbf56ea0d0db387e4fd4000059ff5c438596c12` | inspeção do parecer externo publicado, diff de project/local-artifacts, código/testes e observações r4 | I-109, I-141, I-143, I-132, I-144, I-145, I-112, I-138, I-114, I-115, I-137, I-135, I-117, I-118 | Parecer externo r1 APROVADA COM RESSALVAS preservado; project distingue a versão8b5f0b5 e as correções locais da reauditoria pendente. C1/C2 corrigidos e contraprovas executadas; docs refletem snapshot/troca/limiteTOCTOU/exits. Novas observações têm material e oráculo. Aceite restrito à prova pré-declaração; evidence final e close real ainda são gate da etapa9 do orquestrador. | APPROVED |

Contexto do validador: independente — `/root/f2/verificacao`, perfil `ec_verificador`, contexto novo sem histórico de implementação. Planejador e implementador usaram contextos distintos. A escrita desta tabela e o cálculo dos hashes são do orquestrador.

Limites observados são a janela entre comparação e troca contra escritor não cooperante, ausência de promessa de durabilidade do diretório e ACL/xattr, e recibos locais sem autenticação do executor. A auditoria externa das correções depende da rodada do mantenedor.

### 9. Fechamento

- Documentação: `docs/development/local-artifacts.md` descreve snapshot, troca, precondição, códigos de saída e janela residual.
- `sdd/project.md`: atualizado com parecer r1 APROVADA COM RESSALVAS, versão auditada e correções r4 com reauditoria pendente.
- Inputs da seção 8 alterados no fechamento: nenhum depois da observação independente; hashes calculados e conferidos pela ferramenta.
- Checks de governança: execução pelo comando canônico `close --declare --governance`, com saída em `sdd/tasks/SDD-FECHAMENTO-20261128/r4/fechamento-governanca.log`; releitura em `sdd/tasks/SDD-FECHAMENTO-20261128/r4/fechamento-releitura.log`.
- Pendências: auditoria independente posterior das correções pelo mantenedor. Avisos de outras tasks fechadas identificam seus inputs alterados posteriormente e sua retomada por revisão; preservados os registros históricos.
- Final de governança: `sdd/tasks/SDD-FECHAMENTO-20261128/final-r4-03272020e5d94834a6aced55b0886ad8.json` | SHA-256: `a45d13a12bc03532005e242195acd6af6b1f19f3e192ede72ff2b03738884e26`
- Declaração: close --declare --governance em 2026-11-30; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
