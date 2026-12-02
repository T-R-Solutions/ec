# Spec — web-access

Spec viva da entrada web do Ec (login e senha) e da home pós-login. Consolidada em 2026-11-26, pela
task [ADOCAO-SDD-20261126](../tasks/ADOCAO-SDD-20261126.md), a partir das tasks do modelo anterior `signin-server`, `login-rebuild`, `login-enterprise`,
`login-console`, `login-focused`, `login-brand-assets`, `login-enterprise-refinement`,
`login-alignment-stability`, `login-button-label`, `login-no-top-border` e `post-login-home`
(texto em `0dd3fc6:sdd/tasks/<nome>/`). Os requisitos resumem o comportamento vigente ao fim
dessa sequência; pedidos posteriores substituíram composições anteriores (TeamCity/token,
console). ACs `(herdado)` mantêm o estado registrado, mas a evidência bruta foi removida e não
sustenta nova aprovação.

## O quê

Página de entrada sem sessão com login e senha autenticados no Server real e, depois do login, a
home CI/CD com navegação global e projetos autorizados agrupados em ativos e inativos.

## Por quê

É a porta de entrada do produto e a primeira superfície do RQ-01; cobre parcialmente REQ-03 e
REQ-06 de [first-functional-journey](first-functional-journey.md), sem aprovar a jornada agregada.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Entrar | usuário provisionado | sem sessão | envia login e senha válidos | sessão emitida e home autenticada |
| Credencial inválida | qualquer pessoa | sem sessão | envia login ou senha errados | rejeição sem enumerar identidade, formulário preservado |
| Consultar projetos | usuário autenticado | grants em projetos | abre a home | só projetos autorizados, ativos antes de inativos |
| Sair ou expirar | usuário autenticado | sessão ativa | sai, ou a API responde 401 | dados da sessão limpos e volta à entrada |

Cenários rejeitados: senha tratada como token e autenticação fictícia. Cadastro, recuperação de
conta e SSO não fazem parte desta capacidade. O incremento operacional além da home está
vinculado à primeira jornada funcional, conforme a extensão abaixo.

## Requisitos

- REQ-01: A entrada sem sessão apresenta somente o formulário de login e senha, centralizado e responsivo, com a marca oficial do Ec distribuída com o aplicativo, cores e famílias do contrato do frontend, sem ações ou dados fictícios.
- REQ-02: Login e senha autenticam no Server real por `POST /api/v1/session`; a sessão emitida funciona com a consulta e a revogação existentes.
- REQ-03: A senha usa KDF mantido com salt e nunca aparece em argv, log, YAML ou armazenamento do navegador; limites de entrada e de tentativas rejeitam abuso sem enumerar identidade.
- REQ-04: Campos rotulados, teclado, foco, mostrar e ocultar senha, pendência, erros e recuperação funcionam em desktop, tablet, celular e reflow, nos temas claro e escuro, sem cortar controles.
- REQ-05: A home autenticada tem navegação global CI/CD à esquerda e barra superior com usuário, saída e configurações; destinos futuros indicam indisponibilidade.
- REQ-06: A home lista só os projetos autorizados, ativos antes de inativos pelo campo `active` persistido, em seções recolhíveis por teclado, com busca e estados vazio, carregamento e erro recuperáveis.
- REQ-07: Expiração da sessão, resposta 401 e saída limpam os dados da sessão no frontend.

## Critérios de aceitação

- AC-01 → REQ-01: Entrada nova preserva tokens e famílias canônicos, formulário lidera a tarefa, marca e ícone oficiais preservam proporções e origem sem depender de `.local/`. (herdado)
- AC-02 → REQ-02: Credencial provisionada autentica via `POST /api/v1/session`; credencial inválida é rejeitada; a sessão emitida funciona com consulta e revogação. (herdado)
- AC-03 → REQ-03: Senha com KDF e salt, ausente de argv, log, YAML e storage do navegador; limites rejeitam abuso sem enumerar identidade. (herdado)
- AC-04 → REQ-04: Teclado, foco, mostrar e ocultar senha, pendência e erros funcionam; desktop, tablet, celular e reflow nos dois temas não cortam controles. (herdado)
- AC-05 → REQ-05: Após o login a home apresenta sidebar CI/CD e topbar com usuário, saída e configurações; destinos futuros indicam indisponibilidade. (herdado)
- AC-06 → REQ-06: A listagem autorizada expõe `active` persistido, com projetos existentes migrados como ativos; seções recolhem e reabrem por teclado; busca e estados vazio, carregamento e erro são honestos e recuperáveis. (herdado)
- AC-07 → REQ-07: Expiração, 401 e saída limpam dados; layout mantém controles em desktop e mobile nos dois temas, com foco identificável. (herdado)

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | APPROVED | login-enterprise, login-focused, login-brand-assets (herdado) | ≤ 2026-11-16 |
| AC-02 | APPROVED | login-enterprise (herdado) | ≤ 2026-11-16 |
| AC-03 | APPROVED | login-enterprise (herdado) | ≤ 2026-11-16 |
| AC-04 | APPROVED | login-enterprise, login-focused, login-alignment-stability (herdado) | ≤ 2026-11-16 |
| AC-05 | APPROVED | post-login-home (herdado) | ≤ 2026-11-16 |
| AC-06 | APPROVED | post-login-home (herdado) | ≤ 2026-11-16 |
| AC-07 | APPROVED | post-login-home (herdado) | ≤ 2026-11-16 |

## Limites e questões abertas

- Sem certificação WCAG 2.2 AA integral, leitor de tela nem zoom nativo de 400 %; reflow em
  320 CSS px foi o observado.
- `active` é classificação administrativa: não pausa scheduler nem revoga acesso; muda só por
  administração local, sem endpoint de mutação.
- A aprovação herdada dependia do runner e do gate anteriores; a próxima task visual reavalia
  os ACs que tocar, com o revisor visual do workflow.

## Extensão da navegação — 2026-12-02

[JORNADA-WEB-20261202](../tasks/JORNADA-WEB-20261202.md) liga os projetos autorizados da
home ao detalhe, configuração YAML e execuções. O shell, busca e classificação ativo/inativo
permanecem; links e histórico carregam o contexto pela API e não concedem acesso. Projeto
sem grant recebe 404 sem reapresentar dados anteriores. Recarga mantém a sessão somente em
memória e exige nova entrada; encerramento limpa rascunhos e pedidos privados.

AC-01 e AC-06 da task reobservam navegação e regressões; seu AC-07 exige revisão visual
qualificada. Os aceites herdados acima não aprovam as novas superfícies nem a jornada agregada.
