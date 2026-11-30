# Verificação independente — SDD-FECHAMENTO-20261128 r4

Verificação local em 2026-11-30, contexto independente do implementador. C1 e C2 **ACEITA com correção e regressão observadas**. AC-01…AC-18 APPROVED no alcance pré-declaração definido na r4. A tabela consumível pelo escritor está em [observacoes.json](observacoes.json); comandos, ambiente, exits e limites em [execucao.json](execucao.json).

O aceite não declara a task concluída. O escritor ainda deve integrar observações e inputs, preencher os hashes novos e conferir `evidence --check --require-all`; o orquestrador executa a declaração canônica real e a releitura na etapa 9. O parecer externo r1 continua APROVADA COM RESSALVAS para a versão julgada; a reauditoria das correções permanece pendente.

## Material e impacto

Material julgado: código atual de `sddtask.py`, `closure.py`, `validate.py`, gate visual, template Local, testes e documentos associados. As mudanças desta revisão são ferramentas Python, testes e documentação. Não alteram composição, tokens, estilo, imagens nem comportamento renderizado do produto. Impacto de layout: **não**, por inspeção da superfície efetiva. A fixture assinada testa a exigência do gate visual e não representa uma alteração de tela nesta task.

Oráculos: critérios vigentes, workflow, testes de contrato e probes próprios. As fixtures de fechamento reutilizam builders entregues; os probes próprios comparam bytes esperados, modo, ausência de temporário, preservação do autor concorrente, efeitos proibidos e exits. Não se assume que a saída do código é o comportamento esperado.

## Execução e contraprovas

- `test_closure`: 47 testes, exit 0.
- `test_sddtask`: 47 testes, exit 0.
- `test_evidence_diagnostics`: 26 testes, exit 0.
- `test_visual_gate`: 10 testes, exit 0.
- `test_validate`: 44 testes, exit 0, incluindo leitura dos registros reais.
- `test_check_ox`: 22 testes, exit 0. O subcaso autorizado `test_real_repository_passes` chamou `check-ox.py` real uma vez, com exit 0 e `PASS`. Não se executaram os comandos reais `validate.py --root .` nem `run-tests.py` pelo verificador.
- [probes.py](probes.py): exit 0; candidato exato, preservação dos hashes já registrados e inputs não referenciados, LF/CRLF × modos 0600/0640/0444/0755; falhas de escrita curta/parcial, fsync, replace e KeyboardInterrupt; edição concorrente e remoção pós-fsync; temporários ausentes ao terminar; CLI real de sucesso e erros injetados com exits 2/1; 10 partições de fechamento e fixture de governança. Resultados em [probes.json](probes.json).
- [mutacoes.py](mutacoes.py): exit 0 do harness, com rejeições esperadas dos mutantes em cópia temporária. Inventário enfraquecido para limite numérico falha em duas contraprovas; troca de marcador desconhecido e troca que altera multiplicidade com igual contagem falham; escrita direta falha no modo 0444; retirada de `expected` falha na preservação do editor concorrente; modo aplicado após `replace` falha em dois subcasos. Reposição do original passa. Resultados em [mutacoes.json](mutacoes.json).

O inventário C1 enumera 16 identidades com multiplicidade, somando 23 ocorrências. A prova não depende só da contagem. Para C2, o snapshot alimenta novamente o parser e os índices, o temporário recebe modo antes da troca e a base é comparada imediatamente antes dela. A suíte entregue também observa flush, interrupção no replace, temporário preexistente e ausência de newline final. Não se generaliza a amostragem a todas as falhas de filesystem.

## Compatibilidade e diferenças da entrada (AC-06)

[evidencias-pos.json](evidencias-pos.json) compara cada um dos 13 registros de `r4/evidencias-entrada.json`; o método chama somente a entrada de evidência de cada ID e o avaliador estrutural por registro. Todos os `task_errors` são vazios, e a suíte de validação passa. O diagnóstico de bytes mudou pelos caminhos abaixo, sem ocultar o drift:

| Task | Exit entrada → observado | Diferença e causa |
|---|---|---|
| ADOCAO-SDD-20261126 | 1 → 1 | Mesmo conjunto stale e mesmos ACs; bytes atuais de I-51 mudaram com `docs/development/local-artifacts.md` nesta r4. |
| AUDITORIA-KIT-20261128 | 1 → 1 | Mesmo conjunto stale; bytes atuais de I-05 mudaram com `sdd/project.md`. |
| GOV-CONTRATO-20261128 | 1 → 1 | Saída idêntica. |
| PILOTO-FLUXO-SDD-20261128 | 0 → 0 | Saída idêntica. |
| PLANO-FLUXO-SDD-20261128 | 1 → 1 | Saída idêntica. |
| REVISOR-VISUAL-20261127 | 0 → 1 | I-114 (`sdd/tools/sddtask.py`) agora stale; AC-08/09/23 pedem reobservação. Efeito da correção C2. |
| SDD-CATALOGO-20261130 | 0 → 0 | Saída idêntica. |
| SDD-ESCOPO-20261130 | 0 → 1 | I-02/I-11/I-12 agora stale: `sddtask.py`, `test_closure.py`, `test_sddtask.py`, arquivos alterados por C1/C2; AC-01/03/05/06/07/08 afetados. |
| SDD-ESTADO-20261130 | 0 → 1 | I-01 (`sdd/project.md`) stale após atualizar o estado da auditoria; AC-01 afetado. |
| SDD-EVIDENCIA-20261128 | 1 → 1 | I-14 (`local-artifacts.md`) acrescentado aos stale; bytes atuais de I-63 (`sddtask.py`) mudaram. Ambos alterados na r4; os demais stale já existiam. |
| SDD-FECHAMENTO-20261128 | 1 → 1 | A camada r4 UNVERIFIED ainda não integrada tem 18 hashes de critérios ausentes em vez dos cinco inputs stale da r3. AC-10/18 foram explicitados e AC-16/17/18 acrescentados; a nova observação é necessária pelas correções C1/C2, não uma renovação da evidência antiga. Depois desta entrega o escritor integra, escreve os novos hashes e executa o gate. |
| SKILLS-CATALOGO-20261127 | 1 → 1 | Mesmo conjunto stale e mesmos ACs; bytes atuais de I-15 mudaram com `sddtask.py`. |
| SKILLS-TRIAGEM-20261128 | 1 → 1 | Saída idêntica. |

Os registros fechados alheios foram somente lidos. As diferenças são retomadas explícitas por materiais alterados, sem reescrita dos hashes históricos ou redução do critério de compatibilidade.

## Governança por versão (AC-10)

A fixture rejeita a declaração sem `--governance` (exit 1, bytes preservados, zero checks), roda cada um dos três checks uma vez com runner injetado na declaração autorizada (exit 0), e relê com zero subprocessos (exit 0). Não é execução dos três adaptadores reais.

`git archive 8b5f0b5` foi extraído integralmente em `/tmp/ec-f2-8b5f0b5-tq7yu639`, mantendo os registros históricos. Com [releitura.py](releitura.py), as três tasks GOV-CONTRATO, SKILLS-TRIAGEM e SDD-EVIDENCIA saíram 0 no archive e 1 no checkout atual, por drift. `subprocess.Popen` foi interditado durante cada `T.main close`; houve zero tentativas em cada versão e task. Resultados: [histórico](releitura-8b5f0b5.json), [atual final](releitura-atual.json). A coleta atual preliminar também foi preservada como diagnóstico, mas não sustenta o aceite final.

## Limites e pendências

Não houve falha de produto nos métodos executados. Duas tentativas iniciais do harness próprio falharam por configuração do probe (tag do temporário incorreta e fixture CLI sem declaração de layout); corrigidas no próprio harness e reexecutadas com exit 0. Não motivaram mudança da implementação.

As falhas de I/O e KeyboardInterrupt foram injetadas. Não foram ensaiados queda física do host, disco cheio real, ACL/xattr nem corrida probabilística. A troca de um arquivo não oferece transação global, autenticação ou CAS contra escritor não cooperante na janela entre comparação e replace; o limite está documentado. O modo 0444 não impede troca por quem tem permissão no diretório, conforme comportamento já reconhecido do helper. Interrupção dupla na reversão e interrupção durante checks não foram reensaiadas nesta revisão; não são promovidas a novas garantias.

Não se executaram downloads, commits, publicação, verificação completa ou reauditoria externa. A gravação de evidência no registro real e os checks canônicos reais da etapa 9 permanecem responsabilidade do escritor/orquestrador depois desta observação.
