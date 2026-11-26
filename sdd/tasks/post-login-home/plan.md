# Plano

D-01: composição Operate com sidebar estável, topbar utilitária, busca e lista central compacta. Tokens/fontes Ec preservados. Acordeões independentes, estados reais e nenhuma métrica inventada.
D-02: campo active boolean NOT NULL DEFAULT true no PostgreSQL, listagem aditiva preservando grants e comando administrativo local. Evita confundir ausência de publicação com inatividade. Sem mudança na elegibilidade de execuções.
R-01: regressão de sessão ou respostas tardias; preservar revalidação/expiry e cercar pedidos pelo ciclo de vida.
R-02: perda de conteúdo/foco em mobile ou seções fechadas; controles nativos e testes de teclado/reflow.

Pesquisa oficial em 16/11/2026: [TeamCity Sakura](https://www.jetbrains.com/help/teamcity/teamcity-sakura-ui.html), incluindo imagem project-builds.png inspecionada, e [GitLab navegação](https://docs.gitlab.com/tutorials/left_sidebar/). TeamCity: navegação persistente e lista de builds/projetos de leitura densa; GitLab: separação entre contexto lateral e ações de perfil no topo. Adaptação Ec: grupos ativos/inativos, busca local e ações reais, sem assets copiados.

Superfícies exigidas: docs para contratos/evidências; frontend para Vue/CSS/tipos e cobertura; server para migração/HTTP/CLI Rust; integration para persistência/autorização; e2e para sessão e interações browser. Agent não alterado; dependências transitivas do runner permanecem.

Skills: design-system primária (composição), vue3-engineering (ciclo Vue), rust/database-engineering (persistência e backend), frontend-testing (interações/evidência). Pontes versão 1; entradas e hashes efetivamente lidos registrados abaixo. Métodos subordinados à política de verificação.

- `.codex/skills/design-system/SKILL.md` SHA-256 `14f51fed78ae19f718e1882e6a884ddd3fa2aa515158ecab7cb407e9885a80b9`.

- `.codex/skills/vue3-engineering/SKILL.md` SHA-256 `4a8a4602db93e0380421e194c865d055795334052c15d7924085edc18c4825f2`.

Pesquisa adicional pela raiz: screenshot oficial do GitHub Actions `superlinter-workflow-sidebar.png`, disponível na documentação https://docs.github.com/en/actions/how-tos/monitor-workflows/view-workflow-run-history?tool=webui, inspecionado em 16/11/2026. Recorte evidencia seleção clara, separadores e ícones discretos; não demonstra tela completa. Inspiração para a hierarquia lateral Ec, sem cópia de assets.

- `.codex/skills/frontend-testing/SKILL.md` SHA-256 `7e6f349dc7e302e020877428e2bccde21db7d1748547156c9bf8ad444ce0c87b`; leitura pelo coordenador para harness real e evidência visual.

D-03: contagem esperada Playwright acompanha quarto teste da home; scripts incluída nas superfícies pela alteração do manifesto. R-03: comparar JSON completo do projeto antigo após extensão aditiva confunde nova coluna com perda; comparar todas colunas legadas e assert active=true independente.
