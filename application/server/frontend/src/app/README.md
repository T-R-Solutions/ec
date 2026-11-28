# Composição da interface

**Estado em 16/11/2026:** bootstrap Vue/Pinia, login e composição da home de projetos. Revalidação, expiração e saída pertencem à composição; a home recebe contexto de sessão pela interface pública do domínio.

## Mapa de responsabilidades

[![Como evitar acoplamento entre domínios? app compõe contribuições públicas; domínios consomem shared e, quando configuráveis, a interface de configuration. Stores e implementações privadas não são interfaces de integração.](../../../../../docs/assets/diagrams/frontend-map.svg)](../../../../../docs/assets/diagrams/frontend-map.svg)

app compõe contribuições públicas; domínios consomem shared e, quando configuráveis, a interface de configuration. Stores e implementações privadas não são interfaces de integração.

[Ampliar figura](../../../../../docs/assets/diagrams/frontend-map.svg) · [Fonte Mermaid](../../../../../docs/assets/diagrams/frontend-map.mmd)

`app/` contém bootstrap Vue, registro de Pinia e integração das interfaces públicas de acesso e projetos. Pode depender de `shared/` e de entradas públicas dos domínios; nenhum domínio ou elemento compartilhado pode importar `app/`.

Não concentrar regras de projeto, autorização, publicação ou execução aqui. A integração injeta o contexto de sessão e conecta fluxos entre domínios sem acessar stores privados.

Como este diretório já está em `application/server/frontend/src/`, testes unitários ficam próximos ao código. Integração da composição pertence a `application/server/frontend/tests/integration/`; jornadas de interface, a `application/server/frontend/tests/e2e/`.

[Frontend](../../README.md) · [Organização](../../../../../docs/architecture/application-layout.md) · [Testes](../../../../../docs/development/testing.md).
