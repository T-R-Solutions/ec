# RETOMADA-REPROVACAO-20261204 — Parecer externo

Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este arquivo é regenerado a cada publicação e não deve ser editado.

## Revisão r1 — 2026-12-06

Parecer congelado: `pareceres/RETOMADA-REPROVACAO-20261204/r1/parecer.md` · SHA-256 `57bfb5cba0d43c9ea40e45ee63ac61e7a0c532b8d40fc90187c78a862c24c8fd`

### Parecer de auditoria — retomada de reprovação corrigível

#### 1. Veredito
**APROVADA COM RESSALVAS.** O gate `sdd/tools/terminal_gate.py` impede que uma reprovação corrigível seja registrada como `incompleta` ou `bloqueada`. Ele é aplicado em validate, close e begin-revision. Os testes entregues detectam a remoção do gate. Não encontrei defeito crítico ou alto. As ressalvas são limites de escopo e de cobertura (seções 4 e 5).

#### 2. Rastreabilidade
Requisito, nas palavras do mantenedor: «tratou a reprovação como bloqueio terminal — não deve acontecer jamais». Não há esclarecimentos nem proposta aceita. A rastreabilidade se apoia só no pedido.

| Rn | Estado | Evidência | Limites |
|---|---|---|---|
| R1 — reprovação não pode virar bloqueio terminal | APPROVED (com ressalva) | `terminal_gate.py:154-240` exige, para cada AC não aceito, sem evidência atual ou com pendência, uma linha de impedimento. A linha precisa de tipo (dependência externa ou autorização ausente), condição, input atual e retomada. A mensagem de erro aponta o retorno à etapa 2 (`terminal_gate.py:237`). `closure.py:561-570` roda o gate antes de construir o candidato e não escreve nada ao falhar. `sddtask.py:940-943` roda o gate antes de qualquer escrita em begin-revision. `validate.py:238` também o chama. Os testes cobrem rejeição sem escrita (`test_terminal_gate.py:40`), um impedimento que não esconde outro AC (`:64`) e begin-revision sem manifesto nem escrita (`:167`). | O gate valida estrutura e frescor. Não autentica a causa declarada (ADR-009, "Consequências e limites"). Não controla o término do modelo fora dos comandos SDD. Esse limite está declarado no ADR. Assim, "jamais" vale só para os comandos SDD. |

#### 3. Correções
Nenhuma crítica ou alta.

- **C1 — baixa, ✔ run.** `test_check_ox.py::test_real_repository_passes` falha na sala de testes. A causa é o excluir `sdd/tasks/**` do pacote, que quebra links como `sdd/project.md → tasks/...`. A falha vem do pacote e não é defeito da entrega. Não há correção a fazer. Fica registrada em Cobertura.

#### 4. Suspeitas
- A lista congelada `terminal_legacy.json` aceita por digest as camadas antigas, incluindo `REPARO-AUTOMACAO-20261204 r1`. Não consegui reconferir os digests, porque os registros de `sdd/tasks` estão excluídos do pacote.
- O gate reconhece só os tokens minúsculos `incompleta` e `bloqueada`. Isso é coerente com `validate.TASK_STATES` e `sddtask.CLOSED_STATES`, mas não testei variantes de grafia.
- Não testei entradas adversariais além das do conjunto entregue. A mutação confirma que esse conjunto detecta a remoção do gate.

#### 5. Cobertura
Comandos executados na sala de testes:
- `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests` → exit 0, 241 testes OK, 1 ignorado.
- `python3 -m unittest discover -s tools/governance/tests -p test_check_ox.py` → 24 testes, 1 falha (C1, links para `sdd/tasks` excluído).
- Mutação: `errors()` do gate devolvendo `[]` em cópia (`/saida/verificacoes/mutacao.sh`). Resultado: `test_terminal_gate.py` com 57 falhas em 22 testes. A suíte completa teve 59 falhas. Portanto os testes protegem o comportamento.
  - A sala de testes não enxerga `/saida`. Por isso o mesmo script foi passado inline à ferramenta.
  - Esse pedido terminou com exit 0.

Não verificado:
- Testes Rust e frontend. Ficam fora do escopo deste pedido, que só toca em Python do SDD, e as mudanças das outras tasks estão excluídas do escopo.
- `scripts/`, `scripts/tests` e os demais harnesses proibidos.
- Lacunas do manifesto: os registros de `sdd/tasks/**` estão excluídos, entre eles `COTA-AUTOMACAO-20261205.md`.
- `ignorados`: nenhum.
- Limites do manifesto: `sdd/project.md` e `sdd/specs/*` trazem declarações do executor e foram tratados como material, não como evidência.
- Escopo: as mudanças de outras tasks na entrega (`scripts/`, `tools/quality/`, frontend, etc.) não foram auditadas, por estarem fora do pedido.
