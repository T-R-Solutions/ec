# Plano

Rota completa; perfil alto por mudança de autenticação. Autoridades: AGENTS, constitution, ADR-003, normas de produto, DESIGN e políticas canônicas de verificação/estado local. Mudanças existentes de skills/governança são preservadas.

D-01 / R-01: substituir card central por composição assimétrica com identidade navy e formulário claro. Preservar tokens/famílias; usar sans para leitura e mono para metadados. Alternativa card central rejeitada por não atender refatoração completa. Risco: excesso decorativo e perda de legibilidade; manter modo Operate e conteúdo breve.
D-02 / R-02: adicionar POST /api/v1/session com login/password e emitir sessão bearer existente; preservar GET/DELETE e consumidores token. Credenciais provisionadas via CLI stdin para identidade existente, hash Argon2id com salt e resposta não enumerante. Senha não é token e não persiste no navegador. Limites operacionais persistidos: 30 tentativas/minuto global e 5/minuto por um dos 256 buckets do login; colisões compartilham espera. A política evita armazenamento crescente para nomes inexistentes, com custo de interferência entre identidades explicitado. Senhas novas têm 15 caracteres mínimos e 1024 bytes máximos. Troca revoga sessões atomicamente. Riscos: brute force, custo KDF, enumeração, vazamento e migração; limitar entrada/tentativas, não registrar corpo, cache no-store, migration aditiva e testes de rejeição. Dependência Argon2 exige aprovação específica pois não estava no cache.
D-03 / R-03: formulário nativo com autocomplete adequado, mostrar/ocultar senha, foco após falha, bloqueio de envio concorrente e limpeza da senha. Sessão conserva geração, expiração, refresh e revogação. Risco: falsos estados e perda de foco; testes unitários e browser real.
D-04 / R-04: referências Metronic/ThemeForest, GitLab e Atlassian informam hierarquia e recuperação; nenhum asset/código de template é copiado. Pesquisa textual não é inspeção visual. Evidência browser identifica viewport/renderer e limites.

## Responsabilidades

Orquestrador: SDD e docs comuns. Implementador backend: backend/contracts e testes próprios. Implementador frontend: frontend e harness e2e/frontend_browser.py. Revisão e validação em contexto independente após escritores terminarem. Raiz acompanha como ponte. Capacidades observadas: spawn por papel, mensagens e interrupção; quatro vagas totais, sem presumir liberação até criação bem-sucedida.

## Métodos

Primária design-system: composição e núcleo layout. Application-security: fronteira senha/sessão. Frontend-form-engineering: estado e confirmação do formulário. Frontend-testing: oráculos/capturas. Rust: implementação backend. Entradas efetivamente lidas pelos agentes correspondentes; hashes registram os bytes disponíveis no planejamento, não prova de aplicação.
- `design-system`: ponte `sdd/chain/design-system.md`, bridge_version 1; entrada `.codex/skills/design-system/SKILL.md`, SHA-256 `14f51fed78ae19f718e1882e6a884ddd3fa2aa515158ecab7cb407e9885a80b9`.
- `application-security`: ponte `sdd/chain/application-security.md`, bridge_version 1; entrada `.codex/skills/application-security/SKILL.md`, SHA-256 `3cc0f13461e849cf31e43db95ba3cbcf004881f0b7ade8e7f3dd7cd03d5f884f`.
- `frontend-form-engineering`: ponte `sdd/chain/frontend-form-engineering.md`, bridge_version 1; entrada `.codex/skills/frontend-form-engineering/SKILL.md`, SHA-256 `15f0692409322fc1bf119b85b032d554a7fd163297974439ac87842c1887481e`.
- `frontend-testing`: ponte `sdd/chain/frontend-testing.md`, bridge_version 1; entrada `.codex/skills/frontend-testing/SKILL.md`, SHA-256 `7e6f349dc7e302e020877428e2bccde21db7d1748547156c9bf8ad444ce0c87b`.
- `rust`: ponte `sdd/chain/rust.md`, bridge_version 1; entrada `.codex/skills/rust/SKILL.md`, SHA-256 `d027c1be9dbc5164168075427aa90a15a351202eb5021d2433ac0a016addf50a`.

## Correções motivadas pela execução

O runner diagnóstico revelou dependências/consumidores afetados pela autenticação:
rand_core tem gerações incompatíveis exigidas por Argon2 e PostgreSQL; a exceção
nominal segue o mecanismo existente, mantendo inventário Deny/Audit. A licença
BSD-3-Clause de subtle2.6.1 será reconhecida somente para esse pacote após ler
manifest/LICENSE, sem ampliar allow global. Os harnesses que enumeram migrations
precisam exigir 1,2,3,4, conservando o oráculo de migração exata.

Geiger instalado combina features de metadata de workspace com grafo de raiz
única, rejeitando subtle ativado por Argon2 em um membro irmão. Patch conservador
para construir grafo de workspace, preservando traversal/erro de dependência ativa
não associada, exige regressão real, revisão independente e instalação específica
aprovada antes de reexecutar scanner. Alterar fonte vendor não comprova scanner
instalado. R-04 inclui esse risco de evidência; não reduzir critérios para aprovação.

## Verificação

Superfícies docs, scripts, frontend, server e e2e: documentação/rastreabilidade, contratos da automação, consumidor web, autenticação/migration Rust/PostgreSQL e percurso integrado. Testes focados precedem runner final. Segurança focada por revisão/negativos; scanner security adicional se dependências/preparo autorizados e disponíveis. Nenhuma execução histórica será reutilizada como aprovação. Gate canônico exige recibo final e validador independente. Downloads/scanners com atualização externa não são presumidos autorizados.
