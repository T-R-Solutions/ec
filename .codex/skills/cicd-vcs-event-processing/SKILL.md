---
name: cicd-vcs-event-processing
description: Implement or review CI/CD VCS webhook authentication, event normalization, revision resolution and durable triggers. Skip connector administration and scheduler dispatch.
---

# CI/CD VCS Event Processing

## Scope and inputs

Locate provider/delivery contracts, trust scopes, signature rules, branch/PR policies, immutable
revision APIs and durable intent storage.

Preserve the consumer's stack and policies. Product-specific examples in references do not establish
requirements for this task.

## Procedure

1. Authenticate bounded raw deliveries before trusting normalized fields; distinguish provider
   receipt identity from business trigger identity.
2. Normalize only documented event semantics and apply explicit branch/PR filters without assuming
   forked code has trusted credentials.
3. Resolve immutable source/configuration revisions and provenance; a mutable branch name is not a
   reproducible execution input.
4. Persist deduplication and trigger intent with a defined commit point and recovery path. Replayed
   delivery must not silently create duplicate effects.
5. Test forged/replayed deliveries, conflicting duplicate IDs, missing revisions, provider outage
   and crash windows. Real provider and database guarantees need their own integration evidence.

## Load detail when needed

- [Authentication](references/authentication.md): consult for authentication.
- [Durable ingestion](references/durability-and-idempotency.md): consult for durability and idempotency.
- [Immutable revisions and trust](references/revisions-and-trust.md): consult for revisions and trust.
- [Detailed decisions and failure cases](references/implementation-details.md): consult for a
  complex case, additional constraints or the remaining thematic references; apply only relevant
  steps.

## Completion and limits

Registre contrato afetado, inputs, método, resultado e lacunas; distinga inspeção,
simulação e integração real. Registros importados não são resultados atuais.

Aplique apenas os passos pertinentes, dentro do fluxo e do registro que o projeto exige
para a tarefa; o método opera nesse fluxo sem substituí-lo. Consulte auxiliares disponíveis
somente para questões distintas ainda não resolvidas. O método não amplia a autorização da tarefa.
