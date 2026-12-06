# Spec — Validação independente do Codex

## O quê

Aceite das entregas por verificador Codex em outra sessão a cada rodada, com cobertura do
pedido e retorno à análise quando faltar condição corrigível para aceitar.

## Por quê

POL-06 e GOV-05 separam execução e aceitação. O pedido pode conter requisito ausente dos ACs e
um relato de testes ou a conclusão do executor não o cobre. A mudança operacional é
registrada no [ADR-008](../../docs/decisions/ADR-008-validacao-independente-codex.md).

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Aceite Local ou Completa | coordenação | entrega verificável | delegar sessão nova | pacote neutro e retorno exclusivo ao chamador |
| Omissão do pedido | verificador | ACs existentes satisfeitos | confrontar pedido inteiro | omissão impede aceite e retorna à análise |
| Correção | coordenação | lacuna corrigível | cumprir ciclo de retomada | nova validação com materiais atuais |
| Evidência inválida | coordenação | input mudou | analisar dependências | observações válidas preservadas e dependentes reobservados |
| Retomada de terminal | escritor do registro | input direto de observação aceita ou impedimento declarado divergiu | abrir revisão com a finalidade de retomada | corpo/hash anteriores preservados, dependentes continuam exigindo reobservação |
| Bloqueio externo | coordenação | pré-requisito ausente | registrar condição | aceite dependente bloqueado com retomada |
| Elevação | escritor do registro | Local aberta | elevar rota | contexto e evidências conservados e legado sem campo recebe o template |

Cenários rejeitados: pacote com relatos, identidades ou histórico de agentes e sessão reutilizada e
aceite só pelo relato do executor e pedido omitido compensado por ACs aprovados e atualização de
hash como substituto de observação, reprovação corrigível usada como terminal e impedimento
de um AC encobrindo outro corrigível. O comportamento normativo está no
[workflow](../workflow.md#papel-verificador) e a operação está nos procedimentos vinculados.

## Requisitos

- REQ-01: Cada rodada das rotas com entrega observa o contrato de independência do workflow.
- REQ-02: A revisão confronta todo o pedido e usa inspeção/testes e oráculos independentes.
- REQ-03: Lacuna corrigível ou evidência inválida retoma a análise antes do restante do ciclo,
  preservando escopo, aceite e observações válidas e impedimento externo registra retomada.
- REQ-04: Novos registros das duas rotas incluem contexto, sem invalidar registros legados e
  elevação mantém o contexto presente e acrescenta somente o ausente.

- REQ-05: Terminais não concluídos exigem impedimento por pendência obrigatória, condição,
  input atual e retomada; validate, close e begin-revision compartilham o gate sobre o texto
  original, com legado por identidade e digest congelados. Na finalidade de abertura, drift
  direto qualificado permite retomar sem conceder aceite; estrutura inválida continua recusada
  e validate/close mantêm a conferência estrita.

## Critérios de aceitação

- AC-01 → REQ-01: Rodada independente nas duas rotas | método: inspecionar contrato, perfil e sessão Codex nova | esperado: pacote explícito neutro e comunicação exclusiva com o chamador
- AC-02 → REQ-02: Cobertura do pedido e evidência própria | método: sessão Codex com omissão e depois correção | esperado: omissão detectada apesar de ACs satisfeitos, seguida de confirmação independente
- AC-03 → REQ-03: Retomada cobre análise e ciclo seguinte | método: percorrer omissão, evidência desatualizada e bloqueio externo, com teste da orientação CLI | esperado: ciclo novo nos casos corrigíveis e condição de retomada no bloqueio
- AC-04 → REQ-04: Abertura e elevação mantêm o contexto | método: testes de new/elevate com Local nova e legada | esperado: campo nas duas rotas e preservação seletiva de contexto, IDs, hashes e observações

- AC-05 → REQ-05: Reprovação corrigível nunca justifica terminal nos comandos governados | método: testes negativos de validate/close/begin-revision e positivos de impedimento/legado congelado | esperado: nenhuma escrita em recusa, cobertura por pendência e exit 0 de close só para conclusão aceita

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | APPROVED | [VERIFICACAO-INDEPENDENTE-20261204](../tasks/VERIFICACAO-INDEPENDENTE-20261204.md) | 2026-12-04 |
| AC-02 | APPROVED | [VERIFICACAO-INDEPENDENTE-20261204](../tasks/VERIFICACAO-INDEPENDENTE-20261204.md) | 2026-12-04 |
| AC-03 | APPROVED | [VERIFICACAO-INDEPENDENTE-20261204](../tasks/VERIFICACAO-INDEPENDENTE-20261204.md) | 2026-12-04 |
| AC-04 | APPROVED | [VERIFICACAO-INDEPENDENTE-20261204](../tasks/VERIFICACAO-INDEPENDENTE-20261204.md) | 2026-12-04 |
| AC-05 | APPROVED | [COTA-AUTOMACAO-20261205](../tasks/COTA-AUTOMACAO-20261205.md) | 2026-12-06 |

## Limites e questões abertas

A separação de contexto é operacional e checkout e ferramentas compartilhados não são sandbox.
O verificador pode conhecer o contrato genérico dos papéis sem receber identidades, interações
ou relatos dos participantes. Contexto inadequado requer outra sessão adequada. O mecanismo
visual continua sujeito à qualificação própria, sem dispensa por esta capacidade. O aceite
permanece dependente das observações da task e dos gates vigentes, além da auditoria externa.

O [ADR-009](../../docs/decisions/ADR-009-retomada-de-reprovacao.md) e o
[contrato terminal](../procedures/evidence-and-closure.md#interrupção-terminal) delimitam o gate.
Referências atuais não autenticam condição externa nem autorização. O mecanismo não impede o
término do modelo fora dos comandos SDD.
