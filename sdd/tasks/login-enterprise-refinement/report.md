# Auditoria e refinamento do login — 16/11/2026

## Achados e decisões
Baseline: screenshot fornecido pelo usuário nesta solicitação, não captura própria anterior. Código confirmou marca repetida no descritor, título, ajuda e rodapé; slogan sem informação útil e afirmação de sessão restrita à aba. Painel alongado e foco amplo reforçavam ruído. A auditoria anterior havia validado funcionamento/assets, sem resolver essa hierarquia.

Marca única integrada ao painel400px, título Acessar sua conta, alinhamento esquerdo e ritmo24px. Removidos caption/footer/slogan/session-note; ajuda administrativa única. Foco local2px, identidade/tokens preservados. Doca segue omitido pelo foco operacional.

Token fica na closure do cliente Bearer e Pinia em memória; login.rs persiste sessão PostgreSQL com expiração. Recarregar descarta cliente mas não revoga sessão remota. A promessa foi removida; docs ativas esclarecem distinção. Rede/429 não invalidam credenciais e429 não anuncia tempo arbitrário.

## Percurso observado
1. Entrada2550/1440 claro/escuro: marca única e campos alinhados, sem claims/repetição; saudável.
2. Mobile390 claro/escuro e320: painel fluido, CTA/ajuda legíveis sem overflow; saudável.
3. Baixa altura1024x500/texto200%: estrutura preservada, rolagem natural; reflow640x480 equivalente200%baseline1280x960 confirmou Tab eCTA alcançável. Shortcut Chromium não mudou zoom nativo; método equivalente e ampliação de texto são observações separadas.
4. Campos obrigatórios: mensagem e foco no campo pertinente; saudável.
5. Credenciais401: erro genérico, senha limpa, campos inválidos e foco senha; saudável.
6. Rede/429: recuperação sem rotular credenciais inválidas e sem prazo inventado; saudável.
7. Pending: controles bloqueados, status/spinner/CTA coerentes e deduplicação; saudável.

Revisor independente abriu13capturas e examinou código/docs sem achados materiais. Validador independente inspecionou estados e método equivalente. Capturas e observações em .local/logs/2026-11-16/login-refined-*.png.log (base64), login-refined-browser-observations.log e login-refined-zoom-observations.log.

Typecheck,37testes e build focados PASS; logs login-refined-typecheck.log/login-refined-tests.log. Browser Chromium158.0.8127.18, API simulada para estados de falha/pending,14capturas. Testes existentes de backend/jornadas reais pertencem ao runner, com recibo independente.

Limites: não certifica WCAG integral ou tecnologia assistiva; zoom nativo não observado, reflow equivalente foi validado sem reduzir critério. Nenhuma nova promessa de segurança,SSO/recuperação fictícia ou alteração de autenticação. Escopo parcial da jornada, históricos preservados.
