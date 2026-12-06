# Spec — Revisão CodeQL por ocorrência

## O quê

Vincular a revisão autorizada de uma ocorrência CodeQL ao resultado nativo observado,
sem dispensar a extração saudável, a identidade da ferramenta ou a detecção de
resultados novos. Atende ao mantenedor e ao runner de verificação do Ec.

## Por quê

Uma regra ou linha isolada não distingue ocorrências de contextos diferentes.
A revisão precisa preservar o bruto e perder validade quando seu material muda,
conforme POL-06, mantendo execução, autorização e aceite separados.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Ocorrência observada | mantenedor | SARIF e execução saudáveis, autorização específica | registrar fundamento e vínculo completo | uma ocorrência pode ser revisada sem alterar o bruto |
| Fonte referida alterada | runner | revisão anterior | comparar conteúdo e identidade | ocorrência pendente |
| Ocorrência adicional | runner | revisão de uma ocorrência | avaliar multiplicidade | resultado adicional pendente |
| Índices reordenados | runner | mesmas entidades e referências consistentes | resolver índices locais | identidade semântica preservada |

Cenários rejeitados: configuração inválida ou falha operacional/extrativa mantém erro;
representação desconhecida, referência ambígua ou fonte fora da seleção permanece
pendente. Nenhuma entrada transforma suppressions ou execução parcial em aprovação.

## Requisitos

- REQ-01: Executar a validação SARIF bruta antes da revisão, preservando arquivo nativo, fontes selecionadas, critérios de extração e precedência dos erros.
- REQ-02: Vincular cada revisão ao alvo, regra/descritor, suíte, identidade validada da ferramenta e resultado semântico com todas as localizações e regiões presentes, incluindo relações e fluxos conhecidos.
- REQ-03: Conferir SHA-256 de todas as fontes referidas e pertencimento ao inventário selecionado, sem vincular a revisão a fontes alheias à ocorrência.
- REQ-04: Consumir cada entrada no máximo uma vez e conservar contagens nativa, revisada e pendente; divergência, ocorrência nova ou representação desconhecida não herda aprovação. Revisões sem ocorrência atual permanecem auditáveis, sem criar achados pendentes.

## Critérios de aceitação

- AC-01 → REQ-01: falhas operacionais e de extração permanecem recusadas mesmo com revisão correspondente | método: testes negativos do avaliador/runner | esperado: erro ou bloqueio preservado e bruto intacto.
- AC-02 → REQ-02: revisão aplica-se somente ao resultado e identidade observados | método: mutações de alvo, ferramenta, suíte, descritor, região e fluxo; permutação coerente de índices | esperado: mutações semânticas ficam pendentes e permutação equivalente conserva identidade.
- AC-03 → REQ-03: revisão depende dos bytes de todas as fontes referidas | método: alterar fonte primária, relacionada e fonte sem relação; inserir referência fora da seleção | esperado: alteração referida ou referência externa fica pendente e edição alheia não altera a revisão.
- AC-04 → REQ-04: multiplicidade e contagens mantêm achados adicionais visíveis | método: adicionar ocorrência, duplicar resultado e confrontar recibos nativos | esperado: native_finding_count = reviewed_count + finding_count e nenhuma duplicata extra aprovada.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | APPROVED | [COTA-AUTOMACAO-20261205](../tasks/COTA-AUTOMACAO-20261205.md) | 2026-12-06 |
| AC-02 | APPROVED | [COTA-AUTOMACAO-20261205](../tasks/COTA-AUTOMACAO-20261205.md) | 2026-12-06 |
| AC-03 | APPROVED | [COTA-AUTOMACAO-20261205](../tasks/COTA-AUTOMACAO-20261205.md) | 2026-12-06 |
| AC-04 | APPROVED | [COTA-AUTOMACAO-20261205](../tasks/COTA-AUTOMACAO-20261205.md) | 2026-12-06 |

## Limites e questões abertas

- Autorização para revisar não prova o mérito da classificação; cada ocorrência exige inspeção própria e aceite independente.
- Uma limitação real de evidência histórica deve ser identificada como tal, sem editar a prova nem tratá-la como oráculo atual.
- Identidade de consulta usa os descritores disponíveis e a suíte; ausência de metadado não permite alegar prova de identidade não observada.
