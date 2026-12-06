# CRONOMETRO-AUTOMACAO-20261204 — Atualização do tempo decorrido na automação

- Data de abertura: 2026-12-04
- Rota: Local — atualização do cronômetro da CLI, com comportamento e consumidores conhecidos
- Revisão atual: r1
- Impacto de layout: não — atualização da duração na linha existente do terminal
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — reparo da apresentação da automação descrita em `scripts/README.md`
- Estado: concluída
- Base de governança: `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/base-r1.json` | SHA-256: `ea08d302ddf64445764f9d51943246aded64a66d3c2f38a85ba7134bc08a0ec8`

## 1. Prompt

Pedido original (literal): “está com erro pois o tempo não está sendo contabilizado, sempre fica 00:00”. A captura mostra a fase de preparação da automação, com `decorrido: 00:00`.

### 1 - Objetivos

Mostrar para quem executa a automação quanto tempo a fase ativa já levou, inclusive durante a preparação exibida na captura.

### 2 - Requisitos

- Atualizar o tempo durante fases demoradas, incluindo o inventário inicial, os checks e a finalização com o inventário final e a publicação.
- Usar a frequência já configurada para cada destino de stderr. Encerrar as atualizações ao terminar a fase.

### 3 - Restrições

- Preservar stdout, resultados, códigos de saída, contagem das fases e os intervalos existentes.
- Permissões: edição local e verificações dirigidas. Verificação completa, downloads e publicação exigem autorização explícita em `AGENTS.md`.

### 4 - Critérios de Aceitação

- AC-01: A duração aumenta enquanto a preparação, um check e a finalização estão ativos | método: executar um plano de teste com inventários e check demorados em pseudoterminal | esperado: cada fase exibe um tempo maior que 00:00 antes de seu resultado, sem linhas tardias entre fases.
- AC-02: A apresentação preserva as cadências e os contratos do runner | método: observar stderr redirecionado com intervalo de teste e executar as regressões shell de saída, falha, cancelamento e lock | esperado: uma linha terminada em LF por atualização redirecionada, sem sequências de escape ou retorno de carro, cadência do heartbeat respeitada, stdout e semântica de encerramento preservados.

### 5 - Entrega

- Arquivos/saídas: correção da apresentação, teste de regressão, documentação do runner e registro SDD.
- Regra de conclusão: AC-01 e AC-02 APPROVED, evidências atuais e `sddtask.py close --task CRONOMETRO-AUTOMACAO-20261204` com exit 0.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

SUPOSIÇÃO: o campo continua medindo a fase ativa, conforme posição e contrato existentes.

Análise: o runner chama `progress_tick` apenas no laço de supervisão dos checks. O inventário inicial e a publicação bloqueiam o Bash que desenha a linha. O inventário final ainda acontece depois do último check, sem fase ativa. A correção pode limitar-se à apresentação, mantendo o trabalho e o lock sob o supervisor atual.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios observáveis durante cada fase |
| `.codex/skills/cli-engineering/SKILL.md` | apresentação no terminal | cadência, stderr e preservação de stdout e exits |
| `.codex/skills/software-testing/SKILL.md` | regressão de atualização assíncrona | observação em PTY e testes dos contratos do supervisor |
| `.codex/skills/technical-documentation/SKILL.md` | guia do runner | durações e fases descritas junto aos intervalos de apresentação |
| Skill `command-monitor` do host JetBrains | acompanhamento da suíte shell local | sessão do comando acompanhada até o exit |

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `scripts/stacks/ec/progress.sh`, `scripts/stacks/ec/runtime.sh`, `scripts/tests/test_shell.py` | `PYTHONPATH=scripts/tests python3 -B -m unittest test_shell` | 0 | 55 testes passaram. O renderizador acompanha a fase por um pipe de controle, sem herdar o lock. O inventário final integra a fase de finalização. |
| T-02 | `scripts/README.md` | `PYTHONPATH=scripts/tests python3 -B -m unittest test_native.NativeTests.test_cancel_observed_after_last_command_never_publishes_approval test_native.NativeTests.test_large_native_inventory_survives_aggregation_without_argv_limits`; `bash -n` nos dois scripts; `git diff --check` | 0 | Duas regressões de publicação passaram. Guia atualizado. `sdd/project.md` sem mudança, pois o reparo detalha apresentação do runner e não altera escopo ou estado do produto. |

Falhas e tentativas abandonadas: antes do reparo, o teste em PTY saiu 1 com preparação e finalização sem atualização. O check de teste já atualizava durante a execução.

## 8. Validação

Conferência de impacto de layout: a comparação com a base `140960055263deb998dd8566a979a109c29657e2` e a captura de stderr no PTY mostram os mesmos rótulos e disposição. Mudaram o valor durante a fase e o início da finalização para incluir o inventário final.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `scripts/stacks/ec/progress.sh` | material | `8d40b6047a88b0bf9602078b128291fa3e24b25e08f2c95c3062f751b0a89d6a` |
| I-02 | `scripts/stacks/ec/runtime.sh` | material | `2c2c9eb51107fefe5caff37168e5d0ced8bb5a5b823af2c7c28d2aeccc2eaff3` |
| I-03 | `scripts/config/automation.json` | configuração | `7e6876a05a6e09d9e862f5a4c2c8a646e343bed35a827123826f41e2c34b5718` |
| I-04 | `scripts/tests/test_shell.py` | oráculo | `258061569bda7439ce2ce780164587077d61d8e49f68aeb600fbc5abc27e57b3` |
| I-05 | `scripts/tests/test_native.py` | oráculo | `41bdf3afbce5918bba0a62482637cf108469ccd80cb8e3409b56e0defc5eb4b2` |
| I-06 | `scripts/README.md` | material | `e6614472d04bd8363bfea7690b4fed4e442dd7f578f5bb62c4bcd6e8d4cfe3b5` |
| I-07 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/verify.py.txt` | oráculo | `0620bbaaf2a745aad21917678766d8a9565f394776eddd254603ac0b6ab664f4` |
| I-08 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/phases.stderr.pty` | material | `c4b57bcee8ed30ff9ae0e7af5a372a33f74c5019a466d10ade39a5f7ef8e321d` |
| I-09 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/phases.stdout` | material | `a2a01de18633bc806e2c36c0201542ae84cf12de4e3b9174002b1cde41e5428b` |
| I-10 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/heartbeat.stderr` | material | `8aaefce94d1271e926244ccce8e22ede14e66b3bd02ae139dd45099363d798ed` |
| I-11 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/regressions.stderr` | material | `a5cd772b85779961d9240f03a90618571f26e3663fd7d27361b0cb9298d632d3` |
| I-12 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/parecer.md.txt` | material | `7fb194afac75773fdcb8fbee8180999b5bb86b2d196caf42e4f552b98b6ded06` |
| I-13 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/commands-exits.json` | material | `20901083d8a0424cc5178bfe2254e0cc619de2dfe88f5008b44eb67a46ccf788` |
| I-14 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/inputs-final.json` | material | `b5c1258b9bae353ff41d6815efabb58c3d3b98d11091ec698ec1e6c0e2feacb9` |
| I-15 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/baseline.py.txt` | oráculo | `bca585c2f1b1985e3c3280f5f275e578dbfb129c3d224ebd63a139ea8db76080` |
| I-16 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/baseline.assertions.json` | material | `83708c00b20612058481f2ec98abfa937b0f689f9e289cb0ab1fd7f5a4a8ead0` |
| I-17 | `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/heartbeat.assertions.json` | material | `64b64fecdd83e35cb8f3abf667672ded3d5cdec3edd252b12d355b2077eb36bf` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `0aa399672d293cba6ffc763500ee61dac4fb5cf9d03761f1dbb2aae2b8e4cf63` | Ensaio próprio `verify.py` em PTY e contraprova `baseline.py` sobre scripts da base, ambos exit 0 | I-01, I-02, I-03, I-04, I-06, I-07, I-08, I-09, I-12, I-13, I-14, I-15, I-16 | Preparação, check e finalização exibiram 00:00, 00:01, 00:02 e 00:03 em ordem antes dos resultados, sem linhas tardias. Na base, preparação e finalização só exibiram 00:00, confirmando a reprodução esperada. | APPROVED |
| AC-02 | `858830919c9bc41dde3ed5db456f9eea2d16e04f1042471d06c77f883e0f3361` | Captura própria de stderr com refresh de 1 s e heartbeat de 2 s e 14 regressões shell e de publicação, exit 0 | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12, I-13, I-14, I-17 | Heartbeats separados por 2,003 s e 2,002 s, linhas com LF sem ESC ou CR, sem atualização atrasada na transição. Saída compacta e códigos de falha, cancelamento, timeout e lock conferidos. | APPROVED |

Contexto do validador: `/root/aceite_cronometro`, sessão nova do perfil `ec_verificador` com `fork_turns="none"`, pacote neutro explícito e retorno ao chamador. Conferiu a cobertura do pedido e do impacto, executou oráculos próprios e repetiu regressões. Checkout compartilhado sem isolamento técnico. Testes locais com demoras injetadas, heartbeat de teste com valor distinto do refresh e conferência por inspeção do default de 30 s. A suíte completa de automação não foi executada.

## 9. Fechamento

- Documentação: `scripts/README.md` descreve duração durante inventários e publicação.
- `sdd/project.md`: sem mudança de escopo ou estado do produto.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: NOT APPLICABLE — sem alteração de autoridades, perfis, skills, templates ou checks de governança. `validate.py --root .` saiu 0 como checagem estrutural dirigida.
- Pendências: parecer de auditoria externa a cargo do mantenedor, conforme Evidência e retomada.
- Final de governança: `sdd/tasks/CRONOMETRO-AUTOMACAO-20261204/final-r1-f83c68e441ae4a688e0e04d396d6c959.json` | SHA-256: `ea08d302ddf64445764f9d51943246aded64a66d3c2f38a85ba7134bc08a0ec8`
- Estado final: concluída
