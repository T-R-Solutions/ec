# Multi-layer validation and release gate

> Use the destination's existing requirements and evidence format; named workflow documents are examples, not prerequisites. Optional SDD mapping is configured outside this skill. Ec-specific rules below apply only to an Ec consumer whose current contract establishes them. Commands, fixture paths and historical execution claims from the source package are illustrative or imported evidence unless the corresponding files are present and independently checked; they are not current test results or bundled executable tools.

## Layer 1 — modelo sintético descrito na origem

O pacote de origem descreve um modelo sintético `democtl` com SQLite, ausente
nesta instalação. Ele ilustra gramática, status/exit, dry-run, confirmação,
redação de dados sensíveis, flags TTY, revisão e idempotência concorrente.
Os nomes de helpers e outputs descritos ali não são contratos do Ec.

Para uma avaliação autorizada, descubra os testes reais do consumidor e confirme
que defeitos deliberados falham em oráculos específicos. Isso não constitui
uma auditoria de segurança e cobre somente os casos observados.


## Layer 2 — package/project workflow integrity

Validação estrutural, controles negativos e conferência de empacotamento/ponte
são camadas distintas. Os nomes de scripts da origem não são ferramentas deste
pacote; use os comandos existentes do consumidor e registre o que foi executado. SHA-256 detects unmodified package inconsistencies; it cannot authenticate a publisher without a signed trust root.

## Layer 3 — real product integration (NOT EXECUTED)

Obtain approved CLI command specifications, compiled Rust binary, actual server API, provider credentials in a secure test environment and sandbox test identities. Verify cross-platform terminal tests, real authentication/denial, protected resources, concurrent submissions, backend atomicity, post-restart recovery, network-failure ambiguity, audit correlations and rollback behavior (only if supported). Record version, revision, environment, principal, command and redacted stdout/stderr/exit, server operation ID and AC evidence.

## Exit gate

No product command is complete until its actual REQ/AC map is proven; a CLI that only works against SQLite test data cannot be labeled a working Ec CLI. Missing binaries, policy, real providers, user testing or production-like environment mean `NOT EXECUTED`/`NÃO VERIFICADO`.
