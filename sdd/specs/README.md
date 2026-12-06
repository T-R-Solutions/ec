# Specs vivas

Uma spec por capacidade duradoura de produto ou governança, no formato de [../templates/spec.md](../templates/spec.md).
A task que altera uma capacidade atualiza a spec e cita a task na tabela **Estado atual**.
Uma correção de link ou diagnóstico transitório pode ter task sem nova spec, com justificativa;
um novo contrato estável de CLI de governança, por exemplo, exige spec.

| Spec | Capacidade |
|---|---|
| [first-functional-journey](first-functional-journey.md) | YAML, publicação, fila, execução pelo Agent, logs e artefato da primeira jornada |
| [web-access](web-access.md) | Entrada com login e senha e home pós-login |
| [fechamento-por-inventario](fechamento-por-inventario.md) | Base normativa, detecção de omissão e fechamento por revisão |
| [visao-de-retomada](visao-de-retomada.md) | Consulta somente leitura da camada ativa, observações e pendências |
| [validacao-independente-codex](validacao-independente-codex.md) | Aceite independente, cobertura do pedido e retorno à análise |
| [codeql-occurrence-reviews](codeql-occurrence-reviews.md) | Revisão individual vinculada ao resultado nativo, fontes e identidade da consulta |

As specs migradas em 2026-11-26 marcam os ACs como `(herdado)`: o estado vem do modelo anterior
e a evidência bruta não existe mais no checkout (Git, commit `0dd3fc6`). Reavaliar exige reescrever
o AC com método e esperado.
