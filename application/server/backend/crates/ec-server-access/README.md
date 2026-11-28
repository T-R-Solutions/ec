# ec-server-access — Identidade e acesso

**Estado:** autenticação de sessões e consulta de papel por projeto executáveis,
com hashing/verificação de senhas Argon2id. Pessoas, equipes e herança de
permissões continuam fora deste incremento.

## Mapa de responsabilidades

[![Quais imports Ec são permitidos neste módulo? Setas representam dependências permitidas, não uma implementação existente. O texto abaixo mantém responsabilidades, limites, interfaces propostas e cenários que ainda precisam de verificação.](../../../../../docs/assets/diagrams/server-access.svg)](../../../../../docs/assets/diagrams/server-access.svg)

Setas representam dependências permitidas; manifests e código definem as dependências implementadas.

[Ampliar figura](../../../../../docs/assets/diagrams/server-access.svg) · [Fonte Mermaid](../../../../../docs/assets/diagrams/server-access.mmd)

## Escopo

Identidades verificadas, sessões, pessoas/equipes, vínculos, avaliação de autorização e proveniência de permissões.

YAML declara políticas e vínculos; não autentica uma identidade nem armazena senhas ou tokens.

Fontes: [norma de produto](../../../../../docs/EC-REGRAS-DE-DESIGN-E-PRODUTO.md), §§10, 23; [contexto arquitetural](../../../../../docs/architecture/context.md).

## Integração planejada

O crate consome o contrato público `ec-contracts`, PostgreSQL e Argon2 0.5.3.
Não depende do crate de composição. `authenticate` verifica token, expiração e
revogação no banco; `role` consulta concessão explícita por projeto.

`hash_password` usa Argon2id v19, 19 MiB, duas iterações, uma via e salt de
128 bits do SO. `verify_password` faz derivação também para identidade ausente;
o hash em PHC inclui algoritmo, parâmetros e salt. Senhas preservam espaços,
têm mínimo de 15 caracteres e máximo de 1024 bytes e recusam NUL/CR/LF.
Limites pertencem ao descritor público v1. Não há cadastro, recuperação ou IdP.

## Onde implementar e verificar

- `src/`: autenticação, concessões e testes unitários de política/hash/verificação.
- `tests/`: reservado a integração pela interface pública.
- Cenários de integração entre crates do mesmo monólito pertencem ao `tests/` do crate de composição; entre Server e Agent pertencem a `application/integration/tests/`.

O harness `application/server/backend/tests/password_login_http.py` exercita
HTTP/PostgreSQL, negações, rotação, revogação e limites, incluindo concorrência.
Sua execução pelo collector contribui para a cobertura do Server; isso não
aprova critérios sem o gate atual. Herança permanece pendente.

## Referências

[Organização da aplicação](../../../../../docs/architecture/application-layout.md) · [Política de testes](../../../../../docs/development/testing.md) · [Autoridades](../../../../../sdd/constitution.md).

[Voltar ao componente](../../README.md). Mantenha este escopo junto de mudanças de responsabilidade, interface, dependências ou verificação; publique comandos somente após executá-los.
