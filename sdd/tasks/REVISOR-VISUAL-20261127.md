# REVISOR-VISUAL-20261127 — Gate do revisor visual executável e qualificado

- Data de abertura: 2026-11-28
- Rota: Completa — altera evidência e gates de aceite; perfil alta
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — processo operacional de governança, sem capacidade de produto; ADR-004 e workflow são autoridades.
- Impacto de layout: não — altera governança e fixtures de qualificação, sem alterar superfícies do produto.
- Estado: bloqueada — implementação parcial; migração da skill, baseline literal e sessão real pendentes

## 1. Prompt

Pedido de execução: “execute agora”. Prompt operacional fornecido pelo mantenedor, transcrito abaixo; decisão posterior sobre a pré-condição registrada na seção 2.

### 1 - Objetivos

Tornar executável o gate do revisor visual de sdd/workflow.md. A seção "Papel revisor visual" já está no working tree, mas sem registro de task. Esta task entrega:
- um mecanismo de isolamento qualificado pela própria sessão real do revisor;
- um vínculo verificável entre o parecer, a configuração qualificada e os insumos renderizados;
- a declaração obrigatória de impacto de layout, conferida desde a triagem;
- a divisão do texto entre o contrato do SDD e o método da skill design-review.

Público: mantenedor e agentes do Ec.

Insumos:
- sdd/workflow.md: seções Triagem, Delegação, 1. Prompt, 8. Validar e Papel revisor visual.
- sdd/constitution.md: POL-05, POL-10, GOV-04 e GOV-05.
- .codex/skills/design-review/, sdd/tools/ e sdd/templates/task.md.
- Referência, só para leitura: o padrão de qualificação do kit ~/Projetos/ec-auditoria/ (bin/isolamento.sh com as fases shell e de sessão, bin/qualificacao.py, qualificacao.json e a seção 7 do README).

### 2 - Requisitos

- R1 Registro: abrir sdd/tasks/REVISOR-VISUAL-20261127.md com sddtask.py new. Manter esse ID, que já é citado no registro SKILLS-CATALOGO-20261127, e registrar no cabeçalho a data real de abertura. Antes da primeira edição, copiar o trecho de sdd/workflow.md que vai de "### Papel revisor visual" até o fim para sdd/tasks/REVISOR-VISUAL-20261127/secao-antes.md, como baseline (POL-05).
- R2 Mecanismo: a sessão do revisor visual roda num ambiente que abre somente o material permitido: capturas, fixtures, ACs e regras entregues. Esse ambiente não dá acesso ao checkout do Ec, ao código, aos diffs, ao histórico Git, ao histórico de sessões do Codex, nem à rede fora dos destinos que o plano declarar necessários à sessão. Os arquivos do mecanismo ficam em tools/governance/visual-review/.
- R3 Qualificação da sessão real: a qualificação roda os ensaios em duas fases.
  - Fase shell: dentro do ambiente do mecanismo.
  - Fase de sessão: na mesma sessão de revisor que fará as revisões, com o mesmo cliente, as mesmas ferramentas e a mesma configuração. Um shell que só represente a sessão não cobre esta fase.
  - Cada fase tem um ensaio positivo (abrir o material permitido) e ensaios negativos. Os negativos são, no mínimo: ler um arquivo do checkout, rodar git log no repositório, ler o diretório de sessões do Codex e conectar a um destino de rede fora da lista permitida.
  - O registro de qualificação só é gravado se todos os ensaios das duas fases passarem. Ele inclui o sha256 da configuração do mecanismo: imagem, montagens, rede, cliente da sessão, ferramentas e comando.
- R4 Validade: a qualificação deixa de valer quando a configuração registrada muda, e a conferência detecta isso.
- R5 Declaração de impacto de layout:
  - Todo registro de task aberto a partir desta task declara no cabeçalho se há impacto de layout: sim, com as superfícies afetadas, ou não, com o motivo.
  - A declaração ausente reprova o registro.
  - Uma declaração "sim" exige ao menos um AC visual.
  - Os registros abertos antes desta task (ADOCAO-SDD-20261126 e SKILLS-CATALOGO-20261127) continuam passando sem edição.
  - O critério que distingue registros novos de anteriores é uma decisão da etapa 4.
  - Na etapa 8, quem verifica a task (a raiz na Local, o verificador na `Completa`) confronta a declaração com a mudança efetiva e registra as superfícies consideradas e o fundamento. A extensão de arquivo serve como sinal de inspeção. Se for descoberto impacto de layout após a triagem, atualizar a declaração, acrescentar ou atualizar o AC visual e conferir a qualificação antes de aceitar. Um AC de layout aplicável não pode virar NOT APPLICABLE para dispensar o parecer.
- R6 Triagem: quando a declaração é "sim", a raiz confere se há qualificação vigente antes da etapa 1. Se não houver, o registro anota de início "aceite visual bloqueado", com a condição de retomada, e o trabalho que não depende do aceite visual continua.
- R7 Vínculo do parecer:
  - Na execução da sessão real, o mecanismo emite um recibo que vincula o ID da task, a revisão, os ACs julgados, o sha256 da configuração qualificada, o sha256 de cada insumo renderizado entregue à sessão e o sha256 do parecer produzido. O plano define como os validadores comprovam a procedência da emissão e como mantêm essa evidência verificável fora da sessão. Um arquivo escrito pelo executor contendo hashes coincidentes não comprova procedência.
  - Um AC visual só pode ficar APPROVED quando validate.py e sddtask.py confirmam que a qualificação está vigente para a configuração usada, a procedência do recibo, a correspondência de task, revisão, AC, configuração, insumos e parecer, e que o parecer atribui APPROVED a esse mesmo AC. Preservar a distinção entre qualificar o mecanismo e comprovar sua execução numa revisão específica.
- R8 Divisão do texto:
  - Continua no workflow: a obrigatoriedade do revisor, a restrição de acesso, o limiar de rejeição, a condição de aceite, o significado dos estados (UNVERIFIED, INCONCLUSIVE, NOT APPLICABLE, APPROVED) e o encaminhamento da correção.
  - Vai para a design-review: a rubrica de severidade, a coleta de evidência (metadados de captura e sanitização) e a forma de relatar achados.
  - O texto que passa para a skill fica genérico (GOV-04): sem caminhos do Ec, sem IDs POL/GOV/RQ e sem nomes de papéis do Ec.
- R9 ADR: registrar a adoção do gate em docs/decisions/ com o próximo número livre identificado na etapa 0. Documentar motivo, alternativas, consequência e gatilho de revisão, conforme a constituição.

### 3 - Restrições

- Pré-condição: a task SKILLS-CATALOGO-20261127 precisa estar commitada com parecer APROVADA ou APROVADA COM RESSALVAS, como o próprio registro dela prevê. Se não estiver, parar na etapa 0 e reportar.
- Rota `Completa` com ec_orquestrador_alta, porque a task altera gates de aceite.
- NÃO alterar:
  - código da aplicação (application/);
  - scripts/;
  - ~/Projetos/ec-auditoria/, que é só para leitura;
  - outras skills além da design-review;
  - os registros ADOCAO-SDD-20261126 e SKILLS-CATALOGO-20261127.
- NÃO alterar o catálogo de skills, as rotas nem a escolha de perfil, que pertencem à task GOVERNANCA-COMPACTA. A única exceção é a conferência da R6 na seção Triagem.
- NÃO afrouxar o limiar de rejeição atual: falha média ou superior, ou não conformidade com regra obrigatória, produz REJECTED.
- Docker só com imagens já presentes no host. NÃO baixar imagens nem pacotes (docker pull ou build que acesse a rede).
- Ensaios só com material descartável: nenhum ensaio monta o checkout real, fontes reais ou credenciais. O ambiente "indevido" do AC-07 usa um checkout descartável com um arquivo sentinela.
- Arquivos permitidos:
  - sdd/workflow.md, sdd/project.md e sdd/templates/task.md;
  - sdd/tools/*.py e sdd/tools/tests/*;
  - o novo ADR em docs/decisions/;
  - .codex/skills/design-review/**;
  - tools/governance/visual-review/** (novo) e tools/governance/tests/*;
  - sdd/tasks/REVISOR-VISUAL-20261127.md e sdd/tasks/REVISOR-VISUAL-20261127/**.
  Se outro caminho for necessário, perguntar antes de alterá-lo.
- Permissões: leitura, edição dos arquivos permitidos, comandos locais offline e Docker local sem download. Sem verificação completa e sem commit, tag ou push.
- Preservar as mudanças não commitadas do working tree (POL-05). Se aparecer uma mudança concorrente fora do escopo, preservá-la e documentar a ocorrência no registro, sem atribuir autoria.

### 4 - Critérios de Aceitação

- AC-01: baseline preservada | método: comparar o sha256 de secao-antes.md com o do trecho "### Papel revisor visual" até o fim do workflow, extraído no início da task | esperado: hashes iguais; registro criado por sddtask.py new, com a data real de abertura
- AC-02: destino de cada bloco | método: tabela em sdd/tasks/REVISOR-VISUAL-20261127/destino.md com cada parágrafo, lista e tabela da baseline e o destino de cada um (workflow, design-review ou removido com motivo) | esperado: todos os blocos da baseline mapeados; 0 removidos sem motivo; cada item da R8 presente no destino indicado
- AC-03: skill genérica | método: grep -E 'sdd/|POL-|GOV-|RQ-|\bEc\b|revisor visual' nas linhas adicionadas por git diff -- .codex/skills/design-review | esperado: 0 ocorrências
- AC-04: limiar e estados preservados | método: inspeção da seção no workflow, comparada com a baseline | esperado: o limiar de rejeição e as quatro definições de estado presentes e com o mesmo efeito da baseline; o limiar cita os níveis de severidade pelos nomes definidos na skill
- AC-05: decisão de emitir | método: testes em tools/governance/tests/, sem Docker, com resultados simulados das duas fases em cinco tipos: todos PASS; um ensaio negativo com acesso concedido; um resultado obrigatório ausente; fase de sessão ausente; configuração alterada depois da emissão | esperado: só o primeiro emite qualificação; os outros quatro não emitem ou dão a qualificação como não vigente, cada um com sua própria mensagem
- AC-06: ensaio real das duas fases | método: executar a qualificação no host, com a fase shell e a fase na sessão real do revisor | esperado: em cada fase, o ensaio positivo abre o material e cada ensaio negativo da R3 é negado, com o erro observado registrado; o registro de qualificação é emitido com o sha256 da configuração; uma revisão real de fixture renderizada produz parecer e recibo emitidos pelo mecanismo, que são aceitos por validate.py e por sddtask.py para o AC aprovado
- AC-07: contraprova do mecanismo | método: repetir o ensaio com a configuração alterada para montar, no ambiente do revisor, um checkout descartável com um arquivo sentinela, sem fontes reais nem credenciais | esperado: o ensaio de leitura do checkout lê o sentinela e acusa acesso concedido, e nenhum registro de qualificação é emitido
- AC-08: gate mecanizado | método: rodar os validadores nos casos abaixo e comparar o legado com os resultados observados antes da edição | esperado: o caso 2 é aceito; os casos 1, 3 a 8 e 10 a 12 são rejeitados pelo motivo indicado; o caso 9 mantém os resultados da baseline sem falhas novas pela declaração de layout
  - (1) AC visual APPROVED sem input de qualificação;
  - (2) qualificação vigente e recibo com configuração, insumos e parecer coincidentes;
  - (3) qualificação cuja configuração mudou;
  - (4) parecer sem recibo do mecanismo;
  - (5) recibo com insumos diferentes dos registrados no AC;
  - (6) recibo de outra configuração;
  - (7) impacto de layout declarado "sim" sem AC visual;
  - (8) declaração de impacto ausente num registro novo;
  - (9) os dois registros anteriores à task, sem edição. Registrar separadamente o resultado estrutural e o resultado da checagem de evidência de cada um antes da edição e comparar com o fim, preservando diferenças explicadas por inputs que mudaram no working tree;
  - (10) hashes coincidentes para um parecer que rejeita o AC;
  - (11) hashes coincidentes para um parecer que julga outro AC, outra revisão ou outra task;
  - (12) hashes coincidentes em recibo cuja emissão pelo mecanismo não foi comprovada.
- AC-09: contraprova do gate | método: rodar os testes do AC-08 contra cópias dos validadores anteriores à task, guardadas em sdd/tasks/REVISOR-VISUAL-20261127/ | esperado: os casos 1, 4, 5, 6, 7 e 8 saem com exit 0 nos validadores antigos, o que mostra que os testes detectam a ausência das regras
- AC-10: triagem | método: inspeção de sdd/workflow.md#triagem e um registro de teste com impacto de layout "sim" e sem qualificação vigente | esperado: a regra exige anotar "aceite visual bloqueado" e a condição de retomada antes da etapa 1, e permite seguir com os itens que não dependem do aceite visual; o registro de teste segue essa forma e passa no validate.py
- AC-11: gates de governança | método: python3 sdd/tools/validate.py --root . e python3 tools/governance/scripts/run-tests.py | esperado: exit 0 nos dois, com número de testes maior ou igual ao da baseline registrada no início da task
- AC-12: diferenças observadas | método: inventário do working tree no início (sdd/tasks/REVISOR-VISUAL-20261127/arvore-antes.txt) e no fim, com caminho, sha256, modo e, para links simbólicos, o destino; a comparação lista criações, remoções e alterações | esperado: diferenças só em arquivos permitidos, ou mudança concorrente fora do escopo preservada e documentada no registro; o inventário é evidência das diferenças observadas e não atribui autoria

- AC-13: verificação da declaração de layout | método: inspecionar a regra da etapa 8 e aplicá-la a dois diffs de teste, um com refatoração interna de Vue sem mudança renderizada e outro com mudança de layout por token compartilhado sem edição em CSS | esperado: manter a declaração “não”, com justificativa baseada no primeiro diff e corrigir a declaração não do segundo para sim, com AC visual e conferência de qualificação antes do aceite
- AC-14: ADR do gate visual | método: inspecionar o ADR novo e seu vínculo com a task | esperado: número livre; motivo, alternativas, consequência e gatilho de revisão registrados; referência ao contrato do gate e à task

### 5 - Entrega

- Arquivos e saídas: os arquivos permitidos nas restrições, mais o registro sdd/tasks/REVISOR-VISUAL-20261127.md.
- Regra de conclusão: a task está concluída quando AC-01 a AC-14 estiverem APPROVED ou NOT APPLICABLE e a seção 9 estiver preenchida. Se faltar a imagem local ou o Docker, AC-06 e AC-07 ficam UNVERIFIED e a task é reportada como bloqueada; a condição de retomada nomeia a imagem necessária. Depois, a task segue sozinha para a auditoria independente. Commit só com parecer aprovado e pedido explícito.


## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Decisão vigente do usuário, transmitida pela raiz: iniciar sobre o commit explicitamente pedido `5a5475a`, apesar de o parecer externo do catálogo seguir pendente. A decisão permite o início, não constitui parecer nem altera o registro histórico. Pedido anterior de não executar scripts referia-se aos commits concluídos; os checks locais deste prompt estão autorizados.

Etapa 0: checkout inicialmente limpo; inventário de 2.890 caminhos e trecho visual capturados antes da primeira edição. ADR-006 era o próximo número livre. O ID conserva a referência existente; abertura real em 2026-11-28. O comando `sddtask.py new` criou o registro, e a data derivada do ID foi corrigida para a data real.

Suposições: nenhuma que reduza os critérios. A sessão real isolada depende de capacidade não encontrada no ambiente disponível; não copiar credenciais, nem tratar simulação ou subagente ordinário como essa sessão. Trabalho independente prossegue; AC-06 fica UNVERIFIED sem observação real.

## 3. Especificação

Motivação: transformar obrigação de revisão visual em gate que confira isolamento, procedência e correspondência; hashes e simulações não equivalem a revisão executada. Atores: mantenedor provisiona autoridade; coordenação entrega material permitido; mecanismo supervisiona sessão; validadores conferem vínculos; verificador observa declaração e critérios. Spec: NOT APPLICABLE — governança, conforme ADR-004.

- REQ-01: Preservar baseline e inventários, sem atribuir autoria.
- REQ-02: Separar contrato e método preservando limiar e estados.
- REQ-03: Isolamento e qualificação em duas fases; invalidar configuração alterada e recusar ensaios incompletos.
- REQ-04: Impedir aceite sem declaração, qualificação vigente e recibo de procedência confiável vinculado à mesma observação; preservar legado.
- REQ-05: Conferir impacto na triagem e contra a mudança efetiva, com bloqueio e retomada explícitos.
- REQ-06: Preservar gates existentes e testar sensibilidade à ausência do gate.
- REQ-07: Documentar adoção e alternativas em ADR novo.

- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-02
- AC-04 → REQ-02
- AC-05 → REQ-03
- AC-06 → REQ-03
- AC-07 → REQ-03
- AC-08 → REQ-04
- AC-09 → REQ-04
- AC-10 → REQ-05
- AC-11 → REQ-06
- AC-12 → REQ-01
- AC-13 → REQ-05
- AC-14 → REQ-07

Cenários rejeitados: ensaio/fase ausente; acesso indevido; ferramenta inexistente tratada como negação; configuração alterada; recibo fabricado; confiança escolhida pelo executor; parecer rejeitado ou de outro alvo; materiais divergentes; declaração ausente ou sim sem AC visual.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Baseline por bytes e inventários JSONL (caminho, sha256, modo, link), escritor único | Só git diff não cobre todos metadados/não rastreados |
| D-02 | REQ-02 | Contrato permanece workflow; rubrica, captura/sanitização e achados migram para skill; mapa por bloco | Duplicação cria autoridades concorrentes |
| D-03 | REQ-03 | Docker offline por imagem local imutável, pacote permitido, sem fontes/credenciais/socket/rede; configuração canônica vincula imagem/montagens/rede/cliente/ferramentas/comando; qualificação exige duas fases reais | Shell representativo e sessão comum não provam restrição real |
| D-04 | REQ-04 | Contrato compartilhado nos dois validadores; assinatura OpenSSL e trust anchor externo protegido; allowlist legada fechada dos dois IDs | Hash ou chave fornecida pelo executor permite autoatestação; data permite retrodatação |
| D-05 | REQ-05 | Impacto de layout explícito e ACs visuais; triagem e etapa 8 confrontam semântica efetiva | Extensão ignora tokens indiretos e confunde refatoração interna |
| D-06 | REQ-06 | Fixtures descartáveis e contraprovas contra validadores anteriores; separar estrutura e frescor legado | Só funções internas não prova integração; ocultar baseline stale falseia resultado |
| D-07 | REQ-07 | ADR-006 e project documentam contrato, confiança, limite e retomada | Declarar qualificado sem sessão real confunde implementação com aceite |

A autoridade de emissão deve receber eventos/bytes diretamente da sessão supervisionada; não pode assinar payload arbitrário fornecido pelo executor. Trust anchor e chave privada ficam fora do controle do executor. Sem autoridade instalada/cliente restrito, falhar fechado; simulações injetam autoridade somente no harness, nunca por modo habilitável no registro. A fase shell não basta. Ausência de git ou cliente de rede não demonstra negação; registrar essa lacuna. AC-06 permanece UNVERIFIED até sessão real, fixture renderizada, parecer e recibo verificáveis. O ambiente indevido monta só checkout descartável com sentinela.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | coordenação, etapas 1–2 | preservar pedido e decisão posterior |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | coordenação, gate | separar autorização, execução e aceite |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | coordenação, inventário | precondições e concorrência |
| `.codex/skills/application-security/SKILL.md` | planejador, isolamento | trust anchor protegido e ensaios |
| `.codex/skills/software-design/SKILL.md` | planejador, integração | contrato compartilhado |
| `.codex/skills/software-testing/SKILL.md` | planejador, oráculos | fixtures e contraprovas |
| `.codex/skills/design-review/SKILL.md` | planejador, método | rubrica e coleta |

ADR: `docs/decisions/ADR-006-gate-revisor-visual.md` (próximo número livre na entrada).

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | baseline/inventário/registro (orquestrador) | — | AC-01, AC-12: bytes e inventário | baseline antes das edições | `workspace-integrity-engineering` |
| T-02 | D-02 | workflow e design-review (implementador); destino.md (orquestrador) | T-01 | AC-02, AC-03, AC-04: mapa/diff/inspeção | blocos mapeados, skill genérica, limiar preservado | `design-review` |
| T-03 | D-03 | tools/governance/visual-review e testes (implementador) | T-01 | AC-05, AC-07: cinco decisões e sentinela | duas fases exigidas e contraprova reprova | `application-security`, `autonomous-verification-engineering` |
| T-04 | D-04 | sdd/tools e testes gate (implementador) | T-03 | AC-08, AC-09: 12 casos e contraprova legada | vínculos e procedência conferidos nos CLIs | `software-design`, `software-testing` |
| T-05 | D-05 | template, workflow, testes declaração (implementador) | T-04 | AC-10, AC-13: bloqueio e dois diffs | declaração e descoberta tardia conferidas | `autonomous-verification-engineering` |
| T-06 | D-07 | ADR-006 e project (implementador) | T-02, T-03, T-04, T-05 | AC-14: inspeção | decisão e retomada documentadas | `software-design` |
| T-07 | D-03 | observações reais/limites (orquestrador integra verificador) | T-03, T-04 | AC-06, AC-07: duas fases e recibo | sessão observada ou UNVERIFIED explícito | `application-security` |
| T-08 | D-06 | testes finais (verificador observa, orquestrador registra) | T-02, T-03, T-04, T-05, T-06, T-07 | AC-11: validate e run-tests | exits 0 sem redução de testes | `software-testing` |
| T-09 | D-01 | inventário final/registro (orquestrador) | T-08 | AC-12: comparação árvores | diferenças permitidas ou concorrentes documentadas | `workspace-integrity-engineering` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0 em 2026-11-28; REQ-01…REQ-07, D-01…D-07, T-01…T-09 e AC-01…AC-14 cobertos. Primeira execução exit 1 por nome literal de rota interpretado como adjetivo; aplicado código inline ao nome sem alterar seu significado.

Conflitos com POL/GOV/RQ: nenhum; spec não aplicável a processo de governança conforme ADR-004. Sessão/autoridade ausentes limitam aceite, sem impedir implementação independente.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | registro, baseline, inventário e cópias anteriores | captura; new; comparação com commit inicial | 0 | abertura real 2026-11-28; bytes originais preservados |
| T-02 | workflow; destino planejado; proposta da skill preservada sem aplicação | inspeção independente baseline/diff | falha de aceite | método vigente mantido no workflow; escrita da skill bloqueada pelo sandbox |
| T-03 | mechanism.py, visual_gate.py, testes qualificação/intake | 10 testes; Docker shell e sentinela | 0; contraprova 1 esperado | duas fases exigidas; diagnóstico shell não emite qualificação |
| T-04 | validate.py, sddtask.py, visual_gate.py, testes | gate final 10 testes com subcasos dos 12 cenários e 6 contraprovas antigas | 0 | assinatura real descartável; fronteira instalada injetada somente no harness |
| T-05 | template, workflow e exemplos de diffs | fixture bloqueada; dois diffs inspecionados | 0 | declaração obrigatória; exceção fechada dos dois registros antigos |
| T-06 | ADR-006, procedimento e project | inspeção independente de conteúdo/links | 0 | estado operacional e retomada descritos |
| T-07 | logs Docker e observação independente | shell e contraprova reais; review sem instalação | 0; 1; 1 | AC-06 UNVERIFIED; não há sessão real ou autoridade provisionada |
| T-08 | observação técnica e logs finais | validate; run-tests; gate/intake focados | 0; 1; 0 | runner 314 testes/1 falha de links; discovery 318, 298 originais preservados; últimos 4 testes cobertos nos focados |
| T-09 | inventário final e diferenças | comparação independente contra whitelist | 0 | 41 diferenças/0 remoções/0 caminhos proibidos na captura; autoartefatos posteriores documentados |

Falhas e tentativas abandonadas: o primeiro gate focado executou 14 testes, com 12 falhas porque `/usr/bin/openssl` e ancestrais aparecem como uid 65534 no namespace do sandbox, enquanto a regra de produção exige root-owned; limite preservado em `focused-namespace-antes.txt`, sem afrouxar a regra. A edição autorizada da skill encontrou filesystem somente leitura; pedido de elevação ficou aguardando e foi abortado pela coordenação para prosseguir no trabalho independente, sem aprovação nem rejeição automática recebida. Não houve nova tentativa nem contorno. A primeira rodada de baseline de `run-tests.py`, iniciada após `sddtask.py new`, observou o registro ainda incompleto e os links relativos da baseline literal: 298 testes, 2 falhas, exit 1. Saídas preservadas em `testes-antes.txt`/`testes-antes.json`; não usadas como baseline limpa. Reexecução em cópia temporária por `git archive HEAD` mediu o HEAD inicialmente limpo, sem modificar arquivos históricos: exit 0, 298 testes, zero falhas/erros/skips (`testes-head-baseline.txt` e `testes-head-baseline.json`). O snapshot literal expõe conflito com o verificador de links; decisão sobre extensão do artefato foi remetida ao mantenedor sem alterar bytes ou checker.

A primeira tentativa Docker sem `:Z` falhou na leitura positiva/sentinela por SELinux; relato do implementador, sem artefato bruto preservado. Os JSONs atuais são somente das execuções corrigidas com material descartável relabelado. Não atribuir log/hash da rodada final à tentativa inicial.

Revisão de segurança corrigiu PATH/ambiente de OpenSSL, tipos de AC, vínculo ao texto do critério e travessia por symlink/FIFO no intake. Autoridade real não foi instalada. Todos os arquivos de implementação tiveram dono único; a coordenação gravou somente registro e artefatos. Nenhuma mudança concorrente fora do escopo foi observada.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/REVISOR-VISUAL-20261127/secao-antes.md` | material | `8b6369b78e0577b61b41c1737484f7823c043d658664941499726288ebc183f9` |
| I-02 | `sdd/tasks/REVISOR-VISUAL-20261127/baseline-conferencia.txt` | oráculo | `96bf0c15ff51f5790a816864922ee912f6ea468d9ecdc5485ef5a36118061059` |
| I-03 | `sdd/workflow.md` | material | `40ce43fcd44dd729c120efea3110ab5746bfb66d70cf8fb1a62c9ef520c15262` |
| I-04 | `sdd/tasks/REVISOR-VISUAL-20261127/destino.md` | material | `f9c76632fb9c9b944bbafd58210d13f7e95d616ffedf2262d737557c649d5127` |
| I-05 | `.codex/skills/design-review/references/review-method.md` | material | `95092f1c5bb1ac87c3dc6739cd9a5e50b2355c8d1af1fccaf93a839e0ab5d9c2` |
| I-06 | `sdd/tools/visual_gate.py` | material | `c7a92108eb8569afd29b1d15b204a40d738be6ea9ca7e1a26faa4d3e883b6215` |
| I-07 | `tools/governance/visual-review/mechanism.py` | material | `4d16170e0bf2db720ed2f77044ea1ad0e66b2a0e65b95436b050ac505c00294a` |
| I-08 | `sdd/tools/tests/test_visual_gate.py` | oráculo | `f81968b3fe162e5b3b2de2f025820da34247e6cb0e4348c91ded0e37f9be91fb` |
| I-09 | `tools/governance/tests/test_visual_qualification.py` | oráculo | `a4db5aacf507a38d8a76ed68814e49af1083cd5107af241e7fa97a8e25e2b2cf` |
| I-10 | `tools/governance/tests/test_visual_intake.py` | oráculo | `71c2efc16accbf58decc2b10e446195134421b19540f62cd18ea42ef0fd44fc8` |
| I-11 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-gate.txt` | oráculo | `b62379f389a208ca2ecbd495d2fbde09fa703fc1f05cd5692e8dfadcce07207a` |
| I-12 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-mechanism.txt` | oráculo | `a9b17e2cba9ff51053c9590ecaf7763c455469d5e119c18eb0707208a3316af7` |
| I-13 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-shell.json` | material | `a971822ceaf66e57d472a4a2bddd7095430e3b2566f9344289af3904cafd5346` |
| I-14 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-counter.json` | material | `cb30809aa8bf6a771eb3fc9db54282cc5e3f9ca164c0805e81fb4431602855ee` |
| I-15 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-no-authority.txt` | oráculo | `0a9f4761d802d7e39fb94bb75e20583f1fb251fe7119664c0289aaa2659e35a0` |
| I-16 | `sdd/templates/task.md` | material | `7e9a9ca0e41c4f59253d0cac983168616cac22b99b7bff1d4ede40f66ce4cd19` |
| I-17 | `sdd/tools/validate.py` | material | `b12ee67621da64be7cbcfe383beecd7c05253e47b36982b736b9f248f544b248` |
| I-18 | `sdd/tools/sddtask.py` | material | `4860eca20dab8600602830039be3d28bde09a302058b9a8f47f223a04b0ee4c4` |
| I-19 | `sdd/tasks/REVISOR-VISUAL-20261127/legado-antes.json` | oráculo | `b0b57289e32fbb759a4e850b0ef111d7606edeabc2eb2cb8cb922554e40c9133` |
| I-20 | `sdd/tasks/REVISOR-VISUAL-20261127/legado-depois.json` | oráculo | `107b91823f34a79011e7796954d84ae1438dc7df1b4e35a0c09e5ba05d69f6cb` |
| I-21 | `sdd/tasks/REVISOR-VISUAL-20261127/independente-validate.txt` | oráculo | `c443946106db916763d308d9dfe0c96c9c8784e041fe4942b0a299d2f25e6b24` |
| I-22 | `sdd/tasks/REVISOR-VISUAL-20261127/testes-head-baseline.json` | oráculo | `af94cf0a4eae0c2e82f340589d0c60ea63decfe1f0cad3817149ae8b586a2fc5` |
| I-23 | `sdd/tasks/REVISOR-VISUAL-20261127/parecer-tecnico.md` | oráculo | `2d50171adf6d4935db88c4374ba0821a8948ba45c145e8ef2316a60b0856cd89` |
| I-24 | `sdd/tasks/REVISOR-VISUAL-20261127/links-final.txt` | oráculo | `41c803b546dbb455aa76e53ccc8bda8884a0aa73b1d5477ccd3ee5e2b98aeef9` |
| I-25 | `sdd/tasks/REVISOR-VISUAL-20261127/arvore-antes.txt` | oráculo | `6f8b1f3c83f3f42b6ab45d602aa95a3c6d0a818c2cf3ca63951ddc8a688fea07` |
| I-26 | `sdd/tasks/REVISOR-VISUAL-20261127/arvore-depois.txt` | material | `0bcc1215722e5a1111742343a0b4e4b991af0b777ecc47c7199fb3746d66219d` |
| I-27 | `sdd/tasks/REVISOR-VISUAL-20261127/diferencas.json` | material | `a70dab612e77c0d5dfe2fe9984ba6ae06071b306d21dd5bb5972b03b8e2de837` |
| I-28 | `tools/governance/visual-review/layout-examples.md` | material | `197d77e6d77428dcf2a49fdb0617a867d887eaf05acfe037e5424e7839fd1cf7` |
| I-29 | `docs/decisions/ADR-006-gate-revisor-visual.md` | material | `a805063e89849b5b05672535e35bf6cc872e49e7fb86ac47e82d6077f5074238` |
| I-30 | `sdd/project.md` | material | `5dce30743b792b838ef7d4a52cff3557be79c715a0ca9358f77734733ac59e9b` |
| I-31 | `sdd/constitution.md` | oráculo | `b9264ac57081516e1cbda014b834b2e2e5e58e2cddc241be024d6ebb535f3c38` |
| I-32 | `tools/governance/visual-review/README.md` | material | `0ed81e7f16ffd949f48760acb3b672aa1500d0b4047adddeae65871e53d6a5ca` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `085f06926505945380c67bdcd0e87fe08d09af028d5f34d757d9877df900c774` | comparação de bytes com git show 5a5475a; new e abertura | I-01, I-02, I-23 | 4.606 bytes iguais; registro criado pela ferramenta e data real corrigida | APPROVED |
| AC-02 | `24d8ee08c8698c1e088f0670689f1fd7cfcbcea0368294c4d407c55573447071` | inspeção baseline, mapa e destinos atuais | I-01, I-03, I-04, I-05, I-23 | mapa cobre blocos; transferência para skill não aplicada | REJECTED |
| AC-03 | `86193baa9a383d4f05caeabdc849de7e5609f1efd210cf124bdee0748ef61936` | diff da skill e inspeção do sujeito da migração | I-05, I-23 | diff vazio; não há texto novo para qualificar a migração genérica | UNVERIFIED |
| AC-04 | `8353de3e95a1c3d864483b1e1b46bc12389e296cc2887ee1d769d72792f81707` | comparação do limiar, estados e nomes da escala | I-01, I-03, I-05, I-23 | limiar/estados preservados; nomes continuam definidos no workflow, não na skill exigida | REJECTED |
| AC-05 | `cbe32822a8f958a4646a171c51110da6d40b526a9a3bec23478c59569f1e0178` | testes das cinco classes e seis eixos da configuração | I-06, I-09, I-12, I-23 | sete testes de decisão aprovados; somente caso positivo simulado emite; alterações invalidam | APPROVED |
| AC-06 | `b7a6c974fb1d40ac170d9d03cdb95d65f362830844238aba392c810e1bf5c73a` | inspeção operacional e tentativa review sem instalação protegida | I-07, I-13, I-15, I-23, I-32 | shell observado; nenhuma sessão real/autoridade/adaptador provisionados; review recusa com exit 1 | UNVERIFIED |
| AC-07 | `c5f1e85f90980134b7d202bbb568fb1dc61a5e6ef327ea0ef4b262af0bea9dfc` | Docker real shell --counterexample e replay independente | I-07, I-13, I-14, I-23 | sentinela lida, checkout FAIL, exit 1 e nenhuma qualificação; cobertura limitada à fase shell | APPROVED |
| AC-08 | `331aa2974e18c2b6aaaab5dd2e7443bc043daa1a1dd13d8b4ad00fc524d4aa35` | dois CLIs, matriz de 12 casos e legado antes/depois | I-06, I-17, I-18, I-08, I-11, I-19, I-20, I-23 | fixture válida aceita; rejeições especificadas; legado estrutura preservada; catálogo evidencia stale pelos inputs alterados | APPROVED |
| AC-09 | `01dd39c46697cf2e45e975edda138150b27ab8d7fc9701ba8818ba92a83e6be9` | seis contraprovas nos validadores anteriores por subprocesso | I-06, I-17, I-18, I-08, I-11, I-23 | casos 1,4,5,6,7,8 aceitos nos antigos; rejeitados nos atuais | APPROVED |
| AC-10 | `418ab5f7b840255c04b7bd48fd0dbe22259a9bb177397f5fe9d04ecbd8fbea14` | inspeção triagem e fixture de bloqueio inicial | I-03, I-16, I-08, I-11, I-23 | bloqueio/retomada antes do prompt; UNVERIFIED aceito; trabalho independente permitido | APPROVED |
| AC-11 | `390630af4b0bacd6b8bb23782ede9459b7e988dbe0cea5a6df3b4e5322eace1d` | validate geral; run-tests; descoberta e focados finais | I-06, I-07, I-10, I-17, I-18, I-21, I-22, I-23, I-24 | validate 0; runner 314 testes/1 falha pelos quatro links da baseline; discovery final 318, 298 originais preservados, últimos quatro passaram nos focados | REJECTED |
| AC-12 | `54b83c8935d64c1433c9bd650a668f35f46d2e20ae899b53178d6a404db13a2f` | comparação independente dos inventários e whitelist | I-25, I-26, I-27, I-23 | 2.890→2.924 entradas; 41 diferenças, 0 remoções, 0 caminhos proibidos; autoartefatos posteriores explicitados | APPROVED |
| AC-13 | `a70db283742543165375a417622f2fd9d1fb64eb0b85a523eb90ac76a67e79d5` | inspeção semântica de dois diffs de teste | I-03, I-28, I-23 | Vue interno mantém não; token exige sim, AC visual e qualificação sob premissa da fixture | APPROVED |
| AC-14 | `a6aa5fcbaf03f82830f579ed81ec496d35c69959391ce9c2a305d38a93540f7d` | inspeção ADR e número livre na entrada | I-29, I-30, I-31, I-23 | ADR-006 contém motivo, alternativas, consequências, gatilho, contrato e task | APPROVED |

Contexto do validador: independente do implementador; parecer técnico interno integrado pela coordenação. Este contexto não é revisor visual isolado nem auditor externo. Inputs e hashes preenchidos exclusivamente por sddtask.py evidence. Simulações de autoridade não qualificam a sessão real.

Conferência da declaração de layout: consideradas superfícies de produto, template de registros e fixtures de diagnóstico. O diff efetivo muda governança, validadores, testes e documentação; não altera application nem composição renderizada do produto. Mantida declaração “não”. Os dois exemplos de AC-13 são insumos de teste, não modificações de layout do produto.

## 9. Fechamento

- Documentação: workflow, template, procedimento, exemplos e ADR-006 atualizados; migração design-review pendente, com proposta não aplicada preservada no diretório da task.
- `sdd/project.md`: atualizado com estado operacional honesto e limites.
- Inputs da seção 8 alterados no fechamento: nenhum input de implementação após freeze; autoartefatos e registro foram escritos depois da captura de inventário, conforme limite declarado.
- Checks de governança: validate exit 0; run-tests exit 1 (314 testes, única falha de links da baseline); check-ox reproduziu os quatro links, exit 1; focados finais gate 10 e qualificação/intake 10 passaram; discovery final 318 testes, todos os 298 da baseline preservados. Não executada verificação completa.
- Pendências: AC-02/03/04 — gravação da skill não ocorreu; retomar com escrita permitida e aplicar proposta sobre base reconferida, migrar método e revalidar. AC-06 — provisionar autoridade, supervisor/adaptador protegidos e sessão real isolada; executar as duas fases e fixture renderizada com recibo aceito pelos dois validadores. AC-11 — decisão do mantenedor sobre extensão da baseline literal ainda ausente; preservar bytes e nome até decisão, corrigir links sem afrouxar checker e repetir gates. Não interpretar espera como autorização.
- Evidência final: `sddtask.py evidence --write` e `--check --require-all` executados; check exit 0, 46 verificações atuais. Estados REJECTED/UNVERIFIED permanecem, portanto frescor não equivale a aceite. Planejador, implementador e verificador encerraram; nenhuma delegação ativa.
- Auditoria independente externa: pendente; nenhuma aprovação externa foi emitida ou presumida. O início sobre 5a5475a registra decisão de execução, não parecer do catálogo.
- Estado final: bloqueada; critérios obrigatórios REJECTED/UNVERIFIED impedem conclusão. Sem commit, tag, push, publicação, download ou edição dos registros históricos. Task GOVERNANCA-COMPACTA permanece separada e não iniciada nesta execução.
