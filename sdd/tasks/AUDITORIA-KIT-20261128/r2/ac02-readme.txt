# AC-02 r2 — alinhamento do README do kit (autorizado pelo usuário em 2026-11-28), somente as duas linhas da seção 13
$ git -C ~/Projetos/ec-auditoria diff -- README.md
diff --git a/README.md b/README.md
index 5c85930..9290e2f 100644
--- a/README.md
+++ b/README.md
@@ -301,8 +301,8 @@ Não altera o veredito; a sessão auditora nunca recebe esse relatório.
 | DP-3 até 2 reauditorias | herdada do Ox |
 | DP-4 kit em `~/Projetos/ec-auditoria/` | pedido do mantenedor em 2026-11-26 |
 | DP-5 Docker | herdada do Ox |
-| Download dos `.deb` e da imagem-base | **não feito**: exige pedido explícito |
-| Qualificação | **não feita**: exige os `.deb`, a imagem-base e o token dedicado do mantenedor |
+| Download dos `.deb` e da imagem-base | presentes no kit (`cache/debs/SHA256SUMS`; base `debian:trixie-slim@sha256:a72b4433de1cf7d6bae0c4cee74d0547f58601a643b3375f070c51600d63b6b2`) |
+| Qualificação | PASS em 2026-11-27T10:24:56Z, fases shell e claude (`isolamento/20261127-072257/relatorio.md`); limite: rede de saída do auditor aberta (I-10-auditor LIMITE, sem bloqueio por destino); executor sem rede (I-10-executor PASS); vigência: `bin/impressao.py conferir` |
 
 ## 14. Limitações
 
$ git -C ~/Projetos/ec-auditoria status --short
 M README.md
$ (cd ~/Projetos/ec-auditoria && python3 -I bin/impressao.py conferir)
exit 0
$ sha256sum ~/Projetos/ec-auditoria/README.md ~/Projetos/ec-auditoria/qualificacao.json
5370b5b8c366afcb6f5d26c0d00456c4f5305b1ac563d6888ec19347eb44f9eb  ~/Projetos/ec-auditoria/README.md
f39f4d359bc126716dc026bf2c189a493008e8994adbc6ae7026a8654217b1d3  ~/Projetos/ec-auditoria/qualificacao.json
$ grep -n 'I-10' ~/Projetos/ec-auditoria/isolamento/20261127-072257/relatorio.md
13:| I-10-auditor | LIMITE | rede de saída aberta (a sessão precisa da API; sem proxy não há bloqueio por destino) |
20:| I-10-executor | PASS | sem rede: bloqueada URLError |
