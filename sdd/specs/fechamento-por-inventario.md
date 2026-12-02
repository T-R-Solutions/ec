# Spec — Fechamento por inventário normativo

## O quê

A abertura e o fechamento de tasks observam as superfícies normativas da árvore real e vinculam a decisão a inventários por revisão.

## Por quê

A declaração de arquivos na seção 7 pode omitir uma mudança que exige governança. POL-05 e POL-06 exigem base observada, preservação concorrente e evidência atual.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Abertura | raiz | trabalho autorizado | cria task ou inicia revisão | base capturada antes de editar |
| Omissão | escritor | norma mudou após base | declara fechamento sem caminho | diagnóstico do caminho e recusa |
| Corrida | escritor externo | checks em andamento | muda norma | declaração recusada e bytes preservados |
| Retomada | raiz | task fechada e norma posterior | relê registro | identifica diferença contra snapshot final |

Cenários rejeitados: inventário inválido, base sobrescrita, caminho fora da raiz e revisão sem base.

## Requisitos

- REQ-01: Capturar base antes da primeira edição e recuperá-la sem sobrescrever arquivos existentes.
- REQ-02: Confrontar delta normativo com a seção 7 e exigir os checks de governança.
- REQ-03: Distinguir bytes de entrada e detectar instabilidade posterior durante o fechamento.
- REQ-04: Validar integridade, contenção de caminhos e leitura estável dos inventários.
- REQ-05: Preservar leitura legada e exigir base por nova revisão.
- REQ-06: Vincular declaração a snapshot final preservado e detectar drift posterior.
- REQ-07: Manter a política de exit bruto de todos os checks.
- REQ-08: Documentar o contrato e verificar a integração e a própria adoção.

## Critérios de aceitação

- AC-01 → REQ-01: Abertura captura base normativa antes de editar | método: new e falhas injetadas | esperado: manifesto com tipo, modo e hash; repetição preserva os bytes
- AC-02 → REQ-02: Mudança normativa omitida exige governança e reconciliação | método: adicionar, remover e alterar arquivos em fixtures pela CLI close | esperado: exit não zero aponta omissão; declaração exige --governance
- AC-03 → REQ-03: Alterações preexistentes e concorrentes são preservadas | método: fixture com 141 alterações anteriores e mutação durante checks | esperado: só delta posterior é atribuído ao intervalo; corrida recusa sem sobrescrever terceiro
- AC-04 → REQ-04: Manifestos inválidos e caminhos impróprios são recusados | método: mutar digest, schema, links e simular leitura instável | esperado: diagnóstico e exit não zero sem seguir destino externo
- AC-05 → REQ-05: Registros legados e revisões mantêm validade delimitada | método: reler registros existentes e abrir revisão pela CLI | esperado: legado reconhecido por identidade; revisão nova exige base e preserva histórico
- AC-06 → REQ-06: Snapshot final vincula o fechamento à árvore observada | método: declarar, reler e alterar norma depois de fechar | esperado: releitura aceita snapshot original, pede retomada de caminho desta revisão e informa mudança alheia
- AC-07 → REQ-07: Exit bruto dos checks mantém a decisão D-14 | método: runner falso com outra task em andamento e exit não zero | esperado: declaração recusada e origem identificada
- AC-08 → REQ-08: Integração local preserva os gates e a adoção própria | método: matriz, testes focados, validate.py, check-ox.py e runner de governança | esperado: exits zero no checkout efetivo e base pré-implementação preservada

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-02 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-03 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-04 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-05 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-06 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-07 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |
| AC-08 | APPROVED | [SDD-ESCOPO-20261130](../tasks/SDD-ESCOPO-20261130.md) | 2026-11-30 |

## Limites e questões abertas

- Inventários e recibos locais não autenticam o executor contra alguém que controla o checkout.
- Observações antes/depois detectam divergência entre capturas; não oferecem transação global contra escritores não cooperantes.
- O [workflow](../workflow.md) define os gates; os comandos detalhados estão nos procedimentos de
  [abertura](../procedures/task-lifecycle.md) e [fechamento](../procedures/evidence-and-closure.md).
