# Spec — Visão de retomada da task

## O quê

Consulta somente leitura de uma task SDD, para mantenedor e agentes retomarem o trabalho
com revisão, origem das observações, frescor e pendências visíveis num comando.

## Por quê

A última revisão pode herdar observações anteriores e substituir só alguns critérios.
Ler apenas o cabeçalho ou a última tabela esconde esse vínculo. GOV-05 exige distinguir
estado observado de evidência atual; GOV-10 mantém o registro único como fonte.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Camada inicial | mantenedor | task legível | consultar view | revisão, critérios e origem inicial |
| Revisão parcial | agente | r2 substitui um AC | consultar view | observações efetivas, com herança identificada |
| Input alterado | agente | digest antigo registrado | consultar view | estado registrado preservado e dependentes indicados |
| Pendência | mantenedor | AC sem observação ou pergunta aberta | consultar view | pendência explícita e exit 0 |
| Automação de leitura | consumidor CLI | task disponível | consultar JSON | schema versionado e UTF-8 |

Cenários rejeitados: argumento inválido, task inexistente e falha de leitura/parser →
diagnóstico em stderr e exit 2. Nunca executar comando recuperado, escrever registro ou
conceder aprovação por uma leitura bem-sucedida.

## Requisitos

- REQ-01: `python3 sdd/tools/sddtask.py view --task <ID> [--root <raiz>] [--json]` reutiliza
  o parser e a seleção vigentes; não implementa segunda gramática de registro.
- REQ-02: Mostrar revisão declarada e camada estrutural observada, identidade, rota e estado
  registrado, distinguindo divergência e origem inicial/revisada/herdada de cada observação.
- REQ-03: Informar critério, método, esperado, observação efetiva e frescor dos inputs,
  incluindo alterado/ausente/derivado. Ausência de observação aparece como UNVERIFIED.
- REQ-04: Mostrar perguntas pendentes, ACs não observados ou sem estado aceito, dependentes
  dos inputs e problemas de evidência; manter estado registrado separado da reobservação.
- REQ-05: JSON tem `schema_version: 1`, objeto `task`, listas `layers` e `criteria`, objetos
  `pending` e `closure`; origem identifica camada, revisão, linha e herança. A revisão inicial
  é apresentada como r1. O texto padrão é compacto; o JSON conserva detalhes estruturados.
- REQ-06: Concluir leitura com exit 0 mesmo com pendências; usar exit 2 para erros. Não gravar
  arquivo, executar checks, acessar rede ou aceitar/rejeitar critérios como efeito da consulta.

## Critérios de aceitação

- AC-01 → REQ-01: Semântica acompanha o parser real | método: fixtures com revisões, cercas e obsoletas | esperado: somente critérios e observações efetivos
- AC-02 → REQ-02: Origem e revisão são explícitas | método: r1/r2 com herança e substituição | esperado: origem herdada não é perdida e divergência é visível
- AC-03 → REQ-03: Estado e frescor são independentes | método: inputs atuais, alterados, ausentes e derivados | esperado: divergência não reescreve estado registrado
- AC-04 → REQ-04: Pendências são apresentadas | método: AC sem observação, pergunta e input divergente | esperado: listas delimitadas e exit 0
- AC-05 → REQ-05: Saída humana e JSON apresentam a consulta | método: CLI real, leitura de stdout/JSON | esperado: campos documentados e schema_version 1
- AC-06 → REQ-06: Consulta preserva bytes e não executa ações | método: comparar árvore antes/depois e casos de erro | esperado: nenhuma escrita/check/rede; sucesso 0, erro 2 em stderr

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-02 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-03 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-04 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-05 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-06 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |

## Limites e questões abertas

A visão relata o registro e os diagnósticos canônicos; não é novo veredito nem recibo de
fechamento. A operação detalhada está no [ciclo da task](../procedures/task-lifecycle.md#consulta-da-camada-ativa).
Não há interface gráfica, banco de dados ou execução de comandos recuperados.
