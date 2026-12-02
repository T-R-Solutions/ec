# Interface web — projeto, Formulário/YAML e execução

O frontend Vue 3/TypeScript/Pinia em `application/server/frontend/` oferece entrada por login e senha e uma home autenticada de projetos. A lista usa GET `/api/v1/projects`, preservando o filtro de autorização do backend. Projetos ativos aparecem antes dos inativos em seções recolhíveis; busca, estados vazios e recuperação de erro pertencem à home. Os links dos projetos abrem o detalhe, configuração YAML e execuções com as APIs existentes. O recorte atual é um pipeline de uma etapa, Linux e Git locais confiáveis.

## Executar

Com dependências npm do lock já preparadas e Server/PostgreSQL configurados conforme [publicação](publication.md):

```bash
npm --prefix application/server/frontend run dev -- --port 5173 --strictPort
```

Abra http://127.0.0.1:5173. O proxy Vite encaminha `/api` ao endereço configurado em `scripts/config/automation.json`. Entre com login e senha provisionados administrativamente conforme [publicação](publication.md); não coloque credenciais de banco ou Agent no navegador. Instalação de dependências exige autorização própria quando necessária.

## Contrato de acesso

O formulário envia login e senha em POST `/api/v1/session` e limpa a senha no envio. O Server confirma as credenciais e emite um token opaco, mantido em memória pelo cliente Bearer; a validade da sessão é definida pelo Server. GET `/api/v1/session` consulta a sessão. Cadastro, recuperação e SSO não são implementados. O menu do usuário mostra identidade e validade retornadas pelo Server. Recarregar descarta o cliente local e exige nova entrada; isso não revoga por si só a sessão remota. “Revogar e sair” envia DELETE da sessão. Uma falha distingue descarte local de revogação remota não confirmada. Revalidação ocorre a cada 30s e ao retomar foco, sem sobreposição; erro de transporte exibe confirmação desatualizada e 401 ou expiração conhecida remove o contexto. Autorização continua sendo decisão do Server.

## Operar um projeto

Na home, use **Abrir projeto** na linha de um projeto autorizado. O nome do projeto
expande ou recolhe seus detalhes na lista. A navegação usa fragmentos de URL:
`#/projects/<projeto>`, `#/projects/<projeto>/configuration` e
`#/projects/<projeto>/runs`, com detalhe em `/runs/<runId>`. Voltar/Avançar preservam o
percurso. O detalhe consulta publicada e efetiva separadamente e informa o papel retornado
pela lista autorizada. Projeto invisível ou ausente mostra indisponibilidade; a URL não
concede acesso. Recarga exige nova entrada conforme a política de sessão em memória.

Em **Configuração YAML**, uma revisão existente é carregada com seu texto original. Um
projeto vazio começa sem exemplo executável. Cole o YAML canônico do recurso
`ec/v1alpha1` / `ProjectPipeline`, com repositório e commit local admitidos conforme o guia de
[publicação](publication.md). Nunca forneça credenciais no YAML ou no script.

**Validar YAML** chama o parser/schema do Server e apresenta o diagnóstico ou a projeção
validada. Editar invalida essa confirmação. Referências de repositório e autorização de
publicação continuam verificadas no envio. O editor oferece visualização com realce e linhas,
inserção de campos ausentes, comparação com a base e consulta de revisão histórica; consultar
histórico não substitui o rascunho. O modo Visual permanece pendente.

**Formulário** consulta a projeção dos nove campos pelo mesmo parser/schema do Server.
Alternar os modos sem editar mantém o YAML original, inclusive comentários e CRLF, e a
revisão-base. Em projeto sem revisão, somente a identidade do recurso é conhecida;
preencha os demais campos com os dados reais do pipeline. Não há caminho, commit ou script
de demonstração preenchido automaticamente.

**Revisar alteração do Formulário** prepara outro texto, valida-o no Server e confere a
igualdade de todos os campos antes de oferecer a comparação. **Aplicar ao rascunho** é a
confirmação explícita: a reserialização pode remover comentários e mudar aspas ou quebras
de linha, conforme o aviso e os textos apresentados. **Cancelar alteração** conserva o
texto e a base. Aplicar não publica; a publicação continua sendo uma ação separada.

YAML inválido conserva seu texto e diagnóstico. A última projeção válida permanece
identificada para consulta e não pode substituir implicitamente o texto inválido.
Corrija e valide o YAML atual para retomar o Formulário. Respostas e comparações antigas
são descartadas quando o rascunho, a base, o projeto ou a sessão deixam de corresponder.

**Publicar configuração** está disponível a operator/admin com validação atual. O pedido
conserva base, texto enviado e identificador; o recibo confirma a revisão e nova consulta
atualiza os ponteiros. Uma falha de resposta mostra confirmação pendente. Use **Consultar
recibo de publicação** ou **Reenviar publicação**: o reenvio repete o mesmo pedido, inclusive
quando houve edição posterior. Em conflito, **Comparar revisão remota** permite examinar a
base; **Usar base remota e manter rascunho** exige nova validação antes da publicação.

Em **Execuções**, **Executar revisão publicada** fixa a revisão confirmada. O recibo identifica
runId, revisão, SHA-256 da configuração e commit. Resposta incerta conserva o pedido e oferece
consulta do recibo/reenvio idêntico. A lista e o detalhe consultam o Server; execução ativa é
atualizada por consultas sequenciais, e falha de consulta é indicada como observação desatualizada.
Viewer consulta; o Server decide todas as permissões de leitura e escrita.

O detalhe mostra tentativas, logs da etapa 1 por sequência/stream e saída disponível. Logs
escapam caracteres de controle. Ausência, staging de artefato, truncamento, erro de entrega e
erro de consulta são estados distintos. O download só é liberado com recibo de upload e bytes
que passam sequência, tamanho e SHA-256. Não há cancelamento ou retry manual neste recorte.
Rascunhos e pedidos privados são locais à sessão e descartados na saída; não há recuperação
desses dados locais após recarga do navegador.

## Verificação

Comandos locais: `npm run typecheck`, `npm test`, `npm run build` no frontend. O runner canônico e o gate são definidos na [política de verificação](../../sdd/workflow.md). Playwright testa API simulada; `application/integration/tests/e2e/frontend_browser.py` testa sessão com Server/PostgreSQL reais via browsers Chromium/Firefox preparados na Toolbox Docker. O harness cobre também o percurso de projeto, validação/publicação, recuperação por recibos e execução com Agent/Git locais e saída conhecida. Harnesses de API/backend continuam próprios. A rodada `run-nWKaIDkj` concluiu Chromium e Firefox com Server/PostgreSQL/Agent/Git reais; typecheck, 64 testes Vitest, build e 10 testes de fronteiras passaram. Essa rodada anterior está registrada em [JORNADA-WEB-20261202](../../sdd/tasks/JORNADA-WEB-20261202.md). O incremento Formulário passou na rodada `run-JZz7LqmE`, em Chromium e Firefox com Server/PostgreSQL reais, incluindo bytes/projeção, cancelamento, aplicação e publicação persistida. Typecheck, 87 testes Vitest, build e 10 testes de fronteiras também passaram. Evidências e limites ficam em [FORMULARIO-PIPELINE-20261202](../../sdd/tasks/FORMULARIO-PIPELINE-20261202.md).

O aceite visual das novas superfícies está bloqueado até a instalação e qualificação do
revisor isolado pelo mantenedor. Capturas do harness são evidência técnica e não substituem
parecer qualificado.

Consulte [contrato visual](../../application/server/frontend/DESIGN.md), observações do redesign e tarefa SDD. Aceite desta tarefa não aprova a primeira jornada funcional agregada. Capturas comprovam apresentação observada; leitor de tela e certificação WCAG integral não foram executados.

A refatoração visual de 16/11/2026 usa login autônomo centralizado; a revisão de marca/copy integra assinatura no painel e elimina repetição e promessas de sessão da tela; requisitos e estado de verificação em login-enterprise-refinement. A autenticação mantém o contrato acima.


A home de 16/11/2026 está registrada em post-login-home.
O estado ativo/inativo é administrativo e persistido; sua alteração local é descrita
no guia de publicação. Preferências visuais não alteram configuração operacional.
