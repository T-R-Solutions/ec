# COTA-AUTOMACAO-20261205 — Recuperação da cota e conclusão da automação

- Data de abertura: 2026-12-05
- Rota: Completa — armazenamento, recuperação e integridade dos resultados exigem decisão material
- Revisão atual: r1
- Impacto de layout: não — supervisor, armazenamento temporário e verificações CLI sem mudança de tela
- ACs visuais: nenhum
- Spec(s): `sdd/specs/validacao-independente-codex.md` e `sdd/specs/codeql-occurrence-reviews.md` — retomada e vínculo de revisão dos scanners; demais reparos são operacionais
- Estado: concluída
- Base de governança: `sdd/tasks/COTA-AUTOMACAO-20261205/base-r1.json` | SHA-256: `7e7126017a072bc6091ddf345924acbd22368f37454c81101fbc827408e392aa`

## 1. Prompt

Pedido original (literal) — “É a terceira vez que inicio uma task para corrigir os erros. Corrija tudo”. O usuário forneceu a saída de `scripts/automate.sh run --scope complete`, run `Wc1Esbpg`, com `cat: erro de escrita: Cota da disco excedida` em `agent:coverage` e erro 122 na finalização. Os logs e o workspace preservados são os insumos operacionais.

### 1 - Objetivos

Restabelecer a execução da automação do Ec até seu resultado final e corrigir as falhas verificáveis de armazenamento e finalização, preservando as alterações e evidências existentes.

### 2 - Requisitos

- Identificar a origem da cota e vincular diagnóstico aos logs e ao armazenamento observado.
- Alojar os temporários volumosos em armazenamento privado no filesystem do projeto e preservar exclusão mútua, limpeza limitada ao run e publicação dos resultados.
- Concluir as tentativas de limpeza e publicação mesmo após falha de escrita, com retorno de erro quando o resultado estiver incompleto.
- Executar os testes de regressão e uma nova execução `--scope complete` sobre entradas estabilizadas, corrigindo as falhas no escopo autorizado.
- Atualizar os guias operacionais afetados e conservar o trabalho preexistente.

### 3 - Restrições

- NÃO reduzir gates, limiares, exigências de frescor ou classificação de findings para obter aprovação.
- NÃO apagar evidências, alterações concorrentes, caches centrais ou diretórios de outros trabalhos.
- NÃO realizar downloads, manutenção central, commit, tag, push ou publicação sem autorização expressa pertinente, conforme AGENTS.md.
- Permissões — reparo, testes dirigidos e execução `--scope complete` solicitada. A raiz administra eventuais autorizações adicionais e executa a suíte. O usuário autorizou posteriormente “Autorizar a renovação das três bases” (Trivy, Grype e OSV), limitada a esta verificação e executada pela raiz.
- Aplicam-se POL-05/POL-06, o workflow e seus gates de evidência e fechamento.

### 4 - Critérios de Aceitação

- AC-01: A interrupção e o acúmulo dos runs estão ligados a causas observadas, com recuperação conservando os dados | método: inspeção dos logs, inventário dos diretórios preservados e observação do filesystem | esperado: diagnóstico distingue cota do usuário, espaço disponível e efeitos na finalização.
- AC-02: Temporários volumosos usam diretório privado no filesystem do projeto, mantendo lock cooperativo e rejeitando caminhos inválidos | método: testes de criação, concorrência, symlink, ownership e contenção de limpeza | esperado: exit 0 nos testes, exclusão mútua preservada e nenhum diretório externo removido.
- AC-03: Falha de escrita ou de serviço na finalização mantém tentativas independentes de limpeza e publicação, com erro observável | método: testes de regressão do supervisor e finalizador, incluindo falha de persistência de metadados | esperado: exit 2 sem aprovação indevida, limpeza normal descarta somente o run e logs preservam o resultado observado.
- AC-04: A execução atual de `--scope complete` atinge todos os checks e finalização com aprovação | método: execução do comando de AGENTS.md pela raiz e inspeção dos recibos nativos, estabilidade de entradas e limpeza | esperado: exit 0, complete=true, zero resultados error/blocked/findings, sem alterações de inputs durante o run.
- AC-05: Documentação e delta da entrega refletem o comportamento verificado e preservam os arquivos preexistentes | método: confronto com preimages, revisão dos guias e checks de governança aplicáveis | esperado: documentação consistente, nenhuma sobrescrita alheia e checks aplicáveis exit 0.

- AC-06: A retomada canônica abre revisão de terminal estruturalmente válido com input de observação aceita ou de impedimento já declarado que ficou stale, conservando o corpo histórico e exigindo reobservação | método: teste discriminante de begin-revision, evidence, validate e close com casos de drift e terminal inválido; abertura real das duas tasks afetadas | esperado: abertura somente no caso qualificado, hashes antigos preservados, critérios herdados stale sem aprovação até nova observação e casos inválidos recusados antes de escrever.

- AC-07: Cada revisão CodeQL aplica-se somente à ocorrência individual demonstrada, vinculada ao alvo, resultado semântico com todas as localizações, regiões, relações e fluxos presentes, fontes referidas e identidades disponíveis de ferramenta, suíte e consulta | método: inspeção individual do SARIF atual, testes de mutação de vínculo/multiplicidade, integração do runner e execução nativa final | esperado: bruto preservado, native_finding_count = reviewed_count + finding_count, ocorrências adicionais ou divergentes pendentes, erro operacional/extrativo nunca aprovado e edição de fonte alheia sem invalidar a revisão individual.

### 5 - Entrega

- Arquivos/saídas — correções do runner, regressões, guias afetados, resultados da execução e registro com observações independentes.
- Regra de conclusão — a task está concluída quando AC-01…AC-07 estiverem APPROVED ou NOT APPLICABLE justificado e a seção 9 estiver preenchida, com evidence e close exit 0 conforme workflow.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO — o pedido de correção acompanhado do comando `run --scope complete` autoriza repetir a execução para demonstrar o resultado, conforme triagem da raiz. A autorização posterior “Autorizar a renovação das três bases” cobre Trivy, Grype e OSV para esta verificação. Demais downloads continuam sujeitos à permissão própria de AGENTS.md.

Análise da coordenação — o objetivo inclui superar o ponto de interrupção, concluir os checks posteriores e manter a honestidade do agregado. O tmpfs permite distinguir folga física de cota por usuário. Três runs órfãos somavam cerca de 3,9 GiB e foram movidos pela raiz para `.local/automation-recovery.Sy4vpbcD/` sob o lock, após inspeção de processos. O novo registro cobre a falha de cota e recuperação, referenciando os reparos anteriores `REPARO-AUTOMACAO-20261204` e `REPARO-AUTOMACAO-20261205`. A mudança precisa conservar os deltas anteriores em runtime, testes e documentação. A revisão independente e os recibos da nova suíte decidirão o aceite.

Reanálise após observação independente — os testes do reparo passaram, porém validate global e check-ox saíram 1. O guia scripts/README.md é input de observações das duas tasks anteriores e sua atualização tornou esses inputs obsoletos. O gate terminal agora detecta pendências de reobservação omitidas naquelas camadas. É trabalho corrigível de reconciliação/evidência, encaminhado à raiz, sem encerramento terminal e sem renovação artificial dos hashes anteriores. A raiz autorizou ajustar o mecanismo focal se não houver rota canônica. Planejamento confirmou que begin-revision verifica freshness(closed=False) e recusa antes da captura, contrariando a retomada prevista no procedimento. T-06 distingue somente a finalidade de abertura, mantém validate/close estritos e os inputs herdados stale até reobservação. A revisão Bandit autorizada alterou automation.json, também referenciado pelos impedimentos antigos; a mesma finalidade admite drift direto regular de impedimento já declarado e estruturalmente válido. A raiz confirmou que reabrir requer reobservação da condição alterada, sem exigir que ela continue verdadeira. Inputs/hash finais serão vinculados após o freeze de configuração. O foco nativo run-943c9fd7e2a84848 revelou SC2310, B023, fixture que presume umask permissiva e quatro falsos negativos em fixtures sob .cache. T-07 corrige os três primeiros e T-08 restringe descoberta Git ao root informado, preservando GOV-01. A suíte integral e o aceite continuam pendentes.


Reanálise em 2026-12-06 — o usuário autorizou literalmente “Autorizar revisão por ocorrência” para os 15 CodeQL reaparecidos, e depois “Autorizar revisão dos dois avisos” para dois imports sem uso em evidências históricas adicionais. O baseline run-5ea2a55c70e36b92 observou 18 resultados antes da revisão: os15 anteriores, dois históricos e uma duplicação de import em test_local_state.py corrigível em fonte. Os15 têm descritores atuais iguais; seis resultados mudam somente índices locais de artefatos, exigindo resolução semântica e conferência antes do vínculo. Os dois imports históricos são limitações reais de higiene preservadas, não falsos positivos. Gitleaks observou124 ocorrências nos dois recibos históricos automate.inputs/inputs-after; a raiz confere individualmente regra/posição e referência antes de usar a triagem vigente, preservando os arquivos. T09–T14 cobrem essa extensão; AC07 explicita o novo gate. A preparação começou em cópia isolada /tmp enquanto o baseline mantinha o checkout congelado. A execução baseline terminou54/54, com50 checks aprovados e dois findings (Gitleaks124 pendentes, CodeQL18), exit1/complete=false, sem inputs ou locks alterados; finalização0 descartou o workspace próprio e restaurou o serviço. Após liberação, transposição conferiu as12 precondições de código/docs/registro. Revisões CodeQL não usadas permanecem auditáveis, mas não geram pendência se não existe ocorrência atual; alteração/duplicata de resultado mantém o finding. Autorização permite a revisão, não concede aceite; outro full final e nova sessão independente são necessários. O focal posterior manteve19CodeQL/17revisados/2pendentes novos e15avisos Ruff nos testes; T15 corrige apenas esses pontos em fonte, mantendo visibilidade das ocorrências antes do tratamento.

## 3. Especificação

Motivação — o run Wc1Esbpg esgotou a cota do tmpfs e a finalização encontrou a mesma falha de escrita. Atores são o mantenedor, supervisor, checks e finalizador. Caminho normal exporta os metadados e remove o run próprio. Em falha de publicação, o run permanece recuperável com retorno de erro.

- REQ-01: Registrar causa verificável do EDQUOT, distinguindo cota do usuário, espaço global e runs órfãos.
- REQ-02: Manter builds, cobertura, snapshots, caches e capturas em workspace privado no filesystem do projeto, com lock cooperativo estável e rejeição de symlink, proprietário ou identidade incompatível.
- REQ-03: Tentar restauração de serviços e publicação mesmo após falha de escrita; devolver exit 2 sem aprovação indevida. Exportação bem-sucedida remove o run próprio; exportação malsucedida conserva-o para recuperação.
- REQ-04: Concluir a execução `--scope complete` autorizada sobre entradas finais, com exit 0 e resultados aprovados.
- REQ-05: Atualizar contratos operacionais e preservar mudanças preexistentes.
- REQ-06: Permitir reabrir terminal estruturalmente válido quando somente input regular de observação antes aceita ou de impedimento já declarado divergiu, preservando evidência histórica e obrigação de reobservar.
- REQ-07: Classificar somente ocorrências CodeQL demonstradas com vínculo completo e fontes referidas atuais, preservando bruto, multiplicidade, identidade e recusas nativas.
- AC-07 → REQ-07
- AC-06 → REQ-06
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados — caminho externo, symlink, dono/modo inválido, vínculo alterado ou troca de inode recusam remoção. Escrita falha impede aprovação. A spec existente validacao-independente-codex é atualizada para T-06; os demais reparos são operacionais transitórios.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Registrar tmpfs, cota, runs e recuperação conservada | Inferir só por df confunde espaço global com quota do usuário |
| D-02 | REQ-02 | RUN_DIR em .cache/ec/automation-runtime/run-ID; lock anterior em /tmp mantido; criação/vínculo/validação por descritores, identidade e marcador no local-state.py | Mover só cobertura deixa produtores pesados no tmpfs; mover lock quebra coexistência; CodeQLWorkspace tem contrato exclusivo de alvo |
| D-04 | REQ-03 | Proteger finalização contra errexit, acumular falhas, publicar agregado conservador e conservar run no disco se export falhar | Ignorar falhas publica aprovação indevida; apagar perde diagnóstico; poda seletiva amplia superfície de exclusão |
| D-06 | REQ-04 | Regressões focadas antes da suíte canônica executada pela raiz | Repetir suíte antes do reparo reproduz defeito conhecido |
| D-07 | REQ-05 | Atualizar localização, encerramento e recuperação sobre bases observadas | Sobrescrever arquivos sujos viola POL-05 |
| D-08 | REQ-05, REQ-06 | Finalidade interna de retomada apenas em begin-revision admite drift qualificado de input aceito ou de impedimento já declarado; validate/close mantêm rigor e herança exige reobservação | Repontar input antigo esconderia obsolescência; restaurar guia atual regride a entrega; liberar terminal inválido enfraquece a governança |
| D-09 | REQ-02, REQ-03, REQ-05 | Corrigir closures, modo de fixture sob umask077 e pipeline do finalizador conforme lints nativos; reutilizar primitive de diretório | Suprimir B023/SC2310 ou presumir umask permissiva oculta falhas corrigíveis |
| D-10 | REQ-05 | Limitar descoberta Git à raiz de inspeção, com fallback da fixture e suporte a worktree | Herdar checkout pai ignorado produz inventário vazio e falso negativo da governança |
| D-11 | REQ-07 | Avaliar SARIF bruto antes do matcher puro; vincular resultado semântico, locais/fluxos, descriptor, suite, ferramenta e hashes de todas fontes referidas; validar índices e pertencimento à seleção | Match por regra/linha ou digest global permite herança indevida ou invalida ocorrências por fonte alheia |
| D-14 | REQ-04, REQ-07 | Schema CodeQL próprio e recibos por alvo já exportados, preservando contagens e precedências | Reusar triage Bandit/Gitleaks não representa regiões, relações e identidade exigidas |
| D-15 | REQ-04, REQ-05, REQ-07 | Inspecionar cada resultado atual, preservar provas e atualizar docs/spec; executar novo full e aceite independente | Transcrever diagnóstico anterior ou chamar autorização de aceite não comprova mérito |
| D-16 | REQ-04, REQ-05 | Revisar individualmente ocorrências de recibos Gitleaks pelo mecanismo estrito existente e testar divergência de digest/posição | Excluir recibos ou alterar bytes ocultaria resultados novos |
| D-17 | REQ-02, REQ-03, REQ-04 | Corrigir import duplicado em test_local_state com import unittest.mock único e referências qualificadas | Classificar defeito corrigível em vez de eliminá-lo manteria duplicação desnecessária |

Skills lidas

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios observáveis e limites do pedido |
| `.codex/skills/software-delivery/SKILL.md` | pipeline de verificação | diagnóstico de inputs, recursos e execução canônica |
| `.codex/skills/reliability-engineering/SKILL.md` | falha de recurso e recuperação | contenção do tmpfs e finalização após falha de escrita; referência resource-lifecycle |
| `.codex/skills/software-testing/SKILL.md` | regressões de armazenamento e encerramento | testes negativos, execução nativa e limites dos mocks |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | caminhos, concorrência e preimages | vínculo de identidade, contenção e preservação POL-05; planejador leu file-operations |
| `.codex/skills/software-design/SKILL.md` | responsabilidades do finalizador | planejamento de integração e propagação de erros |
| `.codex/skills/agent-runtime-engineering/SKILL.md` | verificação independente do ciclo do supervisor | sondas de parada por ID, falha de persistência e propagação de exit |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | retomada bloqueada por próprio gate | distinguir abertura de revisão, frescor e aprovação; preservar oráculos e hashes |
| `.codex/skills/application-security/SKILL.md` | classificação individual dos resultados de scanners | distinguir exposição, fixture pública e limitação histórica; não inferir aceite da autorização |

ADR — NOT APPLICABLE — fronteiras do produto preservadas; revisão por ocorrência autorizada é especificada no contrato do gate e na spec vinculada, sem aceitação genérica de risco.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | sdd/tasks/COTA-AUTOMACAO-20261205/ (coordenação) | — | AC-01 inspeção de logs e recuperação | Causa e dados preservados conferíveis | `software-delivery` |
| T-02 | D-02 | scripts/local-state.py, scripts/tests/test_local_state.py (implementador) | T-01 | AC-02 testes de workspace privado, lock, symlink, vínculo e identidade | Testes exit 0 e limpeza contida | `workspace-integrity-engineering` |
| T-03 | D-04 | scripts/stacks/ec/runtime.sh, scripts/tests/test_shell.py e integração no local-state.py (mesmo implementador) | T-02 | AC-03 testes de cleanup/export/atomic_json falhos, agregado conservador, cancelamento | Finalização prossegue e falhas devolvem 2 | `reliability-engineering` |
| T-04 | D-06 | testes e evidência da suíte (implementador nos focados; raiz no run real) | T-03 | AC-04 comando canônico --scope complete e recibos | Exit 0, complete=true, entradas estáveis e limpeza observada | `software-testing` |
| T-05 | D-07 | scripts/README.md, docs/development/local-artifacts.md (implementador); registro e avaliação de sdd/project.md (coordenação) | T-03 | AC-05 confronto de preimages/guias e checks aplicáveis | Docs consistentes e mudanças preexistentes preservadas | `software-delivery` |
| T-06 | D-08 | sdd/tools/terminal_gate.py, sdd/tools/sddtask.py, sdd/tools/tests/test_terminal_gate.py (implementador extra alto); sdd/procedures/evidence-and-closure.md, sdd/specs/validacao-independente-codex.md e duas tasks anteriores (coordenação) | T-05 | AC-06 teste discriminante drift/terminal inválido e abertura canônica real; AC-05 checks globais após retomada | Retomada permitida sem aprovação stale ou mudança nos bytes históricos | `autonomous-verification-engineering` |
| T-07 | D-09 | scripts/local-state.py, scripts/stacks/ec/runtime.sh, scripts/tests/test_local_state.py (implementador runtime) | T-03 | AC-02/AC-03 regressões com umask077; AC-05 Ruff/ShellCheck nativos e triagem revisada pela raiz | Regressões e lints exit 0 | `software-testing` |
| T-08 | D-10 | tools/governance/scripts/governance_support.py, tools/governance/tests/test_check_ox.py (implementador runtime) | T-07 | AC-05 testes de fixture em .cache de Git pai ignorado e worktree, quatro regressões nativas | Inventário contém fontes da fixture, exclusão .cache do próprio projeto preservada e testes exit 0 | `software-testing` |
| T-09 | D-15 | SARIF atual e análise por ocorrência (coordenação) | baseline e liberação do freeze | AC-07 inspeção de cada resultado e vínculo; AC-05 hashes protegidos | Fundamento por ocorrência e bruto/histórico preservados | `application-security` |
| T-10 | D-11 | tools/quality/sarif_report.py, scripts/tests/test_security_evidence.py (implementador CodeQL) | T-09 | AC-07 mutações de semântica, fontes, regiões, ferramenta/consulta e multiplicidade | Match exato, evaluate bruto e erros intactos | `autonomous-verification-engineering` |
| T-11 | D-14 | tools/quality/automation_config.py, tools/quality/native_gates.py, scripts/tests/test_automation_config.py, scripts/tests/test_native.py (mesmo implementador) | T-10 | AC-07 schema/integração/contagens/precedência; AC-04 consumidor real | Config inválida rejeitada e recibos preservados | `autonomous-verification-engineering` |
| T-12 | D-15 | scripts/config/automation.json (raiz); scripts/README.md, docs/development/verification-tools.md, sdd/specs/codeql-occurrence-reviews.md, sdd/specs/README.md e registro (coordenação) | T-11 | AC-05 docs e provas; AC-07 novas contraprovas independentes; AC-04 full final | Classificações demonstradas, docs atuais e nova execução aceita | `autonomous-verification-engineering` |
| T-13 | D-16 | scripts/config/automation.json e relatório sanitizado Gitleaks (raiz); registro (coordenação) | baseline e inspeção individual | AC-04 replay, mutação e gate nativo; AC-05 bytes dos recibos | Referências demonstradas, nenhuma credencial dispensada e bruto preservado | `application-security` |
| T-14 | D-17 | scripts/tests/test_local_state.py (implementador CodeQL) | baseline e liberação do freeze | AC-02/AC-03 suíte local-state; AC-04 CodeQL nativo final | Import duplicado eliminado e regressões exit 0 | `software-testing` |
| T-15 | D-14 | scripts/tests/test_automation_config.py, scripts/tests/test_security_evidence.py, scripts/tests/test_native.py (implementador CodeQL) | T-11 e foco nativo | AC-07 manter semântica dos oráculos; AC-04 Ruff e CodeQL nativos | Statements/imports formatados e programas CLI fora da lista, sem triagem dos avisos corrigíveis | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`) — exit 0 em 2026-12-05. A primeira tentativa saiu 1 por adjetivo sem métrica e duas decisões na mesma célula de item; texto corrigido e decisões consolidadas sem alterar os critérios.

Conflitos com POL/GOV/RQ — nenhum identificado pelo planejamento. Reanálise T-06 identificou ciclo entre a regra de retomada pós-fechamento e o gate implementado; a finalidade da abertura será distinguida mantendo os critérios de aceite. Dificuldade do item justifica implementador extra alto, pois deve preservar simultaneamente rejeição de terminal inválido, histórico e retomada de input stale.

Extensão CodeQL/Gitleaks — matriz da cópia isolada exit 0 em 2026-12-06; não substitui a conferência na raiz após transposição. Primeira montagem recusou separação em branco na tabela, termo sem métrica e input documental stale; tabela/critério ajustados e observação anterior preservada como obsoleta. Spec nova também conferida pelo parser, exit 0 após separar vínculos REQ por critério. Nenhum arquivo real mudou durante essas tentativas. Após transposição autorizada, a matriz da raiz efetiva também saiu0.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tasks/COTA-AUTOMACAO-20261205/` | Inventário de runs recuperados e cópia do stderr original, confronto com filesystem pela raiz | 0 | Três runs preservados. Rustc falhou gravando rmeta/d no target companion; PostgreSQL dedicado está Exited (0), com recibo incompleto após stop. Preimages dos arquivos de implementação capturados antes das edições |
| T-02, T-03, T-04 | `scripts/local-state.py`, `scripts/stacks/ec/runtime.sh`, `scripts/tests/test_local_state.py`, `scripts/tests/test_shell.py` | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest scripts.tests.test_local_state scripts.tests.test_shell.ShellTests -v` | 0 | 73 testes em 61,445 s, saída preservada em testes-implementacao.log. bash -n e git diff --check também exit 0. Cobre paths/vínculos, concorrência, EDQUOT parcial, recibos, cleanup, cancelamento e limite de logs |
| T-05 | `scripts/README.md`, `docs/development/local-artifacts.md` | Inspeção das localizações e condições de limpeza/recuperação; diff --check | 0 | Guias atualizados. sdd/project.md sem impacto de capacidade ou escopo do produto; referência de artefatos já aponta ao guia alterado |
| T-04, T-05 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/` | Verificações próprias da sessão independente e validate/check-ox globais | 0 nos 73 testes e 3 sondas; 1 nos dois checks globais | Logs próprios preservados. Registros anteriores demandam reconciliação por input README alterado, sem defeito funcional novo confirmado nos helpers |
| T-07, T-08 | `scripts/local-state.py`, `scripts/stacks/ec/runtime.sh`, `scripts/tests/test_local_state.py`, `tools/governance/scripts/governance_support.py`, `tools/governance/tests/test_check_ox.py` | 41 testes dirigidos em dois lotes, com umask077 e TMPDIR em .cache; bash -n e diff --check | 0 | Logs em ajustes-focais; contraprova Git antigo falhou 1/2 com inventário vazio, após ceiling passam fixture ignorada e worktree. test_shell.py preservado; triagem/lints nativos com a raiz |
| T-06 | `sdd/tools/terminal_gate.py`, `sdd/tools/sddtask.py`, `sdd/tools/tests/test_terminal_gate.py`, `sdd/procedures/evidence-and-closure.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/tasks/REPARO-AUTOMACAO-20261204.md`, `sdd/tasks/REPARO-AUTOMACAO-20261205.md` | 167 testes focados; abertura canônica r5/r2; validate global e check-ox após retomadas | 0 | Contraprovas anteriores falharam no bloqueio original; novas regras só permitem abrir, mantendo evidence/close reprovados até reobservação. Corpos/hashes antigos preservados; spec aguarda aceite atual |
| T-09 | `sdd/tasks/COTA-AUTOMACAO-20261205/codeql-extension/` | Comparação dos quatro SARIFs atuais e descritores; inspeção das fontes e das três provas históricas | 0 | 18brutos:15 anteriores com descritores iguais, dois imports históricos autorizados e um import real corrigido. Candidatos iniciais12/5; a revisão independente da captura histórica motivou11context-reviewed/6historical-limitation; não é aceite independente |
| T-10, T-11, T-14 | `tools/quality/sarif_report.py`, `tools/quality/automation_config.py`, `tools/quality/native_gates.py`, `scripts/tests/test_security_evidence.py`, `scripts/tests/test_automation_config.py`, `scripts/tests/test_native.py`, `scripts/tests/test_local_state.py` | 112testes na cópia; após remoção de import sem uso,21 afetados; ajuste final na raiz real com22testes incluindo integração e revisões não usadas | 0 | Logs/comandos em codeql-extension; CLI bruta preservada; mudança de fonte/região/consulta, duplicata e falhas operacionais recusadas. Replay baseline18/17/1 conserva o import real pendente até novo scan |
| T-12 | `scripts/config/automation.json`, `scripts/README.md`, `docs/development/verification-tools.md`, `sdd/specs/codeql-occurrence-reviews.md`, `sdd/specs/README.md` | Schema e gerador de candidatos, precondições de transposição, matriz da raiz | 0 | Raiz aplica17entradas após confronto; guias distinguem nativo/revisado/pendente e revisões não usadas. Spec aguarda observação independente; project.md sem capacidade nova de produto, índice de specs atualizado |
| T-13 | `scripts/config/automation.json`, `sdd/tasks/COTA-AUTOMACAO-20261205/codeql-extension/` | Conferência individual dos dois recibos e replay Gitleaks pela raiz, com contraprovas de digest e ocorrência adicional | 0 | 62referências por recibo (58generic-api-key/4sumologic); árvore366/366/0, histórico267sem pendência; digest alterado mantém124pendentes e ocorrência adicional mantém1. Bytes dos recibos preservados; próximo gate nativo ainda necessário |
| T-15 | `scripts/tests/test_automation_config.py`, `scripts/tests/test_security_evidence.py`, `scripts/tests/test_native.py` | 42testes após fix Ruff e dois testesCLI após extração dos programas; AST equivalente no recorte alterado | 0 | Focal run-53012785abc95494 observou19CodeQL:17revisados e2novos pendentes; extraídos programas das listas, sem revisão dessesavisos. Ruff15(E701/I001) corrigidos. Gitleaks633/633/0 e SAST passaram; novo lint e fullfinal pendentes |

Falhas e tentativas abandonadas — matriz inicial recusada, corrigida antes da implementação. As três primeiras leituras da raiz falharam na criação do sandbox por EDQUOT; recuperação do armazenamento permitiu prosseguir. Teste shell novo teve asserção abrangente incluindo fases anteriores e foi corrigido para finalização. Ruff em sandbox saiu 2 por recibo central readonly; ShellCheck inicial saiu 2 por argv incorreto. Tentativa escalada ficou aguardando aprovação por 670 s e a sessão foi interrompida para recuperar o estado; lints transferidos à raiz, sem aceite inferido.


Arquivos alterados — delta normativo integral contra base r1: `sdd/procedures/evidence-and-closure.md`, `sdd/specs/README.md`, `sdd/specs/codeql-occurrence-reviews.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/tools/sddtask.py`, `sdd/tools/terminal_gate.py`, `sdd/tools/tests/test_terminal_gate.py`, `tools/governance/scripts/governance_support.py`, `tools/governance/tests/test_check_ox.py`.

Execução final — comando canônico de AGENTS.md em run-22273704b9f8ce7d, exit 0, complete=true, 52/52 checks aprovados; inputs e locks estáveis, PostgreSQL restaurado e workspace descartado. Parecer independente final aprovou AC-01…AC-07. Estados das specs atualizados após o run conforme parecer, sem alteração de contratos; versões julgadas retidas. `sdd/project.md`: sem mudança de fase/capacidade do produto; guias e índice de specs refletem o reparo.

## 8. Validação

Contexto do validador — rodada final em sessão Codex independente nova, pacote neutro r4, sem planos, relatos ou pareceres prévios da entrega. Observação própria de 89 testes dirigidos (exits 0), contraprovas e recibos finais; comandos e logs preservados em verificacao-final. Independência operacional/de contexto, sem alegação de sandbox. Impacto observado: supervisor CLI, armazenamento e gates, sem alteração de layout. Cobertura integral do pedido aprovada; nenhuma lacuna aplicável atual. Recibos locais não autenticam executor; identidade original de valores privados permanece limite histórico, sem reabrir migração. Auditoria externa é etapa distinta.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-27 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/observations-final.json` | material | `fb50699934b620a8f4938193579302f2c7277b84011a31ad47fa4b4a241fe816` |
| I-28 | `AGENTS.md` | oráculo | `0ac9b3ad7bc2fd09ee3dab2e231c2f4840668429e0eb4dfd137d75f43f1107b9` |
| I-29 | `sdd/constitution.md` | oráculo | `c8fbc3a50071e0fb8e2fe49493427902a8287bb128b4651a51b09b335e1bf67b` |
| I-30 | `sdd/workflow.md` | oráculo | `70fa4d793488dac66801f328f698ab27746487a790ada8985411f8371f60d357` |
| I-31 | `sdd/procedures/evidence-and-closure.md` | oráculo | `126b08ab62e863d64fb9110dee1617796517dc070d92ffcff3d68b26b97257cd` |
| I-32 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/codeql-occurrence-reviews.md.txt` | oráculo | `bc225d502b900449519d82030e17c1d0239ccb1590073da29935b4374f2b2b0c` |
| I-33 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/validacao-independente-codex.md.txt` | oráculo | `97dbf42dd909c6483c9c3019a0dad098274841f700f5604cd7603bd3bb2a92d6` |
| I-34 | `scripts/local-state.py` | material | `f0b9daf782de00915d9741dcbcb7a83e59a3818821e5e40e816601303853bd5e` |
| I-35 | `scripts/stacks/ec/runtime.sh` | material | `848e273aa500f9a78cb55ceb07408aa21c9085cbe5a4e712e6bdbd7e8b8d2c4c` |
| I-36 | `tools/quality/codeql_workspace.py` | material | `0f9c99fdc1a64f2df22a1aa72dd3e72f09b59321d0185ec13b938ae077ebfaaf` |
| I-37 | `scripts/tests/test_local_state.py` | oráculo | `555304f5301614b156a3ba6a9e7520e0e46a72a8a355e50e0976990c48e98e87` |
| I-38 | `scripts/tests/test_shell.py` | oráculo | `9aa367158174452ce63290df0ebf44a483cf9ad237239711dd828d30f239abfe` |
| I-39 | `tools/quality/sarif_report.py` | material | `d72a81a5fa106f32345fc25659cd1f2bf4eec449c5a19e43fc63f3c26e875e68` |
| I-40 | `tools/quality/native_gates.py` | material | `3621d0eacec833d70c141b1df6c316c5be1e172951188ddd29e8ad1de0e6d2e5` |
| I-41 | `tools/quality/automation_config.py` | material | `4930652101bd4f4998f90640cff6b4288487e5afe835fee803dd253031fa4129` |
| I-42 | `tools/quality/secret_history.py` | material | `8a470c72376e2ad50d5b6db709f22bf28005fed0240a2f158662ce4df8c8d2c9` |
| I-43 | `scripts/tests/test_security_evidence.py` | oráculo | `63252b1404e10d55d04a2eec305316ade0ff22584b83355c9deff6462641e209` |
| I-44 | `scripts/tests/test_native.py` | oráculo | `4ce30da2c07d69219d1fc62620d43f435cf5f3a5ae2dcb2e486ee92d34509896` |
| I-45 | `scripts/tests/test_automation_config.py` | oráculo | `6a5b61b3033e278d8ecbbb4bb2fb0018f73cbff44383c32f4814759a25507e74` |
| I-46 | `sdd/tools/terminal_gate.py` | material | `83fddb5546bd9c18e7a3bbc28a1c33ebef8ef3c46f8b2634d5985f162173c18e` |
| I-47 | `sdd/tools/sddtask.py` | material | `0f41d3faa5339d1235b6d9a9043f11f6a0de0df8b69ba94d95aaa0f1fdaba3d4` |
| I-48 | `sdd/tools/validate.py` | material | `4adbc29132835883262ed48a0a0d0bd9ddb41eb03c17031ee1da36912c1b9709` |
| I-49 | `sdd/tools/closure.py` | material | `caf0527140f4d320de1ec09ce184b3b891d928f31e1d8b06f400d6dca458f1f0` |
| I-50 | `sdd/tools/tests/test_terminal_gate.py` | oráculo | `c09263d0a0446d606371c61eda41ef115fedd3f4668e0bceba816aedcf3cb963` |
| I-51 | `scripts/README.md` | material | `2f9c41ab25e46167624fb79571efe83a536d3551743b61409551ad4124622b60` |
| I-52 | `docs/development/local-artifacts.md` | material | `e58284ca05d353d2c57dbc70388e260b296fbcfe9ec7b25a3137c07d29fc1349` |
| I-53 | `docs/development/verification-tools.md` | material | `fe62d9f7c1fb5afec2fe1a30ddc58fe98ee1cc1d16799e727f97b1fde861fefe` |
| I-54 | `sdd/project.md` | material | `5a2dac9faa80f1ff5b42972625a8d3a53e1ca27839333d09d6f94ec5c5ac712f` |
| I-55 | `scripts/config/automation.json` | configuração | `ae8418e99a11196ccf26176027c04aa4b28dfa6190177dd3246d8260f3b1dbee` |
| I-56 | `application/server/backend/Cargo.lock` | configuração | `416f036d5f03d0ad29b187eaca56cf598fe86d4a3664aff483f8615149606951` |
| I-57 | `application/agents/Cargo.lock` | configuração | `beab5780528402161b09a3a7fdeedd30ce7b2a31c14c1c79c0c8145d7a3956f3` |
| I-58 | `application/server/frontend/package-lock.json` | configuração | `5ae33646980786210879179df4428d872a44d1c419a93f8c9e21a5e9f0fa6364` |
| I-59 | `sdd/tasks/COTA-AUTOMACAO-20261205/preimages-manifest.json` | material | `45afa9ae65d650d17aeb55f9d9fa46cf4d18f6a06f9567988778b4b7c9662546` |
| I-60 | `sdd/tasks/COTA-AUTOMACAO-20261205/preimages-governanca.json` | material | `c886fe19a7f0b49d8d1bc5caa7b3bfc17cb1b35938a14688b77053df13e10749` |
| I-61 | `sdd/tasks/COTA-AUTOMACAO-20261205/base-r1.json` | material | `7e7126017a072bc6091ddf345924acbd22368f37454c81101fbc827408e392aa` |
| I-62 | `sdd/tasks/COTA-AUTOMACAO-20261205/storage-current.json` | material | `072960c564ef4962c935a0e9033a9e294cb5bcf3e5a3e78831190f2a76206edf` |
| I-63 | `sdd/tasks/COTA-AUTOMACAO-20261205/recuperacao.json` | material | `f73ff4bd3c6862cb9e86b228c03eba40ec8cff356d8344df3b9cd180b7371496` |
| I-64 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/storage-diagnostic.json` | material | `7abe94197d9e5f83ac58b65a1f8b1e4947033c67a089cd935ba07ff255840438` |
| I-65 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/diagnostic.stdout.log` | material | `7abe94197d9e5f83ac58b65a1f8b1e4947033c67a089cd935ba07ff255840438` |
| I-66 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/diagnostic.py.txt` | oráculo | `31bab8b8372ea8b79d25666562fa6aad9de2ebf6e8dd86f833ead2663c8bc0fe` |
| I-67 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/selected-receipts.json` | material | `aa812d9af450ba4d5a503b837bd28504b3601b83e8c22c61ae774bda3226472e` |
| I-68 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/storage.stderr.log` | material | `d5a73ae4ad212c8ee90b59e90c91a3311bac13b7661b48e5eeba5304fd3b73ed` |
| I-69 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/run_selected.py.txt` | oráculo | `bac91e556ea4f80dc24265745df45099a43457b37ce1ed74dfe8b5cfafbd5323` |
| I-70 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/shell-finalizer-receipt.json` | material | `a796196f15ca1a93e522a84f7739a261356f7839f4f40076fcddeeeb7059965e` |
| I-71 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/shell-finalizer.stderr.log` | material | `6d45461987b8def8820a65084efc42a82b058de92bf5d0608bd7978e06aba5ee` |
| I-72 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/run_more.py.txt` | oráculo | `2e84c90b95db44225a1c102de6519c8cd1bed6e5fb7604db1cf0fe45e1db5b7b` |
| I-73 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/automate.results.log` | material | `1368c38f50b205d494910ff75bda93bd1aa301ca45177aeccb5712b861b82adc` |
| I-74 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/automate.exit.log` | material | `729877d779ae25914df7f2b042fefe27a57a4c0ac054d57a8a5ae92060deaf0e` |
| I-75 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/automate.services.log` | material | `fb03f1956aec18fa3ca38c6f9b6350b9acc472e5a2e9eab09c2bca54eaff0575` |
| I-76 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/final-canonical-command-receipt.json` | material | `31fc74ca114d0f176458d0fde550e1b5d1878de81e24501cbf74ab215e60b37a` |
| I-77 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/run-22273704b9f8ce7d-native-observation.json` | material | `0c4830f53d0734e2cfad51a1c301bbc0c6676416ea519b389fc32cd02268c26c` |
| I-78 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/fullfinal-native.stdout.log` | material | `0c4830f53d0734e2cfad51a1c301bbc0c6676416ea519b389fc32cd02268c26c` |
| I-79 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/observe_native.py.txt` | oráculo | `30cb07395af1c515fa857f66625664640bacec92a428f4f6d762cbbe7845a52c` |
| I-80 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/preservation.json` | material | `6bc45ff7d0881d173bb4b2a9aa067fa286a4d57545712705e15634434c5c289e` |
| I-81 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/base-normative-delta.json` | material | `6ebf472cac9edfd84e5f7c8493b5ad123a3e25abd3d0b411f9119b9ea2e20e2c` |
| I-82 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/preservation.py.txt` | oráculo | `74d71f4e2f5195cdb8f9222c74b58415f126c30eed480ce9ca8854cb0034b0a3` |
| I-83 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/terminal.stderr.log` | material | `e7724524b3a10d0716b432b80e5eb4e7b2b2b1bfd5ec1403c0003fb4e71b53ce` |
| I-84 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/codeql-individual-merit.json` | material | `a2550c7ce809caa5673b182279219ddd6cc341255089d602aeead8f8536d07ac` |
| I-85 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/run-22273704b9f8ce7d-scanner-observation.json` | material | `e3469d83486cd28f4aaeb9df875a552511f9662a870a991682be9e7794520294` |
| I-86 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/final-export-raw-integrity.json` | material | `492193e6799b6205aa295eb5491ce144d4d7a895075dac4c9d52f198e5fd4ad6` |
| I-87 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/custom-command-receipts.json` | material | `8109b92a085705af0876689306fb532eb8077abeb19a314dd37d9d4693d25f2d` |
| I-88 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/probe-catalog.stdout.log` | material | `d8e5a80c413f4e5d6885f6d15aa2ddef7ce5355d6165402f5f519f87dc57c1d2` |
| I-89 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/probe_catalog.py.txt` | oráculo | `c9af4061f453cc8b95390fd18ea2663895d213534a17ed5b5838665c664dadbf` |
| I-90 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-final/observe_scanners.py.txt` | oráculo | `946f6510b177d8c6256af190bb7a8072c09e95e399332f2d3373bd74c8bae342` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `485f0a9497ef3db1b201165a23f80a7e7e9ff3d1c19f9de46be5d15f7dd84556` | Inspect original quota diagnostics, mount/df and measure preserved recovery trees. | I-27, I-59, I-60, I-61, I-62, I-63, I-64, I-65, I-66 | Original writes in /tmp companion fail EDQUOT122; tmpfs has usrquota despite available global bytes/inodes. All three preserved trees match recorded file counts and logical bytes. Limites: No historical numeric per-user usage/limit capture; counts/bytes do not independently authenticate the original move transaction. | APPROVED |
| AC-02 | `9845176958bb8aae4a686a9f93d8c0d00dcca46025258e52c12a46c7bc68d5b8` | Read storage/runtime/CodeQL workspace boundaries; 15 local-state and directed shell lock/workspace tests. | I-27, I-34, I-35, I-36, I-37, I-38, I-67, I-68, I-69 | Private project filesystem runtime; old cooperative lock retained; symlink/owner/mode/inode rejection and scoped cleanup tests exit 0. Limites: Protects cooperating writers; same-UID hostile writers outside guarantee. | APPROVED |
| AC-03 | `35c90c5e1d91f980075998374612973842ca56f797a86e0a143d875553d7b136` | Directed quota/finalizer tests plus real shell error paths. | I-27, I-34, I-35, I-36, I-37, I-38, I-70, I-71, I-72 | Early write error, service failure and metadata persistence failure retain independent export/cleanup attempts, return 2 and do not leave approved receipts; normal finish discards only own run. Test exits0. | APPROVED |
| AC-04 | `0ef17405bf8866c7909c3723f6e32b3605a0d312932fa4fe8640722a89315776` | Read final native aggregate/exit, compare exact current complete plan, hash before/after maps and all current inputs, inspect exports and actual service/workspace state. | I-27, I-55, I-56, I-57, I-58, I-28, I-29, I-30, I-31, I-32, I-33, I-73, I-74, I-75, I-76, I-77, I-78, I-79 | run-22273704b9f8ce7d: 52/52 passed, exit 0, complete=true, changed_inputs=[], updated_lockfiles=[], cancelled=false. Both input maps byte-identical; all 3952 hashes match current checkout. Exit receipt cleanup_error=null/intermediate_artifacts=discarded; workspace absent. Service restored and exact Docker container ID observed exited, matching was_running=false. All four CodeQL workspaces removed with export complete. 14 raw exports match independently retained pre-final bytes/observations. Limites: Shell invocation receipt is not authenticated and elevated process /proc unavailable in namespace. | APPROVED |
| AC-05 | `7e1c509735af6dbe3545d6316868ba043c5c3abdaedc7a366ed1b7fdeb584bc3` | Inspect operational guides against source, normative baseline hashes, all 16 preimages and opaque task-prefix preservation; inspect final lint/governance native focal. | I-27, I-51, I-52, I-53, I-54, I-59, I-60, I-61, I-62, I-63, I-28, I-29, I-30, I-31, I-32, I-33, I-80, I-81, I-82 | Docs describe private project runtime, stable lock, conservative finalization and per-occurrence reviews. 900 baseline normative entries show only eight intended file changes plus CodeQL spec addition; none removed/type/mode/link changed. Both task historical prefixes/hashes retained. Native governance/lints focal passes with all 3952 inputs current. Fullfinal repeats applicable governance checks with exit 0 and unchanged inputs. Limites: Preimages are not a full byte snapshot of every preexisting nonnormative file. Closure bookkeeping remains writer responsibility. | APPROVED |
| AC-06 | `33ff47c917f9550055e58eb2b0e913234ed36fd7a6289cf382b606953cff32cc` | Read shared gate consumers; run 22 terminal tests including real CLI begin/evidence/validate/close drift cases; opaque compare actual reopened tasks. | I-27, I-46, I-47, I-48, I-49, I-50, I-28, I-29, I-30, I-31, I-32, I-33, I-67, I-83, I-69 | Qualified drift allows reopening without acceptance; invalid terminal/evidence rejected before write, old hashes preserved, evidence remains stale until reobservation. Tests exit 0. Both actual tasks contain preserved prefix and revision suffix. | APPROVED |
| AC-07 | `dd636e68bf7b751d6b948391febdc022eff44f2a291160d2aa4a242586677285` | Inspect individual merit and complete current native SARIF; own result/source/index/multiplicity/error mutations and adapter tests; compare final native target/count receipts and preserved raw exports. | I-27, I-39, I-40, I-41, I-42, I-43, I-44, I-45, I-55, I-56, I-57, I-58, I-28, I-29, I-30, I-31, I-32, I-33, I-84, I-85, I-86, I-87, I-88, I-89, I-90 | All 17 individual classifications demonstrated. Current full CodeQL server 2/agent 0/frontend 0/tooling 15: native 17=reviewed 17+pending 0; unused 0. Each final identity recomputed with current referred source bytes and healthy complete extraction. Raw final artifacts unchanged. Additional/duplicate results remain pending in own actual-native mutations; unrelated source changes preserve individual identity. Limites: Tool/query identity limited to available SARIF descriptors, validated immutable CodeQL image/version and suite; no identity beyond observed metadata is claimed. | APPROVED |

### Observações anteriores substituídas pela rodada final (obsoletas)


Conferência de impacto de layout — escopo declarado inclui supervisor CLI, armazenamento transitório, testes e guias. Revisão independente confrontará a mudança efetiva; nenhum componente de tela foi editado nesta entrega.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-04 | `scripts/tests/test_shell.py` | oráculo | `9aa367158174452ce63290df0ebf44a483cf9ad237239711dd828d30f239abfe` |
| I-06 | `docs/development/local-artifacts.md` | material | `e58284ca05d353d2c57dbc70388e260b296fbcfe9ec7b25a3137c07d29fc1349` |
| I-07 | `sdd/tasks/COTA-AUTOMACAO-20261205/original-agent-coverage.stderr.log` | material | `2fc1a9398dd4af020445efebc196c1b7a22706c7e4ce54d3dcfbe2ec3d09b239` |
| I-08 | `sdd/tasks/COTA-AUTOMACAO-20261205/saida-fornecida-pelo-usuario.log` | material | `9dab71d3eaf1695419cfc4c8e1558c62660e58c51038fd96a8633fd2f85fc902` |
| I-09 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/storage-inventory.json` | oráculo | `9d405d717b83e879120d9652f1b88628240593085fe84acb1e3e6913e3a5e75c` |
| I-10 | `sdd/tasks/COTA-AUTOMACAO-20261205/preimages-manifest.json` | configuração | `45afa9ae65d650d17aeb55f9d9fa46cf4d18f6a06f9567988778b4b7c9662546` |
| I-11 | `sdd/tasks/COTA-AUTOMACAO-20261205/freeze.json` | configuração | `41b34e67625a6329e55bf3f6a1344084e916203fd73550ca93c2902913cb641f` |
| I-12 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/verification-inputs-and-exits.json` | oráculo | `7878efa44641ec3595bb7d910ddf517a1428e8da21d922cf2f4f58340e99baea` |
| I-13 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/probes.py.txt` | oráculo | `dfcf9c8b2474518644cf6bbb815c716b9fd727a5b98223ee32b1b453c72e5d94` |
| I-14 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/probes.log` | material | `bf96e976c818ff197eac07caf511514c6a256b2218c47012697477017449837d` |
| I-15 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/local-state.log` | material | `2edbb7c751b83ec4b1f38231949f315a2019c627756fc68f7fa7e65741161ea4` |
| I-16 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/shell.log` | material | `0ebbeb3ad07dc801ff989a62a52a08977d269a353418d85772dc21f6ddba6818` |
| I-17 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/validate.log` | material | `74e032cadf92cb18fcfef4b7c50bd43156702fb36e10195e13b3b0e45aef3f97` |
| I-18 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/check-ox.log` | material | `d4ccb63397b45322b0b21ee8d609abc4a4b1f5f9ba61fe91fceb748a5cafed06` |
| I-19 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/normative-comparison.json` | oráculo | `590c09a622f4ac06df3425bba342251664238cd6adb7e31eff9a68c939219100` |
| I-20 | `AGENTS.md` | oráculo | `0ac9b3ad7bc2fd09ee3dab2e231c2f4840668429e0eb4dfd137d75f43f1107b9` |
| I-21 | `sdd/tasks/COTA-AUTOMACAO-20261205/verificacao-1/parecer.json` | material | `9787b0408266763fd2d4ba13d022816b26e11e30614a3b7836b8e49caa871876` |
| I-22 | `scripts/local-state.py` | material | `f0b9daf782de00915d9741dcbcb7a83e59a3818821e5e40e816601303853bd5e` |
| I-23 | `scripts/stacks/ec/runtime.sh` | material | `848e273aa500f9a78cb55ceb07408aa21c9085cbe5a4e712e6bdbd7e8b8d2c4c` |
| I-25 | `scripts/README.md` | material | `2f9c41ab25e46167624fb79571efe83a536d3551743b61409551ad4124622b60` |
| I-26 | `scripts/tests/test_local_state.py` | oráculo | `555304f5301614b156a3ba6a9e7520e0e46a72a8a355e50e0976990c48e98e87` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `485f0a9497ef3db1b201165a23f80a7e7e9ff3d1c19f9de46be5d15f7dd84556` | Conferência própria de stderr, recibos, findmnt/df e inventário recuperado | I-07, I-08, I-09, I-21 | EDQUOT/122 com tmpfs usrquota; espaço/inodes globais livres na observação; três inventários coincidem; tmp vazios e preimage do supervisor sustentam falha de persistência. Limite numérico de quota e movimentação histórica não observados pessoalmente | APPROVED |
| AC-02 | `9845176958bb8aae4a686a9f93d8c0d00dcca46025258e52c12a46c7bc68d5b8` | Reanálise após correções do foco nativo | I-22, I-23, I-26, I-04 | Fontes mudaram em T-07 e o import do teste em T-14; observação anterior preservada abaixo, aguardando nova sessão independente | UNVERIFIED |
| AC-03 | `35c90c5e1d91f980075998374612973842ca56f797a86e0a143d875553d7b136` | Reanálise após correções do foco nativo | I-22, I-23, I-26, I-04 | Fontes mudaram em T-07 e o import do teste em T-14; observação anterior preservada abaixo, aguardando nova sessão independente | UNVERIFIED |
| AC-04 | `0ef17405bf8866c7909c3723f6e32b3605a0d312932fa4fe8640722a89315776` | Confronto da disponibilidade de execução final e inspeção do comando plan | I-20, I-21 | Plan exit 0; execução canônica final e recibos ainda ausentes nesta rodada | UNVERIFIED |
| AC-05 | `7e1c509735af6dbe3545d6316868ba043c5c3abdaedc7a366ed1b7fdeb584bc3` | Reanálise após extensão autorizada de revisão CodeQL | I-25, I-06, I-20 | Docs em atualização na cópia isolada; observação anterior preservada e novo aceite independente pendente | UNVERIFIED |

Contexto do validador — rodada 1 em sessão Codex `verificacao`, perfil ec_verificador, fork_turns="none". Recebeu somente pacote-neutro.md com pedido, permissões, ACs/REQs, autoridades, base e materiais. Declarou não consultar registros integrais, relatos de implementação ou pareceres anteriores e não editar implementação/registro. Sem subdelegação, downloads ou Docker real nas sondas. Independência operacional e de contexto; checkout compartilhado não comprova isolamento técnico. Parecer cobre pedido e ACs, sem impacto visual observado. Retorno à análise para AC-05; AC-04 aguardando execução final pela raiz.

### Rodada 1 — observações substituídas (obsoletas)

Motivo — T-07 corrigiu os problemas observados no foco nativo e alterou os inputs de AC-02/AC-03. Hashes e observações anteriores permanecem abaixo.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `scripts/local-state.py` | material | `6561cf049c8fc84c61879b6755e323c50a7a7084e7caa678105dfd1342a5e9bd` |
| I-02 | `scripts/stacks/ec/runtime.sh` | material | `f4ca3379ae8148dc52ae43c5bc323a8ac9ec5ae312618f36ce75ef4c2149717f` |
| I-03 | `scripts/tests/test_local_state.py` | oráculo | `d1899ba9e9768100f7938915275ea7f0240df3915bbd6d2dd14dbf617045d89f` |
| I-05 | `scripts/README.md` | material | `2923bc9176b4e9b3c7552d7a484df60bf19fe2dae1c7c54369809c8cf9dd2a67` |
| I-24 | `scripts/tests/test_local_state.py` | oráculo | `2a5d9bc54bb7eae25ab96f638acaa13a02e24df414a11b855db3cc1834371e4f` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `9845176958bb8aae4a686a9f93d8c0d00dcca46025258e52c12a46c7bc68d5b8` | Testes locais e sondas próprias de criação, lock, symlink, modo/UID e vínculo/inode | I-01, I-02, I-03, I-04, I-12, I-13, I-14, I-15, I-16, I-21 | 73 testes e 3 sondas exit 0; filesystem do root real, diretórios 0700/marcador 0600, lock exclusivo e terceiros preservados. UID/fstat simulado para ownership | APPROVED |
| AC-03 | `35c90c5e1d91f980075998374612973842ca56f797a86e0a143d875553d7b136` | Regressões e sondas próprias de serviço/persistência/short writes/EDQUOT | I-01, I-02, I-03, I-04, I-12, I-13, I-14, I-15, I-16, I-21 | Exit 2, complete=false e finalization:error nas falhas; EDQUOT persistente preserva run e recibos vazios; export íntegro remove run próprio. Sondas de serviço com stub | APPROVED |
| AC-05 | `7e1c509735af6dbe3545d6316868ba043c5c3abdaedc7a366ed1b7fdeb584bc3` | Confronto de guias/preimages/base normativa, git diff --check e checks globais próprios | I-05, I-06, I-10, I-11, I-17, I-18, I-19, I-20, I-21 | Documentação e 7 preimages conferem; 900 entradas normativas sem delta; alheios fora desses inventários só conferidos por presença/status. validate 6 falhas e check-ox exit 1 por pendências dos registros antigos | REJECTED |


## 9. Fechamento

- Documentação: scripts/README.md, docs/development/local-artifacts.md, docs/development/verification-tools.md e specs/índice atualizados e conferidos.
- `sdd/project.md`: sem mudança de fase ou capacidade do produto; reparo operacional e governança já descritos.
- Inputs da seção 8 alterados no fechamento: nenhum material funcional; estados das specs registrados após o run, com versões julgadas retidas imutáveis.
- Checks de governança: os três comandos canônicos serão executados por close --declare --governance, com exits no recibo da declaração.
- Pendências: nenhuma de aceite atual; auditoria externa pelo mantenedor permanece pendente antes de commit/tag.
- Final de governança: `sdd/tasks/COTA-AUTOMACAO-20261205/final-r1-082022ae664640a7a5c2f3eff53a6cca.json` | SHA-256: `43815b0dc7aa1bd4053099b0de75bd68a61a7c071143da2c27f2c115a6d5df2c`
- Declaração: close --declare --governance em 2026-12-06; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
