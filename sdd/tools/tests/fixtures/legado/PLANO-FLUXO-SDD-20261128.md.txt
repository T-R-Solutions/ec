# PLANO-FLUXO-SDD-20261128 — Planejar a correção do fluxo SDD do Ec

- Data de abertura: 2026-11-28
- Rota: Local — entrega documental reversível, com regras e ferramentas vigentes mantidas
- Revisão atual: r1
- Impacto de layout: não — plano em Markdown e registro do pedido
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — planejamento de governança sem alteração de capacidade do produto
- Estado: concluída

## 1. Prompt

Pedido original (literal): “Crie o planejamento de correção para o fluxo no ec, de acordo com sua análise. Um planejamento abrangente, que corrija 100% dos erros/problemas encontrados.”

### 1 - Objetivos

Entregar ao mantenedor um plano para corrigir os achados da comparação Ox–Ec, com sequência de execução e condições observáveis de aceite.

### 2 - Requisitos

- Vincular cada achado a uma entrega, responsável, dependências e critério verificável.
- Incluir a compatibilidade dos registros, o piloto de uso, a auditoria externa e a retomada do AC-06.

### 3 - Restrições

- Preservar as regras vigentes, os registros históricos e o estado do kit. Esta entrega é de planejamento.
- Permissões: criar a documentação e o registro da task, com verificação local de governança.

### 4 - Critérios de Aceitação

- AC-01: cobertura rastreável dos achados da comparação | método: confrontar diagnóstico, matriz e critérios do plano | esperado: cada achado liga-se a uma frente e a um critério, com nenhum vínculo órfão
- AC-02: ordem de execução e retomada do gate visual | método: conferir dependências declaradas, contrato visual e plano do kit | esperado: cada frente identifica responsável e dependências e as etapas E0 a E8 incluem autorizações, ensaios e aceite do AC-06
- AC-03: delimitação entre proposta e aceite | método: conferir regra de encerramento, validação e escopo do diff | esperado: o plano exige evidência e decisões do mantenedor pertinentes e o diff se limita ao plano e a este registro

### 5 - Entrega

- Arquivos/saídas: [plano de correção](../../docs/development/plano-correcao-fluxo-sdd.md) e este registro.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: 100% refere-se aos achados identificados na análise Ox–Ec e enumerados no plano. A entrega deste pedido é o planejamento para corrigi-los.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios observáveis, limites e condição de conclusão |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7 | dependências, condições de recuperação e validação documental |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Plano e registro | `docs/development/plano-correcao-fluxo-sdd.md`, `sdd/tasks/PLANO-FLUXO-SDD-20261128.md` | inspeção das fontes e conferência de IDs e etapas em Python | 0 | 12 achados, 7 frentes, 14 critérios, E0 a E8 em ordem e sem vínculos órfãos |

Documentação afetada entregue no plano. O estado e o escopo vigente em `sdd/project.md` permanecem aplicáveis, pois nenhuma correção foi executada.

## 8. Validação

Conferência de impacto de layout: a alteração contém apenas um plano documental e seu registro. Nenhuma superfície renderizada do produto ou configuração do revisor foi alterada.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `docs/development/plano-correcao-fluxo-sdd.md` | material | `c4cf4772b5f4bdf1b1a3aaddff05cfac83868c601aa45e43acec1492c5314c66` |
| I-02 | `sdd/workflow.md` | oráculo | `9ef39601e26e8dc435d0a4163aeda4e2f7258ed0afee3f32f8d26e20dc2706c9` |
| I-03 | `tools/governance/visual-review/README.md` | oráculo | `d878e091823b3dfe787108cd32f0d6e0dac2a47d078459cc227295c4b1d5f3ec` |
| I-04 | `sdd/tasks/REVISOR-VISUAL-20261127.md` | oráculo | `03c072d7cd8fdb61f088517bed1d609cb29b70bc006289013687bc3638886c31` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `b002ab8ca2fd8f35f759a79a91591ecee58f56cc442ae338ecffd45a0dfd28fb` | Comparação da análise Ox–Ec com a matriz de cobertura e inspeção dos vínculos por script Python | I-01, I-02 | Os 12 achados estão mapeados, com 7 frentes e 14 critérios. Todos os critérios e frentes recebem pelo menos um vínculo. | APPROVED |
| AC-02 | `79303caff4b097765420f94344b058937d0b5f67c8fca47070541adba103c6b8` | Conferência das dependências de cada frente, do plano do kit e do contrato visual | I-01, I-03, I-04 | As sete frentes têm responsáveis e dependências. E0–E8 cobrem autorização, qualificação, instalação protegida e aceitação da fixture nos dois validadores. | APPROVED |
| AC-03 | `9ffb0eb3c2345094c7cc38f2970073b03dcf30f22027f91e48d9570a4de5d75f` | Revisão da condição de sucesso e inspeção do `git status` no Ec e no kit | I-01, I-02 | O plano exige evidência por critério e decisão quando aplicável. A árvore do Ec contém somente os dois documentos do pedido e a árvore do kit permanece limpa. | APPROVED |

Contexto do validador: raiz, conforme rota Local para a entrega documental.

## 9. Fechamento

- Documentação: `docs/development/plano-correcao-fluxo-sdd.md`.
- `sdd/project.md`: sem mudança. O plano propõe trabalho futuro, sem alterar capacidades ou permissões vigentes.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 -B sdd/tools/validate.py --root .`, `python3 -B tools/governance/scripts/check-ox.py` e `python3 -B tools/governance/scripts/run-tests.py`, todos com exit 0. `evidence --write` e `evidence --check --require-all` com exit 0, sem problemas em sete verificações.
- Pendências: auditoria independente deste registro documental pelo mantenedor. F1–F7 são a implementação futura definida no plano, com as permissões e dependências de cada frente.
- Estado final: concluída.
