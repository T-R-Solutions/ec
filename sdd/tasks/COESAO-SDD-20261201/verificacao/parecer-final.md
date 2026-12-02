# Parecer independente — COESAO-SDD-20261201

Data: 2026-12-01. Verificador: contexto `/root/coesao/verificacao`, independente dos
implementadores. Resultado local: **AC-01 a AC-05 APPROVED**, sem achado material aberto.
Este parecer é a observação da etapa 8, passo 1; não é auditoria externa nem fechamento.

## Método e escopo

Foram lidos constituição, project, workflow/papel verificador, registro da task e
planejamento acordado. Skills efetivamente lidas: `software-testing`, `cli-engineering`
e `technical-documentation`. Documentos finais foram confrontados com a base r1,
consumidores, parser real, casos derivados dos requisitos e fontes históricas.
Não foram editados implementação, critérios, registro ou entradas do gate.

Impacto de layout confirmado como não: CLI de terminal, governança e Markdown; nenhum
componente, estilo, token ou resultado renderizado do produto foi alterado. A tabela do
pacote visual descreve operação futura; não constitui sessão visual executada.

## Observações por critério

| AC | Método executado | Materiais julgados | Oráculos | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | Comparação semântica das autoridades, extração da convenção e sete testes de contratos | AGENTS.md; sdd/constitution.md; sdd/workflow.md; sdd/specs/README.md; sdd/procedures/commits.md; .codex/skills/commit-governance/SKILL.md; ADR-007 | REQ-01/D-01, regras preservadas na base e test_instruction_contracts.py | Constituição prevalece; AGENTS recebe atribuição de permissões; Consulta termina sem edição/registro/prompt obrigatório; spec condicionada a capacidade duradoura; política Ec de commits preservada em procedimento local e skill ensina método | APPROVED |
| AC-02 | Medição contra manifesto r1; comparação dos trechos extraídos; 16 mutações, quatro testes de repetição, 47 de closure, 26 de evidência e dez de gate visual | workflow; procedures/task-lifecycle.md, evidence-and-closure.md e visual-review.md; specs/fechamento-por-inventario.md; guia visual; base-r1.json | REQ-02/D-02; documentos da base; test_contract_mutations.py, test_rule_text_repetition.py, test_closure.py, test_evidence_diagnostics.py e test_visual_gate.py; documental-probe.py | Workflow 41.186 → 30.609 bytes, redução 10.577 (25,7%); gates de fechamento, inventário, reobservação, cinco estados, qualificação, isolamento e auditoria preservados; fontes de detalhe vinculadas; mutações rejeitadas pelos checks | APPROVED |
| AC-03 | Inspeção cruzada mapa/description, sete casos de seleção e fechamento de dependências; 13 testes do mapa; links locais | workflow#skills; skills alteradas; design-review e referências review-method, layout-core, visual-capture-evidence e test-evidence-and-reporting; procedures/visual-review.md | REQ-03/D-03; descriptions/métodos específicos; test_skill_map_contract.py e documental-probe.py | Rótulo de senha/log local não basta para especialidade; bypass/correlação/chunks ativam os métodos pertinentes; CSS local e token compartilhado distinguem responsabilidades; referências não selecionam skills hospedeiras; seis referências do pacote têm origem/destino, versão e condição, sem abrir checkout ao revisor | APPROVED |
| AC-04 | Testes, sonda própria, uso real e strace; reobservação da spec e procedimento finais | sddtask.py; task_view.py; spec visao-de-retomada.md; procedures/task-lifecycle.md#consulta-da-camada-ativa; project#comandos; PILOTO-FLUXO-SDD-20261128 | REQ-04/D-04 e contrato original; test_task_view.py, test_sddtask.py, ac04-probe.py e leitura manual do registro real | Revisão, origem, herança, estado, frescor e pendências ativos exibidos; nenhum write/check/rede observado; sucesso 0 e erro 2 somente stderr; comando e schema documentados coincidem com execução | APPROVED |
| AC-05 | Recontagem da população; conferência de métricas históricas; leitura de fontes E0–E8; sondagem de presença do host; delimitação da observação recebida | docs/development/coesao-sdd-operacao.md; project; observacao-local.txt; observacao-visual.txt; metricas-casos.json do piloto; trechos literais do kit retidos neste diretório | REQ-05/D-05; registros rastreados do universo definido; metricas-casos.json/resumo.md.txt; ac05-probe.py; README e plano locais do kit | Cinco Locais, quatro concluídas/uma incompleta, 14 ACs e 80–228 linhas conferidos; cinco variantes do piloto conferem, sem inferência causal de ganho; cinco caminhos operacionais ausentes; responsáveis/pré-requisitos E0–E8 e prazo ainda não observado explícitos; AC-06 visual continua UNVERIFIED | APPROVED |

O detalhamento de AC-04 e dos seis ACs da spec está em `ac04-parecer.md`; todos os
seis são sustentados como APPROVED. A reobservação documental final confirmou sintaxe,
exits, campos do JSON, origem herdada e ausência de concessão de aceite pela leitura.

Casos semânticos de AC-03, aplicados por inspeção, não por um classificador automatizado:
rótulo/mapeamento de senha → sem especialidade de segurança; bypass entre projetos →
application-security; texto de log/defeito direto → sem diagnóstico/chunks; sinais de
tentativas divergentes → observability; gaps/redação entre chunks → cicd-logs; mínimo
intrínseco de Grid local → CSS; altura por token compartilhado → design-system.
As decisões concordam com mapa e descriptions. O pacote não exige abrir fontes vedadas:
coordenação resolve cópias e mapa antes da sessão, mantendo bytes e allowlist.

## Comandos observados

Todos os comandos partiram da raiz Ec e terminaram com exit 0 na rodada final:

| Comando | Resultado | Log |
|---|---|---|
| `python3 -B -m unittest discover -s tools/governance/tests -p test_instruction_contracts.py -v` | 7 testes | ac01-contracts.log |
| `python3 -B -m unittest discover -s tools/governance/tests -p test_rule_text_repetition.py -v` | 4 testes | ac02-repetition.log |
| `python3 -B -m unittest discover -s tools/governance/tests -p test_contract_mutations.py -v` | 16 testes | ac02-mutations.log |
| `python3 -B -m unittest discover -s tools/governance/tests -p test_skill_map_contract.py -v` | 13 testes | ac03-skill-map.log |
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_closure.py -v` | 47 testes | ac02-closure.log |
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_evidence_diagnostics.py -v` | 26 testes | ac02-evidence.log |
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_visual_gate.py -v` | 10 testes | ac02-visual-gate.log |
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_task_view.py -v` | 19 testes | ac04-tests-view.log |
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_sddtask.py -v` | 47 testes | ac04-tests-parser.log |
| `python3 -B sdd/tasks/COESAO-SDD-20261201/verificacao/documental-probe.py` | bytes, 180 links/âncoras e sensibilidade da fixture | documental-probe.log |
| `python3 -B sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-probe.py` | cenários compostos e registro real | ac04-probe.log |
| `python3 -B sdd/tasks/COESAO-SDD-20261201/verificacao/ac05-probe.py` | população, métricas, host e cópias | ac05-probe.log |
| `strace -f -e trace=file,process,network -o sdd/tasks/COESAO-SDD-20261201/verificacao/ac04-strace.log python3 sdd/tools/sddtask.py view --task PILOTO-FLUXO-SDD-20261128 --json` | somente leitura; sem processo adicional/rede | ac04-strace.log e ac04-real-piloto.json |
| `git diff --check` | sem erro de whitespace | exit observado na ferramenta |

São 189 testes focados distintos. Na sonda de sensibilidade, a falha unitária impressa é
deliberada e exigida: desabilitar o normalizador somente em memória deve fazer a nova
fixture falhar por asserção. A sonda sai 0 ao observar essa rejeição.

## Achados corrigidos e retenção

A primeira execução de `test_contract_mutations.py` falhou em m12/m16 antes de mutar:
os alvos textuais incluíam conectores/quebras de linha alterados. A implementação atual
muta os tokens no corpo da etapa 8 e remove o comando exato da etapa 9; 16/16 passaram
na reexecução independente. A saída anterior foi preservada em `ac02-mutations-primeira.log`.

O exemplo 6 do ciclo de task apontava “procedimento acima” após ser movido; agora tem
link direto à retomada protegida. O relatório operacional agora distingue HEAD externo
de bytes locais alterados/não rastreados e distingue suíte unitária offline de ensaios
operacionais. Esses ajustes foram reobservados.

Trocar a asserção de repetição incidental do checkout por fixture explícita é justificado:
a mudança editorial removeu a coincidência anterior. O teste ainda exige que texto bruto
repetido seja detectado e referências inline normalizadas sejam aceitas. Uma contraprova
própria desabilitando o normalizador fez o teste falhar, sem mudar o checkout.

## Origem das fontes externas e limites

`kit-readme-status.md.txt` é cópia literal do início de
`/home/rodrigo/Projetos/ec-auditoria/revisor-visual/README.md`, até antes de `## Uso`.
`kit-plano-etapas.md.txt` é cópia literal das seções 3–5 de
`/home/rodrigo/Projetos/ec-auditoria/planos/revisor-visual.md`. Foram lidas da árvore
local em 2026-12-01 e conferidas novamente pela sonda. `revisor-visual/` é untracked;
nenhum commit é atribuído a esses bytes. O escritor deve calcular os digests das cópias
pela ferramenta canônica e registrar sua origem como árvore local.

Os 86 testes/16,270 s do kit são observação recebida da raiz em `observacao-visual.txt`;
o verificador não a transformou em nova execução, sessão real ou qualificação.
As condições do plano operacional foram conferidas contra fontes retidas e contrato
do mecanismo, sem executar E0–E8, usar rede/API ou instalar ferramentas.

A evidência local sustenta os cinco critérios desta task. Auditoria externa, nova mudança
representativa com orquestrador normal e sessão visual real continuam pendentes nos seus
registros. Não houve suíte do produto, verificação completa, downloads, commit/publicação
ou novo runner global. O escritor exclusivo integra as observações, calcula/confere os
hashes e executa os gates de fechamento; nenhuma dessas etapas foi substituída aqui.
