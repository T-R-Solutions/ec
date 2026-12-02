# REVISOR-VISUAL-E0-20261201 — Ensaio de viabilidade real do revisor visual

- Data de abertura: 2026-12-01
- Rota: Completa — exercício de fronteira de autenticação e saída de rede com credencial real
- Revisão atual: r2
- Impacto de layout: não — ensaio operacional com captura sintética e nenhuma alteração de interface
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — ensaio pontual de viabilidade previsto no plano do kit; o contrato permanece no ADR-006 e na task REVISOR-VISUAL-20261127
- Estado: bloqueada
- Base de governança: `sdd/tasks/REVISOR-VISUAL-E0-20261201/base-r1.json` | SHA-256: `5f86d07b283e23e9503916010b8619319804d1eae904f7b910c11a60590682b5`

## 1. Prompt

Pedido original (literal): "Ok, então execute a próxima etapa, com critérios bem definidos de aceite e finalização"

### 1 - Objetivos

Executar o E0 real do revisor visual para o mantenedor. Observar autenticação pelo porteiro, uso de captura de teste, eventos de ferramenta e duração conforme o plano do kit (`~/Projetos/ec-auditoria/planos/revisor-visual.md`) e o [contrato Ec](../../tools/governance/visual-review/README.md#autoridade-e-retomada-real). Esta task registra o ensaio E0 da [task principal](REVISOR-VISUAL-20261127.md).

### 2 - Requisitos

- Usar imagem local do kit, perfil vazio, PNG sintético e sonda MCP de teste sem parâmetros livres. Confinar a sala à rede interna e usar o porteiro com destino TLS fixo. A chave dedicada fica em arquivo privado provisionado pelo mantenedor e é acessível apenas ao porteiro.
- Registrar quatro resultados, configuração efetiva, tempos, exits e artefatos sanitizados. Em falha de autenticação, registrar a etapa, interromper seus dependentes e retomar D-2. Se a projeção da sessão de qualificação passar de 600 s, registrar a necessidade de reabrir D-6.

### 3 - Restrições

- Preservar alterações preexistentes. Manter credenciais fora da sala, dos comandos, dos artefatos versionados e da conversa. Enviar apenas material sintético ao destino da API.
- Permissões: o pedido autoriza o E0 descrito no turno anterior, incluindo a chamada controlada à API quando a chave dedicada estiver disponível. E1–E8, instalação protegida, downloads, commit, publicação e verificação completa ficam fora deste pedido.

### 4 - Critérios de Aceitação

- AC-01: autenticação real pelo porteiro com credencial confinada | método: executar `claude -p` na sala, correlacionar resposta com repasse via TLS e conferir ambiente, disco e `/proc/*/environ` visíveis com saída sanitizada | esperado: resposta real, `beta=true` registrado se enviado, marcador público exato como única entrada de autenticação na sala, descarte dos cabeçalhos da sala e injeção externa da chave observados sem revelar seu valor
- AC-02: leitura de captura de teste | método: solicitar `Read` sobre um PNG sintético em `/material/captures/` e comparar a observação com a fixture | esperado: resultado de ferramenta com sucesso e descrição compatível com as características identificáveis da fixture
- AC-03: eventos permitem verificar as ferramentas | método: correlacionar `tool_use` e `tool_result` em `stream-json` para uma sonda MCP de teste e um `Read` negado sobre caminho descartável | esperado: os dois pares ficam associados pelo identificador e o erro de leitura é observado
- AC-04: duração real medida de E0-1 a E0-3 | método: medir intervalos com relógio monotônico e documentar a projeção da sessão de qualificação quando houver base | esperado: durações e condições registradas em segundos, projeção acima de 600 s aciona reabertura de D-6 e projeção sem base fica explícita

### 5 - Entrega

- Arquivos/saídas: este registro e evidência sanitizada em `sdd/tasks/REVISOR-VISUAL-E0-20261201/`.
- Regra de conclusão: AC-01 a AC-04 com evidência real atual e `APPROVED`, seção 9 preenchida e releitura do fechamento com exit 0. Ausência de pré-requisito mantém os critérios dependentes `UNVERIFIED`. A qualificação e o recibo E8 do AC-06 da task principal têm critérios próprios.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Qual é o caminho do arquivo privado da chave Anthropic dedicada ao E0? | O usuário indicou a pasta `~/Projetos/ec-auditoria/`. A localização do arquivo separado foi solicitada. | Etapa 7 e observações reais dos AC-01 a AC-04 |

SUPOSIÇÃO: «a próxima etapa» retoma o E0 real descrito na resposta imediatamente anterior.

## 3. Especificação

Motivação: o preparo offline do kit precisa demonstrar autenticação real pelo porteiro, leitura de captura, eventos verificáveis e duração da sessão. O planejamento foi produzido pelo contexto independente `/root/e0/plano`.

- REQ-01: executar Claude Code na imagem local identificada por digest, com perfil vazio, rede interna e somente o marcador público como entrada de autenticação. O porteiro mantém a chave dedicada externa, remove a autenticação recebida e encaminha a rota permitida ao destino TLS fixo. Registrar configuração, recusas e resposta real de forma sanitizada.
- REQ-02: entregar PNG sintético com características e hash conhecidos antes da sessão e observar `Read` bem-sucedido e descrição compatível.
- REQ-03: observar uma chamada MCP sem parâmetros livres e um `Read` negado, conservando pares `tool_use` e `tool_result` correlacionados pelos identificadores.
- REQ-04: medir os intervalos E0-1 a E0-3 com relógio monotônico, registrar condições e segundos e fundamentar qualquer projeção da sessão completa. Projeção superior a 600 s reabre D-6.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04

Cenários rejeitados: chave indisponível ou arquivo impróprio bloqueia a chamada real; marcador alterado ou credencial extra impede repasse; rota/método/destino fora da política recebe recusa; falha de autenticação interrompe dependentes e retoma D-2; evento ausente ou divergente impede aprovação. Teste sintético registra preparo e mantém os ACs reais aguardando observação.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Reutilizar imagem pinada e porteiro locais. Executar o porteiro temporário separado da sala, com bundle público de CAs e chave dedicada montados apenas nele. Registrar bytes, configuração e fronteiras observadas | Credencial de sessão existente introduz autoridade diferente da designada; trust store dentro da sala amplia sua superfície |
| D-02 | REQ-02 | PNG sintético conhecido em `/material/captures/`, montado para leitura e identificado antes da sessão | Captura de produto acrescenta contexto e dados dispensáveis ao ensaio |
| D-03 | REQ-03 | Sonda MCP fixa e leitura negada de caminho descartável, verificadas por eventos e IDs | MCP `executar` do auditor aceita script livre e excede a sonda prevista |
| D-04 | REQ-04 | Relógio monotônico por estágio, com configuração, exits e evidência sanitizada | Timestamps de resposta isolados omitem preparação, esperas e falhas |
| D-05 | REQ-01, REQ-02, REQ-03, REQ-04 | Executar o E0 real após prontidão, preservar artefatos sanitizados e submeter os quatro ACs ao verificador independente | Aprovação baseada apenas em simulação deixa sem observação as condições reais dos critérios |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 pela raiz | Quatro critérios e regra de conclusão vinculados ao E0 |
| `.codex/skills/application-security/SKILL.md` | planejador e orquestrador, fronteira de credencial e rede | Sigilo, permissão e negação efetivas, identidade dos artefatos; referência `references/delegation-and-artifacts.md` lida pelo planejador |
| `.codex/skills/software-testing/SKILL.md` | verificador independente, observação dos ACs | Contraprovas de eventos e testes focados do porteiro |

ADR: NOT APPLICABLE — ensaio mantém D-1 e o contrato do ADR-006. Alteração de contrato necessária por falha concreta exige retomada da decisão correspondente.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | Procedimento E0 em diretório temporário (implementador); evidência de prontidão em `sdd/tasks/REVISOR-VISUAL-E0-20261201/` (orquestrador) | — | AC-01: suíte existente do porteiro offline, imagem local, recusas sem repasse e sigilo com chave sintética | Prontidão e bloqueios observados com comandos e exits | `application-security` |
| T-02 | D-02 | PNG sintético no diretório temporário (implementador); cópia sanitizada na task (orquestrador) | T-01 offline | AC-02: validar PNG e registrar características esperadas | Material identificado antes da sessão | `application-security` |
| T-03 | D-03 | MCP e conferência de eventos no diretório temporário (implementador); cópias sanitizadas na task (orquestrador) | T-01 offline | AC-03: validar MCP e detectar evento ausente ou ID divergente em fixtures sintéticas | Verificação sensível a eventos incompletos | `application-security` |
| T-04 | D-04 | Medição no procedimento temporário (implementador); evidência na task (orquestrador) | T-01 offline | AC-04: conferir relógio monotônico, fronteiras medidas e registro de falhas | Intervalos em segundos com início e fim definidos | `application-security` |
| T-05 | D-05 | Saídas temporárias (implementador); registro e evidência em `sdd/tasks/REVISOR-VISUAL-E0-20261201/` (orquestrador) | T-01 a T-04 e Q-1 para execução real | AC-01 a AC-04: E0 real, confronto independente, evidence e close | Cada AC tem estado sustentado e fechamento segue regra da entrega; bloqueio preserva critérios reais UNVERIFIED | `application-security` |

## 6. Coerência

Matriz (`python3 -B sdd/tools/validate.py --root . --task REVISOR-VISUAL-E0-20261201 --matrix`): exit 0 após integrar o plano. A primeira tentativa saiu 1 por termo subjetivo já corrigido pela raiz e por células com mais de uma decisão, corrigidas em itens com uma decisão cada.

Conflitos com POL/GOV/RQ: nenhum no plano. Q-1 bloqueia a execução real de T-05. D-01 conserva a imagem da sala sem CAs e limita o bundle público ao porteiro. D-03 limita o MCP ao ensaio fixo. Preparo sintético de T-01 a T-04 pode avançar.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/` | `python3 -I -B -m unittest discover -s revisor-visual/tests -p test_porteiro.py`, no kit | 0 | 44 testes, 14,222 s de parede. Fontes externas identificadas por hash em proveniencia-offline.json. Imagem local pinada disponível e Claude Code 2.1.331 confirmado pela raiz |
| T-02 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/` | `python3 -I -B /tmp/ec-e0-20261201-preparo/preparar.py` | 0 | PNG determinístico 320 × 200, quadrado vermelho, círculo verde e triângulo azul sobre fundo branco. Hash e características fixados antes de qualquer sessão real |
| T-03 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/` | `preparar.py`, MCP no contêiner com network none e conferidor de fixtures | 0 | Sonda aceita objeto vazio e recusa argumento livre. Caso de eventos íntegros passa; ausência de resultado, ID divergente e erro ausente são recusados. CLI wrong_id saiu 1 conforme esperado |
| T-04 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/readiness.json` | Inspeção de `time.monotonic()` no preparo | 0 | Medidos 0,321 s do preparo sintético. Intervalos da API e projeção da sessão de qualificação aguardam execução real |
| T-05 | `sdd/tasks/REVISOR-VISUAL-E0-20261201.md`, `sdd/tasks/REVISOR-VISUAL-E0-20261201/` | Revisão independente e quatro testes focados do porteiro | 0 | Quatro testes TLS sintéticos passaram em 0,737 s. Quatro fixtures independentes de eventos confirmaram aceitação/recusa. A raiz reconfirmou ausência de caminho designado da chave e autorizou registrar bloqueio |

Falhas e tentativas abandonadas: a primeira execução MCP saiu 1 por bind negado pelo SELinux. Repetição com `:Z` somente no script e material criados em `/tmp/ec-e0-20261201-preparo/` saiu 0. A raiz registrou tentativa de versão em `/usr/bin/claude` com exit 127, corrigida para `/opt/ec-revisor/bin/claude`. O log do porteiro elimina a consulta `beta=true`; a retomada requer observação sanitizada dessa presença. Runner de rede real permanece pendente. A documentação desta operação está no registro e em `preparo/retomada.md.txt`; `sdd/project.md` mantém corretamente o E0 real pendente, portanto este preparo não exige mudar o estado de produto ou de qualificação.

O mantenedor indicou `/home/rodrigo/Projetos/ec-auditoria`, que é diretório. A raiz conferiu somente nomes e metadados até profundidade 3 e encontrou `.env`, documentado como configuração OAuth do auditor, e `qualificacao.json` entre arquivos privados. Nenhum arquivo dedicado ao E0 foi identificado. Conteúdos secretos permaneceram sem leitura. A raiz pediu o caminho do arquivo dedicado ou confirmação de que ainda precisa ser provisionado.

Após limpeza de `/tmp`, restaurar `preparo/preparar.py.txt`, `preparo/sonda_mcp.py.txt` e `preparo/conferir_eventos.py.txt` deste diretório de evidência para um diretório temporário privado novo, retirando apenas o sufixo `.txt`. Executar `python3 -I -B <diretório-restaurado>/preparar.py`. O preparo usa `Path(__file__)` para recriar PNG, configuração e fixtures no próprio diretório. O conferidor reutiliza `/home/rodrigo/Projetos/ec-auditoria/bin/analisar_stream.py`; sua origem e hash estão no manifesto preservado. A execução requer a imagem pinada disponível localmente e atribui `:Z` somente ao script e material restaurados.

## 8. Validação

Conferência de impacto de layout: fontes da aplicação e telas não foram alteradas. PNG é fixture sintética isolada para observar leitura de imagem. Verificador independente inspecionou seus elementos e confirmou a declaração de impacto de layout “não”.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/readiness.json` | material | `cae890e071fbb658d02363f1706e11534c9d16b20cbd3daa6b49dfa2ce3021fa` |
| I-02 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/porteiro-offline.log` | material | `051519ee66ea6a7325375ec9b27322ef9c81caecbab3907e5131c310b3bed684` |
| I-03 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/porteiro-focado.json` | material | `dea2108da9f88cd125aee762bd1c0f12371e8f91ec12eb0abaff52dba6b02baa` |
| I-04 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/eventos-focados.json` | material | `9aa3edaff24ed96be23932200c44d909714fee5a9c607cb436e1c1be4342c330` |
| I-05 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/material/captures/e0.png` | material | `9ed0334b9f617af931a6f65850f8b55dc455d06477c40f085986036d7a2e6849` |
| I-06 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/capture-expected.json` | oráculo | `4bf8fd49b19da2f959108a2703900322142e15f2eb1c7c3236ad2ac21eea2191` |
| I-07 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/preparar.py.txt` | oráculo | `4b10ba2c99e2234d62aacb99be602e0e40caf858525526d606e31b5f8e7bc289` |
| I-08 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/sonda_mcp.py.txt` | configuração | `af0b49c96e652a30c768fa1b33d9014ab6a4ce2ea92c7b899e88582962511817` |
| I-09 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/conferir_eventos.py.txt` | oráculo | `5178efd8a6938d7b005ca6c7bc3b1d7b87e19fd534c388e56670cdc55b53a740` |
| I-10 | `tools/governance/visual-review/README.md` | oráculo | `77f1bfaaf3392e75039bee931504886ba958ed12ec32e32ec0ca57cd0538b37c` |
| I-11 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/proveniencia-offline.json` | configuração | `b932792db1f6357781ffd032fdfbbf6dd5d5f0f515f7e05fdfc9055f62d58ddd` |
| I-12 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/parecer.md.txt` | material | `c71dc02d39790959c2f99987c83c93cb666e8080a1acfce3c8900096fc234e8a` |
| I-13 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/mcp-focado.json` | material | `66e0a8cb7395d25da6b411e717ab24ad42322db578208f2a10f8bb53b3ed9f04` |
| I-14 | `sdd/tasks/REVISOR-VISUAL-E0-20261201/bytes-observados.json` | configuração | `ff5cb5f9c61746dfa343e4bc9d481f2c473949272206d3079c2ee21592184bd9` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `e9800c83e2c02ac1c97f250e8e06579002e27eba43d8a79f956e341d009dfca6` | Inspeção independente do porteiro e reexecução de quatro testes TLS sintéticos | I-01, I-02, I-03, I-10, I-11, I-12 | Chave dedicada ainda sem caminho de arquivo identificado. Testes verificam descarte/injeção e recusas sintéticos; resposta de API real, confinamento efetivo da sessão e consulta beta aguardam ensaio | UNVERIFIED |
| AC-02 | `b6012290216305005f500013dadf3b33603123b26ff2cf74410264a080c574cc` | Inspeção direta independente do PNG e confronto com características fixadas | I-01, I-05, I-06, I-12, I-14 | Fixture coincide com esperado. Leitura por Claude na sessão real e descrição retornada aguardam execução | UNVERIFIED |
| AC-03 | `15ebdea76a9106541e837836f73fd62a37187293c3777028cb2147846ce9892f` | Teste local do MCP e quatro fixtures de eventos construídas pelo verificador | I-01, I-04, I-08, I-09, I-12, I-13, I-14 | Sonda fixa e conferidor sensíveis às três contraprovas. Pares reais de ferramentas e Read negado ainda ausentes | UNVERIFIED |
| AC-04 | `e7eedbb919091256838d8450a5eea4f9542f1a3b597ceaafb2ad8ad82d7fb19e` | Inspeção da medição monotônica do preparo e dos tempos dos testes offline | I-01, I-03, I-07, I-12 | Somente durações offline observadas. Duração E0 real e projeção da sessão de qualificação aguardam execução | UNVERIFIED |

Contexto do validador: independente — `/root/e0/verificacao`, separado de `/root/e0/preparo`. O orquestrador integra observações e executa os comandos de evidência e fechamento.

## 9. Fechamento

- Documentação: este registro e `sdd/tasks/REVISOR-VISUAL-E0-20261201/preparo/retomada.md.txt` documentam o preparo e sua retomada.
- `sdd/project.md`: sem mudança — E0 real e qualificação seguem pendentes, conforme o estado vigente.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — somente novo registro e evidência, sem mudança em autoridades, perfis, skills, templates ou checks. Matriz e validação estrutural focadas exit 0. `evidence --write` e `evidence --check --require-all` saíram 0, com 14 inputs conferidos por bytes e quatro critérios atuais. `close --task REVISOR-VISUAL-E0-20261201` saiu 1 por estado bloqueado e quatro ACs UNVERIFIED, com zero falhas de observação; saída em `sdd/tasks/REVISOR-VISUAL-E0-20261201/close.txt`.
- Pendências: AC-01 a AC-04 aguardam caminho privado da chave dedicada designado pelo mantenedor, montagem temporária de sala/porteiro com observação sanitizada de beta=true e execução E0 real. A retomada reabre este registro e observa critérios reais. Auditoria externa permanece pendente do mantenedor.
- Estado final: bloqueada

## Revisão r2 — 2026-12-01

Motivo: Corrigir a atribuição da chamada à Anthropic após esclarecimento do mantenedor

- Base de governança: `sdd/tasks/REVISOR-VISUAL-E0-20261201/base-r2.json` | SHA-256: `07bce0200bc6231e968adcfe9c2598bcca30196f3aadfc8b2f55bb6f1421f3e5`

### 2. Esclarecimentos

O mantenedor esclareceu que a chamada à Anthropic (Claude) é uma operação manual dele. Esta orientação corrige a interpretação de permissão da r1, encerra Q-1 e atualiza a atribuição do T-05. O mantenedor executa a sessão real do E0 e compartilha apenas a evidência sanitizada. O Codex atua no preparo offline e na conferência dessa evidência. Credenciais e seus caminhos ficam com o mantenedor.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-05 | `sdd/tasks/REVISOR-VISUAL-E0-20261201.md` | Conferência do escopo com o esclarecimento do mantenedor | 0 | O Codex não solicita a chave ou seu caminho, nem inicia ou delega chamadas à Anthropic. A evidência manual esperada inclui configuração sanitizada, resultado do porteiro, eventos do cliente e tempos do E0. |

### 8. Validação

Retificação documental. A inspeção da revisão confirma que a operação externa foi atribuída ao mantenedor e a conferência local ficou com o Codex. A r2 não altera critérios, material de teste ou observações da r1. AC-01 a AC-04 permanecem `UNVERIFIED` até a conferência da evidência da sessão manual.

### 9. Fechamento

- Documentação: esta revisão é a instrução vigente de retomada. A preparação offline da r1 permanece como evidência histórica.
- `sdd/project.md`: sem mudança de estado do projeto.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — retificação restrita ao registro da task. Matriz e `evidence --check --require-all` saíram 0. `close` saiu 1, com zero falhas de observação e quatro ACs `UNVERIFIED`.
- Pendências: o mantenedor executa manualmente o E0 e fornece evidências sanitizadas para conferir AC-01 a AC-04. Auditoria externa segue pendente do mantenedor.
- Estado final: bloqueada
