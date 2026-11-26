# Login com foco no acesso

Pedido de 16/11/2026: refatorar login com referência TeamCity e exemplos Muzli,
sem copiar, preservando cores e fontes DESIGN.md. Rota local.

REQ-01: apresentar entrada própria, compacta, centralizada e responsiva.
REQ-02: preservar identidade visual e comportamento de autenticação existente.
REQ-03: manter teclado, foco, feedback e reflow nos estados de acesso.

- AC-01 → REQ-01: formulário centralizado com marca Ec, sem moldura de console; desktop e mobile sem perda de controles.
- AC-02 → REQ-02: tokens e famílias preservados; credenciais, erros e revogação seguem contrato atual.
- AC-03 → REQ-03: teclado, feedback e reflow permanecem utilizáveis nos testes existentes e inspeção visual.

Relaciona parcialmente AC-03, AC-06 e AC-08 de first-functional-journey.
Não aceita jornada agregada, backend ou demais telas.
