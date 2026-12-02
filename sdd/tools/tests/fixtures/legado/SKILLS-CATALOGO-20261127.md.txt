# SKILLS-CATALOGO-20261127 — Compactar o catálogo de skills e corrigir o parser

- Data de abertura: 2026-11-27
- Rota: Completa — corrige verificação de governança e referências normativas, com risco para a integridade do catálogo
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — mudança de governança sem alteração de capacidade do produto
- Estado: concluída — auditoria independente pendente

## 1. Prompt

Pedido original (literal): "A task 1 já pode ir para o Codex."

### 1 - Objetivos

Compactar o catálogo de skills de sdd/workflow.md, corrigir o parser de exclusões de tools/governance/scripts/check-ox.py e corrigir referências normativas, sem mudar nenhum gate. Público: mantenedor e agentes do Ec. Insumos: sdd/workflow.md, sdd/constitution.md, AGENTS.md, tools/governance/scripts/check-ox.py e governance_support.py, tools/governance/tests/test_check_ox.py, docs/decisions/ADR-004-sdd-model.md.

### 2 - Requisitos

- R1 Catálogo: a seção "## Skills" agrupa as skills por área e pelas etapas em comum, com as exceções de etapa explícitas por skill. Cada uma das 67 skills mantém nome, etapas e gatilho de uso.
- R2 Parser: check-ox.py lê todos os nomes de "Fora do perfil", inclusive em linhas de continuação, e lê o formato agrupado. Mantém as falhas por duplicata, por skill instalada não mapeada e por skill mapeada não instalada.
- R3 Rotas: a regra `Risco novo reclassifica para a rota Completa` deixa de citar a GOV-03.
- R4 GOV-03: reconhece o AGENTS.md como entrada e como fonte operacional das permissões que exigem pedido explícito e do comando da `verificação completa`.
- R5 AGENTS.md, seção "Trabalho visual": um link para a RQ-01 da constituição no lugar dos três links repetidos.
- R6 Numeração: a constituição declara que IDs não são reaproveitados e que lacunas são permitidas.
- R7 GOV-01: um ADR novo (docs/decisions/ADR-005-*.md) registra a base normativa da inspeção de estudos externos: recriar a GOV-01 ou reatribuir a inspeção a um ID existente, com a alternativa descartada, o motivo e o gatilho de revisão. Depois disso, toda citação POL/GOV/RQ em tools/governance/ aponta para um ID presente na constituição. A checagem continua.

### 3 - Restrições

- NÃO mudar gates, rotas, estados de aceite, regras de evidência nem os comandos da etapa 9. O check-ox.py roda só como verificação desta task (AC-06). NÃO alterar a seção "Papel revisor visual": ela pertence à task REVISOR-VISUAL-20261127.
- NÃO adicionar nem remover skills. NÃO alterar .codex/skills/ nem ~/Projetos/ec-auditoria/.
- Arquivos permitidos: sdd/workflow.md, sdd/constitution.md, AGENTS.md, tools/governance/scripts/*.py, tools/governance/tests/*.py, docs/decisions/ADR-005-*.md, sdd/project.md, sdd/tasks/SKILLS-CATALOGO-20261127.md e sdd/tasks/SKILLS-CATALOGO-20261127/.
- Permissões: leitura, edição dos arquivos permitidos e comandos locais offline. Sem downloads, sem verificação completa, sem commit, tag ou push.
- Preservar as mudanças não commitadas do working tree (POL-05).

### 4 - Critérios de Aceitação

- AC-01: mapa de etapas preservado | método: antes da primeira edição, extrair a tabela atual (skill → etapas) para sdd/tasks/SKILLS-CATALOGO-20261127/catalogo-antes.json e, no fim, comparar com o parse do formato novo | esperado: 67 skills, 0 diferenças de etapa, 0 skills sem gatilho de uso
- AC-02: catálogo menor | método: contar as linhas do título "## Skills" até "## Agentes" | esperado: ≤ 45 (hoje são 80)
- AC-03: exclusões lidas | método: teste em test_check_ox.py que instala, numa raiz temporária, cada uma das 4 skills de "Fora do perfil" | esperado: 4 de 4 casos com "Excluded skill installed: <nome>"
- AC-04: contraprova do parser | método: rodar os testes do AC-03 contra a cópia de check-ox.py anterior à task, guardada em sdd/tasks/SKILLS-CATALOGO-20261127/ | esperado: code-knowledge-graph-engineering e iced-engineering não detectadas, e o teste falha
- AC-05: demais falhas do mapa | método: testes com nomes agrupados, duplicata, skill instalada não mapeada e skill mapeada não instalada | esperado: cada caso produz a sua falha; um catálogo agrupado válido produz 0 falhas
- AC-06: árvore real | método: `python3 tools/governance/scripts/check-ox.py --root .` | esperado: exit 0
- AC-07: referências | método: inspeção de sdd/workflow.md#rotas, da GOV-03, da regra de numeração e de AGENTS.md#trabalho-visual | esperado: R3 a R6 atendidos; AGENTS.md#trabalho-visual com 1 link e 0 ocorrências de DESIGN.md, EC-REGRAS-DE-DESIGN ou EC-REGRAS-CRIACAO
- AC-08: GOV-01 | método: listar os IDs POL/GOV/RQ citados em tools/governance/, comparar com os IDs da constituição e rodar o teste que planta um estudo externo | esperado: 0 IDs ausentes; ADR com decisão, alternativa e gatilho de revisão; estudo plantado ainda detectado
- AC-09: gates de governança | método: `python3 sdd/tools/validate.py --root .` e `python3 tools/governance/scripts/run-tests.py` | esperado: exit 0 nos dois, com ≥ 288 testes (o baseline)
- AC-10: escopo | método: lista de sha256 de todos os arquivos do working tree no início da task (sdd/tasks/SKILLS-CATALOGO-20261127/arvore-antes.txt) comparada com a do fim | esperado: diferenças só em arquivos permitidos

### 5 - Entrega

- Arquivos e saídas: os permitidos nas restrições, mais o registro sdd/tasks/SKILLS-CATALOGO-20261127.md.
- Regra de conclusão: a task está concluída quando AC-01 a AC-10 estiverem APPROVED ou NOT APPLICABLE e a seção 9 estiver preenchida. Ela segue sozinha para a auditoria independente. Commit só com parecer aprovado e pedido explícito.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: SUPOSIÇÃO: o inventário do AC-10 cobre todos os caminhos rastreados ou não rastreados e não ignorados pelo Git, inclusive ausências, modos e links simbólicos. O conjunto de caminhos é o do checkout observado, com HEAD `0dd3fc6` e alterações preexistentes.

## 3. Especificação

Motivação: compactar a consulta ao catálogo sem perder seus contratos e corrigir a falsa cobertura das exclusões. Atores: mantenedor, agentes e verificadores de governança. Cenário normal: catálogo agrupado com inventário equivalente. Spec viva: NOT APPLICABLE — governança sem alteração de capacidade do produto, conforme ADR-004.

- REQ-01: preservar os 67 nomes, etapas e gatilhos, agrupando o catálogo em até 45 linhas.
- REQ-02: interpretar nomes agrupados e todo o parágrafo de exclusões, mantendo diagnósticos anteriores e demonstrando sensibilidade à regressão.
- REQ-03: cumprir R3–R6 sem alterar gates, permissões efetivas ou seções protegidas.
- REQ-04: restaurar a GOV-01 com ADR e escopo correspondente à inspeção existente, mantendo a detecção de estudos externos.
- REQ-05: passar na árvore real e nos dois checks de governança, preservando o baseline de pelo menos 288 testes.
- REQ-06: preservar alterações preexistentes e restringir diferenças aos caminhos autorizados.
- AC-01 → REQ-01
- AC-02 → REQ-01
- AC-03 → REQ-02
- AC-04 → REQ-02
- AC-05 → REQ-02
- AC-06 → REQ-05
- AC-07 → REQ-03
- AC-08 → REQ-04
- AC-09 → REQ-05
- AC-10 → REQ-06

Cenários rejeitados: exclusão instalada, duplicata ou skill órfã → diagnóstico; alteração de etapa/gatilho, estudo externo detectável ou mudança fora do escopo → falha de aceite.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-03, REQ-04, REQ-06 | Catálogo agrupado no workflow, referências canônicas corrigidas e GOV-01 restaurada por ADR-005, preservando trechos protegidos e bases observadas. | Resumir gatilhos perderia contratos; mover catálogo criaria outra autoridade; reatribuir GOV-01 a GOV-04 confundiria inspeção de estudos com catálogo. |
| D-02 | REQ-01, REQ-02, REQ-04, REQ-05, REQ-06 | Parser compatível com tabela antiga e agrupada; exclusões por parágrafo; fixtures isoladas, contraprova com original preservado e oráculos específicos reproduzíveis. | Regex de uma linha mantém a falha; parser Markdown genérico adiciona dependência; comparar só pelo parser novo seria circular. |

Contrato compartilhado: tabela com colunas `Skill`, `Área`, `Etapa`, `Usar quando`. A célula Skill contém apenas nomes em crases separados por `<br>`. Etapa declara etapas comuns e exceções por nome, como `4, 7; exceções:` seguido de nome em crases e `: 4`. Usar quando associa cada nome em crases, `: ` e seu gatilho original, separado por `<br>`. O parser de produção extrai nomes só da coluna Skill; o oráculo independente interpreta etapas e gatilhos.

A GOV-01 mantém a responsabilidade já citada pelo scanner; não se presume antiga regra homônima no Ec. O ADR limita a norma às superfícies, identificadores e fingerprints existentes, inclusive arquivos compactados, e preserva POL-07.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Registra o prompt aprovado, os dez critérios e os limites de execução. |
| `.codex/skills/software-design/SKILL.md` | planejador, implementador parser e verificador, etapas 3–8 | Mudança local do parser, consumidores e compatibilidade antiga. |
| `.codex/skills/software-testing/SKILL.md` | planejador, implementador parser e verificador, etapas 3–8 | Fixtures, partições, contraprova e oráculo independente; verificador também leu references/case-design.md. |
| `.codex/skills/technical-documentation/SKILL.md` | planejador, orquestrador, implementador documental e verificador, etapas 3–8 | Fonte canônica, gatilhos preservados e distinção entre histórico e norma vigente. |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | planejador, orquestrador, implementadores e verificador, etapas 3–8 | Bases observadas, escrita disjunta, conflitos e escopo; planejador e verificador também leram references/file-operations.md. |

ADR: `docs/decisions/ADR-005-inspecao-estudos-externos.md` — base normativa da inspeção preservada.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | Implementador documental: sdd/workflow.md, sdd/constitution.md, AGENTS.md, docs/decisions/ADR-005-inspecao-estudos-externos.md, sdd/project.md | — | AC-01, AC-02, AC-07, AC-08, AC-10: comparação independente, contagem, inspeção normativa e manifesto | 67 contratos preservados; ≤45 linhas; R3–R7 atendidos; etapa 9 e papel revisor visual idênticos à base | `technical-documentation`, `workspace-integrity-engineering` |
| T-02 | D-02 | Implementador parser: tools/governance/scripts/check-ox.py, tools/governance/tests/test_check_ox.py, oráculos novos em sdd/tasks/SKILLS-CATALOGO-20261127/; governance_support.py só com necessidade demonstrada | T-01 apenas para integração final; fixtures independentes | AC-01, AC-03, AC-04, AC-05, AC-06, AC-08, AC-09, AC-10: regressões, contraprova, árvore real, checks e manifesto | Parser e regressões passam; parser anterior falha pelas duas exclusões omitidas; checks passam; nenhuma diferença proibida | `software-design`, `software-testing`, `workspace-integrity-engineering` |

Escritor único do registro: orquestrador. Os três artefatos iniciais permanecem imutáveis. Manifesto final enumera a união de caminhos iniciais e `git ls-files --cached --others --exclude-standard -z`, usando lstat, tipo/modo/hash/ausência e caminho JSON. O hash do symlink usa o destino nominal sem segui-lo. O oráculo deve rejeitar mudanças não permitidas, inclusive criação, remoção e modo, e testar nomes com espaço e symlinks. Artefatos citados têm até 1 MiB.

## 6. Coerência

Matriz: `python3 sdd/tools/validate.py --root . --task SKILLS-CATALOGO-20261127 --matrix`, exit 0. Seis REQs derivados, duas decisões e dois itens, sem órfãos. Execução pelo orquestrador após incorporar o plano do ec_planejador.

Conflitos com POL/GOV/RQ: nenhum identificado. Alteração normativa segue o ADR solicitado; spec viva não se aplica ao recorte de governança. A tarefa não cria ou altera layout de produto.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | sdd/workflow.md, sdd/constitution.md, AGENTS.md, docs/decisions/ADR-005-inspecao-estudos-externos.md | Checks locais do implementador: equivalência de contratos; comparação fora Skills; etapa 9/revisor visual; referências normativas e links | 0 | 67 contratos exatos, 23 grupos/36 linhas, 0 IDs ausentes; restante do workflow preservado salvo R3. sdd/project.md sem mudança: nenhuma capacidade, stack ou estado do produto mudou. Verificação independente e oráculos reproduzíveis seguem na etapa 8. |
| T-02 | tools/governance/scripts/check-ox.py, tools/governance/tests/test_check_ox.py, oraculos.py, test_oraculos.py, secoes-protegidas-antes.json e logs sob sdd/tasks/SKILLS-CATALOGO-20261127/ | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/test_oraculos.py`; `python3 -B -m unittest discover -s tools/governance/tests -p test_check_ox.py`; oraculos.py catalogo/referencias/protegidas/contraprova/escopo; check-ox real; validate e run-tests | 0 | 16 testes do oráculo, 22 test_check_ox; 298 testes globais; contraprova wrapper exit 0 com filho exit 1 esperado e exatamente duas falhas. Logs t02-oraculos.log e t02-governanca.log. governance_support.py não precisou mudar. |

Falhas e tentativas abandonadas: preflight do template ainda incompleto teve exit 1 por placeholders; planejador observou 23 falhas antes da incorporação do plano. As expressões literais da seção 1 sobre rota Completa e verificação completa receberam crases para evitar falso positivo lexical, sem alterar critérios.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/workflow.md` | material | `83a2225075f9e655f91a7659296330b807f4873396c50e7f4bdaf800c494807a` |
| I-02 | `sdd/constitution.md` | material | `b9264ac57081516e1cbda014b834b2e2e5e58e2cddc241be024d6ebb535f3c38` |
| I-03 | `AGENTS.md` | material | `6b5fa77e90efdf74b9f8561cbe8275044c1a2e7b86e144c868dd8f8af69ec89b` |
| I-04 | `docs/decisions/ADR-005-inspecao-estudos-externos.md` | material | `c80f894b26f46cf865fa5b98798191b3ce33bbc4b879557bd44a37c5290900dd` |
| I-05 | `tools/governance/scripts/check-ox.py` | material | `21341c6e519f575f58ee0f807eb5a18de0239bc12b641abc1a843a1e95465124` |
| I-06 | `tools/governance/scripts/governance_support.py` | configuração | `3b104bff72c0a367b0893b512d42d8ff7027f292b131b401b208fe88812fd058` |
| I-07 | `tools/governance/tests/test_check_ox.py` | oráculo | `7e3751cd43921dac79b80225a6a750eb7730972037da38139714fc44743ac275` |
| I-08 | `sdd/tasks/SKILLS-CATALOGO-20261127/catalogo-antes.json` | oráculo | `ed6f8f8871e8f03a6bb98b41e29e181dd18ff4be284a6d82390ab1e7c3db3f55` |
| I-09 | `sdd/tasks/SKILLS-CATALOGO-20261127/check-ox-antes.py.txt` | material | `a7dfbe0d7571dbde89626a6fe867ddff905ee4dad71f313d86563e9f27bd6604` |
| I-10 | `sdd/tasks/SKILLS-CATALOGO-20261127/arvore-antes.txt` | oráculo | `cb18ec5d2f72b6d6c61f427e120307487eba4197e23594f39409d1de493cd0fc` |
| I-11 | `sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py` | oráculo | `943f25685645fd34716fe06eb3166c83054de573d81c5a0d26612b2606345cd4` |
| I-12 | `sdd/tasks/SKILLS-CATALOGO-20261127/test_oraculos.py` | oráculo | `f0a68cb295af06916dd35159da2ea62b3932014db9eccd2ef09805ac2efa1e03` |
| I-13 | `sdd/tasks/SKILLS-CATALOGO-20261127/secoes-protegidas-antes.json` | oráculo | `f960c227800c883cb2292b7d31a13aecba2db8e19b74380d0ee08cff09457a4f` |
| I-14 | `tools/governance/config/external-fingerprints.json` | configuração | `cddcb9daf085248770609c711b4bb2bcb090b7a1a17240482957872ada243058` |
| I-15 | `sdd/tools/sddtask.py` | configuração | `09b626af60d3ecf77153016eb03093c3ea2595f690b613bd7f0d9551292563e2` |
| I-16 | `sdd/tools/validate.py` | oráculo | `3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503` |
| I-17 | `tools/governance/scripts/run-tests.py` | oráculo | `09237a3b7b6b22a29ef334f69c96ab9caa82ee9cf64adddc7ec79e9c189e7375` |
| I-18 | `sdd/tasks/SKILLS-CATALOGO-20261127/verificacao-focada.log` | material | `f1ea572e932936812f32608555c39b438240d1cb1e789bb6532be304bc54058d` |
| I-19 | `sdd/tasks/SKILLS-CATALOGO-20261127/verificacao-bases.log` | material | `d138e651a38953668c7b323230a062cbb53a7403b4ca6b7f0f9949e0d9027c31` |
| I-20 | `sdd/tasks/SKILLS-CATALOGO-20261127/verificacao-global.log` | material | `f5fa178fef1d3e1b19f94ecab7cbb713efcc8d22c139dcdf174d4233c1f04bfb` |
| I-21 | `sdd/tasks/SKILLS-CATALOGO-20261127/verificacao-escopo-final.log` | material | `4233683c0968a030eed87ceaf2be723d69936b4e9c46b4c022175e4abcf05401` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `2de0856a288bdf02cc18d5b77cf8dbaa882e67a2f2bdd1f50dd5dfc96b01d93e` | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py catalogo`; extração própria da tabela antiga pelo verificador | I-01, I-08, I-11, I-12, I-18, I-19 | Exit 0; 67 contratos, zero diferenças de etapas ou gatilhos e nenhum gatilho ausente | APPROVED |
| AC-02 | `c9277e62b3555a40147610a64a21423d7a932af8d670868f7dfb41ad34b6ad5a` | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py catalogo` | I-01, I-11, I-18 | Exit 0; seção com 36 linhas, incluindo o título Skills e excluindo Agentes; limite 45 | APPROVED |
| AC-03 | `fce21b51ba4193fb455501ebf32ef5a7ed47bf99f494d6e8d66138ef106c79d0` | Quatro testes `ExcludedSkillTests.test_*_excluded` na suíte focada `python3 -B -m unittest discover -s tools/governance/tests -p test_check_ox.py` | I-05, I-06, I-07, I-15, I-18 | Exit 0; 4/4 exclusões diagnosticadas com a mensagem esperada | APPROVED |
| AC-04 | `a49170cbe0aad5e89465aab1fb8ad6809787af079de2aac31d585761d885d076` | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py contraprova`; CHECK_OX_SUBJECT seleciona a cópia anterior para os mesmos quatro testes | I-09, I-06, I-07, I-11, I-15, I-18, I-19 | Wrapper exit 0; filho exit 1 com exatamente duas falhas pela ausência de diagnóstico: code-knowledge-graph-engineering e iced-engineering | APPROVED |
| AC-05 | `f9ee85f037fb8a7713cbc8b385d80dfa7ee29f803fceb704b6e33feda1fd316a` | `python3 -B -m unittest discover -s tools/governance/tests -p test_check_ox.py` | I-05, I-06, I-07, I-15, I-18 | 22 testes, exit 0; grupo válido, nomes só em Skill, duplicatas internas/entre linhas, órfãos e limites de parágrafo/seção exercitados | APPROVED |
| AC-06 | `1e0ce251738927e97aa006be3415dbd54df1964547660e758b84297db5409cb1` | `python3 tools/governance/scripts/check-ox.py --root .` | I-01, I-02, I-03, I-04, I-05, I-06, I-14, I-15, I-16, I-20, I-21 | Exit 0 no checkout observado; nenhum aceite de produto é inferido | APPROVED |
| AC-07 | `dde202b5ef3120289d669774a5ad35e74976fd9c9d2b02803fbf62e6362bb8ee` | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py referencias` e inspeção semântica independente; `oraculos.py protegidas` | I-01, I-02, I-03, I-11, I-13, I-18, I-19 | R3–R6 atendidos; trabalho visual com 1 link à RQ-01 e zero referências repetidas proibidas; fora Skills somente R3 mudou | APPROVED |
| AC-08 | `a5f245842d84ed276cfeabcf9ce078ab1d62b20efeb0a8e497ba393106a56eb4` | `oraculos.py referencias`; inspeção semântica do ADR; testes de estudo plantado em arquivo e ZIP, nome proibido e membro inseguro | I-02, I-04, I-05, I-06, I-07, I-11, I-14, I-18 | Zero IDs ausentes; decisão, alternativa, motivo e gatilho presentes; estudo plantado continua detectado; alcance limitado ao scanner existente | APPROVED |
| AC-09 | `f7d2a88846cd0beb4219cd6e9a0fe413244a46e9aac31190d29cd79d932462ab` | `python3 sdd/tools/validate.py --root .` e `python3 tools/governance/scripts/run-tests.py` | I-05, I-07, I-10, I-15, I-16, I-17, I-20, I-21 | Ambos exit 0; 298 testes, acima do baseline 288 | APPROVED |
| AC-10 | `c98c8425871f5053a998aeec6b0cb0f6d51f897169fe54ce4c9b2b694d4aa860` | `python3 -B sdd/tasks/SKILLS-CATALOGO-20261127/oraculos.py escopo` e inventário independente do verificador; fixtures `test_oraculos.py` | I-10, I-11, I-12, I-19, I-21 | Exit 0; 3861 caminhos iniciais, 3875 na união, 19 diferenças permitidas e zero proibidas na observação final do verificador | APPROVED |

Contexto do validador: independente — perfil ec_verificador, contexto novo sem histórico herdado, separado dos dois implementadores. Todos os ACs receberam APPROVED; nenhum resultado declarado pelo implementador foi usado como oráculo. Revisão visual NOT APPLICABLE — nenhuma alteração de layout do produto; a seção Papel revisor visual permaneceu idêntica.

Proveniência: os três artefatos iniciais coincidem byte a byte com a captura anterior à primeira edição em /tmp/ec-skills-catalogo-3b5c78_r/. O verificador extraiu novamente os 67 contratos do workflow antigo, conferiu o manifesto das seções protegidas e comparou diretamente o restante do workflow. I-18 contém comandos e resultados focados; I-19 registra a conferência das bases; I-20 contém comandos e resultados globais; I-21 é a saída derivada do comando de escopo acima. Todos os artefatos têm menos de 1 MiB.

Limites: inventário sequencial, sem snapshot atômico, de arquivos rastreados e não ignorados; arquivos ignorados ficam fora. Mudanças posteriores no registro e nos logs de fechamento são permitidas pelo escopo e serão conferidas novamente no fechamento. A inspeção de estudos não promete detectar toda ofuscação; testes de catálogo cobrem o formato contratado, não Markdown arbitrário. Os 16 testes dos oráculos passaram, cobrindo mutações de etapa/gatilho, ausência/duplicação, fronteiras da allowlist, criação/remoção, modo/tipo, symlink nominal e caminhos com espaços/quebra de linha.

## 9. Fechamento

- Documentação: sdd/workflow.md, sdd/constitution.md, AGENTS.md e docs/decisions/ADR-005-inspecao-estudos-externos.md atualizados em T-01.
- `sdd/project.md`: sem mudança — a task corrige governança e não altera capacidade, stack ou estado do produto.
- Inputs da seção 8 alterados no fechamento: nenhum. `sddtask.py evidence --write` preencheu 31 células por ferramenta; `python3 sdd/tools/sddtask.py evidence --task SKILLS-CATALOGO-20261127 --check --require-all` teve exit 0, com zero problemas nas 31 verificações.
- Checks de governança: `python3 sdd/tools/validate.py --root .`, exit 0 (2 tasks, 2 specs); `python3 tools/governance/scripts/run-tests.py`, exit 0 (298 testes), repetidos após o aceite da etapa 8. Saídas em sdd/tasks/SKILLS-CATALOGO-20261127/fechamento-validate.log e fechamento-tests.log. `oraculos.py escopo` no fechamento: exit 0, 3861 caminhos iniciais, 3879 na união, 23 diferenças permitidas e zero proibidas (fechamento-escopo.log). A conferência final dos 31 fingerprints teve exit 0; o check-ox permaneceu apenas método do AC-06. Nenhum artefato excede 1 MiB.
- Pendências: auditoria independente externa pelo mantenedor; o executor não prepara seu pacote. Commit somente depois do parecer previsto e de pedido explícito. Task REVISOR-VISUAL-20261127 fora desta execução, a iniciar só após o commit auditado desta task.
- Estado final: concluída — AC-01 a AC-10 APPROVED, sem pendência de implementação. Etapas 0–9 contabilizadas; nenhuma delegação permanece ativa. Sem download, verificação completa, commit, tag, push ou publicação.
