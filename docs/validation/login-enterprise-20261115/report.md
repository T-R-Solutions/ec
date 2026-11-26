# Entrada enterprise — pesquisa e execução

## Pesquisa em 15/11/2026

- [Metronic no ThemeForest](https://themeforest.net/item/metronic-responsive-admin-dashboard-template/4021469): catálogo oficial e link de preview consultados. A listagem demonstra a origem da referência; não comprova qualidade/segurança do template.
- [Metronic branded sign-in](https://keenthemes.com/metronic/tailwind/demo9/authentication/branded/sign-in): conteúdo oficial apresenta campos, ação principal e região de identidade. Adotamos a separação entre identidade e formulário como decisão própria, preservando cores Ec. Cadastro/social/remember me não serão copiados sem suporte real.
- [GitLab sign-in](https://gitlab.com/users/sign_in): entrada dedicada separa autenticação e ações auxiliares. O Ec mantém apenas ações implementadas, sem lista de provedores fictícios.
- [Atlassian login](https://support.atlassian.com/atlassian-account/docs/log-in-to-your-atlassian-account/): métodos dependem da política administrativa. Isso reforça identificação clara da conta e orientação de acesso por administrador; não implica implementação de SSO no Ec.

Pesquisa textual via web complementada por captura real da referência Metronic no Chromium, inspecionada pelo implementador e coordenador. Observou-se formulário à esquerda, painel de identidade à direita e ações sociais; o Ec adota hierarquia própria com identidade navy à esquerda, formulário claro à direita e somente acesso local disponível. Nenhum template, imagem comercial ou código externo foi incorporado ao produto.

## Fontes da autenticação

[Argon2 0.5.3 / RustCrypto](https://docs.rs/argon2/0.5.3/argon2/) fornece KDF/PHC mantidos; [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) orienta seleção de Argon2id e salt. Consulta técnica em 15/11/2026. A implementação e testes devem comprovar parâmetros e rejeições; estas referências não certificam o Ec. Download específico da dependência foi aprovado pela ferramenta e `cargo fetch` encerrou com exit 0.

## Execução

Frontend: 30 testes Vitest passaram, typecheck passou, cobertura focada 136/137 linhas (99,27%). Playwright com API simulada: 3/3 cenários passaram, incluindo teclado, rejeição, identidade como texto, reflow e bloqueio de envio duplicado. Isso não substitui o percurso com Server real.

Backend: 8 testes focados e Clippy com warnings negados passaram. Harness HTTP/PostgreSQL real passou sete grupos: migration idempotente; provisionamento sem exposição; login/negações/logout; envelope/tipo/limite de corpo; troca de senha; limites persistidos/restart/janela/global/crescimento limitado; concorrência e troca sem deadlock. Banco UUID isolado e processo Server limpos. Runner final repetirá estes cenários com binário instrumentado e logs canônicos.

Capturas observadas no Chromium 158.0.8127.18, DPR1, entrada vazia com foco em Usuário: desktop1440×1000, tablet768×1024, mobile390×844 e reflow320×900. scrollWidth igual viewport em todos. Variante escura inspecionada em1440×1000 após aplicar data-theme no ensaio; não há controle de tema novo na UI. Imagens inspecionadas pelo implementador/coordenador; raiz inspecionou desktop/mobile. Tipografia de título observada via CDP: WenQuanYi Zen Hei (fallback); IBM Plex Sans/Mono permanecem declaradas, sem download. Não alegamos IBM Plex instalada nem certificação WCAG/leitor de tela. Reflow de320px não é ensaio de zoom nativo.

Capturas, condições e hashes de inputs preservados em `.local/logs/2026-11-15/run-cf1b576e5126-login-visual.log` (JSON/base64), sujeitos à retenção canônica. PNGs de inspeção em `/tmp/ec-enterprise-visual/` são temporários. Paleta canônica conservada; hierarquia e posição mudaram integralmente.

Revisão independente `/root/login_redesign/review_login`: sem achados materiais,
escopo e superfícies coerentes. Os65 hashes da evidência visual coincidem com a
árvore; validador independente repetiu a comparação e inspecionou desktop/reflow.

Runner diagnóstico `run-Vz0AfplI`: exit2, finalização/limpeza PASS. Frontend
(typecheck/test/build/coverage), Playwright simulado e jornadas reais Chromium e
Firefox passaram. Governança e scripts também passaram. Rust Server rejeitou
rand_core duplicado, licença de subtle não cadastrada e associação Geiger de
features do workspace; cobertura Server/Agent rejeitou expectativas antigas de
migrations1,2,3. Correções específicas em andamento; resultados não foram
convertidos em aprovação. Recibo em
`.local/logs/2026-11-15/run-Vz0AfplI-automate.results.log`.

Rechecagem focal `run-jFElL872`: exit0, finalização/limpeza PASS. Clippy e Deny
Server/Agent passaram; cobertura Server1833/1939 linhas e Agent754/829 superou
limiar80%. O harness novo de senha foi executado no binário instrumentado. Recibo:
`.local/logs/2026-11-15/run-jFElL872-automate.results.log`. A seleção por checks é
diagnóstica e não substitui as superfícies completas no aceite final.

Revisão afetada independente: sem achados materiais nas exceções precisas, nos
oráculos de migration e no patch Geiger. As políticas de advisory/origem e o erro
por dependência ativa ausente foram preservados. Associação de workspace é
conservadora; a travessia continua enraizada no membro selecionado.

Aceite final permanece condicionado ao recibo final de superfícies completas e
ao gate independente; os registros acima não aprovam outra feature.

## Scanner corrigido e estabilização

Geiger0.14.0+ec.3 passou fixture real de features entre membros e11 regressões de
grafo; smoke contracts terminou exit0 com subtle2.6.1 associado. Evidência em
`.local/logs/2026-11-15/prepare-geiger-ec3-observation.log` e saídas brutas
`prepare-geiger-ec3-contracts.stdout.log`/`.stderr.log`. A primeira espera de
aprovação foi interrompida antes de executar; a solicitação específica seguinte
foi aprovada e `cargo install --offline --locked --debug --force` substituiu ec.2
por ec.3, exit0, em16/11/2026. Binário instalado identificado por hash/versão em
`.local/logs/2026-11-15/prepare-geiger-ec3-install.log` (continuação da preparação
iniciada em15/11). Nenhum download adicional. O runner final deverá comprovar a
execução desse scanner em todos os membros, sem inferir aprovação pelo build.

Documentos e evidências estabilizados para execução final em16/11. Recibo e gate
posteriores permanecem externos para evitar ciclo de hashes; só seu resultado
atual autoriza conclusão.
