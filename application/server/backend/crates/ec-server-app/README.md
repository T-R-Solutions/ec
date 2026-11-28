# ec-server-app — composição

**Estado:** composição executável de validação local, publicação, sessões,
orquestração e resultados. Consulte o [estado do projeto](../../../../../sdd/project.md)
para capacidades e pendências; aceite de governança não é aceite de produto.

Crate técnico do ponto de entrada do monólito, inicialização, construção de adaptadores e conexão das interfaces dos domínios. Sua existência separa composição de regras de negócio; não cria outro serviço.

## Mapa de responsabilidades

[![Como o backend organiza as responsabilidades? O crate de composição pode consumir os oito domínios do backend. O mapa apresenta responsabilidades; a tabela canônica define as demais dependências permitidas. Crates não são serviços ou bancos independentes.](../../../../../docs/assets/diagrams/server-map.svg)](../../../../../docs/assets/diagrams/server-map.svg)

O crate de composição pode consumir os oito domínios do backend. O mapa apresenta responsabilidades; a tabela canônica define as demais dependências permitidas. Crates não são serviços ou bancos independentes.

[Ampliar figura](../../../../../docs/assets/diagrams/server-map.svg) · [Fonte Mermaid](../../../../../docs/assets/diagrams/server-map.mmd)

## Integração planejada

Pode depender dos crates `ec-server-access`, `ec-server-configuration`, `ec-server-projects`, `ec-server-orchestration`, `ec-server-results`, `ec-server-delivery`, `ec-server-extensions`, `ec-server-operations`. Nenhum deles pode depender deste crate. A superfície pública será o ciclo de vida do executável; argumentos, configuração de bootstrap e sinais suportados ainda precisam de especificação. Não concentrar regras de negócio no ponto de entrada.

## Onde implementar e verificar

`src/` mantém composição e testes unitários; `tests/` mantém os testes Cargo de
processo/validação. O harness de senha/HTTP/PostgreSQL está em
`application/server/backend/tests/password_login_http.py` e é acionado pelo
collector de cobertura Server. Jornadas Server/Agent/frontend pertencem a
`application/integration/tests/`.

## Login local com senha

Migration 004 adiciona `password_credentials` e 257 buckets persistidos para
tentativas. Depois de `migrate` e do provisionamento da identidade, o comando
`set-password IDENTIDADE < /caminho/privado/senha` recebe a senha por stdin não
TTY, sem argv/saída de segredo. O arquivo precisa ser protegido pelo operador.
Um terminador final LF/CRLF é removido; espaços continuam significativos.
O comando exige identidade existente, grava hash Argon2id e revoga todas as
sessões da identidade na mesma transação. Não concede papéis.

`POST /api/v1/session` público recebe exatamente `{login,password}` em JSON e
retorna `{token,identity,expires}`. O token aleatório reutiliza as sessões de
8 horas já existentes; `GET` e `DELETE` da mesma rota mantêm Bearer. Respostas
incluem `Cache-Control: no-store`. Login e senha errados/ausentes retornam
`401 credentials` sem indicar existência da identidade.

Antes do KDF, budgets transacionais persistem no PostgreSQL: 30 tentativas por
60 segundos no servidor e 5 por bucket entre 256 buckets derivados do login.
Contas ausentes percorrem o mesmo mecanismo e não criam linhas. Colisões podem
compartilhar espera; o limite global é conservador e pode bloquear logins
legítimos sob abuso. A resposta é `429 login_rate_limit`; após a janela, nova
tentativa é permitida. Não há capacidade enterprise de carga demonstrada.
Os locks dos budgets são liberados antes do KDF. O lock compartilhado da
credencial coordena login com a rotação administrativa e a revogação.

O servidor continua em loopback HTTP. Exposição remota depende de transporte
protegido e implantação apropriada; este incremento não termina TLS, cria
cookies, federação, recuperação ou cadastro. Migrations são aditivas; rollback
de código não remove credenciais e dados persistidos.

## Referências

[Organização da aplicação](../../../../../docs/architecture/application-layout.md) · [Política de testes](../../../../../docs/development/testing.md) · [Autoridades](../../../../../sdd/constitution.md).

[Voltar ao componente](../../README.md). Mantenha este escopo junto de mudanças de responsabilidade, interface, dependências ou verificação; publique comandos somente após executá-los.
