# Observações — 16/11/2026

Mudança: login centralizado até 26rem com marca Ec, CTA integral e ajuda agrupada.
Retiradas moldura console e barras de contexto. Tokens e scripts auth intactos.
Skill design-system e layout-core lidos e aplicados, modo Operate.
Muzli consultado pela raiz: https://muz.li/inspiration/login-screen/.
Não foi realizada cópia de assets ou marca da referência.

Implementador executou npm test (30 testes/7 arquivos), typecheck e build com exit0;
logs próprios em .local/logs/2026-11-16/login-focused-*.log.
Revisor independente /root/login_refactor/review: templates/CSS sem achados,
script auth e tokens intactos; skip/main/labels/Tab preservados; escopo aprovado.
Diagnóstico Chromium do implementador retornou exit3 por lock do runner do
coordenador; não representa resultado dos testes.
Capturas atuais por /tmp/ec-login-focused-static.py e harness Browser existente,
Chromium 158.0.8127.18/Linux, tema claro, login vazio, DPR1: 1440x1000,
390x844, 320x480 e segundo recorte após rolagem para ação em baixa altura.
Implementador abriu as quatro imagens: painel central legível, marca acima,
foco visível e nenhum overflow horizontal. Em 320x480 há rolagem vertical;
ação foi alcançada via scrollIntoView e bounds DOM dentro do viewport.
Captura não prova teclado completo; teste Playwright existente cobre sequência
Tab/skip link e jornada real será reexecutada pelo runner. Fonte efetivamente
resolvida não identificada; nenhuma fonte/asset baixado. Capturas temporárias em
/tmp/ec-login-focused-captures/, não retidas como baseline. Script de captura
encerrou exit0 e removeu servidor. Primeira tentativa sem TOOLBOX_BIN falhou,
segunda no sandbox falhou por gravação externa Toolbox; execução escalada
aprovada completou com sucesso e label shared. Não houve alteração de Toolbox.
WCAG integral/leitor de tela não certificados. Sem downloads/commit/publicação.

Revisor independente /root/login_refactor/review abriu as quatro capturas atuais:
sem achados materiais. Desktop central com marca própria e paleta/tipo preservados;
mobile com controles/rodapé sem overflow; baixa altura com CTA, ajuda e aviso
alcançáveis por rolagem e quebra natural. Raiz também abriu desktop/mobile sem achados.
