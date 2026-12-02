# Jornadas de navegador

A jornada real está em `application/integration/tests/e2e/frontend_browser.py`.
Chromium e Firefox são executados pelo Playwright da Toolbox no Docker; não há
uso de navegador/driver instalado no host. Serviços, portas e seleção pertencem
a `scripts/config/automation.json`. O runner prepara dependências e registra
limpeza/diagnósticos. A variante escolhida precisa estar preparada na Toolbox.

Execute da raiz, com a Toolbox e as imagens já preparadas, sem downloads:

```bash
TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox \
TOOLBOX_SELINUX_LABEL=shared \
  bash scripts/automate.sh run --surface e2e --check chromium --check firefox
```

Os navegadores rodam em sequência porque compartilham as portas declaradas pelo
runner. Não execute outra jornada ou harness HTTP nessas portas ao mesmo tempo.
Esse comando é focado e não substitui a verificação completa.

O harness preserva primeiro os oráculos de sessão, login, revogação, expiração,
home e preferências sem modificar revisões. Depois cria um repositório Git
temporário confiável, admite seu commit no Server e observa estas operações:

- Dois projetos autorizados, links, histórico, recarga e 404 sem grant.
- YAML com comentários e CRLF, bytes originais enviados à validação, diagnóstico
  inválido seguido de texto válido e rascunhos independentes por projeto.
- Publicação por operador, conflito de base resolvido explicitamente, resposta
  perdida após commit e pedido perdido antes do envio. Consulta/reenvio conservam
  requestId e corpo; HTTP e SQL conferem recibos e ausência de duplicação.
- Submissão com resposta perdida e replay idêntico, um único run fixado à revisão,
  hash e commit, mesmo depois de publicar outra revisão.
- Agent real sobre Git local: stdout/stderr sequenciados e artefato baixado pelo
  navegador comparados com bytes e SHA-256 definidos pela fixture em Python.
- Viewer sem ações de publicação/submissão e recusas 403 reais sem novos efeitos.

Depois desses oráculos, `pipeline_form.py` observa o Formulário sobre uma revisão
real com os nove campos, comentários, CRLF e `timeoutSeconds: "0030"`. O corpus
inclui aspas, barra, TAB/LF/CR, controles C0/C1, BOM, emoji e separadores Unicode.
A validação HTTP confere a projeção exata, inclusive campos não editados; o texto
do `<textarea>` normaliza CRLF, por isso a preservação de bytes é conferida nos
pedidos enviados ao Server. A alternância por clique e teclado, o cancelamento da
comparação e a aplicação explícita conservam a revisão-base e não publicam.

O trecho também observa YAML válido → inválido → corrigido, com última projeção
válida somente para consulta, e publica uma edição por Formulário. Revisão e
recibo HTTP são confrontados com bytes, hash, nove campos e base no PostgreSQL.
O projeto inativo `archived`, ainda sem revisão, começa com apenas a identidade
do recurso; recebe um primeiro rascunho validado sem publicação. Essas operações
ocorrem depois dos contadores da jornada YAML, sem alterar seus oráculos.

O wrapper `fetch` pertence somente ao teste e registra URL/corpo dos três POSTs de
domínio e estado das consultas de saída, sem cabeçalhos nem tokens. Ele pode interromper antes do envio ou depois
de consumir a resposta real; não há simulador de Server, Agent ou persistência.
Os bancos UUID, credenciais, checkout e raiz do Agent são descartáveis; a limpeza
remove somente os recursos próprios da execução.

`browser-results.json` registra versão observada do navegador, operações que
passaram, viewports, recibos e oráculos. Capturas de projeto, YAML e execuções
cobrem desktop, tablet e 320 CSS px nos dois temas. Formulário válido, comparação
e YAML inválido têm a mesma matriz de capturas; a trilha de teclado registra
skip link e Tab. Esses artefatos são capturas técnicas, sem parecer visual.
AC-07 da jornada YAML e AC-06 do Formulário permanecem bloqueados até existir autoridade/adaptador e revisor visual
qualificados. Automação de navegador não comprova leitor de tela, zoom nativo
400% ou conformidade WCAG integral.

[Operação e autorização](../../../../scripts/README.md).
