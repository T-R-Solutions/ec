# Alinhamento e feedback estável — 16/11/2026

Marca e título centralizados, labels à esquerda. Reserva Grid intrínseca mede todas8mensagens reais em feedback.ts e warning atual; sizer visibility:hidden/aria-hidden sem IDs/roles/foco; camada ativa conserva semântica. Mensagens não truncadas.

Primeira implementação passou70combinações comdelta0, mas revisão pediu481px/texto200 e identificou spinner sobrepondo rótulo pendente. Causa removida: login usa apenas Entrando… e status textual; estilos de outros consumidores preservados. Falha/capturas anteriores permanecem nos logs, não renovadas como aprovação.

Reexecução final80combinações (8matrizes×10estados: vazio,requiredlogin/password,auth,rede,429,pending,clear,warning,ended). Desktop1440 claro/dark,mobile390 claro/dark,320 e texto200 em1280/320/481. Retângulos painel,logo,h1,inputs,CTA e ajuda medidos x/y/w/h em coordenadas documento para separar rolagem de foco; scroll/CTAviewport registrados. Máximo deslocamento0CSSpx; centroCTA máximo0,0078125px (tolerância0,5 por arredondamento). Nenhuma sobreposição/overflow nas condições observadas.

Raiz inspecionou desktopempty/mobileauth; revisão e validação independentes reobservaram bytes/capturas finais sem achados abertos. Logs login-alignment-retry-browser-observations.log e16capturasbase64 login-alignment-retry-*.png.log. Typecheck,37testes,build aprovados; logs login-alignment-retry-{typecheck,tests,build}.log.

Limites: estados de sessão/API simulados no browser, sem nova autenticação backend; texto200% não é zoom nativo; não certifica WCAG. Conjunto finito de mensagens real coberto, novo texto/idioma exige nova observação. Escopo local, sem aceite agregado.
