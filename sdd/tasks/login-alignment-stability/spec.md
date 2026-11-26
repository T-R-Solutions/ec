# Alinhamento e estabilidade do login

Pedido: centralizar marca/título e Entrar; mensagens não alteram distâncias dos itens.
REQ-01: marca, título e texto da ação centralizados; rótulos permanecem à esquerda.
REQ-02: reservar feedback intrinsecamente conforme conteúdo conhecido, sem corte ou sobreposição.
REQ-03: preservar formulário, teclado e contratos de sessão.

- AC-01 → REQ-01: centros horizontais da marca/título/ação coincidem com painel, inclusive durante pendência, nos tamanhos observados.
- AC-02 → REQ-02: posição/dimensões de painel,marca,título,campos,CTA e ajuda permanecem invariantes entre vazio,obrigatórios,auth,rede,429,pendência,limpeza,aviso e encerramento; tolerância0,5CSSpx apenas arredondamento.
- AC-03 → REQ-03: conteúdo/feedback acessível e testes preservados; desktop/mobile320/390/dark/texto200% sem truncamento ou sobreposição.

Relação parcial first-functional-journey AC-03/06/08, sem aceite agregado.
