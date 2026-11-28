# projects — Gestão de projetos

Estado em 16/11/2026: home autenticada com lista autorizada, busca, grupos ativos/inativos recolhíveis e resumo das revisões. Gestão de hierarquia, criação e edição de projetos continuam pendentes.

A entrada pública `src/index.ts` exporta o contrato `Project` e a home. O domínio recebe cliente API/contexto da composição e consome ícones compartilhados; não importa `app/`. Estado local e requisições pertencem ao ciclo de vida da home. O backend confirma autorização e classificação administrativa.

`active` classifica a lista; não deriva de revisão e não pausa execuções. Respostas antigas sem o campo são tratadas como ativas para compatibilidade com o padrão da migração. Contagens e resultados refletem exclusivamente projetos recebidos do Server.

Testes unitários ficam junto ao código; Playwright com API simulada fica em `tests/playwright` do componente. A jornada com Server/PostgreSQL reais fica em `application/integration/tests/e2e/frontend_browser.py`, desde a raiz. Evidências e gate: `sdd/tasks/post-login-home/`.

[Frontend](../../../README.md) · [Organização](../../../../../../docs/architecture/application-layout.md) · [Política de testes](../../../../../../docs/development/testing.md).
