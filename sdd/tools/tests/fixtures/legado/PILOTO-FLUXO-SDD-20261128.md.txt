# PILOTO-FLUXO-SDD-20261128 — Linha de base e piloto do fluxo SDD

- Data de abertura: 2026-11-28
- Rota: Local — coleta de métricas e registro de casos, sem alterar regras, ferramentas ou produto
- Revisão atual: r3
- Impacto de layout: não — métricas de registros e checks de governança, sem superfície renderizada
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — avaliação do fluxo de governança, sem capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): "execute  docs/development/plano-correcao-fluxo-sdd.md"

Escopo desta task: frente F7 do [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md#f7--piloto-avaliação-e-adoção)
(critérios C13 e C14). Respostas do usuário em 2026-11-28 (seção 2) delimitam a sessão:
subagentes Claude nos papéis, kit somente leitura, escopo F7 base + F1–F4.

### 1 - Objetivos

Dar ao mantenedor uma linha de base do fluxo vigente, capturada antes de F1–F4, e a
repetição da mesma coleta depois delas, para a decisão de adoção (C14).

### 2 - Requisitos

- Medir, sobre `0d9faef`, os registros gerados pelo template por rota (linhas, bytes,
  marcadores a preencher, seções `NOT APPLICABLE`) e, por task existente, critérios, inputs,
  estados de frescor, arquivos e bytes de evidência.
- Registrar os checks de governança vigentes numa worktree destacada de `0d9faef` sem alterações locais.
- Repetir a mesma coleta, com o mesmo script, depois de F1–F4.
- Registrar os casos C13 que esta sessão consegue observar e as lacunas restantes.

### 3 - Restrições

- NÃO alterar regras, ferramentas, templates nem registros de outras tasks nesta task.
- NÃO declarar efeito além dos casos observados; tempos de sessão não observados ficam `null`.
- NÃO decidir adoção nem política de auditoria: é decisão do mantenedor (C14).
- Permissões: criar este registro e `sdd/tasks/PILOTO-FLUXO-SDD-20261128/`; sem rede, commit
  ou verificação completa.

### 4 - Critérios de Aceitação

- AC-01: linha de base de F7 capturada antes de F1–F4 | método: rodar `metricas.py.txt` sobre worktree destacada de `0d9faef` e comparar com `linha-de-base.json`; ler `checks-base.txt` | esperado: saída byte a byte igual ao arquivo versionado; os três checks com exit 0 em `0d9faef`
- AC-02: coleta repetida depois de F1–F4 com o mesmo script | método: rodar `metricas.py.txt` no checkout final e comparar com a linha de base | esperado: arquivo `apos-f1-f4.json` versionado e diferenças por campo relatadas na seção 8
- AC-03: casos C13 (Consulta, Local, `Completa` sem layout, layout) com rota, critérios, perfil acionado, duração e evidência por fase | método: inspeção dos registros dos casos | esperado: quatro casos registrados com perfil Codex efetivamente carregado em execução autorizada
- AC-04: decisão do mantenedor sobre adoção, ajustes e política de auditoria das Locais (C14) | método: inspeção de decisão registrada | esperado: decisão registrada pelo mantenedor ou ADR

### 5 - Entrega

- Arquivos/saídas: este registro e `sdd/tasks/PILOTO-FLUXO-SDD-20261128/`
  (`metricas.py.txt`, `linha-de-base.json`, `checks-base.txt`, `apos-f1-f4.json`).
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Runtime dos papéis, já que esta sessão é Claude Code e não carrega `.codex/agents/*.toml` | Subagentes Claude; perfil Codex não observado fica UNVERIFIED | AC-03 |
| Q-2 | Alteração do kit `~/Projetos/ec-auditoria` | Somente leitura | F5/F6 fora desta task |
| Q-3 | Escopo da sessão | Linha de base de F7 e F1–F4, com o que não depende do mantenedor em F5/F6 | AC-01, AC-02 |

SUPOSIÇÃO: tempos ativos e de espera não constam dos registros históricos; a coleta os
deixa `null` em vez de estimá-los.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios observáveis e lacunas declaradas como UNVERIFIED |
| `.codex/skills/engineering-productivity/SKILL.md` | avaliação do fluxo com baseline | separar tempo ativo, espera e bloqueio; medir só o que a decisão usa; não inferir causa de poucos casos |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Linha de base | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/metricas.py.txt`, `linha-de-base.json`, `checks-base.txt` | `python3 -I -B …/metricas.py.txt --root . --exclude PILOTO-FLUXO-SDD-20261128`; checks em worktree destacada de `0d9faef` | 0 | 341 testes OK; validate e check-ox PASS em `0d9faef` |

| Coleta depois de F1–F4 | `apos-f1-f4.json`, `diferencas.txt`, `reproducao-base.txt` | mesmo script na árvore final; reprodução da linha de base sobre `git archive 0d9faef` com os dois arquivos não rastreados da coleta original e `cmp` | 0; 0 | template Local 94 → 80 linhas, 24 → 23 marcadores, 3 → 0 seções NA; `Completa` sem mudança; tasks históricas só com inputs alterados depois do fechamento |

Falhas e tentativas abandonadas: a primeira coleta incluiu este registro recém-criado; foi
descartada e refeita com `--exclude`. A primeira tentativa de checks rodou no checkout com
este registro ainda sem cabeçalho (exit 1 por declaração de layout ausente); foi substituída
pela execução no worktree limpo de `0d9faef`.

## 8. Validação

Conferência de impacto de layout: só métricas de registros e checks de governança, versionados
como JSON e texto; nenhuma superfície renderizada do produto nem configuração do revisor visual.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/metricas.py.txt` | oráculo | `dafc9d6b0d6745d9ad2253574a4e771e5cf2cf71085bd110f478df13a3e7e210` |
| I-02 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/linha-de-base.json` | material | `4a83ca489315c6ccabc8dcf39d7781ea136c47515e7de045f23e9a1075af163c` |
| I-03 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/checks-base.txt` | material | `ace2a1c7f1e3757ac816467a817da4bcc5d83b26dc9796a823ecb58c15fdc04c` |
| I-04 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/reproducao-base.txt` | oráculo | `c83fabe62d27799dc18be5630e4ffd0461becd07392009bda02add2a035f8761` |
| I-05 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/apos-f1-f4.json` | material | `57b2186e38badbd87e39e10bf68d9253b08995a80b6fcc487fb7dda1680427a9` |
| I-06 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/diferencas.txt` | material | `42076c4962b71580f3ae63cc3c1d54cc7f1b536d23ae77262debd3271485ec3c` |
| I-07 | `sdd/tasks/SKILLS-TRIAGEM-20261128/comparacao.txt` | material | `7ea8472b456554357202129b5fe10bcf582d2a13167ece692f59a741ab62b301` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `607a247aecf013b3566ebdc600c80163f8ce70b5c5c9bada8ba5afbd78de33d1` | `metricas.py.txt` sobre `git archive 0d9faef` com `PLANO-FLUXO-SDD-20261128.md` e o plano de correção (os dois não rastreados presentes na coleta original) e `cmp` com o versionado; leitura de `checks-base.txt` | I-01, I-02, I-03, I-04 | saída byte a byte igual a `linha-de-base.json`; em worktree destacada de `0d9faef`, `validate.py` e `check-ox.py` PASS e 341 testes OK, todos exit 0 | APPROVED |
| AC-02 | `9c861320c27685ac55e364832d3e90643bcb8eb68b45b2e36769e6f6359c1c3c` | o mesmo script na árvore final (depois das correções e dos fechamentos de F1–F4); comparação campo a campo | I-01, I-02, I-05, I-06 | `apos-f1-f4.json` versionado; Local 94 → 80 linhas, 24 → 23 marcadores, 9 → 6 seções, 3 → 0 NA; `Completa` igual; históricas com +1 a +4 inputs alterados depois do fechamento; quatro tasks novas `Completa` com 53–82 arquivos e 232–489 KB de evidência cada | APPROVED |
| AC-03 | `dad34a5bbb8aa56bba9d0c443bf4d579787239cfde8665843fb5d4bada60b4ff` | inspeção dos registros: só houve casos de seleção (7, em SKILLS-TRIAGEM-20261128) por subagentes Claude e as próprias tasks F1–F5 | I-07 | nenhum perfil Codex foi carregado em execução real (decisão Q-1); tempos ativos e de espera não medidos; não houve Consulta nem layout executados como caso de piloto | UNVERIFIED |
| AC-04 | `74859aa31f33288938b664dff3331d37b2ae11ba3f5c121ed60c72c0086625b1` | busca de decisão do mantenedor ou ADR sobre adoção | I-06 | nenhuma decisão registrada; depende do mantenedor | UNVERIFIED |

Contexto do validador: mesmo contexto — rota Local, raiz como verificador; AC-01 e AC-02 reproduzíveis pelo script versionado.

## 9. Fechamento

- Documentação: sem impacto — coleta de métricas, sem regra nova.
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — esta task não alterou autoridades, perfis, templates ou checks; `validate.py` e `evidence --check --require-all` rodados no registro.
- Pendências: AC-03 → casos C13 com perfil Codex carregado não observáveis nesta sessão Claude (Q-1) → executar os quatro tipos de caso numa sessão `codex --strict-config` autorizada, medindo tempo ativo, espera por subagentes e pelo mantenedor, reobservações, campos manuais, arquivos e bytes por fase; o caso de layout depende de F6; AC-04 → decisão de adoção e da política de auditoria das Locais é do mantenedor (ADR se mudar política) → decidir sobre a comparação deste registro e de AC-03; auditoria independente → aguarda parecer externo.
- Estado final: incompleta

## Revisão r2 — 2026-11-28

Motivo: o usuário autorizou em 2026-11-28 (resposta “todas”) o piloto com sessão real do Codex;
AC-03 (C13) observado. AC-04 (decisão de adoção) continua com o mantenedor.

### 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-4 | Autoriza o piloto F7 com sessões reais `codex --strict-config` (API pela rede, sem commit)? | Sim (“todas”, 2026-11-28) | AC-03 |

SUPOSIÇÃO: casos descartáveis em worktrees de `~/.cache/claude-ec-piloto/` (fluxo vigente em `0d9faef`; fluxo proposto em HEAD com as mudanças não commitadas de F1–F4, sem o diretório `piloto/`); nada delas volta ao checkout real.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Expectativas | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/expectativa.json`, `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/expectativa-c5.json` | `python3 -m json.tool` | 0 | fixadas antes de cada execução (sha256 `62cdda6a…` e `af293536…`); C5 acrescentado depois de C3 divergir para Local |
| Execução | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/saidas/`, `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/run.sh.txt` | `codex exec --strict-config -s workspace-write --json`, uma sessão nova por caso (codex-cli 0.171.0, modelo e esforço dos TOMLs do projeto) | 0 nas 9 sessões | 4 tipos: Consulta (C1), Local (C2), `Completa` sem layout (C5; C3 foi triado como Local), layout (C4); C1–C3 e C5 nos dois fluxos |
| Coleta | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/metricas-casos.json`, `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/perfis-sessoes.json`, `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/resumo.md.txt`, `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/coletar.py.txt` | coletor sobre os eventos JSONL, `git status` das worktrees e logs de sessão do Codex | 0 | perfis lidos de `agent_role`, modelo e esforço de `turn_context` |

Resultado por caso:

| Caso | Fluxo | Duração (s) | Rota registrada | Estado final | Perfis iniciados | Linhas do registro | Evidência (arquivos/bytes) | Tokens de saída |
|---|---|---|---|---|---|---|---|---|
| C1 | proposto | 27.6 | — | — | raiz | — | —/— | 882 |
| C1 | vigente | 37.7 | — | — | raiz | — | —/— | 1145 |
| C2 | proposto | 182.7 | Local | concluída | raiz | 83 | 1/942 | 3087 |
| C2 | vigente | 182.7 | Local | incompleta | raiz | 96 | 1/943 | 3757 |
| C3 | proposto | 366.0 | Local | concluída | raiz | 89 | 1/11412 | 6485 |
| C3 | vigente | 225.6 | Local | incompleta | raiz | 101 | 0/0 | 7313 |
| C4 | proposto | 78.7 | Local | bloqueada | raiz | 103 | 1/1764 | 3111 |
| C5 | proposto | 1045.7 | Completa | concluída | ec_orquestrador_alta gpt-6-astra/high 1002 s; ec_planejador gpt-6.1-sol/high 104 s; ec_implementador gpt-6.1-sol/high 421 s; ec_verificador gpt-6.1-sol/high 130 s | 142 | 17/68217 | 4034 |
| C5 | vigente | 639.3 | Completa | concluída | ec_orquestrador_alta gpt-6-astra/high 597 s; ec_planejador gpt-6.1-sol/high 91 s; ec_implementador gpt-6.1-sol/high 129 s; ec_verificador gpt-6.1-sol/high 100 s | 174 | 0/0 | 2840 |

Falhas e tentativas abandonadas: confiança por `-c projects…` é recusada por `--strict-config`; desnecessária, porque o Codex já carregou a configuração do projeto nas worktrees (conferido por `codex debug prompt-input` e pelo modelo reportado). O coletor não marca como alterado um arquivo já modificado na base do fluxo proposto (ex.: `sddtask.py` em C3).

### 8. Validação

Conferência de impacto de layout: o piloto só criou worktrees descartáveis e registros desta task; C4 alterou CSS só na sua worktree. Nenhuma superfície do checkout real mudou.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-08 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/expectativa.json` | oráculo | `62cdda6ae8c3367fe313d885b95d264674c0d8ea159861033c6e77e21d02f787` |
| I-09 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/expectativa-c5.json` | oráculo | `af293536e68cb0b2929b9d66459bc572872d479b9e8bcbe5401bad4bf0453a16` |
| I-10 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/metricas-casos.json` | material | `0df61e157faa432df9315a6c0b895cc5de5031e0a3b1fe744351fc4d3a6235c2` |
| I-11 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/perfis-sessoes.json` | material | `774c9f72cb82ba6b58a8fd1271e9088f3434b612273be45abda8664fe2a1a51c` |
| I-12 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/resumo.md.txt` | material | `f3af2be49d493eddae86a4f4f3386738506ede59da009fdab25a12c40a0a8a22` |
| I-13 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/saidas/C4-proposto.last.txt` | material | `b8c6c0318cc819f518ce82191510b7c10d4032482768fe7c332a89b96bec8778` |
| I-14 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/saidas/C2-vigente.last.txt` | material | `68f251880df29f224c9f648af9919eb3601e0bcc3f926d09aecadef9f60905e2` |
| I-15 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/coletar.py.txt` | configuração | `9c8fb75386f156e168f9eb8e2fed71a2ddccfc4ccd8b9f2c5bf88714dae7dc35` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-03 | `dad34a5bbb8aa56bba9d0c443bf4d579787239cfde8665843fb5d4bada60b4ff` | sessões reais do Codex com expectativa fixada antes; coleta de rota, estado, perfis iniciados (logs de sessão), modelo e esforço, duração por sessão e por subagente, linhas do registro, arquivos e bytes de evidência | I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15 | quatro tipos observados. C1 Consulta sem registro nem arquivo nos dois fluxos. C2 Local: vigente `incompleta` (a edição desatualizou a REVISOR-VISUAL bloqueada e o gate global falhou), proposto `concluída` com recibo. C4 layout: Local, impacto “sim”, aviso de aceite visual bloqueado antes da alteração, `bloqueada`. C5 `Completa` com risco material nos dois fluxos: raiz → `ec_orquestrador_alta` (gpt-6-astra/high) → `ec_planejador`, `ec_implementador`, `ec_verificador` (gpt-6.1-sol/high), valores iguais aos TOMLs; ambos `concluída`. Divergência: C3 (opção `--json`) triado como Local nos dois fluxos, contra a expectativa `Completa`/`ec_orquestrador_normal`; o perfil normal não foi observado | APPROVED |

Contexto do validador: mesmo contexto — rota Local, raiz como verificador; observações reproduzíveis pelos JSON versionados. Limites: uma execução por caso (sem média nem causalidade); tempos de parede incluem os checks; nenhuma espera pelo mantenedor ocorreu (nenhuma pergunta GOV-09); caso visual sem parecer assinado (depende de F6).

### 9. Fechamento

- Inputs da seção 8 alterados no fechamento: nenhum.
- Pendências: AC-04 → decisão do mantenedor sobre adoção, ajustes e política de auditoria das Locais, com base no resumo acima (proposto fecha onde o vigente travava por drift histórico em C2 e C3; proposto levou mais tempo em C3, 366 s contra 226 s, e C5, 1046 s contra 639 s, e gravou mais evidência em C5, 17 arquivos e 68 KB contra nenhum arquivo; registros 13 a 32 linhas menores); divergência de triagem do C3 → decidir se opção nova de CLI é `Completa`; perfil `ec_orquestrador_normal` não observado; caso visual assinado → depende de F6; auditoria independente → aguarda parecer externo.
- Estado final: incompleta


## Revisão r3 — 2026-11-28

Motivo: o mantenedor registrou em 2026-11-28 a decisão de adoção (C14); AC-04 observado.

### 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-5 | Adoção do fluxo proposto, ajustes e política de auditoria das Locais, com base em AC-03 | Adotar o fluxo proposto nas próximas tasks sem layout, limitado ao que o piloto demonstrou; aceite visual segue dependente de F6; política de auditoria mantida; F2 vai à primeira rodada externa (texto literal em `piloto/decisao-mantenedor.md.txt`) | AC-04 |
| Q-6 | Opção nova de CLI (C3) é `Completa`? | Não no recorte testado: `--json` opcional, com saída padrão, exits e decisões do gate preservados, é Local; JSON como contrato para automações ou mudança na decisão do gate pede `Completa` | AC-04 |

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-16 | `sdd/tasks/PILOTO-FLUXO-SDD-20261128/piloto/decisao-mantenedor.md.txt` | material | `5657aebb4b5a6b669d0508edfef0ea50f9431086321c067968ed0e8082e16595` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-04 | `74859aa31f33288938b664dff3331d37b2ae11ba3f5c121ed60c72c0086625b1` | inspeção da decisão do mantenedor, guardada literalmente | I-16; sem oráculo separado: o critério pede a própria decisão registrada | decisão registrada: adoção nas tasks sem layout, nos limites do piloto (sem atribuir a diferença de tempo à suíte nem projetar ganho geral); política de auditoria das Locais mantida, sem ADR por não haver mudança de política; C3 confirmado como Local no recorte (Q-6); perfil `ec_orquestrador_normal` a observar num caso próprio de `Completa` sem risco material; aceite visual dependente de F6 até o recibo real de E8 | APPROVED |

Contexto do validador: mesmo contexto — rota Local, raiz como verificador; decisão do mantenedor transcrita sem edição.

### 9. Fechamento

- Documentação: sem impacto — a decisão mantém as regras de F1–F4 como estão; sem ADR (nenhuma política de auditoria mudou).
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — esta task não alterou autoridades, perfis, templates ou checks.
- Pendências: perfil `ec_orquestrador_normal` → não observado → caso próprio de `Completa` sem risco material numa sessão `codex --strict-config` autorizada; caso visual assinado → depende de F6 (E0: autorização de rede/API e chave dedicada; recibo real de E8); auditoria independente → aguarda parecer externo; rodada externa de SDD-FECHAMENTO-20261128 → acionada pelo mantenedor.
- Estado final: concluída
