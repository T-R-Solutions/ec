# SDD-ESTADO-20261130 — Referências do estado do programa SDD

- Data de abertura: 2026-11-30
- Rota: Local — edição reversível com contrato preservado
- Revisão atual: r1
- Impacto de layout: não — alteração documental de governança
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — apresentação e referências com o contrato preservado
- Estado: concluída
- Base de governança: `sdd/tasks/SDD-ESTADO-20261130/base-r1.json` | SHA-256: `eeee8490e34ca8e82ab4c09f49fcb0f8852b5da403e58b50cfc22117bf68f817`

## 1. Prompt

Pedido original (literal): "efetue o planejamento e execução dos 5 itens".
Continuação autorizada: "continue mesmo sem o parecer do f2".

### 1 - Objetivos

Apontar o estado vigente do piloto, da auditoria e da trilha visual.

### 2 - Requisitos

- Vincular o piloto e sua decisão, F2 e auditoria geral, a task visual e o plano original.

### 3 - Restrições

- Preservar os estados, permissões, política de auditoria e contrato de seleção.
- Permissões: edição e verificações locais. Auditoria externa, downloads, commit e suíte de produto não incluídos.

### 4 - Critérios de Aceitação

- AC-01: links e estados do programa constam no ponto de entrada | método: inspeção das referências do projeto e comparação com o piloto, a auditoria e o preflight | esperado: adoção sem layout, F2 pendente e aceite visual UNVERIFIED apontam aos registros e o plano mantém a linha de base.

### 5 - Entrega

- Arquivos/saídas: `sdd/project.md` e evidências da task.
- Regra de conclusão: os ACs obrigatórios ficam APPROVED, hashes atuais e releitura do fechamento exit 0.

## 2. Esclarecimentos

A execução segue mesmo com o parecer F2 pendente. AC-06 visual continua separado da edição.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | tornar os critérios observáveis | condição de entrega |
| `.codex/skills/technical-documentation/SKILL.md` | estado operacional | fonte vigente e links navegáveis |

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/project.md` | inspeção dos destinos e git diff --check | 0 | resultado observado nos artefatos da etapa 8 |

## 8. Validação

Conferência de impacto de layout: não. A edição altera referência e apresentação de documentação de governança. Aplicação e composições renderizadas permanecem fora do escopo.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/project.md` | material | `76a31e8f28ea948c827e249fd73aec8921c159f72d5ae5efc1bdf675fa9bdfaa` |
| I-02 | `sdd/tasks/SDD-ESTADO-20261130/referencias.log` | oráculo | `f906067200262d0c947e894658a4b97e2d74c011ceb544ba772ec9989876efa5` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `5453e579c6ac105f7529d4ee0ab80d36691d8565381ddd8796d964e0ca616571` | inspeção dos destinos e cruzamento com piloto, auditoria e preflight | I-01, I-02 | cinco referências locais presentes, decisão de adoção e bloqueios confirmados; plano original preservado | APPROVED |

## 9. Fechamento

- Documentação: `sdd/project.md`.
- `sdd/project.md`: atualizado com links e estado observado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: usar a declaração canônica.
- Pendências: auditoria independente posterior conforme workflow.
- Final de governança: `sdd/tasks/SDD-ESTADO-20261130/final-r1-c911777afa4c4cd08059c5c66a535c81.json` | SHA-256: `146ace4e038f97ce71b2ddb6de7fe04df694abfce870dad2506a2cd62880175a`
- Declaração: close --declare --governance em 2026-11-30; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
