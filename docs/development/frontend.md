# Interface web — login e projetos

O frontend Vue 3/TypeScript/Pinia em `application/server/frontend/` oferece entrada por login e senha e uma home autenticada de projetos. A lista usa GET `/api/v1/projects`, preservando o filtro de autorização do backend. Projetos ativos aparecem antes dos inativos em seções recolhíveis; busca, estados vazios e recuperação de erro pertencem à home. Pipelines, execuções e demais telas operacionais continuam pendentes.

## Executar

Com dependências npm do lock já preparadas e Server/PostgreSQL configurados conforme [publicação](publication.md):

```bash
npm --prefix application/server/frontend run dev -- --port 5173 --strictPort
```

Abra http://127.0.0.1:5173. O proxy Vite encaminha `/api` ao endereço configurado em `scripts/config/automation.json`. Entre com login e senha provisionados administrativamente conforme [publicação](publication.md); não coloque credenciais de banco ou Agent no navegador. Instalação de dependências exige autorização própria quando necessária.

## Contrato de acesso

O formulário envia login e senha em POST `/api/v1/session` e limpa a senha no envio. O Server confirma as credenciais e emite um token opaco, mantido em memória pelo cliente Bearer; a validade da sessão é definida pelo Server. GET `/api/v1/session` consulta a sessão. Cadastro, recuperação e SSO não são implementados. O menu do usuário mostra identidade e validade retornadas pelo Server. Recarregar descarta o cliente local e exige nova entrada; isso não revoga por si só a sessão remota. “Revogar e sair” envia DELETE da sessão. Uma falha distingue descarte local de revogação remota não confirmada. Revalidação ocorre a cada 30s e ao retomar foco, sem sobreposição; erro de transporte exibe confirmação desatualizada e 401 ou expiração conhecida remove o contexto. Autorização continua sendo decisão do Server.

## Verificação

Comandos locais: `npm run typecheck`, `npm test`, `npm run build` no frontend. O runner canônico e o gate são definidos na [política de verificação](../../sdd/workflow.md). Playwright testa API simulada; `application/integration/tests/e2e/frontend_browser.py` testa sessão com Server/PostgreSQL reais via browsers Chromium/Firefox preparados na Toolbox Docker. As jornadas anteriores de editor/execuções são históricas, pois as telas foram retiradas; harnesses de API/backend continuam próprios.

Consulte [contrato visual](../../application/server/frontend/DESIGN.md), observações do redesign e tarefa SDD. Aceite desta tarefa não aprova a primeira jornada funcional agregada. Capturas comprovam apresentação observada; leitor de tela e certificação WCAG integral não foram executados.

A refatoração visual de 16/11/2026 usa login autônomo centralizado; a revisão de marca/copy integra assinatura no painel e elimina repetição e promessas de sessão da tela; requisitos e estado de verificação em login-enterprise-refinement. A autenticação mantém o contrato acima.


A home de 16/11/2026 está registrada em post-login-home.
O estado ativo/inativo é administrativo e persistido; sua alteração local é descrita
no guia de publicação. Preferências visuais não alteram configuração operacional.
