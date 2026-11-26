# Observações — home pós-login

16/11/2026. Implementação por backend_active/frontend_home; integração, documentação e harness real pelo coordenador. Revisão independente /root/home_pos_login/review_home examinou contratos, escopo, migração, CLI, grants, sessão, requisições tardias, agrupamento, teclado e docs. Achados iniciais corrigidos: import público da home, ícone compartilhado, rótulos acessíveis das revisões e docs antigas. Parecer final sem achados materiais.

Backend: build offline e fmt passaram; harness real PostgreSQL passou migração1–4→5 com dados, backfill true, persistência false, reativação, filtragem grants e rejeições CLI/HTTP. Banco UUID e processo removidos; container restaurado parado.
Frontend: typecheck/build passaram pelo implementador; 37 unitários em8 arquivos passaram na reexecução atual do coordenador. Coverage focada anterior ao último teste:202/203 linhas; cobertura oficial depende runner.

Jornada Chromium158 real com Server/PostgreSQL: login, recusa genérica, dados autorizados, ativo ec/inativo archived, accordion Enter, temas, reflow, reload, revogação, troca usuário e expiração passaram. Exit0/cleanup0. Tentativas iniciais falharam antes de renderizar por TOOLBOX_BIN ausente e filesystem read-only externo; hipótese confirmada nos streams, execução autorizada fora sandbox resolveu. Nenhuma falha UI inferida desses bloqueios.

Capturas temporárias home-desktop/home-dark1440×1000, mobile390×844 e reflow320×640 DPR1 inspecionadas pelo coordenador e revisor independente; desktop/mobile também pela raiz. Sem achados de clipping horizontal, hierarquia ou perda de controles. Capturas originais ficam temporárias até limpeza; metadata e hashes no log visual preservam observação, sem garantir disponibilidade futura das imagens. Fontes declaradas IBM Plex; fonte instalada efetiva não medida.

Limitações: sem leitor de tela, zoom nativo400% ou certificação WCAG integral. Active organiza a lista; não pausa jobs. Demais destinos CI/CD indisponíveis explicitamente. Aceite agregado da primeira jornada permanece pendente. Runner e gate atuais são necessários para conclusão e ficam registrados por recibo externo aos inputs.

Primeiro runner run-9Ov5FgoG: Chromium/Firefox, frontend e Agent passaram; Server coverage/integration falharam porque snapshot JSON legado passou a incluir active; Playwright4 testes passaram, mas catálogo esperava3. Correções revisadas independentemente: preservar name/published/effective na comparação e afirmar active=true separado; expected_tests=4. Superfície scripts adicionada. Evidências reobservadas sobre estes contratos; novo runner confirma aceite.
