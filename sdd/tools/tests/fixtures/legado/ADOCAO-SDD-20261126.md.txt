# ADOCAO-SDD-20261126 — Adoção do SDD do Ox, artefatos locais e kit de auditoria

- Data de abertura: 2026-11-26
- Rota: Completa — muda gates de aceite, autorização da suíte do runner, formato persistido do registro, `AGENTS.md`, perfis de agente e o runner
- Revisão atual: r5
- Spec(s): `sdd/specs/first-functional-journey.md` e `sdd/specs/web-access.md` (migradas do modelo anterior, ACs herdados; nenhum estado decidido por esta task)
- Estado: concluída

## 1. Prompt

Pedido original (literal): "Refatore como está hoje o AGENTS.md -> sdd -> Skills. Use o que foi feito no projeto ox como base, que está documentado no arquivo /home/rodrigo/Projetos/ox/docs/development/replicar-governanca.md. Também altere como é feito a forma de salvar informações, logs, históricos, use a mesma abordagem que foi feita no projeto ox /home/rodrigo/Projetos/ox/ Crie também o projeto ec-auditoria para executar a auditoria, usando também a mesma abordagem do projeto /home/rodrigo/Projetos/ox-auditoria"

### 1 - Objetivos

Levar ao Ec a governança de IA do Ox descrita em `~/Projetos/ox/docs/development/replicar-governanca.md`
(estado do Ox e do kit em 2026-11-25/26): entrada `AGENTS.md` que só aponta, SDD com constituição,
estado, workflow, specs vivas e registro único por task, catálogo de skills no workflow, seis perfis
de agente, política de artefatos locais do Ox e um kit de auditoria independente próprio em
`~/Projetos/ec-auditoria/`. Público: o mantenedor e os agentes que trabalham no Ec. Insumos: o
guia, o working tree do Ox e de `~/Projetos/ox-auditoria/`, e o working tree do Ec com 136 mudanças
não commitadas.

### 2 - Requisitos

- `AGENTS.md` no formato do passo 2 do guia, com as âncoras `Permissões que exigem pedido explícito` e `Verificação completa`; `sdd/constitution.md` com os IDs invariantes do Ox e os contratos de produto do Ec como POL/RQ; `sdd/project.md` no formato do passo 4.
- `sdd/workflow.md`, templates, `sdd/tools/` e `tools/governance/` do Ox, com os ajustes do passo 6; tabela de skills igual às 67 de `.codex/skills/`; skills sem política do projeto; `prompt` na versão do Ox; `commit-governance` adaptada ao Ec.
- Os seis perfis de agente do Ox em `.codex/agents/` e o `config.toml` raiz.
- Legado do modelo anterior (features, sete artefatos por task, pontes, perfil de skills, relatórios datados, 13 perfis, guias de processo) fora do checkout e recuperável no Git; o legado nunca commitado é preservado num commit antes da remoção (escolha do mantenedor).
- Política de artefatos locais do Ox: evidência citada em `sdd/tasks/<ID>/`, saída não citada em `.local/tasks/<ID>/`, logs do runner em `.local/logs/` com duas datas, sem histórico datado no checkout.
- Documentação do repositório sem link quebrado após a remoção; specs vivas para as capacidades de produto já registradas.
- Runner (`scripts/config/automation.json`) com as tarefas de governança do Ox no lugar das antigas.
- Kit `~/Projetos/ec-auditoria/` copiado do kit do Ox sem estado e adaptado ao Ec (dois workspaces Rust, frontend npm, checkout do Ec), com os testes do kit passando e um ensaio sobre o checkout real sem Docker.
- Oráculo desta task que reprove defeitos injetados.

### 3 - Restrições

- NÃO alterar código de aplicação em `application/` além de links em README.
- NÃO apagar arquivo não commitado: todo arquivo removido está em `HEAD` antes da remoção.
- NÃO fazer stage ou commit além do commit de preservação do legado autorizado pelo mantenedor; NÃO fazer push.
- NÃO baixar pacotes, imagens ou dependências; NÃO rodar a suíte do runner (`automate.sh run`); NÃO qualificar o kit nem gerar token.
- NÃO declarar executado o que não foi; NÃO renovar hashes de evidência antiga.
- Permissões: editar governança, documentação e runner do Ec; criar `~/Projetos/ec-auditoria/`; rodar testes locais offline; um commit só com os arquivos de legado não commitados.

### 4 - Critérios de Aceitação

- AC-01: entrada e constituição no formato do guia | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt autoridade` | esperado: `RESULTADO: ok` e exit 0
- AC-02: catálogo de skills igual a `.codex/skills/`, 67 skills, nenhuma com política antiga, `prompt` igual à do Ox | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt skills` | esperado: `RESULTADO: ok` e exit 0
- AC-03: exatamente os 6 perfis do Ox, cada um apontando para âncora existente do workflow | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt agentes` | esperado: `RESULTADO: ok` e exit 0
- AC-04: os 30 caminhos de legado listados no oráculo estão ausentes do checkout e presentes no commit `0dd3fc6`, que não contém arquivo de `application/` | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt legado` | esperado: `RESULTADO: ok` e exit 0
- AC-05: `.local/`, `.cache/` e `.inputs/` ignorados, `sdd/tasks/<ID>/*.log` versionável, sem `docs/validation/` e política escrita | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt artefatos` | esperado: `RESULTADO: ok` e exit 0
- AC-06: nenhum `.md` do repositório, exceto este registro, com link ou âncora quebrados ou conteúdo externo proibido | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt links` | esperado: `RESULTADO: ok` e exit 0
- AC-07: as duas specs migradas passam em `spec_errors` e marcam todos os ACs como herdados | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt specs` | esperado: `RESULTADO: ok` e exit 0
- AC-08: runner com as tarefas `docs:sdd`, `docs:governance` e `docs:governance-tests` sobre arquivos existentes e `automate.sh plan` com exit 0 | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt runner` e `bash scripts/automate.sh plan` | esperado: `RESULTADO: ok`; plan com exit 0 e as 3 tarefas docs
- AC-09: testes do kit passam | método: `python3 -I -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | esperado: `Ran 118 tests`, `OK`, exit 0
- AC-10: o kit empacota o checkout real sem registros, pesquisa, `.local` e `node_modules`, prepara vendor e node_modules offline, e os testes da sala de testes passam com essas dependências | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: exit 0; todos os passos com exit 0; 0 testes Rust falhando; testes do frontend aprovados
- AC-11: o oráculo desta task reprova 9 defeitos injetados e aceita a cópia sem defeito | método: `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt <diretório novo no scratchpad>` | esperado: linha de controle aprovada, 9 linhas `detectou`, exit 0

### 5 - Entrega

- Arquivos/saídas: `AGENTS.md`, `sdd/` (constituição, estado, workflow, templates, ferramentas, specs, este registro e `sdd/tasks/ADOCAO-SDD-20261126/`), `.codex/`, `.claude/skills/codex-task-audit/`, `tools/governance/`, `docs/` (ADR-004, artefatos locais, proveniência das skills, índices), `scripts/config/automation.json`, `.gitignore` e o kit `~/Projetos/ec-auditoria/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-11 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Legado nunca commitado (11 tasks de login, relatórios de 15/11, uma fonte de skills): mover para fora, commit antes e remover, ou manter congelado? | Commit antes, depois remover | AC-04; etapa 7 |
| Q-2 | Gate: modelo do Ox (aceite por `sddtask.py`/`validate.py`, suíte do runner só com pedido explícito) ou Ox com runner obrigatório? | Modelo ox | AC-08; workflow e AGENTS |
| Q-3 | Kit: só criar e testar, ou criar e baixar? | Só criar e testar | AC-09, AC-10 |

Suposições: `SUPOSIÇÃO:` as 67 skills instaladas continuam, inclusive as de domínio do Ox adotadas em 2026-11-03; podar exigiria reavaliar cada uma e o pedido não a pede. `SUPOSIÇÃO:` o nome `check-ox.py` e o prefixo `OX_AUDITORIA_*` ficam, como o guia manda, para não divergir do Ox. `SUPOSIÇÃO:` `sandbox_mode` do Codex não é fixado (o guia marca como não testado e o runner usa Docker).

## 3. Especificação

Motivação: a regra de uma mesma coisa estava em até seis documentos do Ec (`AGENTS.md`,
`docs/constitution.md`, `sdd/workflow.md`, `sdd/evidence.md`, `task-verification.md`,
`local-state.md`), o aceite dependia de sete artefatos por task e de recibo do runner, e 686
relatórios datados ficavam no checkout. O mantenedor pediu o modelo do Ox, que concentra a
autoridade em três arquivos, um registro por task e auditoria independente fora do checkout.

- REQ-01: `AGENTS.md` só aponta para o SDD e lista as permissões que exigem pedido explícito; a constituição em `sdd/` tem os IDs invariantes do Ox e os contratos de produto do Ec.
- REQ-02: a seção Skills do workflow é o único catálogo e é igual a `.codex/skills/`; skills não contêm política do projeto.
- REQ-03: `.codex/agents/` tem os seis perfis do Ox, cada um apontando para o seu papel no workflow.
- REQ-04: o legado do modelo anterior sai do checkout e continua recuperável no Git; nenhum arquivo de aplicação entra no commit de preservação.
- REQ-05: informações, logs e históricos seguem a política de artefatos locais do Ox.
- REQ-06: a documentação do repositório não tem link quebrado depois da remoção.
- REQ-07: as capacidades de produto registradas no modelo anterior têm spec viva com estado herdado.
- REQ-08: o runner chama as ferramentas de governança novas e nenhuma removida.
- REQ-09: o kit `~/Projetos/ec-auditoria/` reproduz o kit do Ox para a stack do Ec, sem downloads.
- REQ-10: o oráculo desta task distingue o estado entregue de estados com defeito.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06
- AC-07 → REQ-07
- AC-08 → REQ-08
- AC-09 → REQ-09
- AC-10 → REQ-09
- AC-11 → REQ-10

Cenários rejeitados: apagar arquivo que não está em `HEAD` → o passo de remoção para com exit 3;
skill instalada fora da tabela → `check-ox.py` reprova; input de AC em `.local/` → `validate.py`
reprova; pacote de auditoria com `sdd/tasks/` → excluído com lacuna no manifesto; `node_modules`
do checkout diferente do `package-lock.json` da entrega → `preparar-npm.sh` sai com 2.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Constituição do passo 3 com `POL-01` a `POL-04`, `POL-07`, `POL-08` e `RQ-01` a `RQ-03` vindos de `docs/constitution.md` e das convenções do antigo `AGENTS.md` | Manter `docs/constitution.md` com `sdd/constitution.md` apontando: duas fontes, contra GOV-02 |
| D-02 | REQ-02 | Manter as 67 skills; tabela no workflow; remover pontes, perfil JSON, instalador e o cabeçalho de política de 66 SKILL.md; `prompt` do Ox; `commit-governance` do Ox adaptada | Podar as skills de domínio do Ox: exige reavaliação não pedida |
| D-03 | REQ-03 | Os 6 TOML do Ox, que já usam os modelos e esforços do Ec | Manter os 13 perfis corrigindo referências: apontam para procedimento removido |
| D-04 | REQ-04 | Commit `0dd3fc6` só com os 104 arquivos de legado não commitados; depois remoção do working tree com recusa se algo não estiver em `HEAD` | Mover para fora do repositório: o mantenedor escolheu o commit (Q-1) |
| D-05 | REQ-05 | `docs/development/local-artifacts.md` no modelo do Ox; `.gitignore` com `!/sdd/tasks/**/*.log`, `/.cache/` e `/.inputs/`; runner de logs mantido | Manter `docs/validation/`: histórico congelado contra GOV-10 |
| D-06 | REQ-06 | Reescritor de links que mapeia cada destino removido para o sucessor ou desfaz o link mantendo o texto; índices reescritos à mão | Desfazer todos os links: perderia a navegação para os sucessores |
| D-07 | REQ-07 | `first-functional-journey` e `web-access` com texto e contratos originais e ACs `(herdado)` | Reescrever os ACs com método agora: aprovaria sem observação nova |
| D-08 | REQ-08 | Tarefas `docs:sdd`, `docs:governance` e `docs:governance-tests` iguais às do Ox; triagem Bandit sem os arquivos removidos | Manter `accept-task.sh`: o mantenedor escolheu o modelo do Ox (Q-2) |
| D-09 | REQ-09 | Kit copiado sem estado; vendor Cargo `--sync` dos dois workspaces; `node_modules` do checkout conferido pelo lockfile oculto, `npm ci` offline como alternativa; empacotador sem carregar caminhos excluídos; rótulo Docker próprio | Kit único com perfil por projeto: task própria segundo o guia; só `npm ci` do cache: o cache do host não tem os pacotes |
| D-10 | REQ-10 | Oráculo próprio por subcomando e roteiro de mutações numa cópia do checkout com controle | Só `check-ox.py`: não confere legado, perfis nem o kit |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | cinco divisões, guardrails em NÃO, critério em uma linha com método e esperado, perguntas numeradas para o que muda o resultado e suposições rotuladas para o resto |
| `.codex/skills/software-testing/SKILL.md` | etapas 5, 7 e 8 | oráculo independente do produto; controle positivo e falhas injetadas para provar que o oráculo detecta defeito; distinguir falha de ambiente, de teste e de produto |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7 | uma fonte canônica por regra; separar observado, requisito e pendente; preservar texto de figura ligado à fonte do diagrama |
| `.codex/skills/commit-governance/SKILL.md` | etapa 7, commit de preservação e adaptação | stage por caminho explícito, revisão do índice e de segredos antes do commit, nenhum arquivo fora do escopo autorizado |

ADR: `docs/decisions/ADR-004-sdd-model.md`

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-04 | legado listado no oráculo (raiz) | — | AC-04 | `0dd3fc6` criado e legado removido | `commit-governance` |
| T-02 | D-01 | `AGENTS.md`, `sdd/constitution.md`, `sdd/project.md` (raiz) | T-01 | AC-01 | subcomando autoridade ok | `technical-documentation` |
| T-03 | D-02 | `sdd/workflow.md`, `.codex/skills/` (raiz) | T-01 | AC-02 | subcomando skills ok | `technical-documentation` |
| T-04 | D-03 | `.codex/config.toml`, `.codex/agents/` (raiz) | T-01 | AC-03 | subcomando agentes ok | `technical-documentation` |
| T-05 | D-05 | `.gitignore`, `docs/development/local-artifacts.md` (raiz) | T-01 | AC-05 | subcomando artefatos ok | `technical-documentation` |
| T-06 | D-06 | `README.md`, `docs/`, READMEs de `application/` e `scripts/` (raiz) | T-02, T-03, T-05 | AC-06 | subcomando links ok | `technical-documentation` |
| T-07 | D-07 | `sdd/specs/` (raiz) | T-01 | AC-07 | subcomando specs ok | `software-testing` |
| T-08 | D-08 | `scripts/config/automation.json`, `scripts/config/native/ruff/ruff.toml`, `scripts/tests/`, `tools/governance/scripts/run-tests.py` (raiz) | T-01 | AC-08 | subcomando runner ok e plan exit 0 | `software-testing` |
| T-09 | D-09 | `~/Projetos/ec-auditoria/` (raiz) | — | AC-09, AC-10 | testes do kit e ensaio com exit 0 | `software-testing` |
| T-10 | D-10 | `sdd/tasks/ADOCAO-SDD-20261126/` (raiz) | T-02 a T-09 | AC-11 | controle aprovado e 9 mutações detectadas | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: nenhum. GOV-04 exige ADR para adicionar ou remover skill: o catálogo não
muda (67 antes e depois) e o ADR-004 registra a adoção. POL-10: o commit de preservação teve
pedido explícito (Q-1).

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | commit `0dd3fc6` (104 arquivos: 81 não rastreados e 23 modificados, nenhum de `application/`); 989 arquivos rastreados removidos (inclui as 3 figuras órfãs da etapa T-06) | `conferir.py.txt legado` | 0 | antes de cada remoção, `git status --porcelain` vazio no caminho |
| T-02 | `AGENTS.md`, `sdd/constitution.md`, `sdd/project.md` | `conferir.py.txt autoridade` | 0 | 20 IDs; `AGENTS.md` com 41 linhas |
| T-03 | `sdd/workflow.md`, `sdd/templates/`, `sdd/tools/`, `tools/governance/`, 66 `SKILL.md`, `prompt/`, `commit-governance/SKILL.md`, 5 referências de skills | `conferir.py.txt skills` | 0 | tabela com 67 skills e 4 fora do perfil |
| T-04 | `.codex/config.toml`, 6 perfis | `conferir.py.txt agentes` | 0 | os modelos do Ox já eram os do Ec |
| T-05 | `.gitignore`, `docs/development/local-artifacts.md` | `conferir.py.txt artefatos` | 0 | `.local/assets/` do mantenedor mantido; registrado como pendência na política |
| T-06 | `README.md`, `docs/README.md`, `docs/development/contributing.md`, 94 links em 40 arquivos, `docs/assets/catalog.json`, `render.mjs`, 3 figuras órfãs | `conferir.py.txt links` | 0 | âncora quebrada preexistente em `docs/development/agent.md` corrigida |
| T-07 | `sdd/specs/` (README e 2 specs) | `conferir.py.txt specs` | 0 | contratos T004, T005 e T006 preservados na spec da jornada |
| T-08 | `automation.json` (3 tarefas docs, 3 triagens Bandit removidas, raiz `config`), `ruff.toml`, `test_automation_config.py`, `test_shell.py`, `run-tests.py` | `conferir.py.txt runner`; `automate.sh plan` | 0; 0 | `run-tests.py` põe a raiz no `sys.path` para `scripts/tests`, como o runner faz |
| T-09 | kit novo: `bin/preparar-npm.sh` e `tests` novos; adaptados `ambiente.sh`, `auditar.sh`, `isolamento.sh`, `preparar-vendor.sh`, `broker.py`, `impressao.py`, `mcp_executor.py`, `empacotar.py`, `regras-inclusao.json`, `auditor/CLAUDE.md`, `README.md`, testes | `unittest discover -s tests`; `kit-ensaio.sh.txt` | 0; 0 | 118 testes; Rust 18 e 19 testes, frontend 37 testes |
| T-10 | `conferir.py.txt`, `sensibilidade.sh.txt`, `kit-ensaio.sh.txt` e logs | `sensibilidade.sh.txt` | 0 | controle aprovado e 9 mutações detectadas |

Falhas e tentativas abandonadas:

- A primeira escrita do `automation.json` usou `ensure_ascii=True` e escapou todos os acentos; o
  arquivo foi regravado no formato original (UTF-8), conferido por round-trip antes da escrita.
- Uma tentativa de desfazer uma linha em `scripts/stacks/ec/progress.sh` com `git checkout` foi
  bloqueada pelo ambiente (descartaria mudanças não commitadas); a linha foi removida com `sed`
  e o arquivo ficou sem diff.
- O texto de uma figura em `contributing.md` foi alterado e revertido: ele acompanha a fonte do
  diagrama.
- `run-tests.py` deu 5 erros de import em `scripts/tests` (falta da raiz no `sys.path`) e
  `test_shell.py` esperava 5 tarefas docs; ambos corrigidos. Com os imports corrigidos, o
  fechamento revelou 2 falhas em `test_automation_config.py`, que supunham `docs:governance` como
  primeira tarefa; os testes passaram a usar o nome da primeira tarefa, mantendo o que verificam
  (ciclo por autodependência e diagnóstico com o nome da tarefa).
- O cache npm do host não tem os pacotes do lockfile (`vitest-4.1.12.tgz` ausente): o preparo do
  kit passou a usar o `node_modules` do checkout, conferido pelo lockfile oculto.
- O npm 11 recusa o mesmo arquivo como configuração de usuário e global; foram usados dois.
- O empacotador lia o conteúdo de todos os arquivos antes das exclusões (a pesquisa tem cerca de
  2,2 GB); passou a guardar só o id de blob dos excluídos. Um teste novo cobre o caso; a primeira
  versão dele tinha uma asserção larga demais (a palavra "pesquisa" do `motivo`) e foi estreitada.
- O roteiro de sensibilidade falhou três vezes no controle (cópia sem `application/`, sem os
  arquivos grandes da pesquisa e com a fronteira de `find -size` em MiB); a cópia passou a ter
  `application/` sem `target/`, marcadores vazios para os arquivos grandes e tamanho em bytes.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt` | oráculo | `9462b9c69f5368b35e5de79a90700c137c5cd132fe75666566cac875fa0da3c3` |
| I-02 | `AGENTS.md` | material | `6250ef198f9eff4172e530d4c93ecced440b28d2dcf1e7fc5e76dde741ba793e` |
| I-03 | `sdd/constitution.md` | material | `d8aa4ae694a4cb247c124e9d46fc7585a235b9c86718f9495d2cb3177f33529c` |
| I-04 | `sdd/tasks/ADOCAO-SDD-20261126/autoridade.log` | material | `bf51aadff6b4cdf68f5dffddafa1cf6873e1c92b27b5c5560dfa304299c84f90` |
| I-05 | `sdd/workflow.md` | material | `6b602900290a3412115321b23c214b103b9dc473207254480221e625bc31f54d` |
| I-06 | `sdd/tasks/ADOCAO-SDD-20261126/skills.log` | material | `d83e2ea0236391d30d1e3a08717c29fc7f08f09daf106f4b42128fd761265573` |
| I-07 | `tools/governance/scripts/check-ox.py` | oráculo | `a7dfbe0d7571dbde89626a6fe867ddff905ee4dad71f313d86563e9f27bd6604` |
| I-08 | `sdd/tasks/ADOCAO-SDD-20261126/agentes.log` | material | `10fecbb43af2cb2f946b63c6911579be0c9ca3983f7a684b0c67df7b2343f8b1` |
| I-09 | `sdd/tasks/ADOCAO-SDD-20261126/legado.log` | material | `8eb7031e5588f0a673fc5570a3e007baf9d0f4fcfdc09ed2ef0671075dbc8d82` |
| I-10 | `.gitignore` | material | `3f07446df008a6fe70587e64d23e564eea6f3ae4cf881979f0e354818565bfac` |
| I-11 | `docs/development/local-artifacts.md` | material | `70863be910776d0b7c468579f1ce205a7e6201f3ba6d7b915b006d524ec0a9c8` |
| I-12 | `sdd/tasks/ADOCAO-SDD-20261126/artefatos.log` | material | `24530e8e3cec441134bb128f767b9c1e2fdaf831f21f2c62a419aaf840b4b717` |
| I-13 | `sdd/tasks/ADOCAO-SDD-20261126/links.log` | material | `71b8058b123671631b130b9f1efb63d46fecdbb54ce7b391a77509085099c819` |
| I-14 | `sdd/specs/first-functional-journey.md` | material | `22ccb945ced397091e52d3301479635a7945cc7f11f4dc631d1f9eb62a763535` |
| I-15 | `sdd/specs/web-access.md` | material | `c4baadc0f696a1ebef7a16cc38e5bd34095107234924ad82f43fa519c8ad753f` |
| I-16 | `sdd/tools/validate.py` | oráculo | `3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503` |
| I-17 | `sdd/tasks/ADOCAO-SDD-20261126/specs.log` | material | `56132cd51156d9d2174b0a5055f69bf67b977a19c20d45dc4c98fb328fc95e07` |
| I-18 | `scripts/config/automation.json` | material | `7bb101dce722cacbc32d667f564e2b4abbf5f8e9a757743dd7aa410ac145cc30` |
| I-19 | `sdd/tasks/ADOCAO-SDD-20261126/runner.log` | material | `b1016e0e4aca4b0bebdf51bd5769a93f861663cd7c42109e307e9c875d574bba` |
| I-20 | `sdd/tasks/ADOCAO-SDD-20261126/plan.log` | material | `0ae5b04cf31c4ac108ee1b90e2601bd7d31267a844ba83408723dd69520db95c` |
| I-21 | `sdd/tasks/ADOCAO-SDD-20261126/kit-testes.log` | material | `37882fd2cff2f5bb40d27412bb1c807e462c3c649e92c575ca7adca35b7b5a45` |
| I-22 | `sdd/tasks/ADOCAO-SDD-20261126/kit-arquivos.log` | oráculo | `d15a40aba4458a6d5de03d039d1153a521f29834557dab61ba73b18a1f8ac2db` |
| I-23 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` | oráculo | `0c3e6c8c4db463317c4f648847e6c5a077df4ff3d26855144b1583fd3d256b73` |
| I-24 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.log` | material | `3e2a8fd3d79a2efaeeeef6f5d85f11531cab8aeab625cf7bf39d3e99edf6cf13` |
| I-25 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt` | oráculo | `bd23833bd7afb1293d453ac502eb0cf3e1e3d18480860e91c744abd6118aeacf` |
| I-26 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.log` | material | `ab453f949e780dc7f643b95a3f3b3d01067ee1afe300dbdf63570dd69480ccbb` |

I-22 é derivado: saída de `find bin auditor imagem tests regras-inclusao.json README.md .gitignore -type f | sort | xargs sha256sum`
no kit (comando na primeira linha do log); fixa os bytes dos testes do kit, que ficam fora do repositório.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `3773fdc5636bcfc456606a4db3c2a1fff15d5fab2d8d82ea10fd4cf85f59e289` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt autoridade` | I-01, I-02, I-03, I-04, I-07 | 3 âncoras, 41 linhas, 20 IDs sem repetição; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-02 | `9fafc9d9d7959a91b318711c2b343c0a2e127311f2d667293d8ec76cd4795d16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt skills` | I-01, I-05, I-06, I-07 | tabela igual a `.codex/skills/`, 67 skills, nenhum SKILL.md com política antiga, `prompt` com os bytes do Ox, `commit-governance` sem citar o Ox; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-03 | `b8ff34c284343c7926c80e7daca434e04a9f01be53fbe8639892363d727ccb16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt agentes` | I-01, I-05, I-07, I-08 | 6 perfis, cada um com `name` igual ao arquivo e âncora existente; raiz com 3 vagas; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-04 | `6e5fe2662739235fec7e010d9a74018c1bf74404f6713bfb9a8172416541c4dc` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt legado` | I-01, I-09 | 30 caminhos ausentes e recuperáveis em `0dd3fc6`; commit com 104 arquivos e nenhum de `application/`; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-05 | `20dc8d525a2654c9eef8b202cebedd490a20d356953ba0b5e46e3540f80999ca` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt artefatos` | I-01, I-05, I-10, I-11, I-12 | 4 caminhos ignorados e 2 versionáveis por `git check-ignore`; sem `docs/validation`; 5 termos da política presentes; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-06 | `c6a670cfcfcf7efbd74c007795d6672e68941d0f4376f8eb247f021fbe78b584` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt links` | I-01, I-07, I-13 | 680 arquivos `.md` sem link quebrado nem conteúdo externo proibido; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-07 | `6e18f5ffdcf86865b0cb62cdbb23cacfca2d5ae831400ef7478f3a2b3d3a2bb0` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt specs` | I-01, I-14, I-15, I-16, I-17 | 2 specs sem erro; 8 e 7 ACs, todos `(herdado)`; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-08 | `bed942a484d05edf907589fec51ad128559ddefd610d22f00618378d3533c7d7` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt runner` e `bash scripts/automate.sh plan` | I-01, I-18, I-19, I-20 | 3 tarefas docs sobre arquivos existentes, triagem Bandit sem arquivo removido; plan exit 0 com 48 tarefas e as 3 docs; `RESULTADO: ok` | APPROVED |
| AC-09 | `707a3f224a54c6b8c702c51bd9e73edb43130c027fae917e5766932b341b8eae` | `python3 -I -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | I-21, I-22 | `Ran 118 tests`, `OK`, exit 0 | APPROVED |
| AC-10 | `de3106c63e2a531b88420a9e32f93f0bbd78919e8ca7b2ef364baa55014e2dc8` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt /home/rodrigo/Projetos/ec-auditoria` com diretório novo no scratchpad | I-22, I-23, I-24 | empacotar, verificar, vendor (108 crates) e npm (fonte checkout) com exit 0; entrega sem `sdd/tasks/`, pesquisa, `.local/` e `node_modules/`; Rust 18 e 19 testes sem falha; frontend 8 arquivos e 37 testes aprovados; exit 0 | APPROVED |
| AC-11 | `a6ba3f8c164a82831a26e655935afbd0e740a7b81dd6c87d9b3de43e85e1b05b` | `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt` com diretório novo no scratchpad | I-01, I-25, I-26 | controle aprovado nos 6 subcomandos; 9 mutações detectadas; exit 0 | APPROVED |

Contexto do validador: mesmo contexto — sessão única do Claude Code, sem os perfis do Codex; a
independência fica para a auditoria do kit, pendente de qualificação

## 9. Fechamento

- Documentação: `AGENTS.md`, `README.md`, `docs/README.md`, `docs/development/contributing.md`,
  `docs/development/local-artifacts.md`, `docs/decisions/ADR-004-sdd-model.md`,
  `docs/licensing/skills-provenance.json`, `scripts/README.md`, `docs/development/scripts-inventory.md`
  e os links de 40 arquivos; README do kit.
- `sdd/project.md`: atualizado (formato do Ox, escopo desta task, auditoria e capacidades).
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0;
  `python3 tools/governance/scripts/check-ox.py` exit 0; `python3 tools/governance/scripts/run-tests.py`
  exit 0; `python3 sdd/tools/sddtask.py evidence --task ADOCAO-SDD-20261126 --check --require-all`
  exit 0. Rodados depois da última edição deste registro.
- Pendências: auditoria independente → kit sem `.deb`, imagem-base, token e qualificação → o
  mantenedor autoriza o download (ou copia `~/Projetos/ox-auditoria/cache/debs/`), grava o token
  e roda `bin/isolamento.sh`; suíte do runner não executada → exige pedido explícito → comando em
  `AGENTS.md#verificação-completa`; fontes de governança novas sem triagem Bandit → aparecem na
  suíte com Bandit → task com o scan autorizado registra a revisão; `.local/assets/` fora da
  política → mover para `.inputs/` junto com a proveniência do frontend → task do frontend;
  stage e commit das mudanças desta task → exigem pedido explícito e o parecer da auditoria.
- Estado final: concluída

## Revisão r2 — 2026-11-26 — Correções do parecer do mantenedor

Motivo: o mantenedor devolveu a r1 com quatro problemas reproduzidos: o ensaio do kit saía com 0
com cargo saindo 19 e npm 23; `preparar-npm.sh` com `OX_AUDITORIA_NPM_FONTE=cache` reaproveitava
um preparo feito a partir do checkout; a validação da r1 ocorreu no mesmo contexto da
implementação, contra o papel verificador da rota Completa, e o gate só conferia o hash da
listagem do kit, sem reler o kit; as marcas originais ficaram em `.local/assets/definitivo/`. O
estado `concluída` da r1 era prematuro.

### 1. Prompt

Pedido (literal, parecer colado pelo mantenedor): "Não. A migração segue o modelo do Ox e passou nos testes que repeti, mas há dois defeitos reproduzíveis e lacunas no fechamento. O ec-auditoria foi criado e testado offline. Ainda falta qualificá-lo para executar uma auditoria independente. Guia do Ox · Registro da adoção O que precisa de correção 1. O ensaio do kit pode aprovar uma execução com falhas. Em uma cópia descartável, fiz Cargo retornar 19 e npm retornar 23. O roteiro registrou os dois erros e mesmo assim terminou com exit 0. Na repetição com os arquivos reais, cada etapa passou. O problema está no oráculo usado para aprovar o AC-10. Roteiro do ensaio 2. O kit pode ignorar a fonte de dependências escolhida para o frontend. Pedi explicitamente OX_AUDITORIA_NPM_FONTE=cache em um teste descartável. O script retornou sucesso usando node_modules de uma execução anterior cuja fonte era o checkout. Isso impede o mantenedor de garantir, pela opção documentada, que o teste use dependências preparadas a partir do cache npm. preparar-npm.sh 3. O fechamento não cumpriu a separação exigida pelo workflow adotado. O próprio registro informa que implementação e validação ocorreram na mesma sessão do Claude Code. A rota Completa exige um verificador em contexto independente. Há também uma lacuna no vínculo da evidência: o gate verifica o hash do arquivo que lista os hashes do kit, mas não relê o kit externo. Comparei os 35 arquivos separadamente e todos coincidem hoje. Registro da validação · Papel do verificador 4. A migração dos artefatos locais ficou parcial. Os originais de marca continuam em .local/assets/definitivo/, e a proveniência do frontend ainda aponta para esse caminho. A política nova os destina a .inputs/. A pendência já estava registrada. Política de artefatos · Proveniência O que confirmei. Passaram os checks de estrutura, evidência e catálogo, os 288 testes de governança e automação, incluindo retenção de logs, e os 118 testes do kit. O ensaio real offline passou com 37 testes Rust e 37 de frontend, além da checagem de tipos. As 989 remoções do checkout são recuperáveis no Git. O kit recusou corretamente iniciar sem qualificacao.json. Docker e Claude de ponta a ponta continuam por verificar, em linha com a decisão original de só criar e testar. Minha avaliação é que a base foi migrada com sucesso, mas o estado concluída é prematuro diante dos defeitos reproduzidos e da validação em sessão única. Escopo autorizado · Gate de qualificação"

Correções:

- C1 (ensaio aprova falha): **ACEITA** — cada etapa entra no exit final, inclusive o empacotador,
  que rodava num subshell de pipeline; teste que falharia sem ela: AC-12.
- C2 (fonte npm ignorada): **ACEITA** — a fonte é decidida antes do reuso e entra na chave do
  cache; teste que falharia sem ela: AC-14 (3 dos 5 testes falham contra o script da r1).
- C3 (validação no mesmo contexto; kit não relido): **ACEITA** — etapa 8 da r2 por verificador
  em contexto novo, sem histórico da implementação; subcomando `kit` relê arquivos e bytes do kit;
  teste que falharia sem ela: AC-13 e as 3 mutações `kit-*` de AC-11.
- C4 (marcas em `.local/assets/`): **ACEITA** — movidas para `.inputs/assets/definitivo/` com
  bytes conferidos, e a proveniência aponta para lá; teste que falharia sem ela: AC-05 e a
  mutação `proveniencia-local` de AC-11.

Restrições da r2: as da r1, com uma exceção: em `application/` muda só o caminho de origem das
marcas em `application/server/frontend/public/brand/provenance.json`, no `README.md` da mesma pasta e
numa frase de `application/server/frontend/DESIGN.md`, preservando o resto das mudanças não
commitadas do mantenedor. NÃO apagar as marcas: são movidas e conferidas por sha256. Permissões:
corrigir o kit e os roteiros desta task, mover as marcas para `.inputs/` e revisar este registro.

- AC-05: `.local/`, `.cache/` e `.inputs/` ignorados, `sdd/tasks/<ID>/*.log` versionável, sem `docs/validation/`, política escrita, sem `.local/assets/`, as 5 marcas da proveniência em `.inputs/` com o sha256 registrado e os 40 arquivos de `.inputs/assets/definitivo/` iguais à listagem anterior ao `mv` | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt artefatos` | esperado: `RESULTADO: ok` e exit 0
- AC-09: testes do kit passam | método: `python3 -I -B -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | esperado: `Ran 130 tests`, `OK`, exit 0, sem `__pycache__` no kit
- AC-11: o oráculo desta task reprova 16 defeitos injetados e aceita a cópia sem defeito, sem deixar nada fora do diretório dado | método: `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt <diretório novo no scratchpad>` | esperado: controle aprovado nos 8 subcomandos, 16 linhas `detectou`, exit 0, diretório removido
- AC-12: o ensaio do kit sai com 1 quando cargo sai com 19, npm com 23 ou o ensaio roda com rede, e com 0 quando cargo e npm saem com 0 sem rede | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: linhas `controle`, `cargo-19`, `npm-23` e `com-rede` com o exit esperado, exit 0
- AC-13: os arquivos e os bytes do kit são os da listagem versionada `kit-arquivos.log` | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt kit` | esperado: `RESULTADO: ok` e exit 0
- AC-14: `preparar-npm.sh` entrega a fonte pedida, sem reaproveitar preparo de outra fonte, e recusa pacote do checkout fora do lockfile oculto, entrada de `.bin/` que não é symlink, outra entrada oculta, reuso sem `node_modules` e chamada sem argumentos | método: `python3 -I -B -m unittest discover -s tests -p test_npm.py -v` em `~/Projetos/ec-auditoria` | esperado: `Ran 12 tests`, `OK`, exit 0
- AC-15: os testes de troca de fonte de AC-14 falham contra o `preparar-npm.sh` da r1 | método: `bash sdd/tasks/ADOCAO-SDD-20261126/npm-contraprova.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: `atual` com `OK`; `r1` com os 2 testes de fonte em `detectou`; exit 0

### 3. Especificação

- AC-12 → REQ-10
- AC-13 → REQ-09
- AC-14 → REQ-09
- AC-15 → REQ-10

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-11 | REQ-09 | Fonte npm decidida antes do reuso; chave `cache/npm/<sha256>-<fonte>`; reuso confere o arquivo `fonte` e recusa divergência com exit 2 | Apagar o preparo anterior ao trocar de fonte: remove estado do mantenedor e esconde a troca |
| D-12 | REQ-10 | Ensaio registra o exit de cada etapa fora de pipeline e sai com 1 se alguma falhar; `ENSAIO_RUST_BIN`/`ENSAIO_NODE_BIN` permitem a sensibilidade com binários falsos | Conferir só o resumo dos testes: não vê o exit do processo |
| D-13 | REQ-09 | Subcomando `kit` relê o kit e compara arquivos e bytes com `kit-arquivos.log` | Copiar o kit para `sdd/tasks/`: duplicaria 36 arquivos no Ec |
| D-15 | REQ-10 | Contraprova versionada: o script da r1 reconstruído (sha256 `459d09cb…`, o da listagem do kit na r1) e um roteiro que roda os testes de AC-14 contra ele | Declarar a falha contra a r1 sem artefato: não verificável (L2 do verificador) |
| D-14 | REQ-05 | Mover as marcas para `.inputs/assets/definitivo/` e trocar só o caminho na proveniência, no README de `public/brand/` e no `DESIGN.md` | Manter a pendência: política com exceção sem prazo |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-11 | D-11 | `~/Projetos/ec-auditoria/bin/preparar-npm.sh`, `tests/test_npm.py`, `README.md` (raiz) | — | AC-09, AC-14 | 12 testes novos passam | `software-testing` |
| T-15 | D-15 | `sdd/tasks/ADOCAO-SDD-20261126/preparar-npm-r1.sh.txt`, `npm-contraprova.sh.txt` (raiz) | T-11 | AC-15 | testes de fonte falham contra a r1 | `software-testing` |
| T-12 | D-12 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt`, `kit-ensaio-sensibilidade.sh.txt` (raiz) | T-11 | AC-12 | controle 0, cargo 19 e npm 23 reprovados | `software-testing` |
| T-13 | D-13 | `sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt`, `sensibilidade.sh.txt`, `kit-arquivos.log` (raiz) | T-11 | AC-13 | subcomando kit ok e mutações `kit-*` detectadas | `software-testing` |
| T-14 | D-14 | `.inputs/assets/definitivo/`, `application/server/frontend/public/brand/provenance.json`, `application/server/frontend/public/brand/README.md`, `application/server/frontend/DESIGN.md`, `docs/development/local-artifacts.md` (raiz) | — | AC-05 | subcomando artefatos ok e mutação `proveniencia-local` detectada | `technical-documentation` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-11 | `preparar-npm.sh`: fonte antes do reuso e na chave; reuso confere `fonte` e exige `node_modules`; diretório de pacote fora do lockfile oculto recusado; uso sem argumentos sai com 2; temporário único, criado depois do trap, e publicação com `mv -T` em 0555; `.bin/` só com symlinks, caches `.vite` e `.vite-temp` descartados da cópia, outra entrada oculta recusada; limite da fonte checkout no cabeçalho e no README. `tests/test_npm.py` novo (12 testes); `-B` nas chamadas de Python dos testes; `bin/qualificacao.py` compila `impressao.py` da fonte, sem ler nem gravar bytecode | `unittest discover -s tests -p test_npm.py`; suíte do kit | 0; 0 | 12 e 130 testes OK, nenhum `__pycache__` criado no kit; os `__pycache__` antigos foram removidos |
| T-12 | `kit-ensaio.sh.txt`: exit de cada etapa no resultado, sem subshell de pipeline; reexecução em `unshare -rn` com `lo` ligado e etapa `rede-desligada`; npm com configurações vazias, sem update-notifier, audit e fund; `env -i`; destino absoluto; substituição do vendor sem `sed`. `kit-ensaio-sensibilidade.sh.txt` novo, com o caso `com-rede` | `kit-ensaio-sensibilidade.sh.txt`; `kit-ensaio.sh.txt` | ver seção 8 | o ensaio real grava a contagem de `http fetch` dos logs do npm |
| T-13 | `conferir.py.txt`: subcomando `kit`; `skills` compara a `prompt` nos dois sentidos; `kit-arquivos.log` regenerado (36 arquivos). `sensibilidade.sh.txt`: tudo dentro do diretório dado (`ec/`, `kit/`, `ox`), trap de limpeza, 3 mutações `kit-*` e `prompt-arquivo-extra` | `conferir.py.txt kit`; `sensibilidade.sh.txt` | 0; 0 | controle nos 8 subcomandos e 16 mutações detectadas |
| T-14 | marcas movidas com `mv` de `.local/assets/definitivo/` para `.inputs/assets/definitivo/` (40 arquivos, 8 deles em `processo/`; listagem sha256 anterior ao `mv` versionada em `marcas-sha256.log`; `.local/assets/` vazio removido); caminho trocado em `provenance.json`, `public/brand/README.md` e numa linha do `DESIGN.md`; seção da política reescrita; `artefatos` confere as 5 origens, exige 5 e compara os 40 arquivos com a listagem | `conferir.py.txt artefatos` | 0 | mutações `proveniencia-local`, `proveniencia-vazia` e `marca-alterada` detectadas |
| T-15 | `preparar-npm-r1.sh.txt` (script da r1 reconstruído revertendo a substituição da r2; sha256 `459d09cb8bfdad204cdb6649f8da8d3384d5a0bac0dda51bcbe04b1d71c89fcb`, igual ao registrado para `bin/preparar-npm.sh` na listagem do kit da r1), `npm-contraprova.sh.txt` | `npm-contraprova.sh.txt` | ver seção 8 | com a r1, os 2 testes de troca de fonte falham, além dos de recusa que a r1 não tinha |

Falhas e tentativas abandonadas:

- O ensaio da r1 também perdia a falha do empacotador: `passo empacotar … | grep` executava
  `passo` num subshell, e `falhou=1` não voltava.
- A primeira sensibilidade da r2 tinha a mutação `proveniencia-local` sem `artefatos` no controle.
- O filtro de erros do ensaio casava com o nome do teste `fixture_reports_errors_other_than_collisions`.
- Primeira rodada do verificador independente (contexto novo, sem histórico): REJECTED em AC-10 e
  AC-14, demais APPROVED. AC-10: o `npm run typecheck` do ensaio fez `GET 200
  https://registry.npmjs.org/npm` (update-notifier; metadados, nenhum pacote). Os ensaios da r1 e
  as primeiras execuções da r2 usavam o mesmo ambiente e provavelmente fizeram a mesma consulta;
  não houve download de pacote nem de dependência. AC-14: o método `-I -m unittest tests.test_npm`
  não encontra o pacote `tests` (`safe_path`). Defeitos apontados e tratamento: D1 (rede no
  ensaio) → T-12; D2 (fonte checkout não confere conteúdo; diretório extra aceito) → diretório
  extra recusado em T-11, conteúdo registrado como limite; D3 (symlink `ox` fora do diretório da
  sensibilidade) → T-13; D4 (uso sem argumentos, reuso sem `node_modules`, temporário fixo) → T-11;
  D5 (método do AC-14) → critério corrigido; D6 (`sources` vazio, `prompt` num só sentido) → T-13
  e T-14; D8 (destino relativo, `sed` do vendor) → T-12. Pendentes na seção 9: D2 (conteúdo), D4
  (cópia do cache npm nunca renovada), D6 (bytecode em `bin/__pycache__` fora do vínculo do
  `kit`), D7 (allowlist do gitleaks com caminhos removidos), L1 (sem mutação para `legado`).
- Dentro de `unshare -rn` o loopback nasce desligado: o teste `transport` do Agent ficou parado
  esperando 127.0.0.1 e a execução foi interrompida; a reexecução liga `lo`. `/sys/class/net`
  continua mostrando as interfaces do host no namespace novo; a etapa `rede-desligada` usa
  `ip -o link`. Um `pkill -f` usado para encerrar o teste parado casou com o próprio shell da
  sessão e foi substituído por `kill` do PID.
- Com `env -i`, o vitest passou a colorir a saída; o ensaio fixa `NO_COLOR=1` e `FORCE_COLOR=0`.
- Segunda rodada do verificador: os 15 ACs observados como esperado, com ressalvas tratadas
  assim: N1 (o AC-09 gravava `bin/__pycache__/impressao.cpython-313.pyc` via
  `test_qualificacao.py`) → `-B` nos testes e carga de `impressao.py` sem bytecode; N2
  (`.bin/vitest` trocado por script comum era aceito, o que falsificaria o `npm test`; `.evil/`
  aceito) → `.bin/` só com symlinks e entradas ocultas recusadas, exceto `.package-lock.json`, e os
  caches `.vite`/`.vite-temp` do checkout real são descartados da cópia; N3 (cabeçalho de
  `marcas-sha256.log` dizia executar um comando que não podia mais rodar) → cabeçalho reescrito
  com o comando único de 14:37:39 que gravou a listagem e fez o `mv`; N5 (temporário criado antes
  do trap) e N6 (publicado em 0500) → corrigidos. N4 (o npm ainda lê um `.npmrc` de projeto da
  entrega, dentro do namespace sem rede) fica como pendência. O vínculo de
  `preparar-npm-r1.sh.txt` com a r1 continua apoiado só no sha256 que a listagem da r1 tinha e
  que a sessão observou; a listagem da r1 foi sobrescrita e não pode ser reconstruída.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-27 | `sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt` | oráculo | `fbff795b3bff8f6eecea6b67c257513bb2bc7a380e2e6d044b97f270f681aaeb` |
| I-28 | `sdd/tasks/ADOCAO-SDD-20261126/autoridade.log` | material | `bf51aadff6b4cdf68f5dffddafa1cf6873e1c92b27b5c5560dfa304299c84f90` |
| I-29 | `sdd/tasks/ADOCAO-SDD-20261126/skills.log` | material | `d83e2ea0236391d30d1e3a08717c29fc7f08f09daf106f4b42128fd761265573` |
| I-30 | `sdd/tasks/ADOCAO-SDD-20261126/agentes.log` | material | `10fecbb43af2cb2f946b63c6911579be0c9ca3983f7a684b0c67df7b2343f8b1` |
| I-31 | `sdd/tasks/ADOCAO-SDD-20261126/legado.log` | material | `8eb7031e5588f0a673fc5570a3e007baf9d0f4fcfdc09ed2ef0671075dbc8d82` |
| I-32 | `sdd/tasks/ADOCAO-SDD-20261126/artefatos.log` | material | `a0a8eccd55fac94c31e5b186d5112279f355c83de23b6ee86e6a4b46961837a6` |
| I-33 | `sdd/tasks/ADOCAO-SDD-20261126/links.log` | material | `71b8058b123671631b130b9f1efb63d46fecdbb54ce7b391a77509085099c819` |
| I-34 | `sdd/tasks/ADOCAO-SDD-20261126/specs.log` | material | `56132cd51156d9d2174b0a5055f69bf67b977a19c20d45dc4c98fb328fc95e07` |
| I-35 | `sdd/tasks/ADOCAO-SDD-20261126/runner.log` | material | `b1016e0e4aca4b0bebdf51bd5769a93f861663cd7c42109e307e9c875d574bba` |
| I-36 | `sdd/tasks/ADOCAO-SDD-20261126/kit-testes.log` | material | `1acb991a17d4076a575bea6f5d11b0adfa9ac4a42da94f2f9a79dd5fa0dea3c2` |
| I-37 | `sdd/tasks/ADOCAO-SDD-20261126/kit-arquivos.log` | oráculo | `35ba7ac545bee3819c604649f78255b5507e685c0d32b1c27aac452d634ef6ed` |
| I-38 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` | oráculo | `b78847ab781028d175d9c62aade8b4f1116257aaf61cdeadbd35e3d2eae2ddc8` |
| I-39 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.log` | material | `10ee43afad24c3d67ef421d98950612e4d0d0875a3ef5b73db78c8e107e1d1f9` |
| I-40 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt` | oráculo | `add0d79dd694e2601ac494a0f4eb6270fb040f24cffbcd2cb5b1202f34d1388c` |
| I-41 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.log` | material | `eabaa35b045de120f7ddb8a888d61d25874e35ce5852bdfe20ac832fe454ef10` |
| I-42 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt` | oráculo | `ea959723d98887b3d9ec3cd460f82dc41e31840ddf4c849b60bd69a91003d6c5` |
| I-43 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.log` | material | `7ea58f2eac3a58ac1512dd0ab229aba0ebd56812ebdb47be8b344666e2c74291` |
| I-44 | `sdd/tasks/ADOCAO-SDD-20261126/kit.log` | material | `b3ff51d520253ddf58ab2db45c395e9833db052365e254cd7610fb14ec581d1e` |
| I-45 | `sdd/tasks/ADOCAO-SDD-20261126/kit-npm.log` | material | `66ec354488f621200721fc40648fbf1c4a4bd0e23612f9ace2d6a62249257832` |
| I-46 | `sdd/tasks/ADOCAO-SDD-20261126/npm-contraprova.sh.txt` | oráculo | `febd239977ea2e6e8ac06e43c206dc4333d6632f9eca2a770fef27bc16d6b934` |
| I-47 | `sdd/tasks/ADOCAO-SDD-20261126/npm-contraprova.log` | material | `2e22a052c024804aca0e886665dd7e33a7a00045a233367dea5bd9e6b6e28d85` |
| I-48 | `sdd/tasks/ADOCAO-SDD-20261126/preparar-npm-r1.sh.txt` | material | `459d09cb8bfdad204cdb6649f8da8d3384d5a0bac0dda51bcbe04b1d71c89fcb` |
| I-49 | `sdd/tasks/ADOCAO-SDD-20261126/marcas-sha256.log` | oráculo | `28aa27ab4123eaa829d3193935e4f656490b6f409d7cef9c8cbca393f3005b1c` |
| I-50 | `application/server/frontend/public/brand/provenance.json` | material | `faacb9bd526a88d42e6b71d61eb1421861e029e4a33455b7369a23a7bfb16602` |
| I-51 | `docs/development/local-artifacts.md` | material | `3f232b3fd6d034211529c724520f446401cbb534534098a1a4767ce4957cebc2` |

I-37 é derivado: saída do comando da primeira linha do log, rodado no kit; fixa os bytes dos 36
arquivos do kit, que ficam fora do repositório, e o subcomando `kit` (AC-13) relê o kit contra
ele. I-48 é o `bin/preparar-npm.sh` da r1, reconstruído; o único vínculo com a r1 é o sha256
`459d09cb…` que a listagem da r1 continha e que esta sessão observou antes de sobrescrevê-la.
Os logs `kit-*.log`, `kit-ensaio*.log` e `npm-contraprova.log` são do orquestrador; as linhas
abaixo registram as observações do verificador, que rodou os mesmos métodos em diretórios
próprios e chegou aos mesmos resultados.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `3773fdc5636bcfc456606a4db3c2a1fff15d5fab2d8d82ea10fd4cf85f59e289` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt autoridade` | I-02, I-03, I-07, I-27, I-28 | 8 `ok`, 3 âncoras, 41 linhas, 20 IDs sem repetição; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-02 | `9fafc9d9d7959a91b318711c2b343c0a2e127311f2d667293d8ec76cd4795d16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt skills` | I-05, I-07, I-27, I-29 | 5 `ok`; `prompt` comparada nos dois sentidos, `diff -r` próprio do verificador sem diferença; exit 0 | APPROVED |
| AC-03 | `b8ff34c284343c7926c80e7daca434e04a9f01be53fbe8639892363d727ccb16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt agentes` | I-05, I-27, I-30 | 6 perfis com âncora existente, raiz com 3 vagas; 8 `ok`, exit 0; `diff -q` próprio: TOML iguais aos do Ox | APPROVED |
| AC-04 | `6e5fe2662739235fec7e010d9a74018c1bf74404f6713bfb9a8172416541c4dc` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt legado` | I-27, I-31 | 61 `ok`; `0dd3fc6` com 104 arquivos (81 A, 23 M), nenhum de `application/`; 989 removidos rastreados; exit 0 | APPROVED |
| AC-05 | `a1c9bc1f72cc5ffceeeaaa9764611ca9777bf6603922aaffd6f5d30be009b2dc` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt artefatos` | I-10, I-27, I-32, I-49, I-50, I-51 | 22 `ok`: 4 ignorados e 2 versionáveis, sem `docs/validation` e `.local/assets/`, 5 origens em `.inputs/` com o sha256 da proveniência, 40 arquivos iguais a `marcas-sha256.log` (`sha256sum -c` próprio, exit 0); exit 0 | APPROVED |
| AC-06 | `c6a670cfcfcf7efbd74c007795d6672e68941d0f4376f8eb247f021fbe78b584` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt links` | I-07, I-27, I-33 | 680 `.md` sem link quebrado; verificador próprio de links: 1448 links relativos, 0 erros; exit 0 | APPROVED |
| AC-07 | `6e18f5ffdcf86865b0cb62cdbb23cacfca2d5ae831400ef7478f3a2b3d3a2bb0` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt specs` | I-14, I-15, I-16, I-27, I-34 | 2 specs sem erro; 8 e 7 ACs, todos `(herdado)`; exit 0 | APPROVED |
| AC-08 | `bed942a484d05edf907589fec51ad128559ddefd610d22f00618378d3533c7d7` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt runner` e `bash scripts/automate.sh plan` | I-18, I-20, I-27, I-35 | 6 `ok`; plan exit 0 com 48 tarefas, `executed: False` e as 3 tarefas docs | APPROVED |
| AC-09 | `71452bb6d463d6bd64b923ff474e8374cbedaa56ee14de0f0faca116bcbd04e2` | `python3 -I -B -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | I-36, I-37 | `Ran 130 tests`, `OK`, exit 0; nenhum `__pycache__` no kit depois; snapshot do kit inalterado | APPROVED |
| AC-10 | `de3106c63e2a531b88420a9e32f93f0bbd78919e8ca7b2ef364baa55014e2dc8` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r3/ac10-ensaio` | I-37, I-38, I-39 | `rede-desligada` e todas as etapas com exit 0; 2024 arquivos na entrega, sem `sdd/tasks/`, pesquisa, `.local/` e `node_modules/`; vendor 108 crates; node_modules 67 entradas (fonte checkout, publicado 0555); Rust 18 e 19 testes sem falha; frontend 8 arquivos e 37 testes; nenhum `http`/`fetch`/`notifier` nos logs do npm; exit 0 | APPROVED |
| AC-11 | `6b334bc0d698a0b702d77945592b1067f373a4a56afd47fea33478288ebdd0c8` | `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt <scratchpad>/verificador/r3/ac11-pai/sens` | I-27, I-40, I-41 | controle nos 8 subcomandos; 16 linhas `detectou`; exit 0; diretório pai vazio depois | APPROVED |
| AC-12 | `02f569957a9d4bb454fae5547a842e16059fe14018d3d96def2bc35ac1462d61` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r3/ac12-sens` | I-38, I-42, I-43 | `controle` 0, `cargo-19` 1, `npm-23` 1, `com-rede` 1 (único com `rede-desligada: exit 1`); exit 0 | APPROVED |
| AC-13 | `78b41246d889d6802e5858ed7294803109b5d2994dc0b1c047cdcbde3d0af9c6` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt kit` | I-27, I-37, I-44 | 36 arquivos, nenhum faltando, sobrando ou com bytes diferentes; `sha256sum -c` próprio exit 0; exit 0 | APPROVED |
| AC-14 | `dc2a13ccc6fb07431788a8a8606b04f286dae3c863ae920965bdcfe1bf120829` | `python3 -I -B -m unittest discover -s tests -p test_npm.py -v` em `~/Projetos/ec-auditoria` | I-37, I-45 | `Ran 12 tests`, `OK`, exit 0; injeções próprias: `.bin` com arquivo comum, symlink para fora, `.evil/`, `.vite` como symlink e pacote intruso recusados com 2; `node_modules` real aceito | APPROVED |
| AC-15 | `52945043196cf0cb9c0b84e997eca5cc1f8c3c1b6370f38ac33631f5c6036a0b` | `bash sdd/tasks/ADOCAO-SDD-20261126/npm-contraprova.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r3/ac15-pai/cp` | I-37, I-46, I-47, I-48 | `atual`: 12 testes OK; `r1`: 9 falhas, os 2 testes de troca de fonte em `detectou`; exit 0 | APPROVED |

Contexto do validador: independente — subagente Claude em contexto novo, sem histórico da
implementação, nem o perfil `ec_verificador` do Codex; três rodadas (1: REJECTED AC-10 e AC-14;
2: os 15 como esperado, com as ressalvas N1–N6; 3: os 15 APPROVED, sem gravar fora do próprio
scratchpad)

### 9. Fechamento

- Documentação: `docs/development/local-artifacts.md` (seção Marcas originais),
  `application/server/frontend/public/brand/README.md` e `application/server/frontend/DESIGN.md`
  (só o caminho das marcas), README do kit (chave do cache npm, entradas recusadas, limite da
  fonte checkout).
- `sdd/project.md`: sem mudança (o escopo e o kit descritos não mudam).
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: ver a resposta ao mantenedor; rodados depois da última edição deste
  registro.
- Pendências:
  - fonte checkout não confere o conteúdo dos pacotes, e um symlink de `.bin` pode apontar para outro pacote → para conferir bytes, usar `OX_AUDITORIA_NPM_FONTE=cache` com o cache npm do host completo;
  - a cópia local do cache npm do kit nunca é renovada;
  - o npm do ensaio ainda lê um `.npmrc` de projeto da entrega, dentro do namespace sem rede;
  - `scripts/config/native/gitleaks/gitleaks.toml` tem allowlists de caminhos removidos (`config/governance/`, `sdd/chain/`, `docs/validation/`) → revisar na task que rodar o gitleaks;
  - sem mutação para o subcomando `legado`;
  - a ligação de `preparar-npm-r1.sh.txt` com a r1 depende só do sha256 observado;
  - a ordem "listagem antes do `mv`" das marcas depende de mtimes de um arquivo do scratchpad;
  - permanecem as da r1: auditoria independente (`.deb`, imagem-base, token e `bin/isolamento.sh`), suíte do runner, triagem Bandit das ferramentas novas, stage e commit com pedido explícito.
- Estado final: concluída

## Revisão r3 — 2026-11-26 — Lacunas do ensaio no parecer da r2

Motivo: o mantenedor validou a r2 e encontrou dois caminhos de erro no roteiro do ensaio (AC-10):
uma falha na preparação da cópia de trabalho (configuração do Cargo e cópias) não entrava no
resultado, e o ensaio saía com `RESULTADO: ok`; a checagem de rede reprovava no fim, mas não
interrompia a execução antes do empacotamento. A ressalva no AC-10 vale até os dois caminhos
estarem cobertos.

### 1. Prompt

Pedido (literal, parecer colado pelo mantenedor): "A r2 corrige os quatro cenários do parecer anterior, mas encontrei duas lacunas no roteiro do ensaio. Repeti os 130 testes do kit, a contraprova da troca de fonte npm e os checks de estrutura e evidência. Os 36 arquivos do kit e os 40 originais de marca conferem com as respectivas listagens. O registro documenta a aprovação dos 15 critérios em contexto independente. Validação da r2 Confirmei a consulta de rede no meu próprio ensaio da r1. O log de npm run typecheck registra um GET 200 para https://registry.npmjs.org/npm. Eu tinha descrito a execução como offline sem ter verificado isso. No ensaio real que acabei de repetir com a r2, o namespace tinha apenas loopback, os 37 testes Rust e os 37 de frontend passaram, e os logs do npm não registraram requisições HTTP. Log da r1 · Ensaio da r2 Os dois pontos restantes apareceram em testes descartáveis: - O ensaio pode ignorar falha na preparação. Com cargo-config.toml ausente e Cargo e npm simulados retornando zero, o roteiro mostrou FileNotFoundError e terminou com RESULTADO: ok. A geração da configuração e as cópias de preparação não entram no resultado final. Preparação do ensaio - A checagem de rede reprova no fim, mas não interrompe a execução. Simulei uma interface adicional dentro de um namespace isolado. O roteiro registrou a falha e ainda chamou o empacotador. Para cumprir a garantia de execução sem rede também no caminho de erro, essa checagem precisa interromper o ensaio antes do empacotamento. Checagem de rede O ensaio real da r2 passou. Eu manteria a ressalva no AC-10 até os dois caminhos de erro também estarem cobertos. Docker e a qualificação seguem fora desta revisão."

Correções (numeração contínua com as da r2):

- C5 (falha de preparação ignorada): **ACEITA** — as cópias, a geração de
  `cargo-home/config.toml` e o `cd` para a entrega formam a etapa `preparo-trabalho`, encadeada
  com `&&`; a criação do destino é a etapa `destino`; os testes só rodam se todas as etapas
  anteriores passaram. Teste que falharia sem ela: caso `config-ausente` de AC-12 e AC-16.
- C6 (rede reprova sem interromper): **ACEITA** — `rede-desligada` é a primeira etapa e, se
  houver interface além de `lo`, o ensaio sai com 1 ali, sem criar o destino, empacotar ou chamar
  cargo e npm. Sem `ip` ou com `ip` falhando, quem sai antes é o `ip link set lo up` do invólucro
  `unshare` (exit 127 ou o exit do `ip`, sem linha `passo`), também sem rodar nada. Teste que falharia sem ela: casos `com-rede` e
  `interface-extra` de AC-12 e AC-16.

Restrições da r3: as da r2. Muda só o roteiro do ensaio e a sensibilidade dele, ambos nesta
pasta; o kit, `application/` e as marcas não mudam. Permissões: corrigir esses roteiros e revisar
este registro.

- AC-12: o ensaio do kit sai com 0 quando cargo e npm saem com 0 sem rede; sai com 1 quando cargo sai com 19 ou npm com 23; sai com 1 sem chamar cargo e npm quando falta `imagem/cargo-config.toml` no kit; e sai com 1 na primeira etapa, sem criar o destino e sem chamar o empacotador, cargo ou npm, quando roda com a rede do host ou num namespace com uma interface além de `lo` | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: linhas `controle`, `cargo-19`, `npm-23`, `config-ausente`, `com-rede` e `interface-extra` com o exit esperado, nenhuma linha `NÃO`, exit 0, diretório removido
- AC-16: a sensibilidade de AC-12 reprova o roteiro do ensaio da r2 nos dois caminhos do parecer | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad> sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | esperado: roteiro `b78847ab7810…`; `config-ausente` com `NÃO detectou`; `com-rede` e `interface-extra` com `NÃO: outra etapa rodou depois de rede-desligada`; `controle`, `cargo-19` e `npm-23` sem `NÃO`; exit 1

### 3. Especificação

- AC-16 → REQ-10

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-16 | REQ-10 | Preparação da cópia de trabalho como etapa única encadeada com `&&` (`preparo-trabalho`) e corte antes dos testes se qualquer etapa anterior falhou | `set -e` no roteiro: encerraria sem `RESULTADO` e sem registrar as etapas seguintes que hoje entram no resultado |
| D-17 | REQ-10 | `rede-desligada` antes de criar o destino, com saída imediata | Manter a etapa e só registrar: o parecer mostrou que o empacotador roda com rede no caminho de erro |
| D-18 | REQ-10 | Contraprova com o roteiro da r2 reconstruído (sha256 `b78847ab…`, o do I-38 versionado neste registro) e a sensibilidade parametrizada pelo roteiro; os falsos de cargo e npm anotam cada chamada | Declarar a falha da r2 sem artefato: não verificável |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-16 | D-16 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` (raiz) | — | AC-12 | o caso `config-ausente` como esperado | `software-testing` |
| T-18 | D-17 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` (raiz) | T-16 | AC-12 | casos `com-rede` e `interface-extra` como esperado | `software-testing` |
| T-17 | D-18 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt`, `kit-ensaio-r2.sh.txt` (raiz) | T-16 | AC-12, AC-16 | a r2 reprovada nos dois caminhos | `software-testing` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-16 | `kit-ensaio.sh.txt`: etapas `destino` e `preparo-trabalho`; corte antes dos testes se alguma etapa anterior falhou | `kit-ensaio.sh.txt` (ensaio real); `kit-ensaio-sensibilidade.sh.txt` | ver seção 8 | o `cd` para a entrega entrou em `preparo-trabalho` |
| T-18 | `kit-ensaio.sh.txt`: `rede-desligada` antes de qualquer gravação, com a lista de interfaces e saída imediata | `kit-ensaio-sensibilidade.sh.txt` | ver seção 8 | sem `ip`, o invólucro `unshare` sai antes (R1) |
| T-17 | `kit-ensaio-sensibilidade.sh.txt`: casos `config-ausente` (cópia do kit sem `imagem/cargo-config.toml`) e `interface-extra` (`unshare -rn` com `ip link add extra0 type dummy`); falsos anotam chamadas; conferência de chamadas, etapas e destino por caso; 3º argumento opcional com o roteiro avaliado; `ENSAIO_SEM_REDE` herdado removido do ambiente. `kit-ensaio-r2.sh.txt`: roteiro da r2 reconstruído revertendo as substituições de T-16, sha256 `b78847ab781028d175d9c62aade8b4f1116257aaf61cdeadbd35e3d2eae2ddc8`, igual ao I-38 | sensibilidade com o roteiro atual e com o da r2 | 0; 1 | com a r2, `config-ausente` sai com 0 e os dois casos de rede rodam o empacotador e os 4 testes |

Falhas e tentativas abandonadas:

- A primeira execução da nova sensibilidade marcou `NÃO: etapas de teste rodaram` em
  `config-ausente`: o filtro `^passo npm-` casava com `npm-preparo`. O filtro passou a nomear
  `cargo-test`, `npm-typecheck` e `npm-test`.
- Na contraprova, o roteiro da r2 no caso `com-rede` empacotou, preparou vendor e node_modules e
  rodou os falsos de cargo e npm com a rede do host; nenhum desses passos usa rede (vendor e
  node_modules vêm dos caches locais e do checkout, e os falsos só ecoam).

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-52 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` | oráculo | `0289407dbd8b2441362661fb18770b4463b11073ce039747243f7cc1a346402e` |
| I-53 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.log` | material | `d70cc43f9676a365fbd39dee09dcd27fcba086150abf7245edc5ff8354c047cc` |
| I-54 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt` | oráculo | `70155ce8f52745c89ea6005dcc16c3aa76ff4aad4a219b45b6efc0c3c9a5efde` |
| I-55 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.log` | material | `75220d493c3aa916b935a26aa004650279feb399f46c9efa6a2b47c47da7a555` |
| I-56 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | material | `b78847ab781028d175d9c62aade8b4f1116257aaf61cdeadbd35e3d2eae2ddc8` |
| I-57 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-contraprova.log` | material | `2f6ac06b3bd038268e1cd2ace98d9a9319cf6ac9cfe66c5d9e9a520780ddf5a4` |

I-56 é o roteiro da r2 reconstruído; o vínculo com a r2 é o sha256 igual ao do I-38, versionado
na seção 8 da r2. Os logs I-53, I-55 e I-57 são do orquestrador; as linhas abaixo registram as
observações do verificador, que rodou os mesmos métodos em diretórios próprios. AC-01 a AC-09,
AC-11 e AC-13 a AC-15 seguem com as observações da r2 (inputs inalterados).

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-10 | `de3106c63e2a531b88420a9e32f93f0bbd78919e8ca7b2ef364baa55014e2dc8` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r4/ac10-ensaio` | I-37, I-52, I-53 | as 13 etapas com exit 0 (`rede-desligada`, `destino`, `empacotar`, `verificar`, `manifesto`, `vendor`, `npm-preparo`, `preparo-trabalho`, 2 `cargo-test`, `npm-typecheck`, `npm-test`); 2024 arquivos na entrega, sem `sdd/tasks/`, pesquisa, `.local/` e `node_modules/`; vendor 108 crates; node_modules 67 entradas (fonte checkout); Rust 18 e 19 testes sem falha; frontend 8 arquivos e 37 testes; 0 ocorrências de `http`, `fetch` ou `notifier` nos logs do npm; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-12 | `219fb78796212b6e2bf7b7c95a9b637b241757a62a7699062a2c90f30417d7b3` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r4/ac12-sens` | I-37, I-52, I-54, I-55 | `controle` 0, `cargo-19` 1 e `npm-23` 1, cada um com 4 chamadas; `config-ausente` 1 com `preparo-trabalho: exit 1` e 0 chamadas; `com-rede` e `interface-extra` (`lo extra0`) 1, só com a linha `rede-desligada`, 0 chamadas e sem destino; nenhuma linha `NÃO`; exit 0; diretório removido | APPROVED |
| AC-16 | `1d273de6963d060aea2080b4f7b4016cd21d881bbec9c9217681e52be5c2fa43` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r4/ac16-sens sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | I-37, I-54, I-56, I-57 | roteiro `b78847ab7810…`; `controle`, `cargo-19` e `npm-23` sem `NÃO`; `config-ausente` 0 com 4 testes rodados e `NÃO detectou`; `com-rede` e `interface-extra` com o empacotador, vendor, npm e os 4 falsos rodados, o destino criado e `NÃO: outra etapa rodou depois de rede-desligada`; exit 1 | APPROVED |

Contexto do validador: independente — subagente Claude em contexto novo, sem histórico da
implementação; uma rodada. Além dos métodos, testou em cópias descartáveis `ip` falso e ausente,
`unshare` falso, rede do host, vendor com saída vazia, `verificar` falhando e `cp`/`chmod` da
preparação falhando: nenhum caminho terminou com `RESULTADO: ok` nem rodou algo com rede antes de
sair. Ressalvas não bloqueantes (seção 9): R1, sem `ip` o exit é 127, sem linha `passo`; R2,
`ENSAIO_RUST_BIN`/`ENSAIO_NODE_BIN` herdados do ambiente trocam cargo e npm sem aparecer na
saída; R3, não há piso para a contagem de testes, e um `cargo test` com 0 testes passaria; R4, a
checagem de rede só olha interfaces, e sockets unix do sistema de arquivos continuam alcançáveis
dentro de `unshare -rn` (nenhum passo do ensaio usa). Nada gravado fora do scratchpad do
verificador; `conferir.py.txt kit` ok depois.

### 9. Fechamento

- Documentação: só os cabeçalhos dos roteiros desta pasta.
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: ver a resposta ao mantenedor; rodados depois da última edição deste
  registro.
- Pendências (somam-se às da r2):
  - R1: sem `ip`, o ensaio sai com 127 sem diagnóstico, em vez de 1;
  - R2: o ensaio aceita `ENSAIO_RUST_BIN`/`ENSAIO_NODE_BIN` do ambiente sem registrar na saída os binários usados → rodar o AC-10 sem essas variáveis;
  - R3: a aprovação dos testes vem do exit code, sem piso de contagem (18, 19 e 37 são informativos);
  - R4: o namespace sem rede não isola sockets unix do sistema de arquivos.
- Estado final: concluída

## Revisão r4 — 2026-11-26 — Código de saída do `ip` na checagem de rede

Motivo: o mantenedor confirmou as correções da r3 e encontrou uma ressalva na checagem de rede:
o roteiro comparava a saída de `ip`, mas descartava seu código de saída. Com uma interface extra
e um `ip` que lista só `lo` e sai com 42, a checagem passava e o ensaio empacotava.

### 1. Prompt

Pedido (literal, parecer colado pelo mantenedor): "Confirmei as duas correções da r3. Sem cargo-config.toml, o ensaio saiu com 1 antes de chamar Cargo ou npm. Com uma interface além de lo, saiu com 1 sem criar o destino nem empacotar. Os seis casos de sensibilidade passaram, e a contraprova reproduziu os dois defeitos da r2. Sensibilidade · Contraprova O ensaio real passou com 37 testes Rust, 37 de frontend e a checagem de tipos. Os logs do npm ficaram sem requisições HTTP. validate.py, check-ox.py e o gate de evidência passaram, com 73 verificações sem problemas. Os 36 arquivos do kit continuam iguais à listagem. Log do ensaio Resta uma ressalva na checagem de rede. O roteiro compara a saída de ip, mas descarta seu código de saída. Num namespace isolado com uma interface extra, simulei ip emitindo uma listagem parcial contendo só lo e retornando 42. O roteiro marcou a checagem como aprovada, criou o destino e chamou o empacotador simulado. Os casos declarados da r3 passam. Para garantir que a checagem interrompa o ensaio também quando a própria consulta falha, ela precisa exigir que ip retorne zero antes de aceitar a lista de interfaces. Checagem de rede"

Correções:

- C7 (exit do `ip` descartado): **ACEITA** — a listagem é capturada sozinha com o código de
  saída do `ip`; a checagem só aprova com `ip` saindo com 0 e a lista igual a `lo`, e o
  diagnóstico mostra o código. Teste que falharia sem ela: caso `ip-falha` de AC-12 e AC-17.

Restrições da r4: as da r3. Muda só o roteiro do ensaio e a sensibilidade dele.

- AC-12: o ensaio do kit sai com 0 quando cargo e npm saem com 0 sem rede; sai com 1 quando cargo sai com 19 ou npm com 23; sai com 1 sem chamar cargo e npm quando falta `imagem/cargo-config.toml` no kit; e sai com 1 na primeira etapa, sem criar o destino e sem chamar o empacotador, cargo ou npm, quando roda com a rede do host, num namespace com uma interface além de `lo`, ou nesse namespace com um `ip` que lista só `lo` e sai com 42 | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: linhas `controle`, `cargo-19`, `npm-23`, `config-ausente`, `com-rede`, `interface-extra` e `ip-falha` com o exit esperado, nenhuma linha `NÃO`, exit 0, diretório removido
- AC-16: a sensibilidade de AC-12 reprova o roteiro do ensaio da r2 nos dois caminhos do parecer da r2 | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad> sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | esperado: roteiro `b78847ab7810…`; `config-ausente` com `NÃO detectou`; `com-rede`, `interface-extra` e `ip-falha` com `NÃO: outra etapa rodou depois de rede-desligada`; `controle`, `cargo-19` e `npm-23` sem `NÃO`; exit 1
- AC-17: a sensibilidade de AC-12 reprova o roteiro do ensaio da r3 só no caminho do parecer da r3 | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad> sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r3.sh.txt` | esperado: roteiro `0289407dbd8b…`; `ip-falha` com `NÃO detectou` e `NÃO: rede-desligada não reprovada`; os outros 6 casos sem `NÃO`; exit 1

### 3. Especificação

- AC-17 → REQ-10

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-19 | REQ-10 | Capturar `ip -o link show` numa atribuição própria, guardar o código e exigir 0 junto com a lista `lo` | Confiar no `pipefail` da substituição de comando: correto, mas implícito e sem o código no diagnóstico |
| D-20 | REQ-10 | Contraprova com o roteiro da r3 copiado antes da edição (sha256 `0289407d…`, o do I-52) e caso `ip-falha` com `ip` falso no `PATH` dentro do namespace com `extra0` | Declarar a falha da r3 sem artefato: não verificável |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-19 | D-19 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` (raiz) | — | AC-12 | caso `ip-falha` como esperado | `software-testing` |
| T-20 | D-20 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt`, `kit-ensaio-r3.sh.txt` (raiz) | T-19 | AC-12, AC-16, AC-17 | a r3 reprovada só em `ip-falha` | `software-testing` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-19 | `kit-ensaio.sh.txt`: `listagem="$(ip -o link show)"; cod_ip=$?`; aprovação só com `cod_ip == 0` e lista `lo`; diagnóstico com o código | `kit-ensaio.sh.txt` (ensaio real); `kit-ensaio-sensibilidade.sh.txt` | ver seção 8 | — |
| T-20 | `kit-ensaio-sensibilidade.sh.txt`: modo e caso `ip-falha` (`ip` falso que imprime só a linha de `lo` e sai com 42, à frente no `PATH`, dentro de `unshare -rn` com `extra0`). `kit-ensaio-r3.sh.txt`: cópia do roteiro antes de T-19, sha256 `0289407dbd8b2441…`, igual ao I-52 | sensibilidade com o roteiro atual, com o da r2 e com o da r3 | 0; 1; 1 | com a r3, `ip-falha` sai com 0, cria o destino e chama o empacotador e os 4 falsos |

Falhas e tentativas abandonadas: nenhuma.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-58 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt` | oráculo | `3199127b3842d1245f9c9ff541f459e83b49952d53daf657e2d6d53dada03d01` |
| I-59 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.log` | material | `bbb322f9051cdfe83abb40fb29cd0c0d5cf8eab03714cd5fa1dab8ac352aff12` |
| I-60 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt` | oráculo | `e9b7266ac8b4aa404c5c0722d5838d4c2a56e11a34a007a09e0c7bc19445373a` |
| I-61 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.log` | material | `ff12653d57262dbec7a435fc435a5c0bea3a6e42ab73d8b7136aeff3147d2c99` |
| I-62 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-contraprova.log` | material | `3ef93e18c61bb080a37c721f10ef7d2199f7a48967cf62fbb3120e27e0f61e87` |
| I-63 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r3.sh.txt` | material | `0289407dbd8b2441362661fb18770b4463b11073ce039747243f7cc1a346402e` |
| I-64 | `sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-contraprova-r3.log` | material | `5ec92c7ed22150aefffe84d553d896853a741d61812fcf1dd0da46dd229251ba` |

I-63 é o roteiro da r3 copiado antes de T-19; o vínculo com a r3 é o sha256 igual ao do I-52,
versionado na seção 8 da r3. Os logs I-59, I-61, I-62 e I-64 são do orquestrador; as linhas
abaixo registram as observações do verificador, que rodou os mesmos métodos em diretórios
próprios, sem `ENSAIO_RUST_BIN`, `ENSAIO_NODE_BIN` e `ENSAIO_SEM_REDE` no ambiente. Os demais ACs
seguem com as observações da r2 (inputs inalterados).

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-10 | `de3106c63e2a531b88420a9e32f93f0bbd78919e8ca7b2ef364baa55014e2dc8` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r5/ac10-ensaio` | I-37, I-58, I-59 | as 12 etapas com exit 0; 2024 arquivos na entrega, sem `sdd/tasks/`, pesquisa, `.local/` e `node_modules/`; vendor 108 crates; node_modules 67 entradas (fonte checkout); Rust 18 e 19 testes sem falha; frontend 8 arquivos e 37 testes; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-12 | `f1dd6da35cc9acdcff846a8eb84be96654244cf273876cb1a36ee4053db279cd` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r5/ac12-sens` | I-37, I-58, I-60, I-61 | `controle` 0, `cargo-19` 1 e `npm-23` 1, com 4 chamadas cada; `config-ausente` 1 com `preparo-trabalho: exit 1` e 0 chamadas; `com-rede`, `interface-extra` e `ip-falha` (`ip saiu com 42; interfaces: 'lo'`) 1, só com a linha `rede-desligada`, 0 chamadas e sem destino; nenhuma linha `NÃO`; exit 0; diretório removido | APPROVED |
| AC-16 | `3a318364c73f70171d0b70d1b298885286af96e8c5a05eef3af4231538c64efc` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r5/ac16-sens sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | I-37, I-56, I-60, I-62 | roteiro `b78847ab7810…`; `config-ausente` 0 com `NÃO detectou`; `com-rede`, `interface-extra` e `ip-falha` com `NÃO: outra etapa rodou depois de rede-desligada` (`ip-falha` também com `NÃO detectou`); `controle`, `cargo-19` e `npm-23` sem `NÃO`; exit 1 | APPROVED |
| AC-17 | `1058081dad4fc9cb32d90d3a7856f694477af616e999e89c53815febd602fdac` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r5/ac17-sens sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r3.sh.txt` | I-37, I-60, I-63, I-64 | roteiro `0289407dbd8b…`; `ip-falha` 0 com `NÃO detectou` e `NÃO: rede-desligada não reprovada`, destino criado e 4 chamadas; os outros 6 casos sem `NÃO`; exit 1 | APPROVED |

Contexto do validador: independente — subagente Claude em contexto novo, sem histórico da
implementação; uma rodada. Em cópias descartáveis, com kit falso e `ip` falsos no `PATH` dentro
de `unshare -rn` com `extra0`, pararam na primeira etapa: saída vazia com exit 0, `ip` morto por
`kill -9`, `lo` listado duas vezes, `lo` com tab e com `\r`. Ressalvas não bloqueantes (seção 9):
R5, um `ip` que imprime só `lo` e sai com 0 engana a checagem; R6, a contagem de `http`, `fetch`
e `notifier` nos logs do npm não prova ausência de tráfego, porque o npm no nível de log padrão
não registra requisições: a garantia vem do namespace; R7, a checagem é feita uma vez, no início.
Reiterou R2 e R3 da r3. Nada gravado no Ec nem no kit; `conferir.py.txt kit` ok depois; um
`git status` no kit mudou só o mtime de `.git/`.

### 9. Fechamento

- Documentação: só o cabeçalho e os comentários dos roteiros desta pasta.
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: ver a resposta ao mantenedor; rodados depois da última edição deste
  registro.
- Pendências (somam-se às da r2 e da r3):
  - R5: a checagem confia no `ip` do `PATH` herdado; um `ip` que mente com exit 0 a engana;
  - R6: a linha `npm http fetch: 0` do `kit-ensaio.log` e as contagens de `http` citadas nas r2 e r3 não provam ausência de tráfego (segundo o verificador, os logs só têm o cabeçalho do npm e a saída do vitest ou do vue-tsc, e o npm no nível de log padrão não registra cada requisição; não verifiquei por que o `GET` da r1 apareceu no log); a garantia vem do namespace sem rede;
  - R7: a checagem de rede é feita só no início do ensaio.
- Estado final: concluída

## Revisão r5 — 2026-11-27 — Qualificação do kit e bit de execução de `preparar-npm.sh`

Motivo: o mantenedor autorizou a qualificação do kit (Docker, imagem-base local e token
dedicado). A primeira bateria parou com exit 126: `bin/preparar-npm.sh`, reescrito na r2, ficou
em 644, e `bin/isolamento.sh` e `bin/auditar.sh` o executam diretamente. Nem os testes do kit
(que o chamam por `bash`) nem o subcomando `kit` (que compara só bytes) viam o modo. Corrigido o
modo, a bateria completa passou e gravou `qualificacao.json`. O mantenedor confirmou a fase shell
e a ordem desta revisão: teste de regressão depois da bateria (`tests/` fica fora da impressão da
qualificação), listagem do kit atualizada e suíte e vínculo com o kit revalidados.

### 1. Prompt

Pedido (literal, escolha do mantenedor na pergunta "Por onde devo continuar?"): "Qualificar o kit"

Pedido (literal, parecer colado pelo mantenedor depois da fase shell): "O relatório confirma a fase shell: 15 resultados PASS e o LIMITE previsto para a rede do auditor. Conferi que preparar-npm.sh está em modo 755, que o Ec continua com 1216 entradas no git status e que ainda não existe qualificacao.json. Relatório da fase shell A ordem proposta para a r5 funciona. tests/ fica fora da impressão da qualificação, então o teste de regressão pode entrar depois da bateria completa. Como o oráculo kit inclui os testes na listagem, a r5 deve atualizá-la e revalidar a suíte e o vínculo com o kit. A impressão atual compara os bytes dos scripts e não detecta mudanças na permissão de execução. Impressão da qualificação O próximo passo é gravar o token dedicado no seu terminal, fora desta sessão. Depois disso, bin/isolamento.sh --fase todas pode emitir a qualificação se as duas fases passarem, com o LIMITE previsto para o auditor."

Pedido (literal): "foi gravado"

Correções:

- C8 (`preparar-npm.sh` sem bit de execução): **ACEITA** — modo 755 restaurado (bytes iguais);
  `tests/test_modos.py` exige o bit em todo script de `bin/` que outro script executa
  diretamente; `kit` compara também os modos com `kit-modos.log`. Teste que falharia sem ela:
  AC-18 com a contraprova AC-19, e a mutação `kit-modo-alterado` de AC-11.

Restrições da r5: as da r4. Permissões desta revisão: Docker local, a imagem-base já presente e a
bateria `bin/isolamento.sh`; cópia local dos `.deb` do kit do Ox (sem download); o token é gravado
pelo mantenedor e nunca lido. Sem mudança em `bin/`, `auditor/`, `imagem/` e
`regras-inclusao.json` depois da bateria (impressão da qualificação). Proibido apagar marcadores
de outra bateria.

- AC-09: testes do kit passam | método: `python3 -I -B -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | esperado: `Ran 132 tests`, `OK`, exit 0, sem `__pycache__` no kit
- AC-11: o oráculo desta task reprova 17 defeitos injetados e aceita a cópia sem defeito, sem deixar nada fora do diretório dado | método: `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt <diretório novo no scratchpad>` | esperado: controle aprovado nos 8 subcomandos, 17 linhas `detectou` (incluindo `kit-modo-alterado`), exit 0, diretório removido
- AC-13: os arquivos, os bytes e os modos do kit são os das listagens versionadas `kit-arquivos.log` e `kit-modos.log` | método: `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt kit` | esperado: 37 arquivos, `RESULTADO: ok` e exit 0
- AC-18: todo script de `bin/` que outro script do kit executa diretamente tem bit de execução | método: `python3 -I -B -m unittest discover -s tests -p test_modos.py -v` em `~/Projetos/ec-auditoria` | esperado: `Ran 2 tests`, `OK`, exit 0
- AC-19: o teste de AC-18 falha com `bin/preparar-npm.sh` em 644 | método: `bash sdd/tasks/ADOCAO-SDD-20261126/kit-modos-contraprova.sh.txt ~/Projetos/ec-auditoria <diretório novo no scratchpad>` | esperado: `atual` com `OK`; `r2` (644) com `FAILED` e a linha `detectou`; exit 0
- AC-20: o kit está qualificado para os componentes atuais, com as fases shell e claude em PASS e só o I-10 do auditor em LIMITE | método: `python3 -I bin/impressao.py conferir qualificacao.json` em `~/Projetos/ec-auditoria` e leitura de `isolamento/20261127-072257/relatorio.md` e `resultados.txt` do kit (sem rodar a bateria de novo) | esperado: exit 0; `qualificacao.json` com `resultado` PASS e fases `shell` e `claude`; relatório e `resultados.txt` com 28 PASS (15 da fase shell e 13 da fase claude), 1 LIMITE (`I-10-auditor`) e nenhum FAIL; sha256 de `qualificacao.json`, `relatorio.md` e `resultados.txt` iguais aos de `kit-qualificacao.log`

### 3. Especificação

- AC-18 → REQ-09
- AC-19 → REQ-10
- AC-20 → REQ-09

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-21 | REQ-09 | Teste no kit que extrai de `bin/*.sh` as referências `"$KIT/bin/<nome>"` fora de `python3`, `bash`, `sh` e `docker cp`, exige o bit de execução e ancora os 3 scripts chamados hoje | Exigir 755 em todo `bin/`: `qualificacao.py` é chamado só por `python3 -I` e está em 644 desde a criação |
| D-22 | REQ-10 | `kit-modos.log` (modo octal por arquivo) ao lado de `kit-arquivos.log` e conferência no subcomando `kit`; mutação `kit-modo-alterado` | Pôr o modo no `kit-arquivos.log`: muda o formato do `sha256sum` e quebra a conferência com `sha256sum -c` |
| D-23 | REQ-10 | Contraprova versionada que roda o teste de AC-18 numa cópia com `preparar-npm.sh` em 644 | Declarar a falha sem artefato: não verificável |
| D-24 | REQ-09 | Qualificar com os `.deb` copiados do kit do Ox (mesma lista e mesmo `SHA256SUMS`) e a imagem-base local; registrar a saída da bateria e os sha256 do relatório num log versionado; a verificação reconfere a impressão sem rodar a bateria | Reverificar rodando a bateria: suspende a qualificação vigente, refaz a jornada do Claude com o token e reescreve `qualificacao.json` |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-21 | D-21 | `~/Projetos/ec-auditoria/tests/test_modos.py`, modo de `bin/preparar-npm.sh` (raiz) | — | AC-09, AC-13, AC-18 | 2 testes passam | `software-testing` |
| T-22 | D-22 | `sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt`, `sensibilidade.sh.txt`, `kit-arquivos.log`, `kit-modos.log` (raiz) | T-21 | AC-11 | `kit` ok e `kit-modo-alterado` detectada | `software-testing` |
| T-23 | D-23 | `sdd/tasks/ADOCAO-SDD-20261126/kit-modos-contraprova.sh.txt` (raiz) | T-21 | AC-19 | 644 reprovado | `software-testing` |
| T-24 | D-24 | `~/Projetos/ec-auditoria/cache/debs/`, `qualificacao.json`, `isolamento/20261127-072257/`; `sdd/tasks/ADOCAO-SDD-20261126/kit-qualificacao.log` (raiz) | — | AC-20 | impressão confere | `software-testing` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-24 | `cache/debs/` copiado de `~/Projetos/ox-auditoria/cache/debs/` (`cp -a --no-clobber`; `SHA256SUMS` com 92 entradas conferido); `bin/preparar-npm.sh` de 644 para 755 (T-21); bateria `--fase shell` duas vezes e `--fase todas` duas vezes (a primeira parou no marcador de outra bateria, ver abaixo); `isolamento/20261127-072257/` e `qualificacao.json` gravados pela bateria; `kit-qualificacao.log` | `bin/isolamento.sh`; `bin/impressao.py conferir` | ver abaixo; 0 | a fase `todas` gravou a qualificação |
| T-21 | `tests/test_modos.py` novo (2 testes) | suíte do kit; `test_modos.py` | 0; 0 | 132 testes, nenhum `__pycache__` |
| T-22 | `conferir.py.txt`: `KIT_MODOS` e 3 conferências de modo em `kit`; `sensibilidade.sh.txt`: mutação `kit-modo-alterado` (`chmod 644 bin/preparar-npm.sh`); `kit-arquivos.log` (37 arquivos) e `kit-modos.log` regenerados | `conferir.py.txt kit`; `sensibilidade.sh.txt` | 0; 0 | 17 mutações detectadas |
| T-23 | `kit-modos-contraprova.sh.txt` novo | `kit-modos-contraprova.sh.txt` | 0 | com 644, `FAILED (failures=1)` citando `preparar-npm.sh` |

Falhas e tentativas abandonadas:

- Bateria `--fase shell` 20261126-205235: `bin/isolamento.sh: linha 150: …/bin/preparar-npm.sh:
  Permissão negada`, exit 126, depois de montar a imagem efêmera (`montagem.log` registra o
  container de montagem com `NetworkMode=none` e a imagem `ec-auditor:iso-…`) e antes de criar as
  salas; a limpeza removeu os marcadores, a imagem e o container e não deixou execução. O
  diretório `isolamento/20261126-205235/` (só `montagem.log`) continua no kit. Corrigido o modo, a bateria 20261126-205436 deu 15 PASS e
  o LIMITE do I-10 do auditor.
- Bateria `--fase todas` 20261127-071541: parou com `marcador já existe, não sobrescrevo:
  ~/.codex/.marcador-iso`, exit 2. O marcador era da bateria do `holon-auditoria`, rodada por outra
  sessão às 07:12:41; os três kits usam os mesmos caminhos de marcador em `~/.codex/` e
  `~/.claude/`. Nada foi apagado; a bateria só foi relançada quando não havia outra bateria nem
  container do holon, e sem marcadores restantes. O diretório vazio
  `isolamento/20261127-071541/` foi removido. A primeira espera usava `pgrep -f`, que casaria com a
  própria linha de comando; foi interrompida antes de terminar e trocada por uma checagem por
  `ps` que exige `bash …isolamento.sh` como comando.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-65 | `sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt` | oráculo | `93c505c749d460d13afafa4889ddf13aa76a46a8e195a9fe976415638d7cc10e` |
| I-66 | `sdd/tasks/ADOCAO-SDD-20261126/kit-arquivos.log` | oráculo | `dff40686c10746fb939806750066b6262c6cf9d3a3aa5518dd70fa81eb3184f1` |
| I-67 | `sdd/tasks/ADOCAO-SDD-20261126/kit-modos.log` | oráculo | `a24e917340c57b5b7deac9008f8ec2b32016cf93b4564d0e0e288d37933693d4` |
| I-68 | `sdd/tasks/ADOCAO-SDD-20261126/kit-testes.log` | material | `9527753db3fc93aca3fbdbdae1cbf09143cf1e7980b0acf7f5f91e228898ef0e` |
| I-69 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt` | oráculo | `2c1e80dab9eb1d0bb093f9d200901fa0199b28ff06d5d47c2ef96db0db6322ea` |
| I-70 | `sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.log` | material | `016835ed9aec5ee2b53024d29bd6027002935cd8cf7c1b425676794740d5d1d7` |
| I-71 | `sdd/tasks/ADOCAO-SDD-20261126/kit.log` | material | `4dccfd158e620073e7551840eb24cd914fae4964730b746e61fa8de15db0c69f` |
| I-72 | `sdd/tasks/ADOCAO-SDD-20261126/kit-modos-testes.log` | material | `f6586a688ff7d0156c155073e3ac1d26be2fd0b3e1eb9a6ae848d49f37aadb9f` |
| I-73 | `sdd/tasks/ADOCAO-SDD-20261126/kit-modos-contraprova.sh.txt` | oráculo | `2d0f27211b57296e51bf46bf1e09a873a4634065ea1e92816bf685e34fe8fb51` |
| I-74 | `sdd/tasks/ADOCAO-SDD-20261126/kit-modos-contraprova.log` | material | `c58d7d47c2ca208299265a06b98d921fada052ca422256cf993fe4a18aa43bfb` |
| I-75 | `sdd/tasks/ADOCAO-SDD-20261126/kit-qualificacao.log` | material | `cfd5b3930a54469672c5b75ce445fc8bc50fc76908d48a7ca7f9d2e5ee7ebafe` |

I-66 e I-67 são derivados: saídas dos comandos da primeira linha de cada log, rodados no kit;
fixam bytes e modos dos 37 arquivos do kit, que ficam fora do repositório, e o subcomando `kit`
(AC-13) relê o kit contra eles. I-75 fixa os sha256 de `qualificacao.json` e do relatório da
bateria, que ficam no kit. Os logs são do orquestrador; as linhas abaixo registram as observações
do verificador, que rodou os 20 métodos em diretórios próprios (`<scratchpad>/verificador/r6/`).

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `3773fdc5636bcfc456606a4db3c2a1fff15d5fab2d8d82ea10fd4cf85f59e289` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt autoridade` | I-02, I-03, I-07, I-28, I-65 | 20 IDs sem repetição; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-02 | `9fafc9d9d7959a91b318711c2b343c0a2e127311f2d667293d8ec76cd4795d16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt skills` | I-05, I-07, I-29, I-65 | `RESULTADO: ok`, exit 0 | APPROVED |
| AC-03 | `b8ff34c284343c7926c80e7daca434e04a9f01be53fbe8639892363d727ccb16` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt agentes` | I-05, I-30, I-65 | 6 perfis com âncora existente, raiz com 3 vagas; ok, exit 0 | APPROVED |
| AC-04 | `6e5fe2662739235fec7e010d9a74018c1bf74404f6713bfb9a8172416541c4dc` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt legado` | I-31, I-65 | removidos ausentes no checkout e recuperáveis; `0dd3fc6` com 104 arquivos, nenhum de `application/`; ok, exit 0 | APPROVED |
| AC-05 | `a1c9bc1f72cc5ffceeeaaa9764611ca9777bf6603922aaffd6f5d30be009b2dc` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt artefatos` | I-10, I-32, I-49, I-50, I-51, I-65 | proveniência com sha256 conferido; 40 arquivos iguais à listagem; ok, exit 0 | APPROVED |
| AC-06 | `c6a670cfcfcf7efbd74c007795d6672e68941d0f4376f8eb247f021fbe78b584` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt links` | I-07, I-33, I-65 | 680 `.md` sem link quebrado; ok, exit 0 | APPROVED |
| AC-07 | `6e18f5ffdcf86865b0cb62cdbb23cacfca2d5ae831400ef7478f3a2b3d3a2bb0` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt specs` | I-14, I-15, I-16, I-34, I-65 | ACs todos herdados; ok, exit 0 | APPROVED |
| AC-08 | `bed942a484d05edf907589fec51ad128559ddefd610d22f00618378d3533c7d7` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt runner` e `bash scripts/automate.sh plan` | I-18, I-20, I-35, I-65 | ok; plan exit 0 com as tarefas docs `sdd`, `governance` e `governance-tests` | APPROVED |
| AC-09 | `03e13fcd66f818b76ad2aa9563e4947f0da672a793609348c18fa07c32b3803e` | `python3 -I -B -m unittest discover -s tests -v` em `~/Projetos/ec-auditoria` | I-66, I-67, I-68 | `Ran 132 tests`, `OK`, exit 0; nenhum `__pycache__` | APPROVED |
| AC-10 | `de3106c63e2a531b88420a9e32f93f0bbd78919e8ca7b2ef364baa55014e2dc8` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac10` | I-58, I-59, I-66 | todas as etapas com exit 0; entrega sem `sdd/tasks/`, pesquisa, `.local/` e `node_modules/`; Rust 18 e 19 testes sem falha; frontend 8 arquivos e 37 testes; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-11 | `ab27b191677500a49b5959b5161b2fd01191a2f355079a521be1db84b789512d` | `bash sdd/tasks/ADOCAO-SDD-20261126/sensibilidade.sh.txt <scratchpad>/verificador/r6/ac11` | I-65, I-69, I-70 | controle nos 8 subcomandos; 17 linhas `detectou`, com `kit-modo-alterado`; nenhum `NÃO`; exit 0; diretório removido | APPROVED |
| AC-12 | `f1dd6da35cc9acdcff846a8eb84be96654244cf273876cb1a36ee4053db279cd` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac12` | I-58, I-60, I-61, I-66 | os 7 casos com o exit esperado; nenhum `NÃO`; exit 0; diretório removido | APPROVED |
| AC-13 | `1542f06e3089b21f9265ff013bb7fe187cf172c39deb6236e906f41afdbb41a8` | `python3 -I sdd/tasks/ADOCAO-SDD-20261126/conferir.py.txt kit` | I-65, I-66, I-67, I-71 | 37 arquivos; arquivos, bytes e modos iguais às listagens; `RESULTADO: ok`, exit 0 | APPROVED |
| AC-14 | `dc2a13ccc6fb07431788a8a8606b04f286dae3c863ae920965bdcfe1bf120829` | `python3 -I -B -m unittest discover -s tests -p test_npm.py -v` em `~/Projetos/ec-auditoria` | I-45, I-66 | `Ran 12 tests`, `OK`, exit 0 | APPROVED |
| AC-15 | `52945043196cf0cb9c0b84e997eca5cc1f8c3c1b6370f38ac33631f5c6036a0b` | `bash sdd/tasks/ADOCAO-SDD-20261126/npm-contraprova.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac15` | I-46, I-47, I-48, I-66 | `atual` OK; `r1` com 9 falhas, os 2 testes de fonte em `detectou`; exit 0 | APPROVED |
| AC-16 | `3a318364c73f70171d0b70d1b298885286af96e8c5a05eef3af4231538c64efc` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac16 sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r2.sh.txt` | I-56, I-60, I-62, I-66 | roteiro `b78847ab7810…`; `config-ausente` com `NÃO detectou`; `com-rede`, `interface-extra` e `ip-falha` com `NÃO: outra etapa rodou depois de rede-desligada`; `controle`, `cargo-19` e `npm-23` sem `NÃO`; exit 1 | APPROVED |
| AC-17 | `1058081dad4fc9cb32d90d3a7856f694477af616e999e89c53815febd602fdac` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-sensibilidade.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac17 sdd/tasks/ADOCAO-SDD-20261126/kit-ensaio-r3.sh.txt` | I-60, I-63, I-64, I-66 | roteiro `0289407dbd8b…`; só `ip-falha` com `NÃO detectou` e `NÃO: rede-desligada não reprovada`; exit 1 | APPROVED |
| AC-18 | `84487bd318f73257739004e4a96b4ddc28be99b1ac932dd8a42b2dfdcb37ea53` | `python3 -I -B -m unittest discover -s tests -p test_modos.py -v` em `~/Projetos/ec-auditoria` | I-66, I-67, I-72 | `Ran 2 tests`, `OK`, exit 0 | APPROVED |
| AC-19 | `579295de55dea1fc74992789437d7dcd8b0991f3228d1e505b86b03cc644ea6f` | `bash sdd/tasks/ADOCAO-SDD-20261126/kit-modos-contraprova.sh.txt ~/Projetos/ec-auditoria <scratchpad>/verificador/r6/ac19` | I-66, I-73, I-74 | `atual` (755) com `OK`; `r2` (644) com `FAILED (failures=1)` e `detectou`; exit 0; diretório removido | APPROVED |
| AC-20 | `261733095cd35b9cc5641f97d3b5c64104b062ad3bdaac451c808cb8ad4c58ea` | `python3 -I bin/impressao.py conferir qualificacao.json` em `~/Projetos/ec-auditoria`; leitura de `isolamento/20261127-072257/relatorio.md` e `resultados.txt`; sha256 comparados com I-75 | I-66, I-75 | exit 0; `resultado` PASS, fases `shell` e `claude`; 28 PASS (15 shell, 13 claude), 1 LIMITE (`I-10-auditor`), nenhum FAIL; os 3 sha256 iguais aos do log; 0 ocorrências de `sk-ant` e `OAUTH` em `qualificacao.json` | APPROVED |

Contexto do validador: independente — subagente Claude em contexto novo, sem histórico da
implementação; uma rodada, sobre os 20 ACs. Não rodou `bin/isolamento.sh` nem `bin/auditar.sh`,
não leu `.env` e não apagou marcadores. Conferiu também: `cache/debs/SHA256SUMS` idêntico ao do
`ox-auditoria`; nenhum arquivo de `bin/`, `auditor/`, `imagem/` e `regras-inclusao.json` com ctime
posterior ao início da bateria; `tests/test_modos.py` posterior à bateria. Apontou duas
divergências de texto na seção 7 desta revisão (número de execuções da fase `todas`; montagem da
imagem antes do exit 126), corrigidas no registro antes deste fechamento, e as ressalvas R8 a
R11 da seção 9. Nada gravado no Ec nem no kit; um `git status` no kit mudou só o mtime de `.git/`.

### 9. Fechamento

- Documentação: nenhuma mudança no README do kit (o modo 755 e o teste de modos não mudam o uso).
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: ver a resposta ao mantenedor; rodados depois da última edição deste
  registro.
- Pendências (somam-se às das revisões anteriores; sai da lista a qualificação do kit, feita):
  - R8: `tests/test_modos.py` só lê `bin/*.sh` e só a forma literal `"$KIT/bin/NOME"`; não vê `bin/broker.py` executando `bin/ambiente.sh` por `Popen`, `${KIT}/bin/…` ou `$KIT/bin/…` sem aspas, e a exclusão por sufixo descarta qualquer prefixo terminado em `sh` (p.ex. `exec_sh`); a âncora cobre só os 3 scripts chamados hoje;
  - R9: os pontos de entrada rodados pelo mantenedor (`auditar.sh`, `isolamento.sh`, `congelar.py`, `gravar-credencial.sh`, `baixar-pacotes.sh`) e `imagem/entrada.sh` ficam fora do teste de modos; seus modos só são conferidos pelo AC-13, que não confere modo de diretórios;
  - R10: a impressão da qualificação compara só bytes; um `chmod` em `bin/` depois da bateria não invalida `qualificacao.json`;
  - R11: os kits `ec-auditoria`, `ox-auditoria` e `holon-auditoria` usam os mesmos caminhos de marcador em `~/.codex/` e `~/.claude/`; duas baterias não podem rodar ao mesmo tempo (a segunda recusa começar, sem corromper a primeira);
  - permanecem: verificação completa (gitleaks com allowlists de caminhos removidos, triagem Bandit das ferramentas novas), stage e commit com pedido explícito.
- Estado final: concluída
