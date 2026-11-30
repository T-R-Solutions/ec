# AUDITORIA-KIT-20261128 — Estado verificável da auditoria externa (F5)

- Data de abertura: 2026-11-28
- Rota: Local — conferência somente leitura do kit e registro do estado, sem alterar regras, kit ou produto
- Revisão atual: r2
- Impacto de layout: não — conferência de qualificação do kit de auditoria, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — governança do processo, sem capacidade do produto
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F5 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f5--auditoria-externa-com-estado-verificável),
achado A09, critérios C09 e C10, no limite da resposta Q-2 do usuário (kit somente leitura).

### 1 - Objetivos

Dar ao mantenedor o estado observado da qualificação do kit geral `~/Projetos/ec-auditoria`
e as condições exatas para alinhar a fonte do estado e executar a rodada real (C10).

### 2 - Requisitos

- Rodar `python3 -I bin/impressao.py conferir` da raiz do kit e registrar o exit.
- Demonstrar, sem escrever no kit, que alteração de componente invalida a qualificação.
- Confrontar a qualificação observada com o estado declarado no README do kit.
- Registrar as condições de retomada de C10 (rodada real) e do alinhamento do README.

### 3 - Restrições

- NÃO escrever em `~/Projetos/ec-auditoria` (Q-2); mutações só em cópia no scratchpad.
- NÃO preparar, selecionar nem instruir pacote de auditoria: é papel do mantenedor.
- Permissões: criar este registro e `sdd/tasks/AUDITORIA-KIT-20261128/`; sem rede ou commit.

### 4 - Critérios de Aceitação

- AC-01: (C09) qualificação vigente conferida e invalidada por alteração de componente | método: `impressao.py conferir` no kit e numa cópia com e sem um byte alterado | esperado: exit 0 no kit e na cópia sem mutação; exit 1 na cópia com mutação; `git status` do kit vazio antes e depois
- AC-02: (C09) fonte do estado e referências concordam com a qualificação observada | método: confrontar `qualificacao.json` (resultado, fases, data) com o README do kit e `sdd/project.md` | esperado: o README do kit declara a qualificação observada, com data
- AC-03: (C10) rodada real do Ec com pacote do mantenedor, parecer congelado e cópia encaminhada | método: inspeção de `sdd/tasks/<ID>.review.md` de uma task fechada | esperado: cópia do parecer presente e tratamento registrado

### 5 - Entrega

- Arquivos/saídas: este registro e `sdd/tasks/AUDITORIA-KIT-20261128/c09-conferencia.txt`.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Alteração do kit `~/Projetos/ec-auditoria` | Somente leitura (decisão Q-2 de PILOTO-FLUXO-SDD-20261128) | AC-02 |

Suposições: nenhuma

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios com contraprova e lacunas como UNVERIFIED |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | gate por critério | contraprova por mutação em cópia; separar observação de declaração |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Conferência C09 | `sdd/tasks/AUDITORIA-KIT-20261128/c09-conferencia.txt` | `impressao.py conferir` no kit (0), na cópia (0) e na cópia com `auditor/CLAUDE.md` alterado (1) | 0 | kit em `56b738d` sem alterações antes e depois |

Falhas e tentativas abandonadas: nenhuma

## 8. Validação

Conferência de impacto de layout: só leitura do kit e um log; nenhuma superfície renderizada
do produto nem configuração do revisor visual alterada.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/AUDITORIA-KIT-20261128/c09-conferencia.txt` | material | `701c6a31a00bac7e90347d8cc8c19d8ac25e2de140aaee752482a23195e95a11` |
| I-02 | saída de `sha256sum` sobre `~/Projetos/ec-auditoria/bin/impressao.py` (fora da raiz do Ec) | oráculo | fcda6854ac2dcda2c02f75eea29e978d59a8ea8fb311d49451cc329796aecdeb |
| I-03 | saída de `sha256sum` sobre `~/Projetos/ec-auditoria/qualificacao.json` (resultado PASS, fases shell e claude, data 2026-11-27T10:24:56+00:00) | oráculo | f39f4d359bc126716dc026bf2c189a493008e8994adbc6ae7026a8654217b1d3 |
| I-04 | saída de `sha256sum` sobre `~/Projetos/ec-auditoria/README.md` (linha 305: “Qualificação \| **não feita**”) | material | d1a48f66c92dc0b72b1e57cbec8e816647b34f4763bed12bbb23cb594082ff7c |
| I-05 | `sdd/project.md` | material | `d14cbd4566887ef99a91e75af4f27bedf4e016c861145f53fc34e3174d992eef` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `bae09e629550b5354db0291544bde587bff12f7984b0c54a13d781e9e60ad697` | `impressao.py conferir` no kit, numa cópia de `bin/`, `auditor/`, `imagem/`, `regras-inclusao.json`, `qualificacao.json` e `cache/debs/SHA256SUMS` com `OX_AUDITORIA_KIT` apontando para a cópia, e na cópia após um byte acrescentado a `auditor/CLAUDE.md` | I-01, I-02, I-03 | exit 0, 0 e 1 (“componente mudou desde a qualificação: kit”); `git status` do kit vazio antes e depois | APPROVED |
| AC-02 | `9200c0a927686f684d0e749ee14c745edef144d3674c7125a4355d47ae575fc8` | Confronto de `qualificacao.json` com a seção 13 do README do kit e com `sdd/project.md` | I-03, I-04, I-05 | `qualificacao.json` registra PASS nas fases shell e claude em 2026-11-27; o README do kit ainda declara “Qualificação: não feita”; `sdd/project.md` só aponta para o README. A fonte do estado diverge da qualificação observada. Correção exige escrita no kit (fora de Q-2) | REJECTED |
| AC-03 | `3f353c1b3618cc10624e96b264ff7582646547e0749c0b118c1458c14d49dbab` | Busca de `sdd/tasks/*.review.md` | I-05 | nenhuma cópia de parecer no Ec; a rodada depende do mantenedor (pacote, sessão auditora, congelamento e encaminhamento) | UNVERIFIED |

Contexto do validador: mesmo contexto — rota Local, raiz como verificador; observação reproduzível pelo log versionado.

## 9. Fechamento

- Documentação: sem impacto no Ec; o README do kit precisa de alinhamento (pendência).
- `sdd/project.md`: sem mudança; continua apontando para o README do kit como fonte do estado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — esta task não alterou autoridades, perfis, templates ou checks; `validate.py --task` e `evidence --check --require-all` exit 0.
- Pendências: AC-02 → README do kit declara qualificação “não feita” embora `conferir` passe → mantenedor autoriza escrita no kit para alinhar a seção 13 à qualificação de 2026-11-27, com data e limite de rede de saída da sala, e reobserva AC-02; AC-03 → rodada real depende do mantenedor → preparar o pacote de uma task fechada pelo kit, congelar o parecer e encaminhar a cópia `.review.md` da task.
- Estado final: incompleta.

## Revisão r2 — 2026-11-28

Motivo: o usuário autorizou em 2026-11-28 a edição de duas linhas da seção 13 do README do kit
(qualificação e presença dos `.deb`/imagem-base), sem commit; AC-02 reobservado.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| README do kit | `~/Projetos/ec-auditoria/README.md` (só as linhas “Download dos `.deb` e da imagem-base” e “Qualificação” da seção 13) | `git diff` do kit; `impressao.py conferir` | 0 | README fora da impressão digital do kit; qualificação continua vigente |

Falhas e tentativas abandonadas: nenhuma. Resíduo fora da autorização: a linha 88 do README
(“Preparação”, item 1) ainda diz que o download dos `.deb` não foi feito.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-06 | `sdd/tasks/AUDITORIA-KIT-20261128/r2/ac02-readme.txt` | material | `5c5ab467d8d072545782366d9ba6f763d5443f5ad71dc052ef70c7d033099519` |
| I-07 | saída de `sha256sum` sobre `~/Projetos/ec-auditoria/README.md` depois da edição (fora da raiz do Ec) | material | 5370b5b8c366afcb6f5d26c0d00456c4f5305b1ac563d6888ec19347eb44f9eb |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `9200c0a927686f684d0e749ee14c745edef144d3674c7125a4355d47ae575fc8` | diff do README do kit; `impressao.py conferir`; confronto das linhas novas com `qualificacao.json` e com o relatório de isolamento (I-10) | I-03, I-06, I-07 | seção 13 declara qualificação PASS em 2026-11-27T10:24:56Z nas fases shell e claude, com o relatório, o limite de rede de saída do auditor (I-10-auditor LIMITE) e o executor sem rede (I-10-executor PASS); `conferir` exit 0; kit só com `README.md` modificado; a linha 88 ainda diz que o download não foi feito | APPROVED |

Contexto do validador: mesmo contexto — rota Local, raiz como verificador; observação reproduzível pelo log versionado.

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum.
- Pendências: AC-03 → rodada real depende do mantenedor (escolher a base, preparar o pacote pelo kit, acionar a sessão auditora, congelar e encaminhar a cópia `.review.md`; o executor não prepara nem instrui o pacote); linha 88 do README do kit desatualizada → editar com autorização; commit no kit → sem pedido.
- Estado final: incompleta

