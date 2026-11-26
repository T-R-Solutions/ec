# Tela inicial pós-login

Pedido de 16/11/2026. Criar home CI/CD com navegação esquerda, barra superior de usuário/configurações e projetos ativos antes dos inativos em áreas recolhíveis. Rota completa: extensão aditiva do estado administrativo de projeto.

REQ-01: home autenticada com navegação global, identidade e preferências funcionais.
REQ-02: consultar somente projetos autorizados e agrupar estado persistido explícito.
REQ-03: recolher/reabrir áreas, buscar projetos e recuperar carregamento/erros.
REQ-04: preservar sessão, acessibilidade e reflow nos temas claro/escuro.

- AC-01 → REQ-01: após login a home apresenta sidebar CI/CD e topbar com usuário, saída e configurações; destinos futuros indicam indisponibilidade.
- AC-02 → REQ-02: listagem autorizada expõe active persistido, migrando projetos existentes como ativos; ativos precedem inativos sem inferência por execução/publicação.
- AC-03 → REQ-03: seções independentes recolhem/reabrem via teclado; busca e estados vazio, carregamento e erro são honestos e recuperáveis.
- AC-04 → REQ-04: expiração/401/saída limpam dados; layout mantém controles em desktop/mobile e temas, com foco identificável.

active é classificação administrativa de organização; não pausa scheduler nem revoga acesso. Mudança por administração local, sem novo endpoint de mutação. Não inclui criação de projetos, telas completas de pipelines/execuções ou aceite agregado da jornada.
