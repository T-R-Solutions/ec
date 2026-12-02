# Verificação independente — AC-04

Data: 2026-12-01. Contexto independente `/root/coesao/verificacao`.

## Escopo e método

Inspeção de `sdd/tools/sddtask.py`, `sdd/tools/task_view.py` e
`sdd/tools/tests/test_task_view.py`, contra REQ-04/D-04 da task e o contrato
do planejamento `/tmp/coesao-plano.md`. Confronto adicional com os seis
critérios de `sdd/specs/visao-de-retomada.md`.

Skills lidas: `software-testing`, `cli-engineering` e
`technical-documentation`. As autoridades lidas foram constituição, project,
workflow (incluindo papel verificador) e o registro da task. Não houve edição
de implementação, critério, registro ou entrada do gate.

Impacto de layout conferido: não. O delta examinado é CLI Python e documentação
Markdown de governança; não cria nem altera componente, estilo ou token do
produto. Saída de terminal foi observada como contrato CLI.

## Observação

| AC | Método | Material | Oráculo | Resultado | Estado |
|---|---|---|---|---|---|
| Task AC-04 | Inspeção de responsabilidades, 19 testes view, 47 testes parser, sonda independente e CLI real sob strace | sddtask.py, task_view.py, test_task_view.py, test_sddtask.py, registro PILOTO-FLUXO-SDD-20261128 e logs deste diretório | REQ-04/D-04 e contrato acordado no planejamento; expectativas independentes na sonda | Camada r3 do registro real, quatro ACs, AC-04 da r3, AC-03 herdado e pendências da seção 9 da r3 exibidos; estado registrado separado do frescor; leituras concluídas saem 0; erros saem 2 somente em stderr; nenhuma escrita, check, subprocesso adicional ou rede observados | APPROVED |

O material implementado reutiliza `parse`, `effective_observations`, `freshness`,
`evidence_problems` e `dependents`. A apresentação não implementa outra gramática
do registro nem chama fechamento/validação. O import da apresentação desabilita
bytecode antes de carregar o módulo. O rastreamento real mostrou apenas o exec
inicial de Python, nenhum `open` para escrita, mkdir/rename/unlink, socket ou
conexão. A comparação da árvore da fixture também preservou bytes e modos.

| AC da spec | Evidência observada | Estado recomendado |
|---|---|---|
| AC-01 | Revisões substituem somente AC próprio; cercas, comentários e tabelas obsoletas não substituem observações; parser existente usado | APPROVED |
| AC-02 | Origem inicial, r2 e herdada; revisão declarada divergente sinalizada; uso real r3 confere contra linhas do registro | APPROVED |
| AC-03 | Critério e input atuais, alterados, ausentes e derivada repetida; alteração fora do trecho afeta só consumidor do arquivo inteiro; estado registrado preservado | APPROVED |
| AC-04 | Pergunta Q-9, AC sem observação, estado não aceito e dependentes aparecem; pendências mantêm exit 0 | APPROVED |
| AC-05 | JSON UTF-8 schema_version 1 e campos documentados; saída humana inclui origem, resultado e pendências; controles de terminal escapados | APPROVED |
| AC-06 | Snapshot da fixture, comando citado sem execução, strace no registro real, erros de argumento/alvo/UTF-8 e ausência de cabeçalho | APPROVED |

## Comandos e resultados

- `python3 -B -m unittest discover -s sdd/tools/tests -p test_task_view.py -v`: exit 0, 19 testes; `ac04-tests-view.log`.
- `python3 -B -m unittest discover -s sdd/tools/tests -p test_sddtask.py -v`: exit 0, 47 testes; `ac04-tests-parser.log`.
- `python3 -B sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-probe.py`: exit 0; `ac04-probe.log`.
- `strace -f -e trace=file,process,network -o sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-strace.log python3 sdd/tools/sddtask.py view --task PILOTO-FLUXO-SDD-20261128 --json`: exit 0; JSON em `ac04-real-piloto.json`.
- Saída humana sobre PILOTO em `ac04-real-piloto.txt`.

Na preparação da sonda independente, a primeira execução tinha duas tabelas sem
linha vazia, lidas como uma tabela pelo parser vigente; corrigida a fixture.
A segunda execução esperava só a derivada como causa de ausência, mas o contrato
canônico inclui também sua dependência; a asserção foi ajustada para exigir os
dois ACs afetados e suas causas relevantes sem impor exclusividade. Esses erros
de harness não são falhas do produto. A execução final passou integralmente.

## Limites

A observação prova os cenários executados e o processo Linux rastreado, sem
pretender prova universal de ausência de falhas. A documentação operacional ainda
estava em edição durante esta rodada e será confrontada na verificação documental
final. Não houve rede, download, commit, suíte do produto ou runner global.
O escritor exclusivo deve vincular materiais e oráculos finais pela ferramenta
de evidência; este parecer não grava hashes nem concede fechamento.

## Complemento após estabilização documental

A spec, `sdd/procedures/task-lifecycle.md#consulta-da-camada-ativa` e a entrada de
comandos de `sdd/project.md` foram reobservadas em 2026-12-01. Sintaxe, campos,
schema_version 1, exits e limites de somente leitura concordam com a execução
real registrada. A limitação documental anterior foi resolvida. AC-04 da task
e os seis ACs da spec permanecem APPROVED; o parecer integrado está em
`parecer-final.md` neste diretório.
