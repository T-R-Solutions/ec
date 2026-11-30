# Specs vivas

Uma spec por capacidade duradoura do produto, no formato de [../templates/spec.md](../templates/spec.md).
A task que altera uma capacidade atualiza a spec e cita a task na tabela **Estado atual**.

| Spec | Capacidade |
|---|---|
| [first-functional-journey](first-functional-journey.md) | YAML, publicação, fila, execução pelo Agent, logs e artefato da primeira jornada |
| [web-access](web-access.md) | Entrada com login e senha e home pós-login |
| [fechamento-por-inventario](fechamento-por-inventario.md) | Base normativa, detecção de omissão e fechamento por revisão |

As specs migradas em 2026-11-26 marcam os ACs como `(herdado)`: o estado vem do modelo anterior
e a evidência bruta não existe mais no checkout (Git, commit `0dd3fc6`). Reavaliar exige reescrever
o AC com método e esperado.
