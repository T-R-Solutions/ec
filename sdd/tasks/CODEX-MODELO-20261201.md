# CODEX-MODELO-20261201 — Persistir GPT-6.2 high na sessão raiz

- Data de abertura: 2026-12-01
- Rota: Local — duas opções de modelo, reversível, sem mudança de permissões ou papéis
- Revisão atual: r2
- Impacto de layout: não — seleção de modelo da ferramenta, sem alteração de interface
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — preferência local da ferramenta, sem nova capacidade do Ec
- Estado: concluída
- Base de governança: `sdd/tasks/CODEX-MODELO-20261201/base-r1.json` | SHA-256: `a53431c153f9722d3f700bec342256eb1e29fb064fb4111d1cd2428f92912ff9`

## 1. Prompt

Pedido original (literal): "porque toda vez que digito /clear muda para o modelo gpt-6.1 Quero que fique no modelo GPT-6.2 high. ainda está dessa forma"

### 1 - Objetivos

Definir GPT-6.2 high como padrão da sessão principal no projeto Ec e explicar a divergência.

### 2 - Requisitos

- Ajustar modelo e esforço da raiz no arquivo local, que ainda define GPT-6.1 medium.
- Verificar TOML e preservar as demais configurações.

### 3 - Restrições

- NÃO alterar papéis de subagentes, permissões, arquivos globais, nem trabalho preexistente.
- NÃO executar downloads, commits, publicação ou verificação completa.
- NÃO afirmar teste de /clear sem observação na interface.
- Permissões: alteração local pedida pelo usuário, sujeita à proteção de escrita de .codex.

### 4 - Critérios de Aceitação

- AC-01: padrão local da raiz em GPT-6.2 high, demais opções preservadas | método: parse TOML e comparação com base-r1.json | esperado: model gpt-6.2-sol e model_reasoning_effort high, sem outras diferenças semânticas

### 5 - Entrega

- Arquivos/saídas: `.codex/config.toml`, este registro e evidência de inspeção.
- Regra de conclusão: a task está concluída quando AC-01 estiver APPROVED ou NOT APPLICABLE e a seção 9 estiver preenchida, com close exit 0.

## 2. Esclarecimentos

SUPOSIÇÃO: o pedido refere-se à sessão principal; os papéis especializados mantêm seus modelos.
Sem questão pendente: a configuração global já define gpt-6.2-sol/high; o projeto sobrescreve com gpt-6.1-sol/medium.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | escopo, preservação e aceite observável |
| `/home/rodrigo/.codex/skills/.system/openai-docs/SKILL.md` | configuração do Codex | confirmação oficial da precedência local sobre global |

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Modelo padrão | `.codex/config.toml`, `sdd/tasks/CODEX-MODELO-20261201/` | parse TOML e comparação com base | 0 | duas opções da raiz; documentação neste registro; project.md sem impacto no estado do produto |

Falhas e tentativas abandonadas: nenhuma.

## 8. Validação

Conferência de impacto de layout: configuração da ferramenta e registro; nenhuma superfície renderizada do Ec alterada.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `.codex/config.toml` | material | `d478253f1a1c7905be9ecc348204df3a0487978348eb7c5bb80292975935246c` |
| I-02 | `sdd/tasks/CODEX-MODELO-20261201/inspecao.txt` | oráculo | `c232dbe2a2f45b91b698438f6712227efad3686789c56c3f837037ad9101e7e1` |
| I-03 | `sdd/tasks/CODEX-MODELO-20261201/base-r1.json` | configuração | `a53431c153f9722d3f700bec342256eb1e29fb064fb4111d1cd2428f92912ff9` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `0ea399654a63e5b831ff23ab5fcf058ff4890f0fb83e987dee5b16afc98580f7` | parse TOML e comparação com base | I-01, I-02, I-03 | TOML válido; GPT-6.2 high; reversão das duas linhas reproduz SHA-256 da base, preservando os demais bytes | APPROVED |

## 9. Fechamento

- Documentação: este registro explica a precedência documentada em https://developers.openai.com/codex/config-basic/ (consulta em 2026-12-01).
- `sdd/project.md`: sem mudança — configuração de ferramenta não altera produto ou governança do fluxo.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `close --declare --governance` exit 0; `validate.py`, `check-ox.py` e `run-tests.py` com exit 0; recibo abaixo.
- Pendências: teste interativo após /clear não executado; auditoria independente aguarda mantenedor.
- Final de governança: `sdd/tasks/CODEX-MODELO-20261201/final-r1-83f68f46c3a44e7fbd94ad0e2935a151.json` | SHA-256: `dcf88c37da62b985129232bde681a80b8c8440effb6e1e23bd29bd687959cfb4`
- Declaração: close --declare --governance em 2026-12-01; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

## Revisão r2 — 2026-12-01

Motivo: Verificar a persistência do modelo e do esforço no /clear após a auditoria

- Base de governança: `sdd/tasks/CODEX-MODELO-20261201/base-r2.json` | SHA-256: `16b9f27e0cd7abdf3191239ac2035ab889a904a4113afd39700b172045d58fd1`

### 1. Prompt

Pedido original (literal): "crie um planejamento e execute as correções desses itens"

#### 1 - Objetivos

Verificar para o mantenedor se a sessão principal do Codex mantém GPT-6.2 high ao executar `/clear` no Ec. A r1 comprovou a configuração do projeto e a auditoria apontou a falta de observação na interface.

#### 2 - Requisitos

- Observar o modelo e o esforço efetivos numa sessão descartável do Codex CLI, antes e depois de `/clear`, e confirmar que o comando iniciou outra sessão.
- Se o cliente reproduzir o desvio, identificar a origem com evidência e aplicar a correção no escopo do Ec quando a origem estiver no checkout.

#### 3 - Restrições

- NÃO limpar a sessão ativa do usuário, fixar o modelo por flag durante o ensaio, alterar a configuração global ou expor dados de conta e credenciais.
- NÃO executar downloads, commits, publicação ou verificação completa.
- Permissões: ensaio interativo em outra sessão e ajustes locais no Ec, se o problema for reproduzido.

#### 4 - Critérios de Aceitação

- AC-01: padrão local da raiz em GPT-6.2 high, demais opções preservadas | método: parse TOML e comparação com base-r1.json | esperado: model gpt-6.2-sol e model_reasoning_effort high, sem outras diferenças semânticas
- AC-02: `/clear` inicia outra sessão raiz e preserva o modelo e o esforço efetivos no Ec | método: Codex CLI instalado na raiz do Ec, `/status`, `/clear`, `/status`, comparação de modelo, esforço e identidades de sessão | esperado: gpt-6.2-sol e high nos dois estados, com identidades diferentes

#### 5 - Entrega

- Arquivos/saídas: este registro e observação sanitizada do cliente local.
- Regra de conclusão: AC-01 e AC-02 com aceite vigente, seção 9 preenchida e releitura do fechamento com exit 0.

### 2. Esclarecimentos

SUPOSIÇÃO: o cliente do ensaio é o Codex CLI instalado. O resultado fica associado à versão e à configuração observadas.

### 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critério de aceite ligado ao comportamento observado |
| `/home/rodrigo/.codex/skills/.system/openai-docs/SKILL.md` | depuração da ferramenta | identificar a interface e verificar o comportamento na versão instalada |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Persistência no terminal | `sdd/tasks/CODEX-MODELO-20261201.md`, `sdd/tasks/CODEX-MODELO-20261201/` | Codex CLI interativo com `/status`, `/clear`, `/status` | 0 | CLI 0.172.0 preservou GPT-6.2-Sol high e abriu outra sessão. Configuração do Ec sem edição na r2. |
| Delta concorrente | `sdd/tools/tests/test_visual_gate.py` | Inventário entre base e árvore efetiva | 0 | Alteração da frente `TESTES-PACOTE-20261201` r2 incluída no fechamento pelo delta normativo compartilhado. |

Falhas e tentativas abandonadas: o ambiente protegido impediu abrir o lock do daemon. O primeiro ensaio autorizado no CLI 0.171.0 observou os dois estados e terminou com exit 1 por capitalização no comparador. A primeira repetição saiu 2 após o prazo de inicialização, sem estados observados. A confirmação com prazo maior no CLI 0.172.0 saiu 0 na sonda e no cliente.

### 8. Validação

Conferência de impacto de layout: ensaio de configuração no cliente Codex e registro do SDD, sem alteração de interface do Ec.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-04 | `.codex/config.toml` | configuração | `d478253f1a1c7905be9ecc348204df3a0487978348eb7c5bb80292975935246c` |
| I-05 | `sdd/tasks/CODEX-MODELO-20261201/clear-cli-primeira-observacao.txt` | material | `53eff2f265543fd6fe5778609c18bc323428026648185ffc6bd60e9ecacb9b12` |
| I-06 | `sdd/tasks/CODEX-MODELO-20261201/probe-clear-confirmacao.py.txt` | oráculo | `1c0ef51aa0e4cc4b5c574b6ef118a4d6cfb9081b3db54fd226b951950419e234` |
| I-07 | `sdd/tasks/CODEX-MODELO-20261201/clear-cli-confirmacao.txt` | material | `567c90b54f58853c48678bc59d1c3cc04fed52cd7994d484c0d487dbc5a5915c` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `3d6566cc08736c77c7ae5484430dc1c8726bc1862c91d9f611fdffe5a9482d5f` | observação de `/status` antes e depois de `/clear`, com comparação dos IDs e saída do cliente | I-04, I-05, I-06, I-07 | No CLI 0.172.0, GPT-6.2-Sol e esforço high nos dois estados, com IDs diferentes e exit 0. A leitura preliminar do CLI 0.171.0 mostrou os mesmos valores. A configuração global observada também define esse modelo e esforço. | APPROVED |

### 9. Fechamento

- Documentação: plano e observação sanitizada neste registro e em seus anexos.
- `sdd/project.md`: sem mudança — diagnóstico da ferramenta Codex sem efeito em capacidade do Ec.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: declaração canônica com `--governance` pelo delta concorrente em `sdd/tools/tests/test_visual_gate.py`.
- Pendências: publicação do parecer externo r1 e revisão independente da observação, a cargo do mantenedor.
- Final de governança: `sdd/tasks/CODEX-MODELO-20261201/final-r2-75e133df6b1f4f32899563064071f609.json` | SHA-256: `ea2cf80061a4e32092c8e5ed676a1f6666c1d339de491a17042ca9a94af2e520`
- Declaração: close --declare --governance em 2026-12-01; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
