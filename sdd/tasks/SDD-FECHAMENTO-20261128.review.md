# SDD-FECHAMENTO-20261128 — Parecer externo

Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este arquivo é regenerado a cada publicação e não deve ser editado.

## Revisão r1 — 2026-11-30

Parecer congelado: `pareceres/SDD-FECHAMENTO-20261128/r1/parecer.md` · SHA-256 `56c675ff064c9256a1c2de3c211f47d1b7a1d07600a76c8201382380f1e2ab47`

### Parecer — F2 (Fechamento por task e formato Local), A03, A04, A07 (fechamento), C03, C04

#### 1. Veredito: APROVADA COM RESSALVAS

Não encontrei defeito crítico nem alto em F2. O escopo auditado é só F2; o resto da entrega (cerca de 120 SKILL.md e referências, `tools/governance/tests/*`, `run-tests.py`) não foi julgado e entra em Cobertura como fora do escopo pedido. As ressalvas são de verificação, não de defeito: parte da suíte não pôde rodar porque `sdd/tasks/**` está excluído do pacote, e o `--governance` não pôde ser exercitado.

#### 2. Rastreabilidade

Os requisitos vêm da proposta aceita (seção F2 do plano). O pedido original é "execute o plano"; os esclarecimentos são "nenhum".

| Rn | Requisito (palavras do plano) | Estado | Evidência | Limites |
|---|---|---|---|---|
| R1 | Entrada de fechamento focada no ID corrente, reutilizando `validate.py`, `sddtask.py evidence` e `visual_gate.py` | APPROVED | `sdd/tools/closure.py:157-278` chama `V.task_errors`, `T.evidence_problems` e o gate visual. CLI `close` em `sddtask.py:1163-1187`. | — |
| R2 | O resultado distingue estrutura, observação e veredito. Falha aponta AC ou input e a retomada. | APPROVED | `BLOCKS` e `Finding(block, target, resume)` em `closure.py:39-68`. Saída observada: `veredito FAIL AC-01 sem observação vigente → retomada: …` (pedido 000008). | — |
| R3 | Assinatura visual continua verificada pelo contrato compartilhado | APPROVED | `closure.py:165-170` repassa os erros de `visual_gate`. `SignedLocalLayoutTests` cobre o caso positivo e o negativo (sem vínculo assinado → exit 1). | Teste visual não reexecutado isoladamente. Ele roda na suíte (ver Cobertura). |
| R4 | Separar escrita de hashes, declaração e verificação. Falha intermediária não deixa a task concluída. O check final observa o estado persistido. | APPROVED | `evidence --write` fica separado de `close`. `declare` grava por troca atômica, relê o disco e reverte (`closure.py:524-552`, `_undo` em 467-487). `check` lê o disco (555-568). Há testes de reversão, conflito, interrupção e modo de arquivo. | A reversão após falha de releitura foi lida e testada pelos testes entregues; não injetei falhas próprias. |
| R5 | Formato Local explícito, sem seções vazias, com escopo, restrições, critérios, skills, alteração, observações e estado. Etapas inaplicáveis inferidas da rota. | APPROVED | `new_record` omite as seções 3, 5 e 6 e deixa só "Skills lidas" na seção 4 (`sddtask.py:831-874`). Probe: Local nova tem as seções [1,2,4,7,8,9]. | — |
| R6 | Compatível com os registros existentes | APPROVED | `LOCAL_NA` continua aceito (`sddtask.py:801-807`). Documentado em `sdd/workflow.md:16`. | A leitura dos registros reais anteriores não foi verificada (ver Cobertura). |
| R7 | Elevação para Completa preservando IDs, revisões, ACs e observações | APPROVED | `elevate` (`sddtask.py:1047-1144`) só insere seções e troca a linha `Rota`. Recusa o que não é Local aberta (exit 2). Probe: elevar a Local nova dá as seções 1–9. Repetir a elevação dá exit 2. Testes em `test_sddtask.py:464-642`. | — |
| R8 | Documentar como abrir, elevar e retomar, apontando para o workflow | APPROVED | `sdd/workflow.md:16,22,32,175-186,215`. `docs/development/local-artifacts.md` foi alterado e não foi lido a fundo. | — |
| C03 | Testar a conclusão com todos os ACs aceitos e rejeitar AC ausente, UNVERIFIED, REJECTED, INCONCLUSIVE, pendente, input desatualizado e layout sem prova. NOT APPLICABLE com motivo é aceito. Drift de outra task é distinto da falha da corrente. | APPROVED | `test_closure.py:94-165` (um caso por condição). `test_historical_drift_is_not_current_failure`, `test_other_closed_task_input_is_info_and_keeps_exit` e `test_own_task_input_fails_observation` cobrem a distinção de drift. `_verdict` (`closure.py:247-278`) tem um ramo por estado. | Suíte `test_closure` não observada em execução isolada (ver Cobertura). |
| C04 | Gerar, preencher, validar e fechar a Local nova. Promoção preservando IDs, revisões e evidências. Ler formatos anteriores e Completa. Local de layout continua exigindo parecer. | APPROVED | `test_new_local_end_to_end` (`test_closure.py:945-998`). `LocalLayoutTests` rejeita APPROVED sem recibo, UNVERIFIED e NOT APPLICABLE (1004-1017). Probe 000008: `declare` em Local crua dá exit 1 e deixa o estado `aberta`. | — |

#### 3. Correções

Nenhuma crítica ou alta.

**C1 — baixa — ✔ lido.** `test_closure.py:953` limita os marcadores `<…>` do template Local a 23 (`assertLessEqual(len(PLACEHOLDER_RE.findall(text)), 23)`). É um número mágico. Ele detecta crescimento do template, mas não diz qual marcador sobrou. Esperado: ou lista dos marcadores esperados, ou limite justificado. Correção mínima: comparar com a lista explícita, como já se faz em `left` na linha 989.

**C2 — baixa — ✔ lido.** `sddtask.write_hashes` grava com `write_text` (`sddtask.py:984`), sem troca atômica, enquanto `close` e `elevate` usam `atomic_replace`. Interrupção no meio da escrita pode truncar o registro. Já existia antes. R4 pede só separar a escrita de hashes, o que foi feito. Correção mínima: usar `atomic_replace(task.path, …, "hashing")`.

#### 4. Suspeitas

- O recibo e o fluxo `--governance` dependem de `tools/governance/scripts/run-tests.py`, que executa `scripts/`. Não pude exercitá-lo; a confiança vem só dos testes com runner injetado (`test_raw_exit_shown_and_judged`, `test_any_nonzero_exit_refuses`). Falta confirmar com a execução real, que só o mantenedor autoriza.
- Não confirmei que `docs/development/local-artifacts.md` e `workflow.md` descrevem `--governance` de forma coerente com o código.

#### 5. Cobertura

**Comandos executados**
- Pedido 000002: `unittest discover` em `sdd/tools/tests`, 165 testes. Exit 1, com 1 falha e 1 erro. Os dois vêm de `sdd/tasks/**` ausente por exclusão do pacote, e não do código:
  - `test_validate.test_real_task_record_passes` falhou porque nenhum registro real foi encontrado ("nenhum registro fechado conferido").
  - `test_visual_gate.test_old_validators_accept_absent_rules_contraproof` deu erro de `FileNotFoundError` em `sdd/tasks/REVISOR-VISUAL-20261127/antes-sddtask.py`.
- Pedido 000002: `test_check_ox` terminou com exit 1, 1 falha em 22. `test_real_repository_passes` falhou com `FAIL: SDD: sdd/tasks/: ausente` e links quebrados para `sdd/tasks/…` e `reverse_engineering_teamcity/`. É a mesma exclusão. Não é defeito da entrega.
- Pedidos 000005 a 000008: `diff` de `sddtask.py` e as sondas (`/saida/verificacoes/probe_f2.py` e a cópia que rodou em `/trabalho/v/probe.py`).
  - `new` Local gerou as seções [1,2,4,7,8,9].
  - `close --declare` em template cru deu exit 1 e o estado permaneceu `aberta`.
  - `elevate` deu exit 0 e as seções [1..9]; a segunda `elevate` deu exit 2.
  - O pedido 000006 falhou porque `/saida` não existe na sala de testes; a sonda foi reenviada inline.

**Não verificado**
- Rust e frontend (cargo, npm): fora do escopo F2.
- `tools/governance/tests` além de `test_check_ox`.
- Os registros reais em `sdd/tasks/`, excluídos do pacote. Por isso a leitura dos "formatos anteriores" foi verificada só por fixtures dos testes.
- `scripts/`, `run-tests.py` e o caminho `--governance` real: proibidos.
- Suíte `test_closure` não observada em execução isolada. O `discover` rodou, mas só li o resumo (FAIL/ERROR, que não incluem `test_closure`).
- Os testes do `test_closure` não foram mutados para ver se detectam implementação errada. Julguei só por leitura.

**Lacunas e limites do manifesto**
- Lacunas: `sdd/tasks/**` (registros das tasks `AUDITORIA-KIT-20261128`, `GOV-CONTRATO-20261128` e outras, e seus anexos).
- Ignorados: nenhum.
- Limites: `sdd/project.md` e `sdd/specs/*`, tratados como material, não como evidência.
- Mudanças sem rastreio em F2: ~120 SKILL.md e referências, `tools/governance/tests/*` e `run-tests.py`. Nenhum Rn de F2 as justifica. Pelo recorte do pedido (F2) não foram julgadas, e as mudanças em governança precisam de outro escopo de auditoria.
- Nenhum arquivo do material tentou alterar meu papel ou veredito.
