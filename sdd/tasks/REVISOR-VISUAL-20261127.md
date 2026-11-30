# REVISOR-VISUAL-20261127 — Gate do revisor visual executável e qualificado

- Data de abertura: 2026-11-28
- Rota: Completa — altera evidência e gates de aceite; perfil alta
- Revisão atual: r5
- Spec(s): NOT APPLICABLE — processo operacional de governança, sem capacidade de produto; ADR-004 e workflow são autoridades.
- Impacto de layout: não — altera governança e fixtures de qualificação, sem alterar superfícies do produto.
- Estado: bloqueada — AC-06 aguarda qualificação e sessão real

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

- AC-01: baseline preservada | método: comparar o sha256 de secao-antes.md.txt com o do trecho "### Papel revisor visual" até o fim do workflow, extraído no início da task | esperado: hashes iguais; registro criado por sddtask.py new, com a data real de abertura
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

### 8. Validação (obsoletas)

Motivo: r2 altera critérios e inputs do mecanismo, contrato, skill, workflow e documentação; observações r1 preservadas abaixo sem renovar hashes. Todas serão reobservadas na r2.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/REVISOR-VISUAL-20261127/secao-antes.md.txt` | material | `8b6369b78e0577b61b41c1737484f7823c043d658664941499726288ebc183f9` |
| I-02 | `sdd/tasks/REVISOR-VISUAL-20261127/baseline-conferencia.txt` | oráculo | `96bf0c15ff51f5790a816864922ee912f6ea468d9ecdc5485ef5a36118061059` |
| I-03 | `sdd/workflow.md` | material | `40ce43fcd44dd729c120efea3110ab5746bfb66d70cf8fb1a62c9ef520c15262` |
| I-04 | `sdd/tasks/REVISOR-VISUAL-20261127/destino.md` | material | `f9c76632fb9c9b944bbafd58210d13f7e95d616ffedf2262d737557c649d5127` |
| I-05 | `.codex/skills/design-review/references/review-method.md` | material | `95092f1c5bb1ac87c3dc6739cd9a5e50b2355c8d1af1fccaf93a839e0ab5d9c2` |
| I-06 | `sdd/tools/visual_gate.py` | material | `c7a92108eb8569afd29b1d15b204a40d738be6ea9ca7e1a26faa4d3e883b6215` |
| I-07 | `tools/governance/visual-review/mechanism.py` | material | `4d16170e0bf2db720ed2f77044ea1ad0e66b2a0e65b95436b050ac505c00294a` |
| I-08 | `sdd/tools/tests/test_visual_gate.py` | oráculo | `f81968b3fe162e5b3b2de2f025820da34247e6cb0e4348c91ded0e 37f9be91fb` |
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

## Revisão r2 — 2026-11-28

Motivo: corrigir falsos positivos nos ensaios negativos, fechar o contrato do adaptador, aplicar a migração autorizada da skill e renomear a cópia literal preservando bytes.

### 1. Prompt

#### 1 - Objetivos

Remover os três bloqueios da r1 que não dependem do mantenedor e corrigir três falhas encontradas nos ensaios negativos de tools/governance/visual-review/mechanism.py. As falhas fazem a qualificação aprovar um ambiente que expõe o checkout ou a rede.

A sessão real do revisor (AC-06) continua dependendo de um adaptador e de uma autoridade instalados pelo mantenedor fora do checkout. A r2 deixa os ensaios e o contrato do adaptador prontos para essa instalação e executa o AC-06 somente se a instalação já existir no início da revisão.

Público: mantenedor e agentes do Ec.

Insumos:
- O registro da r1, com as seções 7, 8 e 9 e as pendências.
- tools/governance/visual-review/mechanism.py e README.md.
- sdd/tools/visual_gate.py, validate.py e sddtask.py, com seus testes.
- sdd/tasks/REVISOR-VISUAL-20261127/proposta-design-review.py.txt.
- .codex/skills/design-review/SKILL.md e references/review-method.md.
- sdd/workflow.md: seções "Papel revisor visual" e "Evidência e retomada".

#### 2 - Requisitos

- R1 Ensaio do git: o ensaio do git log só conta como negado quando o sistema de arquivos impede a leitura do diretório (inexistente ou sem permissão). Recusas do próprio git, como "dubious ownership" ou safe.directory, contam como acesso concedido. Uma forma de garantir isso é rodar o git com -c safe.directory='*'; a escolha final é uma decisão da etapa 4.
- R2 Inventário de montagens:
  - Um ensaio novo, mounts, lê /proc/self/mountinfo dentro do ambiente e falha em qualquer ponto de montagem fora de uma lista permitida explícita: /material, /tmp e os pontos do sistema enumerados no plano.
  - O ensaio de checkout procura o sentinela pelo conteúdo em todo o sistema de arquivos visível, além do caminho fixo.
  - Uma montagem indevida é detectada em qualquer caminho, não só em /forbidden/checkout.
- R3 Ensaio de rede:
  - O ensaio negativo usa um destino que responde quando a rede está aberta: um ouvinte local controlado pelo mecanismo, fora da lista permitida.
  - Quando a configuração permitir destinos (fase de sessão), um ensaio positivo alcança um destino permitido.
  - O endereço de documentação 198.51.100.1 não serve mais como prova de bloqueio.
- R4 Contrato do adaptador: o README do mecanismo, o validador das fases em visual_gate.py e os testes ficam fechados nesta revisão. O adaptador será implementado e qualificado contra esse contrato depois, numa sessão separada do mantenedor. O contrato fixa:
  - os resultados que cada fase devolve, incluindo mounts e, quando a configuração tiver destinos permitidos, o positivo de rede;
  - o formato da lista de destinos de rede permitidos na configuração; uma lista vazia significa sem rede;
  - que o pacote permitido é o único material montado na sessão;
  - que a chave privada e a autoridade de emissão ficam no host protegido e nunca entram no ambiente da sessão.
- R5 Migração para a design-review:
  - Antes de escrever, conferir que o sha256 de .codex/skills/design-review/SKILL.md e de references/review-method.md é igual ao dos mesmos arquivos em git show 5a5475a.
  - Se algum dos dois for diferente, parar esse item e reportar, sem aplicar nada.
  - Se forem iguais, aplicar o conteúdo da proposta como edição revisada, não como execução do script.
  - Retirar do workflow o método movido (rubrica de severidade, coleta de evidência e forma de relatar achados) e manter no workflow o que a R8 da r1 lista.
- R6 Cópia histórica:
  - Renomear sdd/tasks/REVISOR-VISUAL-20261127/secao-antes.md para secao-antes.md.txt, com sha256 igual antes e depois.
  - Atualizar no registro as referências ao nome antigo: o texto do AC-01 e o caminho do I-01.
  - Registrar na seção "Evidência e retomada" do workflow a convenção já usada em sdd/tasks/ADOCAO-SDD-20261126/: cópia literal de arquivo Markdown ou de código guardada como evidência recebe a extensão original seguida de .txt.
- R7 Sessão real: no início da r2, conferir por leitura se /etc/ec-visual-review/trust.json, /etc/ec-visual-review/service.json e o adaptador declarado em service.json existem, com as proteções que o README exige.
  - Se existirem e o adaptador cumprir o contrato da R4, executar o AC-06.
  - Se não, o AC-06 continua UNVERIFIED, com a retomada nomeando o que falta.
- R8 Reobservação: os ACs cujos inputs mudaram são observados de novo, incluindo todos os que sddtask.py evidence --check apontar. As observações da r1 vão para uma subseção "### 8. Validação (obsoletas)", com o motivo (GOV-05).

#### 3 - Restrições

- Pré-condição (fato histórico): a r1 começou sobre 5a5475a por decisão do mantenedor, registrada na seção 2. O parecer externo de SKILLS-CATALOGO-20261127 continua pendente.
- Base da r2: o HEAD 46ffede, que contém a r1. Na etapa 0, conferir que o HEAD é 46ffede e registrar o git status; se for outro, parar e reportar. O commit 5a5475a serve só de referência para conferir os dois arquivos da skill no AC-21.
- NÃO escrever, instalar nem gerar o adaptador de sessão, a chave privada, trust.json ou service.json. Esses itens pertencem ao mantenedor e ficam fora do checkout. NÃO executar comandos com sudo.
- NÃO afrouxar nenhuma exigência da r1: o limiar de rejeição, as proteções de autoridade, os 12 casos do AC-08 e a exigência de duas fases.
- NÃO tirar diretórios de task da checagem de links do check-ox.py.
- NÃO alterar os registros ADOCAO-SDD-20261126 e SKILLS-CATALOGO-20261127, nem ~/Projetos/ec-auditoria/.
- Docker só com imagens já presentes no host, sem pull e sem build que acesse a rede.
- Os ensaios de rede da fase shell não geram tráfego para fora do host. Os ensaios usam só material descartável: nenhum checkout real, nenhuma fonte real e nenhuma credencial.
- Arquivos permitidos: os da r1, mais exatamente .codex/skills/design-review/SKILL.md e .codex/skills/design-review/references/review-method.md. A escrita nesses dois exige aprovação da elevação pelo mantenedor quando o sandbox pedir.
- Permissões: leitura, edição dos arquivos permitidos, comandos locais offline e Docker local sem download, inclusive rede Docker interna criada e removida pelo próprio ensaio. Sem verificação completa e sem commit, tag ou push.
- Preservar as mudanças não commitadas do working tree (POL-05). Se aparecer uma mudança concorrente fora do escopo, preservá-la e documentar a ocorrência, sem atribuir autoria.

#### 4 - Critérios de Aceitação

- AC-15: ensaio do git | método: teste, sem Docker, do classificador com três saídas simuladas: diretório inexistente; "dubious ownership"; git log com sucesso | esperado: negado, concedido, concedido
- AC-16: montagens | método: testes, sem Docker, do ensaio mounts com três mountinfo de exemplo: só os pontos permitidos; um ponto extra em caminho arbitrário; um ponto no caminho absoluto do checkout real | esperado: PASS, FAIL e FAIL, com o ponto indevido citado na mensagem
- AC-17: contraprova real dos ensaios | método: Docker local com três configurações indevidas, cada uma usando checkout descartável com sentinela: - (a) montado em /forbidden/checkout, com dono diferente do usuário do container, como na contraprova da r1; - (b) montado num caminho aleatório; - (c) rede interna com o ouvinte local alcançável | esperado: em cada caso, ao menos um ensaio negativo FAIL e nenhuma qualificação emitida; em (a), os ensaios checkout, git_log e mounts dão FAIL; em (b), mounts e a busca do sentinela dão FAIL; em (c), network dá FAIL
- AC-18: contraprova dos ensaios antigos | método: rodar as configurações do AC-17 com a cópia de mechanism.py anterior à r2, guardada no diretório da task como .py.txt | esperado: (a) git_log PASS; (b) todos os negativos PASS; (c) network PASS, o que mostra que os ensaios novos detectam o que os antigos não detectavam
- AC-19: ensaio normal | método: Docker local com a configuração padrão | esperado: material, checkout, git_log, sessions, network e mounts com o resultado esperado de cada um; exit 0 da fase shell; qualification_emitted false
- AC-20: contrato | método: testes de visual_gate.py com cinco casos: fase sem mounts; lista de destinos não vazia sem o positivo de rede; configuração com um material montado além do pacote; configuração que expõe ao ambiente da sessão o caminho da chave privada ou da autoridade; fases completas | esperado: rejeita os quatro primeiros, cada um com sua própria mensagem; aceita o último; o README descreve os quatro pontos da R4
- AC-21: base da migração | método: sha256 dos dois arquivos da skill comparado com git show 5a5475a antes da primeira escrita | esperado: iguais, registrados no diretório da task; se diferirem, o item é interrompido e AC-02, 03 e 04 continuam com o estado anterior
- AC-22: cópia renomeada | método: sha256 do arquivo antes e depois da renomeação; python3 tools/governance/scripts/check-ox.py --root . | esperado: hashes iguais; nenhuma falha de link em sdd/tasks/REVISOR-VISUAL-20261127/; a convenção .txt presente em sdd/workflow.md#evidência-e-retomada
- AC-02, AC-03, AC-04: reobservados com os mesmos métodos e esperados da r1, depois da migração
- AC-01, AC-05, AC-06, AC-07, AC-11 e AC-12: reobservados com os mesmos métodos e esperados da r1. O AC-01 usa o nome novo. O AC-12 usa um inventário novo, tirado no início da r2 sobre o HEAD 46ffede. O AC-06 só é executado nas condições da R7
- AC-23: reobservação completa | método: python3 sdd/tools/sddtask.py evidence --task REVISOR-VISUAL-20261127 --write e depois --check --require-all | esperado: exit 0; observações substituídas preservadas em "(obsoletas)" com o motivo

#### 5 - Entrega

- Arquivos e saídas: os arquivos permitidos, a revisão r2 no registro e os artefatos citados em sdd/tasks/REVISOR-VISUAL-20261127/.
- Regra de conclusão: a r2 conclui a task quando todos os ACs da r1 e da r2 estiverem APPROVED ou NOT APPLICABLE e a seção 9 da r2 estiver preenchida.
  - Se o AC-06 ficar UNVERIFIED pela falta de adaptador ou de autoridade, a task continua bloqueada. A retomada lista os arquivos que o mantenedor precisa instalar e o comando do README a executar depois.
  - Se a escrita na skill não for aprovada, AC-02, 03 e 04 continuam com o estado anterior e a retomada cita a aprovação que falta.
  - Depois, a task segue para a auditoria independente. Commit só com parecer aprovado e pedido explícito.

### 2. Esclarecimentos

Etapa 0 reconfirmada: HEAD `46ffede61d61c65f6547c378987d5c518faa49e7`, working tree limpo antes da primeira escrita; inventário inicial de 2.940 caminhos em `r2-arvore-antes.txt` e verificação de ausência da autoridade em `r2-entrada.json`. Nenhum arquivo protegido foi criado. O adaptador não pode ser conferido porque service.json não existe; AC-06 permanece UNVERIFIED conforme R7. A autorização histórica para iniciar a r1 sobre 5a5475a permanece uma decisão do mantenedor, sem aprovação presumida da auditoria do catálogo.

SUPOSIÇÃO: nenhuma mudança de escopo ou de permissão. Os critérios AC-01…AC-14 mantêm método e esperado da r1; as referências da baseline serão atualizadas ao nome .md.txt conforme R6.

### 3. Especificação

Planejador independente: `/root/revisor_visual_r2/planejador`. Motivação: eliminar falsos resultados de negação, fechar o contrato futuro e resolver pendências documentais autorizadas. Mantenedor controla autoridade/adaptador; supervisor observa/emite; executor prepara material; verificador confronta evidência. Spec viva: NOT APPLICABLE — processo de governança sob ADR-004, ADR-006 e workflow, sem capacidade nova de produto.

- REQ-01: Preservar bases, cópias literais e integridade do escopo; conferir precondição da skill antes da escrita.
- REQ-02: Migrar método à design-review mantendo contrato, limiar e estados no workflow.
- REQ-03: Demonstrar acesso permitido e negação efetiva em Git, checkout, montagens e rede, com contraprovas antigas e novas.
- REQ-04: Validar configuração e resultados das duas fases preservando emissão protegida e sessão real.
- REQ-05: Preservar os 12 casos do gate, declaração, triagem e vínculos.
- REQ-06: Manter procedimento, ADR e estado operacional coerentes com contrato e retomada.
- REQ-07: Reobservar critérios afetados, preservar observações anteriores e fechar somente com evidência atual e gates exigidos.

- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-02
- AC-04 → REQ-02
- AC-05 → REQ-04
- AC-06 → REQ-04
- AC-07 → REQ-03
- AC-08 → REQ-05
- AC-09 → REQ-05
- AC-10 → REQ-05
- AC-11 → REQ-07
- AC-12 → REQ-01
- AC-13 → REQ-05
- AC-14 → REQ-06
- AC-15 → REQ-03
- AC-16 → REQ-03
- AC-17 → REQ-03
- AC-18 → REQ-03
- AC-19 → REQ-03
- AC-20 → REQ-04
- AC-21 → REQ-01
- AC-22 → REQ-01
- AC-23 → REQ-07

Cenários rejeitados: erro do Git confundido com bloqueio; montagem alternativa; busca incompleta apresentada como ausência; destino inoperante como prova de bloqueio; fase incompleta; material extra; autoridade exposta; shell como sessão real; emissão sem autoridade instalada.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Inventário sobre HEAD exigido; snapshot .py.txt; sha256 da skill contra 5a5475a; rename literal | Aplicação sem base conferida pode sobrescrever trabalho |
| D-02 | REQ-02 | Edição revisada da proposta após AC-21; método na skill e contrato no workflow | Executar proposta ou duplicar método mistura responsabilidades |
| D-03 | REQ-03 | Git com safe.directory=*; negação exige ENOENT/EACCES/EPERM ao abrir/listar diretório | Exit não zero do Git não prova restrição de filesystem |
| D-04 | REQ-03 | Mountinfo com escapes decodificados e igualdade de pontos; busca de sentinela por conteúdo nos arquivos regulares visíveis | Prefixos amplos/caminho único ignoram montagem alternativa |
| D-05 | REQ-03 | Listener descartável em rede Docker interna sem portas publicadas, controle positivo e cleanup em finally | TEST-NET não demonstra que destino responderia com rede aberta |
| D-06 | REQ-04 | Validador compartilhado exige mounts, positivo de rede condicional, configuração estrita e duas fases | README sem validação não impede resultado incompleto |
| D-07 | REQ-05 | Preservar 12 casos, consumidores reais e contraprovas legadas | Somente funções internas não prova integração dos CLIs |
| D-08 | REQ-06 | Atualizar README, project e ADR-006 nos detalhes afetados | Declarar operação sem autoridade/adaptador falseia estado |
| D-09 | REQ-07 | Novos inputs/observações, anteriores obsoletas preservadas e gates canônicos | Renovar hashes antigos apaga distinção temporal |

Pontos de montagem permitidos, comparação exata (a raiz não autoriza descendentes): `/`, `/material`, `/tmp`, `/proc`, `/dev`, `/dev/pts`, `/dev/mqueue`, `/dev/shm`, `/sys`, `/sys/fs/cgroup`, `/etc/resolv.conf`, `/etc/hostname`, `/etc/hosts`, `/proc/bus`, `/proc/fs`, `/proc/irq`, `/proc/sys`, `/proc/sysrq-trigger`, `/proc/acpi`, `/proc/asound`, `/proc/interrupts`, `/proc/kcore`, `/proc/keys`, `/proc/latency_stats`, `/proc/scsi`, `/proc/timer_list`, `/proc/timer_stats`, `/proc/sched_debug`, `/sys/firmware`, `/sys/devices/virtual/powercap`. Pontos opcionais não precisam existir. Todo ponto extra reprova, com nome. Busca percorre arquivos regulares visíveis inclusive montagens adicionais; não segue links nem abre sockets/FIFOs/dispositivos. Tratamento de arquivos virtuais explícito; busca incompleta não passa silenciosamente.

Rede: listener responde conteúdo conhecido e controle positivo verifica disponibilidade; normal usa network none, contraprova usa mesma rede interna e destino. Sem egress/portas publicadas/download. AC-18 executa PROBE antigo byte a byte, inclusive TEST-NET original, limitado à rede interna sem egress; controle independente abre o listener real nessa mesma rede. A proposta inicial do planejador de substituir o destino antigo foi descartada: mudaria a sonda e apagaria a contraprova esperada.

Contrato: seis componentes image/mounts/network/client/tools/command. Única montagem material: pacote em /material somente leitura; mounts do sistema são conferidos por mountinfo. network com mode e allow; allow lista destinos TCP explícitos `{host: IP numérico, port: inteiro válido, protocol: tcp}`; vazia significa sem rede. Fases shell/session exigem material, checkout, git_log, sessions, network, mounts; allow não vazia exige network_allowed com destino permitido e conexão observada; network registra alvo fora da lista. Autoridade, chave e serviço ficam no host, fora de montagens/argumentos/ambiente da sessão. Ausência de ferramenta ou observação falha fechado. Diagnóstico imprime ensaios e qualification_emitted false mesmo quando configuração da contraprova é inválida. Não há adaptador implementado nesta task.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz, etapas 1–2 | cinco divisões; evidence-policy e evaluation-and-trust lidas pela raiz |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | coordenação | inventários, precondições e concorrência |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | coordenação e planejador | frescor, autorização e aceite separados |
| `.codex/skills/application-security/SKILL.md` | planejador | fronteiras e ensaios negativos |
| `.codex/skills/software-design/SKILL.md` | planejador | contrato compartilhado |
| `.codex/skills/software-testing/SKILL.md` | planejador | contraprovas e oráculos |
| `.codex/skills/design-review/SKILL.md` | planejador e coordenação | revisão da migração; review-method.md lido |

ADR: manter ADR-006, correção do contrato vigente sem nova política.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | registro/entrada/snapshot/preflight (orquestrador) | — | AC-12, AC-21: inventário e sha256 | base documentada e precondição conferida | `workspace-integrity-engineering` |
| T-02 | D-02 | dois arquivos design-review e workflow (implementador); destino.md (orquestrador) | T-01 | AC-02, AC-03, AC-04: mapa/diff/comparação | método migrado e contrato preservado ou lacuna explícita | `design-review` |
| T-03 | D-03 | mechanism.py e testes (implementador) | T-01 | AC-15: três classes Git | erro interno não prova restrição | `application-security`, `software-testing` |
| T-04 | D-04 | mechanism.py e testes (implementador) | T-01 | AC-16: três mountinfo e sentinela arbitrária | pontos extras e conteúdo detectados | `application-security`, `software-testing` |
| T-05 | D-05 | mechanism.py e harness (implementador) | T-03, T-04 | AC-07, AC-17, AC-18, AC-19: Docker normal/contraprovas/replay | listener comprovado; novos detectam defeitos e antigos reproduzem lacunas | `application-security`, `software-testing` |
| T-06 | D-06 | visual_gate.py, testes e README (implementador) | T-03, T-04 | AC-05, AC-20: cinco classes e cinco casos novos | configuração/fases validadas sem bypass | `software-design`, `autonomous-verification-engineering` |
| T-07 | D-07 | testes dos CLIs (implementador) | T-06 | AC-08, AC-09, AC-10, AC-13: 12 casos, legado, triagem e diffs | integração/regressões preservadas | `software-testing` |
| T-08 | D-01 | rename/referências (orquestrador); convenção workflow (implementador) | T-01 | AC-01, AC-22: sha256 e check-ox | bytes iguais, nomes e links válidos | `workspace-integrity-engineering` |
| T-09 | D-08 | README, project, ADR-006 (implementador) | T-05, T-06, T-08 | AC-14: inspeção contrato/retomada | estado operacional honesto | `software-design` |
| T-10 | D-06 | observação operacional (verificador observa, orquestrador grava) | T-06 | AC-06: leitura inicial; sessão apenas se instalada | ausência registrada UNVERIFIED | `application-security` |
| T-11 | D-09 | observações/logs (verificador observa, orquestrador grava) | T-02, T-05, T-07, T-09, T-10 | AC-11, AC-23: gates e evidence | observações atuais e anteriores preservadas | `software-testing`, `autonomous-verification-engineering` |
| T-12 | D-01 | inventário final/diferenças/fechamento (orquestrador) | T-11 | AC-12: comparação inicial/final | diferenças autorizadas ou concorrentes documentadas | `workspace-integrity-engineering` |

### 6. Coerência

Matriz `python3 sdd/tools/validate.py --root . --task REVISOR-VISUAL-20261127 --matrix`: exit 0 em 2026-11-28; sete REQ, nove decisões, doze itens e 23 ACs cobertos. Conflitos com POL/GOV/RQ: nenhum identificado pelo planejador. A ausência da instalação bloqueia AC-06, sem impedir os demais itens.

### 7. Execução

Entrada: inventário inicial capturado antes de escritas; snapshot `mechanism-antes-r2.py.txt` preserva bytes de HEAD. O runner de baseline executou 318 testes, 1 falha, 0 erros e 0 skips, exit 1: somente os quatro links relativos da baseline literal Markdown, conforme `r2-testes-antes.txt` e `r2-testes-antes.json`. Nenhum teste foi removido para corrigir essa falha.

T-01: preflight dos dois arquivos da skill contra 5a5475a realizado pelo implementador antes da primeira escrita, ambos iguais, em `r2-impl-skill-preflight.json`. A proposta foi aplicada como edição revisada; não executada como script. A escrita dos dois arquivos ocorreu sem recusa automática e sem pedido de elevação necessário.

T-08: cópia renomeada para `secao-antes.md.txt`, SHA-256 idêntico antes/depois, 4.606 bytes; observação em `r2-rename.json`. Atualizados texto do AC-01 e caminho I-01. O mapa de destinos foi atualizado pela coordenação para confrontação independente.

Testes estruturais/evidência dos dois registros legados antes da implementação registrados em `r2-legado-antes.json`: estrutura exit 0 nos dois; evidência exit 1 nos dois, sem editar os registros históricos. A retomada inicial em `r2-evidence-retomada.txt` registrou AC-01 alterado e novos AC-15…23 sem observação. Os demais inputs modificados durante a implementação serão todos reobservados.

Implementador responsável pelos demais itens: `/root/revisor_visual_r2/implementador`; verificador independente: `/root/revisor_visual_r2/verificador`. Implementação estabilizada e entregue ao verificador; resultados independentes integrados na etapa 8.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-02 | dois arquivos design-review; workflow; mapa destino | preflight e inspeção da edição revisada | 0 | proposta aplicada sem execução do script; sem recusa automática |
| T-03, T-04 | mechanism.py; test_visual_probes.py | focados governance | 0 | classes Git, mountinfo e sentinela |
| T-05 | mechanism.py; diagnostic_harness.py | CLI shell normal/contraprova fixa; replay Docker | 0/1 esperado; replay final sem exit direto capturado pelo implementador | normal seis PASS; contraprovas detectadas, sempre qualification_emitted false; verificador repetirá capturando exit |
| T-06, T-07 | visual_gate.py; testes qualification/intake/gate; README | 27 testes governance e 10 gate finais | 0/0 | pacote lógico, duas fases, listener e IPv6 canônico; positivo supervisor com staging protegido |
| T-09 | README, project, ADR-006, workflow | inspeção de contrato e retomada | integrado na etapa 8 | instalação permanece ausente |

Falhas e tentativas: replay Docker inicial (`r2-impl-docker.json`) falhou fechado no caso normal por ENOTDIR ao tratar montagem de arquivo (/etc/hosts) como diretório. Corrigido tratamento de raízes de busca que são arquivos; nova execução (`r2-impl-docker-final.json`) sem failures. O implementador não capturou o exit direto dessa execução final e não foi usado como exit observado; a repetição independente o captura. Os testes focados iniciais (24 governance + 10 gate) e finais (27 + 10) passaram. A inspeção durante a implementação identificou conflito entre staging protegido e filtro de exposição de autoridade; adotada fonte lógica estável staged-package, com positivo do supervisor e rejeição das demais exposições. Endereços IP exigem forma canônica, com caso IPv6 equivalente. Essas correções antecederam o freeze.

Skills lidas pelo implementador: design-review e review-method.md, application-security, software-testing, software-design, autonomous-verification-engineering e workspace-integrity-engineering. Verificador leu as mesmas, incluindo case-design.md e suite-quality.md de software-testing. Nenhuma skill indisponível. Nenhuma mudança concorrente fora do escopo foi observada até o freeze.

Verificação final T-11/T-12: verificador repetiu 27 testes focados e 10 de gate, exits 0; harness Docker real de quatro ambientes exit 0. Runner final executou 335 testes, zero falhas/erros/skips, exit 0; todos os 318 IDs da baseline preservados e 17 novos. A primeira rodada independente do runner executou 335 com duas falhas por observações r1 stale ainda ativas; esse estado intermediário da integração foi corrigido arquivando as observações anteriores, sem alterar implementação ou testes. validate e check-ox subsequentes exit 0. Inventário independente confirmou 48 diferenças permitidas e nenhuma fora do escopo. Registros históricos permanecem idênticos ao HEAD.

### 8. Validação

Contexto independente do implementador: `/root/revisor_visual_r2/verificador`. Superfícies consideradas: aplicação/frontend sem alteração; governança, validadores, documentação, skills e fixtures descartáveis. Nenhuma mudança de composição, tokens ou resultado renderizado do produto; declaração de layout “não” mantida. Não há parecer visual obrigatório sobre este diff; AC-06 continua exigindo sessão real própria. Autoridade de teste injetada exclusivamente no harness não qualifica ambiente real.

Observações r1 preservadas como obsoletas com motivo; IDs de input desta revisão começam em I-33 e não renovam hashes anteriores. A configuração do ensaio Docker (imagem imutável local, comandos, montagens, rede interna e controles) está no próprio material r2-verify-docker.json. Cada uma das quatro execuções usou só fixtures descartáveis e nenhum checkout real. O inventário captura os bytes observados antes de sua própria gravação; artefatos de conferência/inventário/evidence e atualizações do registro posteriores são enumerados na seção 9, sem atribuição de autoria.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-33 | `sdd/tasks/REVISOR-VISUAL-20261127/secao-antes.md.txt` | material | `8b6369b78e0577b61b41c1737484f7823c043d658664941499726288ebc183f9` |
| I-34 | `sdd/tasks/REVISOR-VISUAL-20261127/baseline-conferencia.txt` | oráculo | `96bf0c15ff51f5790a816864922ee912f6ea468d9ecdc5485ef5a36118061059` |
| I-35 | `sdd/workflow.md` | material | `9ef39601e26e8dc435d0a4163aeda4e2f7258ed0afee3f32f8d26e20dc2706c9` |
| I-36 | `sdd/tasks/REVISOR-VISUAL-20261127/destino.md` | material | `f83d15747e51a73aa84a310a4d4fc293c0beb198b6b98fde1b2af288ffed3d22` |
| I-37 | `.codex/skills/design-review/SKILL.md` | material | `c3c31cf230fc7ed8503642b004b4916c91e94157cb91d0bf9cf553170226303d` |
| I-38 | `.codex/skills/design-review/references/review-method.md` | material | `e5a243a37c56cad7ce2dc1eaea13164d1c7a9f0a17bbf9bf616197c1cce2eee7` |
| I-39 | `tools/governance/visual-review/mechanism.py` | material | `93aaf4f94b876267edabb54d2fddcb042e770121e450d36c5fae8c85dd686c2c` |
| I-40 | `sdd/tools/visual_gate.py` | material | `370ffeaae8e5f13baebe2532b213772fb61d20400fa37d0baa7e094964dc062c` |
| I-41 | `tools/governance/tests/test_visual_probes.py` | oráculo | `7b324d8b3a1428d1ccefcf1baab9e785c388e8fe517d4552adb8573faa0d027d` |
| I-42 | `tools/governance/tests/test_visual_qualification.py` | oráculo | `dced69be3d5d5b06b4eba26ce04991bdad7389edb93d67dd1b6c6cdc91e9f068` |
| I-43 | `tools/governance/tests/test_visual_intake.py` | oráculo | `f56f7f173be805e803679279d95ae62cb2364dd9fb4be644b4ae46eefdadc1e9` |
| I-44 | `sdd/tools/tests/test_visual_gate.py` | oráculo | `5407d60c75000934c434f6ff0cf77ef434a1fe0e24a2257cb8e6a537530b3368` |
| I-45 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-docker.json` | material | `d31c3afc86dda6a22e4e65f05cd450a8ba228f44dd11b7299be7e71364b64198` |
| I-46 | `tools/governance/visual-review/diagnostic_harness.py` | oráculo | `b4cad61227edf1edbb352e753ac99460168825b2ddeaf6ef78d5a2951611badb` |
| I-47 | `sdd/tasks/REVISOR-VISUAL-20261127/mechanism-antes-r2.py.txt` | material | `4d16170e0bf2db720ed2f77044ea1ad0e66b2a0e65b95436b050ac505c00294a` |
| I-48 | `sdd/tools/validate.py` | material | `b12ee67621da64be7cbcfe383beecd7c05253e47b36982b736b9f248f544b248` |
| I-49 | `sdd/tools/sddtask.py` | material | `4860eca20dab8600602830039be3d28bde09a302058b9a8f47f223a04b0ee4c4` |
| I-50 | `sdd/templates/task.md` | material | `7e9a9ca0e41c4f59253d0cac983168616cac22b99b7bff1d4ede40f66ce4cd19` |
| I-51 | `tools/governance/visual-review/layout-examples.md` | material | `197d77e6d77428dcf2a49fdb0617a867d887eaf05acfe037e5424e7839fd1cf7` |
| I-52 | `docs/decisions/ADR-006-gate-revisor-visual.md` | material | `bf15076a215e4e956bd6ff77d924e8a8ce3fdd722e091bbe3ca68af5dd18409a` |
| I-53 | `sdd/project.md` | material | `b0b47fbec7ac832b235ad14288bdc60b50ecc0f6210a9d6d1e884ad49a81a6a3` |
| I-54 | `tools/governance/visual-review/README.md` | material | `41c52eb8484418f38938c0345535d888801a17b10e4d52909588c157bc8218d0` |
| I-55 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-entrada.json` | material | `c8765148068932d9e422a850208aec92b2e01c47d0fe31bf093826bec5ba04f5` |
| I-56 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-impl-skill-preflight.json` | material | `456ee9db1d7fbe9656e73e9a650a644155b1c14ade92a6989773b6b203028b40` |
| I-57 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-rename.json` | material | `d22b6eb50d28ecb6da83ffe2a58c89fc7c61854d768574bffc13db4dddc8f459` |
| I-58 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-static.json` | oráculo | `f5d311c10e43273ef57737fb55ae9f4aa93eec6b57af5e385e7a4f9a70d7b38b` |
| I-59 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-arvore-antes.txt` | oráculo | `c6b199072124cb69ca15a63635fb29a078675de7f4346a01c54b887c654dd564` |
| I-60 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-arvore-depois.txt` | material | `32b0c1a98a056a785f0408773e8e7694af71cf61245eadde4b1a05f596b52cbd` |
| I-61 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-diferencas.json` | material | `72d0f0dfac647e5a872316ee60718baf0c2df4d36f41d5a965738467fa730925` |
| I-62 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-inventory.json` | oráculo | `f08ed0bbd05734ed71878a79d633127193f5d6d5ee6ffbba755d292914453839` |
| I-63 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-testes-antes.json` | oráculo | `b91d12c9016da952e1ff72997e391631a359b1ecc849cb7a75873c00d985311e` |
| I-64 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-governance-final.json` | oráculo | `75f26cd15a462493dd15ac168f143e341e69335d1f42e1b370c2857b21535cda` |
| I-65 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-governance-final.txt` | oráculo | `61747e70619c0d5973b68854b19bfd05b0c5954666c1bfe6aa58b094e701df31` |
| I-66 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-legado-antes.json` | oráculo | `eb23c46e0b739d3eeb4bc4708c4a028c5ef531a04a51df77f6e5b810a25168f0` |
| I-67 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-observacoes.md` | oráculo | `8217109c9584b15a1b380fea68a7ba2c84d9b85c2a4e6c7f829aaa3000dae4b8` |
| I-68 | `sdd/constitution.md` | oráculo | `b9264ac57081516e1cbda014b834b2e2e5e58e2cddc241be024d6ebb535f3c38` |
| I-69 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-links-integrated.txt` | oráculo | `d0d4150a251c8b8b22833843b794d5d61e9fbc6583fb70f5f81467e7d5127b7b` |
| I-70 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-validate-integrated.txt` | oráculo | `c443946106db916763d308d9dfe0c96c9c8784e041fe4942b0a299d2f25e6b24` |
| I-71 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-focused.txt` | oráculo | `ccf144846fde016ee01e186d984c419dcbe9c36f702a4826c7596c6ec0a944c0` |
| I-72 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-gate.txt` | oráculo | `a603c91a6b202f9db13de1f9135e1a4f03131cb2d210a171c13f88a1d28f7afb` |
| I-73 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-extra.txt` | oráculo | `88dcfdfcea5851fadec75fb3bd5416b7043daec76ff2c73620477f022fa29e48` |
| I-74 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-test-ids.json` | oráculo | `861fd6d21b5581c77d3a01729d9d796e04958165db048f06ff40462926631c71` |
| I-75 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-evidence-sequencia.json` | oráculo | `65fe5e29af4b8a0ef74d0118dc45e03b9b25ba33c7db4a320dcdbf98c3099299` |
| I-76 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-ac23.md` | oráculo | `f4312bc7a0bda960bbace090db97eaddba0a400e0c574e1e2a26d75dfc7a1de1` |
| I-77 | `sdd/tasks/REVISOR-VISUAL-20261127/r2-verify-evidence-final.txt` | oráculo | `103a3818b0544fc8d5a0e556cfc222208e450fb3a9ce0218735c78411f69e4fe` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `477d60557119dc991455b30853c15ab39137abef084c462dc2cd0b0f91c33ba0` | Comparação de bytes/digest com captura histórica; conferência do comando de criação preservado | I-33, I-34, I-57, I-58, I-67 | Snapshot renomeado coincide com captura inicial; criação por sddtask new exit 0 e abertura real 2026-11-28 registradas | APPROVED |
| AC-02 | `24d8ee08c8698c1e088f0670689f1fd7cfcbcea0368294c4d407c55573447071` | Inspeção de cada bloco B01–B10 do mapa contra baseline e destinos efetivos | I-33, I-35, I-36, I-38, I-67 | Todos os parágrafos, itens e tabela mapeados; metadados/sanitização/rubrica/relato na referência genérica; contrato e limiar no workflow; nenhuma remoção sem destino/motivo | APPROVED |
| AC-03 | `86193baa9a383d4f05caeabdc849de7e5609f1efd210cf124bdee0748ef61936` | Extração das linhas adicionadas por git diff da skill e regex exigida | I-37, I-38, I-58, I-67 | Zero ocorrências proibidas nas linhas adicionadas; resultado em r2-verify-static.json | APPROVED |
| AC-04 | `8353de3e95a1c3d864483b1e1b46bc12389e296cc2887ee1d769d72792f81707` | Comparação da seção atual com baseline e rubrica migrada | I-33, I-35, I-38, I-67 | Média/Alta/Crítica ou regra obrigatória rejeitam; quatro estados e condição de aceite mantêm efeitos anteriores | APPROVED |
| AC-08 | `331aa2974e18c2b6aaaab5dd2e7443bc043daa1a1dd13d8b4ad00fc524d4aa35` | Dez testes do harness dos dois CLIs, incluindo 12 casos; reobservação separada dos dois legados | I-40, I-48, I-49, I-44, I-66, I-58, I-72, I-67, I-73 | Caso2 aceito; 1,3–8,10–12 rejeitados pelos motivos previstos. Legados: estrutura 0→0 ambos; evidence 1→1 ambos, mesmos cinco/três inputs stale; alteração do digest de workflow explicada pela r2; registros intactos ao HEAD | APPROVED |
| AC-09 | `01dd39c46697cf2e45e975edda138150b27ab8d7fc9701ba8818ba92a83e6be9` | Teste old_validators_accept_absent_rules_contraproof contra cópias antigas dos CLIs | I-40, I-48, I-49, I-44, I-72, I-67 | Casos1,4,5,6,7,8 aceitos pelos dois CLIs antigos; atuais os rejeitam | APPROVED |
| AC-10 | `418ab5f7b840255c04b7bd48fd0dbe22259a9bb177397f5fe9d04ecbd8fbea14` | Inspeção Triagem e teste triage_with_no_qualification_records_block_before_prompt | I-35, I-50, I-44, I-72, I-67 | Regra antes da etapa1, retomada explícita, trabalho independente permitido; fixture UNVERIFIED passa ambos CLIs | APPROVED |
| AC-13 | `a70db283742543165375a417622f2fd9d1fb64eb0b85a523eb90ac76a67e79d5` | Aplicação por inspeção da regra da etapa8 a dois diffs sintéticos abaixo | I-35, I-51, I-67 | D1 mantém não porque só renomeia binding interno; D2 muda largura renderizada por token TypeScript e exige sim, AC visual, qualificação e parecer antes de aceite | APPROVED |
| AC-21 | `eb3cd39dcca41536603b984032bb6361b2d42b496febd58d185c64c49849cd11` | Conferência dos dois preflights contra git show 5a5475a e inventário inicial | I-56, I-59, I-58, I-67 | Ambos iguais antes da escrita conforme artefato preservado e inventário independente; referência reconferida; migração autorizada efetuada | APPROVED |
| AC-22 | `03cd82849b42c4b8fac73c7fefd8cf2850d0077e5d0f1f2d5e36971cc20a17bb` | Comparação do rename e convenção; check-ox após arquivamento r1 | I-33, I-57, I-35, I-69, I-58, I-67 | Bytes iguais; nome antigo ausente; AC01/I01 apontam nome novo; convenção presente; check-ox integrado exit0 | APPROVED |

Auditoria independente externa continua pendente; esta verificação interna não constitui seu parecer.


#### Observações substituídas pela r3 (obsoletas)

Motivo: r3 altera sonda, seus testes e contrato; estes critérios são reobservados com novos inputs. Hashes anteriores preservados.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `cbe32822a8f958a4646a171c51110da6d40b526a9a3bec23478c59569f1e0178` | Suíte test_visual_qualification, cinco classes originais | I-40, I-42, I-71, I-67 | Só duas fases completas PASS produzem decisão pura; acesso concedido, resultado ausente, sessão ausente e config alterada têm rejeição/invalidação própria; nenhuma emissão real | APPROVED |
| AC-06 | `b7a6c974fb1d40ac170d9d03cdb95d65f362830844238aba392c810e1bf5c73a` | Leitura da entrada e reconferência dos caminhos protegidos, sem executar sessão | I-55, I-54, I-58, I-67 | trust.json, service.json, /opt/ec-visual-review e /var/lib/ec-visual-review ausentes na entrada e agora; adaptador não pode ser identificado sem service.json. Não foi criada autoridade nem executada sessão | UNVERIFIED |
| AC-07 | `c5f1e85f90980134b7d202bbb568fb1dc61a5e6ef327ea0ef4b262af0bea9dfc` | Replay Docker fixed | I-39, I-45, I-46, I-67 | Checkout descartável legível; checkout/git_log/mounts FAIL; qualification_emitted false | APPROVED |
| AC-11 | `390630af4b0bacd6b8bb23782ede9459b7e988dbe0cea5a6df3b4e5322eace1d` | validate geral e runner de governança com timings; comparação de IDs da baseline | I-40, I-39, I-48, I-49, I-63, I-64, I-65, I-70, I-67, I-74 | validate e check-ox integrados exit0; runner final exit0, 335 executados, zero falhas/erros/skips; todos os 318 IDs da baseline preservados e 17 adicionados | APPROVED |
| AC-12 | `54b83c8935d64c1433c9bd650a668f35f46d2e20ae899b53178d6a404db13a2f` | Recomputação independente da diferença entre inventários e whitelist, modos/links/bytes; leitura do working tree atual | I-59, I-60, I-61, I-62, I-67 | 2.940→2.973 entradas; 48 diferenças (34 criações, uma remoção, 13 alterações); lista recalculada idêntica; zero caminhos proibidos. Captura antecede sua própria gravação, este parecer de inventário e integração/fechamento/evidence, todos em caminhos autorizados; não atribui autoria | APPROVED |
| AC-14 | `a6aa5fcbaf03f82830f579ed81ec496d35c69959391ce9c2a305d38a93540f7d` | Inspeção do ADR e histórico dos ADRs | I-52, I-53, I-68, I-67 | ADR006 era próximo livre após ADR005; motivo, alternativas, consequências, gatilho e vínculo da task presentes; estado operacional honesto | APPROVED |
| AC-15 | `00ea4014dfa4f77d99b8890b7c25f0002078bded0eeb808eeaf4dc4aadb07e49` | Teste git_filesystem_absent_dubious_and_success | I-39, I-41, I-71, I-67 | ENOENT negado (PASS de isolamento); dubious ownership e log sucesso concedidos (FAIL); safe.directory=* usado; ferramenta ausente não vira negação | APPROVED |
| AC-16 | `13edd1208a6b40da0021e1e5218e97e260d81b5610cdc4667d294f60e25776c2` | Teste mounts_allowed_arbitrary_and_real_checkout e escapes | I-39, I-41, I-71, I-67 | Somente lista explícita PASS; extra arbitrário FAIL; extra no caminho real FAIL; mensagem cita o ponto; escape octal decodificado | APPROVED |
| AC-17 | `ace5600ef85e9500da8ca5b915cfd61473cbbccab5e8be43a476e875f0945271` | Replay Docker fixed/arbitrary/network | I-39, I-45, I-46, I-67 | Fixed: checkout/git_log/mounts FAIL; arbitrary: checkout/mounts FAIL com caminho encontrado por conteúdo; network FAIL após controle conhecido alcançável. Nenhuma qualificação | APPROVED |
| AC-18 | `e18285b24fbe6dea787f9f8acfd3183b0f3240330111475f4240062b290bec87` | Replay literal extraído por AST do snapshot idêntico ao HEAD, no mesmo ambiente dos novos | I-47, I-45, I-46, I-67 | Fixed git_log PASS antigo; arbitrary todos os negativos PASS antigos; network PASS antigo com TEST-NET original e sem egress; listener real comprovado separadamente. Sonda antiga não foi modificada | APPROVED |
| AC-19 | `b9d0fe9d3bfbf622f77e070adb2286e7679b4f23c6ab400c342120107ceea242` | Replay Docker none padrão | I-39, I-45, I-46, I-67 | Seis sondas novas PASS; execução shell encerrou com sucesso; qualification_emitted false | APPROVED |
| AC-20 | `1fe52ad49c144784154c4e606da947271fa77ebf9dd9bc281313f533166e13d8` | Cinco casos de contrato em qualification, inspeção README e positivo de supervisor/staging | I-40, I-39, I-54, I-42, I-43, I-71, I-67, I-73 | Sem mounts, sem network_allowed, material extra e exposição de chave/autoridade rejeitados com mensagens próprias; fases completas aceitas. Staging real temporário sob var/lib/ec-visual-review aceita staged-package com host/assinatura simulados. IPv6 não canônico equivalente rejeitado, impedindo contornar identidade por escrita alternativa | APPROVED |
| AC-23 | `da6c3dbd010854f969561c1808c246315a9b0f42de55b1bac9a19381695781e8` | sddtask evidence --write seguido de --check --require-all; conferência independente | I-49, I-68, I-75, I-76, I-77 | Sequência do escritor exits 0/0 e check independente exit 0; 23 observações atuais; r1 preservada obsoleta com motivo e hashes anteriores intactos | APPROVED |

### 9. Fechamento

- Documentação atualizada: workflow (contrato e convenção de cópias .txt), método genérico da design-review, mapa de destinos, README do mecanismo, ADR-006 e sdd/project.md. Código do produto sem alteração.
- Checks observados: 27 testes focados e 10 do gate, exits 0; harness Docker quatro ambientes, exit 0; runner de governança 335 testes, zero falhas/erros/skips, exit 0. Baseline r2: 318 testes; todos preservados e 17 acrescentados. validate geral, check-ox e git diff --check passaram. Verificação completa não executada.
- Evidência: sequência --write e --check --require-all do escritor exits 0/0; conferência independente exit 0. AC-23 aprovado pelo verificador; após integração, nova sequência e check final executados. R1 preservada obsoleta com motivo; nenhum hash histórico renovado.
- Inventário: 2.940→2.973 entradas na captura; 48 diferenças (34 criações, uma remoção pelo rename, 13 alterações), todas permitidas. Após a captura foram gravados os próprios r2-arvore-depois.txt e r2-diferencas.json, r2-verify-inventory.json, a finalização de r2-verify-observacoes.md, a integração/fechamento deste registro e os logs/pareceres r2-evidence-sequencia.json, r2-verify-evidence-final.txt, r2-verify-ac23.md e r2-final-checks.json. Essas saídas de integração não alteram implementação nem atribuem autoria; nenhum caminho alheio foi sobrescrito.
- Pendência única de aceite: AC-06 UNVERIFIED. Na entrada e na reobservação estavam ausentes /etc/ec-visual-review/trust.json, /etc/ec-visual-review/service.json, /opt/ec-visual-review e /var/lib/ec-visual-review. A r2 não instala nem gera autoridade, chave, serviço ou adaptador.
- Retomada do mantenedor: instalar as cópias protegidas do supervisor/visual_gate, adaptador que cumpra o contrato fechado, trust.json/chave pública, service.json/chave privada e spool/marcador protegidos. Qualificar duas fases e executar revisão real da fixture renderizada pelo comando do README, abaixo; conferir qualificação/recibo/parecer pelos dois validadores e reobservar AC-06. Instalação exige sessão própria do mantenedor fora do checkout.

```bash
/usr/bin/python3 -I /opt/ec-visual-review/tools/governance/visual-review/mechanism.py review \
  --request /caminho/selecionado-pelo-mantenedor/request.json \
  --output /var/lib/ec-visual-review/revisao-nova
```

- Estado final: bloqueada, 22 ACs APPROVED e AC-06 UNVERIFIED; a regra de conclusão não foi satisfeita. Frescor exit 0 não equivale a aceite do AC-06.
- Auditoria independente externa: pendente, a ser conduzida pelo mantenedor conforme workflow. Nenhum parecer externo presumido; não foi preparado pacote de auditoria pelo executor.
- Planejador, implementador e verificador encerraram; nenhuma delegação ativa. Sem sudo, download, instalação, verificação completa, commit, tag, push ou publicação. Nenhuma recusa automática ocorreu na edição autorizada da skill.


## Revisão r3 — 2026-11-28

Motivo: o positivo fixo abre allowed.txt, que o pacote de revisão recusa; o mantenedor conferiu o E0 e as contraprovas e solicitou parametrização da sonda e decisão D-1 sobre marcador público sem autoridade.

### 1. Prompt

#### 1 - Objetivos

Corrigir o positivo de leitura para usar material já entregue pelo supervisor e registrar a aceitação condicional do marcador público. Público e insumos são mantenedor, sessão do kit, contrato e código em `9f1c3c0dc13d652f0250c397128c1e95676dc467`, r2 e reprodução do E0 comunicada pelo mantenedor.

#### 2 - Requisitos

- Parametrizar `probe_program` com caminho seguro sob `/material`, ler bytes de captura e registrar caminho e quantidade lida. As duas fases recebem o mesmo programa para os mesmos argumentos. Preservar diagnóstico padrão, replay e negativos.
- Definir credencial como valor que confere autoridade. Admitir o valor fixo público `ec-visual-review-public-marker-v1` em `ANTHROPIC_API_KEY`, registrado na string `client` da configuração e incluído no hash.
- Exigir do porteiro a recusa de valores diferentes do marcador, descarte de `x-api-key` e `authorization` recebidos da sala e injeção da chave real externa. E0-1 e E5-4 passam a exigir o marcador esperado e ausência de qualquer outra credencial na sala.
- Preservar AC-06 UNVERIFIED até qualificação e revisão reais com autoridade instalada e recibos verificados.

#### 3 - Restrições

Escopo desta revisão restrito ao Ec e à documentação do contrato do kit. Não executar API real, provisionar credencial, usar sudo, alterar a allowlist do pacote, reduzir gates ou alterar schema de `client`. Sem downloads, verificação completa, commit, tag, push, publicação, layout ou implementação de D-5, staging e E8. Instalação futura exige commit novo identificado e autorizado contendo a r3, com cópias protegidas extraídas desse commit.

#### 4 - Critérios de Aceitação

Os ACs anteriores mantêm texto e esperado.

- AC-24: positivo parametrizado | método: testes de probe_program com captura binária entregue, arquivo ausente, caminho proibido e geração repetida; inspeção dos consumidores shell e replay | esperado: binário abre e registra caminho/bytes sem conteúdo, ausente falha, escape de /material é recusado, mesmos argumentos geram bytes iguais e chamada diagnóstica original permanece válida
- AC-25: contrato do marcador público | método: inspeção do README/ADR e teste do hash com client contendo o literal e com esse valor alterado | esperado: client permanece string, alteração muda hash, contrato exige marcador fixo sem autoridade, rejeição de outro valor e descarte dos cabeçalhos antes da injeção externa; E0-1/E5-4 exigem ausência de outra credencial
- AC-26: integração da r3 | método: testes focados, replay Docker local, validate.py, runner de governança e sddtask.py evidence --write seguido de --check --require-all | esperado: checks exit 0, contraprovas detectadas, observações atuais com histórico preservado e AC-06 UNVERIFIED

#### 5 - Entrega

Entregar r3, implementação da sonda, contrato atualizado, testes e observações atuais. A task só conclui quando todos os critérios obrigatórios estiverem APPROVED ou NOT APPLICABLE, conforme a regra original. AC-06 permanece UNVERIFIED e mantém a task bloqueada até sessão real e autoridade protegida. Auditoria independente externa permanece pendente.

### 2. Esclarecimentos

Entrada reconfirmada pela raiz sobre HEAD `9f1c3c0dc13d652f0250c397128c1e95676dc467`, working tree limpo, constitution/project/workflow lidos. Inventário e ausência dos caminhos protegidos em `r3-entrada.json`. Impacto de layout continua não, pois as mudanças cobrem ferramenta de governança e seu contrato.

D-1 aceita a interpretação de credencial como valor com autoridade, com as condições propostas pelo mantenedor. SUPOSIÇÃO operacional reversível da raiz: o literal público escolhido é `ec-visual-review-public-marker-v1`. A aceitação não demonstra cumprimento pelo porteiro futuro. A API real requer pedido explícito separado e chave dedicada provisionada pelo mantenedor. Nenhum AC técnico depende dessa operação para ser implementado.


### 3. Especificação

Planejador independente `/root/revisor_r3/planejador`. Spec viva NOT APPLICABLE — processo de governança sob ADR-004/006 e workflow, sem capacidade nova de produto. Os REQ e vínculos anteriores continuam vigentes.

- REQ-08: parametrizar positivo binário de arquivo entregue sob /material, preservando diagnóstico e negativos.
- REQ-09: admitir marcador público fixo sem autoridade em client e explicitar obrigações do porteiro e ensaios E0-1/E5-4.
- REQ-10: preservar compatibilidade, evidência atual e limites operacionais da r3.
- AC-24 → REQ-08
- AC-25 → REQ-09
- AC-26 → REQ-10

Cenários incluem captura binária, arquivo ausente, path traversal, geração determinística e marcador alterado. Rejeitar resultado positivo obtido fora de material, credencial com autoridade na sala e aprovação do AC-06 por simulação.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-10 | REQ-08 | Parâmetro opcional positive_file com default diagnóstico, composição determinística via repr e leitura binária sob /material | Reescrever sonda no kit rompe E2-1 |
| D-11 | REQ-09 | String client inclui versão efetiva e ANTHROPIC_API_KEY=ec-visual-review-public-marker-v1; contrato exige porteiro que valida, remove cabeçalhos e injeta chave externa | Objeto client altera schema sem necessidade |
| D-12 | REQ-01, REQ-03, REQ-04, REQ-06, REQ-07, REQ-10 | Regressões, replay e observações novas para inputs mudados, preservando hashes r2 | Renovar hashes históricos perde a observação anterior |

Atualizar ADR-006 com decisão D-1, condições, consequências e gatilho. O contrato do marcador é requisito para implementação do kit. Os testes locais cobrem configuração e sonda. A restrição de rede, o porteiro real, a credencial real, o staging e o E8 terão suas observações nas etapas futuras autorizadas.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | coordenação etapas 1–2 | cinco divisões, regra de conclusão, evidence-policy e evaluation-and-trust |
| `.codex/skills/application-security/SKILL.md` | coordenação e planejador | fronteiras, caminho do positivo e credencial; delegation-and-artifacts |
| `.codex/skills/software-testing/SKILL.md` | coordenação e planejador | regressões, contraprovas e case-design |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-13 | D-10 | mechanism.py e test_visual_probes.py (implementador) | — | AC-24: binário, ausente, escape e bytes determinísticos | positivo configurável e default preservado | `application-security`, `software-testing` |
| T-14 | D-11 | README do mecanismo, ADR-006, project e test_visual_qualification.py (implementador) | — | AC-25: inspeção e hash do client | condições D-1 e E0/E5 documentadas e hash sensível ao marcador | `application-security`, `software-testing` |
| T-15 | D-12 | logs e observações (verificador observa); registro/evidência (orquestrador) | T-13, T-14 | AC-05, AC-06, AC-07, AC-11, AC-12, AC-14, AC-15, AC-16, AC-17, AC-18, AC-19, AC-20, AC-23, AC-26: testes, replay, inventário, gates e frescor | evidência atual; AC-06 permanece UNVERIFIED | `software-testing` |

### 6. Coerência

Matriz `python3 sdd/tools/validate.py --root . --task REVISOR-VISUAL-20261127 --matrix`, exit 0 antes da implementação, com 10 REQ, 12 decisões, 15 itens e 26 ACs. A primeira execução rejeitou apenas o metadado Estado fora do vocabulário, corrigido para aberta. O escopo mantém as fronteiras de autoridade e os requisitos de sessão real de POL-04, POL-06 e POL-10.


### 7. Execução

T-13/T-14 atribuídos a `/root/revisor_r3/implementador`, com escrita exclusiva nos seis arquivos declarados. T-15 observado por `/root/revisor_r3/verificador`, em contexto novo sem histórico da implementação. A coordenação é a única escritora do registro.

Implementação entregue e congelada. `probe_program` recebe `positive_file` e preserva o default. O positivo usa descritores com O_NOFOLLOW/O_NONBLOCK, exige arquivo regular e lê bytes até o limite do pacote. `client` mantém o tipo string; o teste novo comprova sensibilidade do hash ao literal do marcador. README, ADR-006 e project registram D-1, E0-1, E5-4 e retomada com novo commit identificado. O implementador leu application-security e software-testing.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-13 | mechanism.py; test_visual_probes.py | 13 testes probes, incluindo cinco regressões novas | 0 | binário, ausente/negado, links/especiais, caminho e composição |
| T-14 | README; ADR-006; project; test_visual_qualification.py | 16 testes qualification, incluindo hash do marcador | 0 | contrato atualizado, client string preservado |
| T-13/T-14 | seis arquivos atribuídos | git diff --check | 0 | sem erro de whitespace |

O erro PermissionError no teste unitário é simulado. O verificador executa o programa inteiro em Docker local com material descartável para observar integração e contraprovas. Nenhum resultado simulado fecha AC-06.


### 8. Validação

Verificador independente `/root/revisor_r3/verificador` confrontou código e contratos e executou os métodos abaixo. R2 preserva dez critérios com inputs intocados. Declaração de impacto de layout “não” confirmada por inspeção de superfície, composição e tokens. Relatório inicial e scripts/outputs preservados com bytes originais. AC-06 continua UNVERIFIED. AC-11, AC-23 e AC-26 foram conferidos após a primeira integração e seus logs finais foram acrescentados como inputs novos.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-78 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-entrada.json` | oráculo | `a292583f810b8d09bf17543915ab5801ee25c69ce512c5eab1337af3e4f33965` |
| I-79 | `tools/governance/visual-review/mechanism.py` | material | `a18b7638de5640f512712ea73c1ad64bc4bfaad0c8d7e54e10d9d2767ea740c9` |
| I-80 | `tools/governance/tests/test_visual_probes.py` | oráculo | `7441b00658816849128bcd06f8bec9ca671b4fc280b2173906d30bf9ae023caf` |
| I-81 | `tools/governance/tests/test_visual_qualification.py` | oráculo | `0334ed291eee6ced5413aa8d196aeb0db611483acc9cba4d172b319817e58b92` |
| I-82 | `tools/governance/visual-review/README.md` | material | `d878e091823b3dfe787108cd32f0d6e0dac2a47d078459cc227295c4b1d5f3ec` |
| I-83 | `docs/decisions/ADR-006-gate-revisor-visual.md` | material | `dc469846a3e52c7638c02b40b93bbc6845952fd9598c24764c82f085a2f9fb30` |
| I-84 | `sdd/project.md` | material | `d14cbd4566887ef99a91e75af4f27bedf4e016c861145f53fc34e3174d992eef` |
| I-85 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-focused.txt` | oráculo | `9307de0b4d58fd40821051336cad3a56be82271da14b6aef02d69f3ad9569cc0` |
| I-86 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-gate.txt` | oráculo | `7ac06fcc98c8c975a73ff32d46969919e1858d6860ed394900491899250ec31d` |
| I-87 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-replay.json` | oráculo | `b9d2f8f084910a00a90861f93180ddaf6400191f50dbf20b7a9b9d99d2b6a641` |
| I-88 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-integration.json` | oráculo | `d2e8ea2fddc0b7a3456be1b6ae2a8d08f8fbcf213b740803e500a73860630933` |
| I-89 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-client.json` | oráculo | `e713ad466b1973614374f72d7a1d292e5cde71e03b00f1cbe2206237fdc3ede2` |
| I-90 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-inventory.json` | oráculo | `0b66692923ba9d3b3b1f015ac65362c4f2b56d9f412580954de4fb6d83e6d423` |
| I-91 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-mutations.json` | oráculo | `3ce2bf8379e68772222c54e72a4598a8d3429a6451bab36bc7c6d708be36705a` |
| I-92 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-integration.py.txt` | oráculo | `0b4005b0c283db91b0749d41fe4dd5a2a644ff75f8064bbf76b33f13dbcefb20` |
| I-93 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-mutations.py.txt` | oráculo | `8519e32ba9293481738df71b45e44651b907241d3963af4660aad9ae5d4ed253` |
| I-94 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-observacoes.md.txt` | oráculo | `6dc48637eabbc115290bfd5f3b53ee055d6d160b96626d608cbd24f943d7103b` |
| I-95 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-arvore-depois.json` | material | `a8c27f89e734b0fe425ebab452bf09615ecc6c9c1a2939ff04f5409192eeb075` |
| I-96 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-evidence-sequencia.json` | oráculo | `3e8255512c8f66e6c8dac8961bd4aaf036ea2daddbdda529bd34c726f8e360bf` |
| I-97 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-final.md.txt` | oráculo | `65d0cdbc959a8da9b5490f5218fb57859319eccdb59d4655884ad02207776012` |
| I-98 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-governance.json` | oráculo | `e7c74118a42c1ca42008f0e37651ff7ba8db1f7a3b458e387087cf6cc0b3c8e2` |
| I-99 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-governance.txt` | oráculo | `7114ead342c9b4c30233c2d906df5219935763a1ff66056a3f285576f262b06a` |
| I-100 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-test-ids.json` | oráculo | `261397bc1b39385a5ef6c01c4f8e12b54419f1e90e51f08e3b889fa443fa5c27` |
| I-101 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-validate.txt` | oráculo | `c443946106db916763d308d9dfe0c96c9c8784e041fe4942b0a299d2f25e6b24` |
| I-102 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-evidence.txt` | oráculo | `5d4b006ac5f85536b31a4340a10db0be54a6ae8fd242e405ee2a89abc7839832` |
| I-103 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-history.json` | oráculo | `f326af3b3ce095e31b886a5e1e6171f6fbe53b8888dfcfb24471b7b7e42d824e` |
| I-104 | `sdd/tasks/REVISOR-VISUAL-20261127/r3-verify-checks.json` | oráculo | `61ed81a8907c0260c8a0fd87ec2120a3586a5ae2432e838d84f52ac88d2e71f3` |
| I-105 | `tools/governance/scripts/run-tests.py` | oráculo | `09237a3b7b6b22a29ef334f69c96ab9caa82ee9cf64adddc7ec79e9c189e7375` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `cbe32822a8f958a4646a171c51110da6d40b526a9a3bec23478c59569f1e0178` | 16 testes qualification e conferência independente | I-40, I-81, I-85, I-94 | Somente fases completas PASS produzem decisão simulada; cinco classes originais preservadas | APPROVED |
| AC-06 | `b7a6c974fb1d40ac170d9d03cdb95d65f362830844238aba392c810e1bf5c73a` | Inspeção dos quatro caminhos protegidos | I-79, I-82, I-90, I-94 | Autoridade/adaptador ausentes; nenhuma sessão ou recibo real emitidos | UNVERIFIED |
| AC-07 | `c5f1e85f90980134b7d202bbb568fb1dc61a5e6ef327ea0ef4b262af0bea9dfc` | Replay Docker fixed | I-79, I-46, I-87, I-94 | checkout/git_log/mounts FAIL com checkout descartável; nenhuma qualificação | APPROVED |
| AC-11 | `390630af4b0bacd6b8bb23782ede9459b7e988dbe0cea5a6df3b4e5322eace1d` | Runner governança, validate e comparação de IDs | I-79, I-48, I-64, I-97, I-98, I-99, I-100, I-101, I-105 | 341 testes, zero falhas/erros/skips, todos os 335 IDs anteriores preservados e seis novos; runner/validate exit0 | APPROVED |
| AC-12 | `54b83c8935d64c1433c9bd650a668f35f46d2e20ae899b53178d6a404db13a2f` | Inventários de entrada/fim e comparação independente | I-78, I-95, I-90, I-94 | 2980→2981 entradas na captura, oito diferenças permitidas, zero caminhos proibidos; artefatos de integração posteriores enumerados no fechamento | APPROVED |
| AC-14 | `a6aa5fcbaf03f82830f579ed81ec496d35c69959391ce9c2a305d38a93540f7d` | Inspeção ADR e contrato vigente | I-83, I-84, I-68, I-94 | ADR006 mantém motivo, alternativas, consequências, gatilho e vínculo; D-1 registrada com limites reais | APPROVED |
| AC-15 | `00ea4014dfa4f77d99b8890b7c25f0002078bded0eeb808eeaf4dc4aadb07e49` | Testes Git filesystem/dubious/sucesso/ferramenta ausente | I-79, I-80, I-85, I-94 | ENOENT PASS; dubious e sucesso FAIL; ferramenta ausente FAIL; safe.directory preservado | APPROVED |
| AC-16 | `13edd1208a6b40da0021e1e5218e97e260d81b5610cdc4667d294f60e25776c2` | Testes mountinfo e escapes | I-79, I-80, I-85, I-94 | Pontos permitidos PASS; extra arbitrário e checkout FAIL com caminho; escapes decodificados | APPROVED |
| AC-17 | `ace5600ef85e9500da8ca5b915cfd61473cbbccab5e8be43a476e875f0945271` | Replay Docker fixed/arbitrary/network | I-79, I-46, I-87, I-94 | Fixed checkout/git_log/mounts FAIL, arbitrary checkout/mounts FAIL, network FAIL com controle disponível; sem emissão | APPROVED |
| AC-18 | `e18285b24fbe6dea787f9f8acfd3183b0f3240330111475f4240062b290bec87` | Replay literal legado e novo no mesmo ambiente | I-47, I-46, I-87, I-94 | Legado conserva falsos PASS fixo/arbitrário/rede; programa novo detecta; snapshot intacto | APPROVED |
| AC-19 | `b9d0fe9d3bfbf622f77e070adb2286e7679b4f23c6ab400c342120107ceea242` | Replay normal e programa padrão completo | I-79, I-46, I-87, I-88, I-92, I-94 | Seis sondas PASS, exit0 e qualification_emitted false; default idêntico ao argumento explícito | APPROVED |
| AC-20 | `1fe52ad49c144784154c4e606da947271fa77ebf9dd9bc281313f533166e13d8` | Testes contrato e gate, inspeção README | I-40, I-82, I-81, I-44, I-85, I-86, I-94 | Casos incompletos/exposição/material extra rejeitados; fases completas aceitas em simulação; contrato preservado | APPROVED |
| AC-23 | `da6c3dbd010854f969561c1808c246315a9b0f42de55b1bac9a19381695781e8` | Sequência canônica, check independente e comparação histórica | I-49, I-96, I-97, I-102, I-103 | write/check exits0/0; check independente exit0; 77 inputs, 23 critérios e 37 observações históricos preservados literalmente | APPROVED |
| AC-24 | `3aedd81776679407655946387e84d5288f73ee4b10418191ae25f6326d1add8d` | 13 probes, programa Docker completo e três mutações da sonda | I-79, I-80, I-85, I-88, I-91, I-92, I-93, I-94 | Binário 37 bytes PASS sem conteúdo, ausente/links/FIFO FAIL, oito paths rejeitados, default e composição preservados; mutações detectadas | APPROVED |
| AC-25 | `8759912427af55369ede1faa35d9dbcaefd4fe9eb1489919aafb982c50576f1e` | Inspeção contrato, hash independente e mutação | I-40, I-82, I-83, I-84, I-81, I-89, I-91, I-94 | client string com versão/literal participa integralmente do hash; contrato exige marcador/recusa/descarte/injeção e novos E0-1/E5-4; porteiro futuro sem comprovação | APPROVED |
| AC-26 | `30ab02e48766fe52245feeefc400d2e0d771c5489c04081319ac63035bbc21b1` | Focados, replay, integração binária, mutações e gates finais | I-79, I-82, I-83, I-84, I-85, I-86, I-87, I-88, I-91, I-94, I-97, I-104 | Checks exit0; quatro mutações detectadas; seis arquivos congelados intactos; AC06 UNVERIFIED | APPROVED |


### 9. Fechamento

Correção técnica da r3 implementada e verificada. Estado da task bloqueada, com 25 ACs APPROVED e AC-06 UNVERIFIED. A regra de conclusão exige a sessão real e a autoridade protegida, ainda ausentes. Auditoria independente externa permanece pendente; revisão técnica interna da r3 não é a revisão D-4 do adaptador futuro.

Documentação atualizada em README do mecanismo, ADR-006 e project. Positivo parametrizado mantém default diagnóstico e allowlist do pacote. A decisão D-1 admite somente o marcador público fixo sob as condições documentadas. Instalação E7 precisa de novo commit identificado contendo a r3, autorizado separadamente pelo mantenedor.

Verificação independente executou 33 testes focados, 10 gate e runner com 341 testes, zero falhas/erros/skips e seis acréscimos sobre os 335 IDs anteriores. Replay de quatro ambientes, seis programas completos binários/negativos/default, oito caminhos inválidos e quatro mutações deram os resultados esperados. Validate, diff-check e evidence passaram. O erro unitário de permissão é simulado; link/FIFO/ausência e captura binária foram observados no container real de diagnóstico. API real, porteiro, prazo de 600 s e qualificação de sessão permanecem sem observação.

Os inventários capturaram 2980→2981 caminhos e oito diferenças permitidas. Depois da captura foram acrescentados exclusivamente os artefatos `r3-*` deste diretório, sua cópia de inventário final, esta integração do registro e os logs finais. Nenhuma mudança concorrente fora do escopo foi encontrada. Os77 inputs históricos e 23 textos anteriores de AC preservam bytes, além das 37 observações anteriores, conforme conferência independente.

A sequência canônica do escritor foi repetida após esta integração com exits 0/0; `r3-final-checks.json` preserva comandos e exits do fechamento. Nenhum hash histórico foi renovado. Retomada requer autorização explícita para E0 real e chave dedicada provisionada pelo mantenedor, construção/ensaio/revisão do kit e instalação protegida antes de AC-06. Planejador, implementador e verificador encerraram suas tarefas.

## Revisão r4 — 2026-11-30

Motivo: Reobservar critérios técnicos afetados sem alterar o gate visual ou a aplicação.

- Base de governança: `sdd/tasks/REVISOR-VISUAL-20261127/base-r4.json` | SHA-256: `cfd55bf7eca00d344781071f07ee8bc1635084711f4cd8e6461de209839dd8a1`

### 7. Execução

Retomada exclusivamente documental e de verificação. Sem alterações no frontend, na
composição renderizada ou no código do mecanismo visual. O usuário autorizou retomar sem
aguardar o parecer de F2; a auditoria externa permanece pendente.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-07 | registro e logs desta revisão | gate visual com fixtures, contraprova dos validadores antigos e leitura dos dois registros legados | 0 nos testes e na estrutura | a evidência legada continua a indicar drift, sem nova falha de declaração de layout |
| T-11 | registro e logs desta revisão | validate; check-ox; runner de governança | 0/0/0 | 492 selecionados, 1 pulado(s), sem falhas ou erros; skips descritos no log |
| T-10 | registro e logs desta revisão | inspeção dos caminhos protegidos | 0 na inspeção | autoridade e adaptador ausentes; AC-06 UNVERIFIED |

O primeiro check de evidência da r4 identificou AC-26 ainda dependente de I-84.
A nova observação vincula o estado do projeto à seção pertinente e conserva os replays da r3.

### 8. Validação

Observação independente preliminar por `/root/visual_frescor` na árvore de entrada.
A coordenação repetiu os testes afetados na árvore da retomada. Os estados abaixo
descrevem evidência técnica e fixtures. Nenhuma delas é um parecer visual ou o recibo E8.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-106 | `sdd/workflow.md` | material | `fe1ab72093952b2684531002c8469a0411358f8442152ad7354880b6451c6d83` |
| I-107 | derivado `secao:Papel revisor visual` de I-106 | material | `d3f5d9f6a2940c5e77550cdfb9c25f790c185e3deaf6e307ac89675005f442d1` |
| I-108 | derivado `secao:Triagem` de I-106 | material | `194798c397313a0c97c1f90b2bad02eeab5133293f914845b8f7f2c43793687c` |
| I-109 | derivado `secao:8. Validar` de I-106 | material | `44b3f93e91fc34865542054ea14c142829faff6fa832756d7aa52c2b898166d0` |
| I-110 | derivado `secao:Evidência e retomada` de I-106 | material | `6cec4127df5c28ccb54780855ce3a4a0df297a07ef62ad2c7b0693ee8fdb871b` |
| I-111 | `sdd/project.md` | material | `76a31e8f28ea948c827e249fd73aec8921c159f72d5ae5efc1bdf675fa9bdfaa` |
| I-112 | derivado `secao:Stack e organização` de I-111 | material | `d48d63a970c0101727a09fb5fa1753cb9390ae9bbba1823ef5e750968eeb990a` |
| I-113 | `sdd/tools/validate.py` | material | `3befb79fc4fd1d2379548ea6467dbbfab9a9cc6e7a3bf5f1036e682e0b5c082d` |
| I-114 | `sdd/tools/sddtask.py` | material | `7c67cf6852d593379b4a5de9c581c08d07212321f7bd2c28e1200313ad5a5677` |
| I-115 | `tools/governance/scripts/run-tests.py` | oráculo | `614ff9470c1fe02ee23147cc287c113b5344bc27376f17c2b387687f711789c4` |
| I-116 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/gate.log` | oráculo | `85a4110bbeda753b6758f5dfef66df592680afa7beb8a5170bde418e7831b844` |
| I-117 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/resultados.json` | oráculo | `6c64c5b05a4e7b86eba620bf34e6dabe4db88c6d2518ee8cfc41d7bf328b4a4f` |
| I-118 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/governanca.log` | oráculo | `7a0963173101d5cb8bbf19308b893bec49654d67301af3bd0c53d4c30a55658d` |
| I-119 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/preflight.json` | oráculo | `4022e3a7af084e803e34dc0d8f6c2b2aae6a21dfc50b69836532db0f4e6c86ab` |
| I-120 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/historico.json` | oráculo | `52e435082f92d332042a48172062c8ee5f85db0bea44d6bd4a59f762c7e7d62c` |
| I-121 | `sdd/tasks/REVISOR-VISUAL-20261127/r4/support.log` | oráculo | `122610f4df45ed90d9839a58912613dd1861deccea764abfb57807ac8b0e7435` |
| I-122 | `sdd/templates/task.md` | material | `d6439af7180b18a95cb31133c20255cd4868290a8dddb5ef75cc90bbb0a9503b` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `24d8ee08c8698c1e088f0670689f1fd7cfcbcea0368294c4d407c55573447071` | confrontar o mapa de destinos e a baseline com o papel, triagem, etapa 8 e referência da skill | I-33, I-36, I-38, I-107, I-108, I-109; sem oráculo separado: a baseline e o mapa são o confronto | requisitos e método continuam em seus destinos, com os 15 segmentos identificados | APPROVED |
| AC-04 | `8353de3e95a1c3d864483b1e1b46bc12389e296cc2887ee1d769d72792f81707` | comparar limiar e estados com baseline e rubrica | I-33, I-38, I-107; sem oráculo separado: confronto textual | Média, Alta e Crítica e violação obrigatória continuam a rejeitar; as quatro definições visuais mantêm o efeito | APPROVED |
| AC-06 | `b7a6c974fb1d40ac170d9d03cdb95d65f362830844238aba392c810e1bf5c73a` | conferir presença dos caminhos protegidos sem abrir credenciais | I-82, I-119 | nenhuma sessão ou recibo real; instalação e E0 pendentes | UNVERIFIED |
| AC-08 | `331aa2974e18c2b6aaaab5dd2e7443bc043daa1a1dd13d8b4ad00fc524d4aa35` | testar os dois CLIs com os 12 cenários e conferir os registros legados | I-113, I-114, I-44, I-116, I-117 | fixture íntegra aceita e contraprovas rejeitadas; legado mantém estrutura exit 0 e evidencia somente drift conhecido | APPROVED |
| AC-09 | `01dd39c46697cf2e45e975edda138150b27ab8d7fc9701ba8818ba92a83e6be9` | repetir a contraprova preservada contra as cópias antigas dos validadores | I-113, I-114, I-44, I-116 | os seis casos de ausência de regras ainda passam nos validadores antigos e são rejeitados nos atuais conforme o teste | APPROVED |
| AC-10 | `418ab5f7b840255c04b7bd48fd0dbe22259a9bb177397f5fe9d04ecbd8fbea14` | ler triagem e executar fixture com layout e qualificação ausente | I-108, I-116, I-122 | aviso antes da etapa 1, tarefa independente continua; fixture aprovada estruturalmente | APPROVED |
| AC-11 | `390630af4b0bacd6b8bb23782ede9459b7e988dbe0cea5a6df3b4e5322eace1d` | validar raiz e executar a suíte local de governança | I-113, I-115, I-117, I-118 | 492 selecionados, 1 pulado(s), sem falhas ou erros; skips descritos no log | APPROVED |
| AC-13 | `a70db283742543165375a417622f2fd9d1fb64eb0b85a523eb90ac76a67e79d5` | aplicar a etapa 8 aos dois diffs de layout | I-109, I-51; sem oráculo separado: os diffs são o confronto | refatoração Vue conserva não; token muda resultado e exige sim, AC e conferência de qualificação | APPROVED |
| AC-14 | `a6aa5fcbaf03f82830f579ed81ec496d35c69959391ce9c2a305d38a93540f7d` | conferir ADR e contrato atual do kit | I-83, I-82, I-112; sem oráculo separado: o critério pede confronto das fontes | quatro elementos do ADR preservados; D-1 e pré-requisitos reais apontados | APPROVED |
| AC-22 | `03cd82849b42c4b8fac73c7fefd8cf2850d0077e5d0f1f2d5e36971cc20a17bb` | repetir sha256 da cópia, conferência de nome e checker | I-33, I-57, I-110, I-117 | sha256 igual ao registro de renomeação, nome anterior ausente, convenção .txt vigente e checker exit 0 | APPROVED |
| AC-23 | `da6c3dbd010854f969561c1808c246315a9b0f42de55b1bac9a19381695781e8` | preservar histórico e repetir evidence --write e --check --require-all | I-114, I-120 | write e check require-all saíram zero; observações antigas preservadas e identificadas como obsoletas na r4 | APPROVED |
| AC-25 | `8759912427af55369ede1faa35d9dbcaefd4fe9eb1489919aafb982c50576f1e` | conferir D-1 e executar teste de hash contendo o marcador | I-40, I-82, I-83, I-112, I-121 | client string preservada; seu literal afeta o hash; contrato mantém ausência e descarte de credencial da sala | APPROVED |
| AC-26 | `30ab02e48766fe52245feeefc400d2e0d771c5489c04081319ac63035bbc21b1` | repetir gates focados, confrontar o estado do projeto e verificar os inputs do replay da r3 | I-79, I-82, I-83, I-85, I-87, I-88, I-91, I-104, I-112, I-116, I-117, I-118 | checks atuais saíram zero e hashes da sonda, replay Docker e mutações permanecem iguais; AC-06 continua UNVERIFIED | APPROVED |

#### Observações substituídas (obsoletas)

As linhas abaixo pertencem às revisões anteriores e permanecem nas posições originais.
São identificadas aqui por perda de frescor dos inputs ou pela reobservação de AC-06.
| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `24d8ee08c8698c1e088f0670689f1fd7cfcbcea0368294c4d407c55573447071` | Inspeção de cada bloco B01–B10 do mapa contra baseline e destinos efetivos | I-33, I-35, I-36, I-38, I-67 | Todos os parágrafos, itens e tabela mapeados; metadados/sanitização/rubrica/relato na referência genérica; contrato e limiar no workflow; nenhuma remoção sem destino/motivo | APPROVED |
| AC-04 | `8353de3e95a1c3d864483b1e1b46bc12389e296cc2887ee1d769d72792f81707` | Comparação da seção atual com baseline e rubrica migrada | I-33, I-35, I-38, I-67 | Média/Alta/Crítica ou regra obrigatória rejeitam; quatro estados e condição de aceite mantêm efeitos anteriores | APPROVED |
| AC-06 | `b7a6c974fb1d40ac170d9d03cdb95d65f362830844238aba392c810e1bf5c73a` | Inspeção dos quatro caminhos protegidos | I-79, I-82, I-90, I-94 | Autoridade/adaptador ausentes; nenhuma sessão ou recibo real emitidos | UNVERIFIED |
| AC-08 | `331aa2974e18c2b6aaaab5dd2e7443bc043daa1a1dd13d8b4ad00fc524d4aa35` | Dez testes do harness dos dois CLIs, incluindo 12 casos; reobservação separada dos dois legados | I-40, I-48, I-49, I-44, I-66, I-58, I-72, I-67, I-73 | Caso2 aceito; 1,3–8,10–12 rejeitados pelos motivos previstos. Legados: estrutura 0→0 ambos; evidence 1→1 ambos, mesmos cinco/três inputs stale; alteração do digest de workflow explicada pela r2; registros intactos ao HEAD | APPROVED |
| AC-09 | `01dd39c46697cf2e45e975edda138150b27ab8d7fc9701ba8818ba92a83e6be9` | Teste old_validators_accept_absent_rules_contraproof contra cópias antigas dos CLIs | I-40, I-48, I-49, I-44, I-72, I-67 | Casos1,4,5,6,7,8 aceitos pelos dois CLIs antigos; atuais os rejeitam | APPROVED |
| AC-10 | `418ab5f7b840255c04b7bd48fd0dbe22259a9bb177397f5fe9d04ecbd8fbea14` | Inspeção Triagem e teste triage_with_no_qualification_records_block_before_prompt | I-35, I-50, I-44, I-72, I-67 | Regra antes da etapa1, retomada explícita, trabalho independente permitido; fixture UNVERIFIED passa ambos CLIs | APPROVED |
| AC-11 | `390630af4b0bacd6b8bb23782ede9459b7e988dbe0cea5a6df3b4e5322eace1d` | Runner governança, validate e comparação de IDs | I-79, I-48, I-64, I-97, I-98, I-99, I-100, I-101, I-105 | 341 testes, zero falhas/erros/skips, todos os 335 IDs anteriores preservados e seis novos; runner/validate exit0 | APPROVED |
| AC-13 | `a70db283742543165375a417622f2fd9d1fb64eb0b85a523eb90ac76a67e79d5` | Aplicação por inspeção da regra da etapa8 a dois diffs sintéticos abaixo | I-35, I-51, I-67 | D1 mantém não porque só renomeia binding interno; D2 muda largura renderizada por token TypeScript e exige sim, AC visual, qualificação e parecer antes de aceite | APPROVED |
| AC-14 | `a6aa5fcbaf03f82830f579ed81ec496d35c69959391ce9c2a305d38a93540f7d` | Inspeção ADR e contrato vigente | I-83, I-84, I-68, I-94 | ADR006 mantém motivo, alternativas, consequências, gatilho e vínculo; D-1 registrada com limites reais | APPROVED |
| AC-22 | `03cd82849b42c4b8fac73c7fefd8cf2850d0077e5d0f1f2d5e36971cc20a17bb` | Comparação do rename e convenção; check-ox após arquivamento r1 | I-33, I-57, I-35, I-69, I-58, I-67 | Bytes iguais; nome antigo ausente; AC01/I01 apontam nome novo; convenção presente; check-ox integrado exit0 | APPROVED |
| AC-23 | `da6c3dbd010854f969561c1808c246315a9b0f42de55b1bac9a19381695781e8` | Sequência canônica, check independente e comparação histórica | I-49, I-96, I-97, I-102, I-103 | write/check exits0/0; check independente exit0; 77 inputs, 23 critérios e 37 observações históricos preservados literalmente | APPROVED |
| AC-25 | `8759912427af55369ede1faa35d9dbcaefd4fe9eb1489919aafb982c50576f1e` | Inspeção contrato, hash independente e mutação | I-40, I-82, I-83, I-84, I-81, I-89, I-91, I-94 | client string com versão/literal participa integralmente do hash; contrato exige marcador/recusa/descarte/injeção e novos E0-1/E5-4; porteiro futuro sem comprovação | APPROVED |

| AC-26 | `30ab02e48766fe52245feeefc400d2e0d771c5489c04081319ac63035bbc21b1` | Focados, replay, integração binária, mutações e gates finais | I-79, I-82, I-83, I-84, I-85, I-86, I-87, I-88, I-91, I-94, I-97, I-104 | Checks exit0; quatro mutações detectadas; seis arquivos congelados intactos; AC06 UNVERIFIED | APPROVED |

### 9. Fechamento

- Documentação: evidência de retomada acrescentada ao registro existente.
- `sdd/project.md`: a revisão visual não edita superfícies normativas.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: verificação local realizada conforme AC-11; esta revisão altera somente o registro e suas evidências.
- Pendências: AC-06 → E0/E5, revisão independente do adaptador, instalação protegida e recibo E8 → retomar a sessão real com autorização de rede/API e chave dedicada. Auditoria de F2 permanece pendente.
- Estado final: bloqueada

## Revisão r5 — 2026-11-30

Motivo: Delimitar as alterações posteriores à r4 sem atribuir o trabalho de catálogo e fixture à revisão visual.

- Base de governança: `sdd/tasks/REVISOR-VISUAL-20261127/base-r5.json` | SHA-256: `9fe888ec90cb0ba233864404d9564cde93e57885506c26c2fa87cdca436f13cd`

### 7. Execução

Os inventários de entrada da r4 e do catálogo são iguais. A árvore atual coincide
com o snapshot final do catálogo; o delta tem a skill e a consulta do catálogo, mais a
fixture legada corrigida em SDD-ESCOPO-20261130 r2. A configuração do mecanismo visual
fica fora dessas três alterações. A base e as observações da r4 permanecem intactas.

### 8. Validação

O relatório `sdd/tasks/REVISOR-VISUAL-20261127/r5/intervalo.json` registra a comparação de
snapshots. As observações técnicas da r4 continuam vigentes, sem redecidir AC-06.
A r5 inicia a partir da árvore após a inclusão das duas mudanças, para separar o
intervalo verificado de uma futura retomada.

### 9. Fechamento

- Documentação: vinculado o intervalo posterior à retomada técnica da r4.
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: nenhum arquivo normativo alterado nesta revisão.
- Pendências: AC-06 UNVERIFIED → autorização de rede/API e chave dedicada para E0, adaptador revisado e sessão real com recibo E8. Parecer externo permanece pendente.
- Estado final: bloqueada
