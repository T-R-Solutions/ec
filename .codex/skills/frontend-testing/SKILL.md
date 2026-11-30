---
name: frontend-testing
description: Implement or diagnose frontend unit, component, browser and end-to-end tests. Use for interaction or harness evidence; skip generic test strategy and backend-only contracts.
---

# Frontend Testing — Observable Contracts, Deterministic Tests and Trustworthy Evidence

## Scope and inputs

Locate the actual frontend, dependencies, supported browsers, backend boundary, test commands and
expected user outcome. A synthetic target is a different test subject.

Preserve the consumer's stack and policies. Product-specific examples in references do not establish
requirements for this task.

## Procedure

1. Map each risk to the smallest test boundary that can observe it; distinguish pure logic,
   component rendering, browser behavior and backend integration.
2. Derive assertions from visible outcomes and an independent contract. Prefer semantic queries; a
   click or successful request alone does not establish completion.
3. Control fixtures, time, network and asynchronous conditions. Use bounded observation instead of
   sleeps and preserve failures rather than retrying them into a pass.
4. Exercise affected error, denied, empty, loading, cancellation and recovery states. Keep
   mocked-provider checks distinct from real integrations.
5. Inspect discovery, failures, skips and cleanup; retain reproductions and versions. Browser
   automation alone does not prove assistive-technology support or usability.

## Load detail when needed

- Ao derivar cenários de composição visual, consulte o
  núcleo de layout em `.codex/skills/design-system/references/layout-core.md`
  (caminho desde a raiz Ec; em outro consumidor, localize a skill design-system). Traduza
  requisitos em oráculos observáveis, separando inspeção visual, interação e
  integração. Testes sem decisão visual usam apenas as referências pertinentes.
- Para capturas e regressão visual, consulte [evidência de captura](references/visual-capture-evidence.md):
  condições comparáveis, prontidão, matriz proporcional e limites dos screenshots.

- [Test layers, scope, and ownership](references/test-layers-and-scope.md): consult for test layers and scope.
- [Vue component testing with Vue Test Utils v2](references/vue-component-testing.md): consult for
  vue component testing.
- [Async causality and deterministic clocks](references/asynchronous-behavior-and-timers.md):
  consult for asynchronous behavior and timers.
- [Detailed decisions and failure cases](references/implementation-details.md): consult for a
  complex case, additional constraints or the remaining thematic references; apply only relevant
  steps.

## Completion and limits

Registre contrato afetado, inputs, método, resultado e lacunas; distinga inspeção,
simulação e integração real. Registros importados não são resultados atuais.

Aplique apenas os passos pertinentes, dentro do fluxo e do registro que o projeto exige
para a tarefa; o método opera nesse fluxo sem substituí-lo. Consulte auxiliares disponíveis
somente para questões distintas ainda não resolvidas. O método não amplia a autorização da tarefa.
