# Backend do Ec Server

Implementação e pendências são mantidas no [estado do projeto](../../../sdd/project.md).
Os guias de [publicação](../../../docs/development/publication.md),
[orquestração](../../../docs/development/orchestration.md) e
[Agent/saída](../../../docs/development/agent.md) delimitam os incrementos.

**Local:** `application/server/backend/`, relativo à raiz. Caminhos abreviados neste documento são locais ao componente ou módulo citado.

Monólito modular Rust com workspace, manifests/lock e testes de produto.
A divisão abaixo organiza responsabilidades; os guias delimitam o que está
implementado em cada incremento. Verificações seguem a
[política comum](../../../sdd/workflow.md) e o
[contrato Toolbox/Ec](../../../scripts/README.md).

## Mapa de responsabilidades

[![Como o backend organiza as responsabilidades? O crate de composição pode consumir os oito domínios do backend. O mapa apresenta responsabilidades; a tabela canônica define as demais dependências permitidas. Crates não são serviços ou bancos independentes.](../../../docs/assets/diagrams/server-map.svg)](../../../docs/assets/diagrams/server-map.svg)

O crate de composição pode consumir os oito domínios do backend. O mapa apresenta responsabilidades; a tabela canônica define as demais dependências permitidas. Crates não são serviços ou bancos independentes.

[Ampliar figura](../../../docs/assets/diagrams/server-map.svg) · [Fonte Mermaid](../../../docs/assets/diagrams/server-map.mmd)

## Módulos

- [ec-server-access](crates/ec-server-access/README.md): identidade e acesso.
- [ec-server-configuration](crates/ec-server-configuration/README.md): configuração e publicação.
- [ec-server-projects](crates/ec-server-projects/README.md): projetos e definições de pipelines.
- [ec-server-orchestration](crates/ec-server-orchestration/README.md): execuções e infraestrutura.
- [ec-server-results](crates/ec-server-results/README.md): resultados e retenção.
- [ec-server-delivery](crates/ec-server-delivery/README.md): ambientes e entregas.
- [ec-server-extensions](crates/ec-server-extensions/README.md): integrações e extensões.
- [ec-server-operations](crates/ec-server-operations/README.md): operação e auditoria.
- [ec-server-app](crates/ec-server-app/README.md): ponto de entrada e composição.

Projetos e definições de pipelines permanecem juntos por compartilharem escopo, parâmetros e templates. Execuções, fila e estado de agentes ficam em orchestration para não fragmentar prematuramente invariantes de alocação e tentativa. Extensions separa integrações e plugins em módulos internos, sem assumir que compartilham políticas de confiança.

## Workspace, adaptadores e testes

O workspace Cargo está em `application/server/backend/Cargo.toml`, com membros explícitos e versões em workspace.dependencies. O contrato público em application/contracts também é membro; não há dependência de implementação privada do Agent.

Adaptadores HTTP, PostgreSQL e armazenamento pertencem aos domínios responsáveis por seus contratos, conectados por `ec-server-app`. O contrato público v1 compartilha vocabulário e limites, sem criar autoridade paralela de configuração. As transações que cruzarem domínios precisam ser especificadas antes do código; esta estrutura não estabelece uma transação por crate.

Unitários ficam em `src/`; integração de cada crate em seu `tests/`. Integração entre crates/adaptadores e testes de processo do Server ficam em `crates/ec-server-app/tests/`. Cenários entre componentes ficam em `application/integration/tests/`.

## Entrada com login e senha

O incremento de senha mantém os tokens de sessão e adiciona o endpoint público
de login e o comando administrativo `set-password`. Consulte o
[contrato da composição](crates/ec-server-app/README.md#login-local-com-senha)
para provisionamento, política, limites e compromissos operacionais.

O harness `tests/password_login_http.py` usa o container PostgreSQL dedicado
definido em `scripts/config/automation.json`, cria/remove banco UUID e encerra
os próprios processos. O collector de cobertura Server o executa com o
binário instrumentado. Em execução focada, é preciso compilar com
`test-failpoints` e informar `EC_COVERAGE_SERVER_BIN`; a feature permite a
saída limpa por EOF para persistir perfis LLVM. A execução e o aceite seguem
a política comum, incluindo disponibilidade e preparo dos serviços.

[Organização e dependências](../../../docs/architecture/application-layout.md) · [Política de testes](../../../docs/development/testing.md) · [Autoridades](../../../sdd/constitution.md) · [Server](../README.md).

[Mapa da aplicação](../../README.md) · [Contribuir e verificar o checkout](../../../docs/development/contributing.md)
