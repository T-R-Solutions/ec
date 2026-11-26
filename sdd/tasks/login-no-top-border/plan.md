# Plano

D-01: retirar apenas border-top:4px solid var(--ec-shell) de .access-page e
corrigir descrição do topo em DESIGN.md. Sem alteração de layout interna.
R-01: alterar regra vizinha sem intenção; precondição de ocorrência única e
inspeção do delta atual delimitam a remoção.
Método: ajuste CSS localizado conforme design-system previamente lido.
Superfícies docs/frontend: documentação e compilação/testes do frontend.
E2E amplo dispensado neste recorte ornamental: controles, eventos, scripts,
auth, navegação e árvore DOM não são alterados.
