# revisor-visual — preparação offline (E1 e E3)

Peças do [plano do revisor visual](../planos/revisor-visual.md) que andam sem rede enquanto o
E0 real aguarda a chave dedicada e a autorização de rede/API. Nada aqui foi instalado, nem
commitado, e nada usa credencial real.

| Etapa | Peça | Estado |
|---|---|---|
| E1 | `bin/imagem.sh`, `bin/fechamento_debs.py`, `bin/inventario.py`, `imagem/` | montada e inventariada sem rede; contraprovas em `ensaios/E1-*/contraprovas.txt` |
| E3 | `bin/porteiro.py` | E3-1 a E3-3 com destino TLS simulado (`tests/test_porteiro.py`); E3-4 depende de E5 |
| E2, E4–E8 | — | não iniciadas |

