# Verificação técnica independente — SDD-ESCOPO-20261130

Observação de 2026-11-30, em contexto separado do implementador, após o congelamento de fonte que corrigiu abertura de revisão legada e atualização de `Revisão atual`. Este documento é a verificação técnica da etapa 8; a auditoria externa permanece pendente.

Impacto de layout confrontado com o código efetivo: não. As superfícies alteradas são captura de arquivos, CLI Python, validadores, testes e documentação de governança; não há alteração de resultado renderizado do produto. Não se aplica parecer visual a esta task.

Skills lidas e aplicadas: `software-testing` (casos, oráculos e controle negativo), `cli-engineering` (subprocessos reais, exits e diagnóstico), `workspace-integrity-engineering` (contenção e concorrência), `autonomous-verification-engineering` (gates e frescor) e `software-evolution` (identidade legada e migração).

## Inputs e papel

- Material M-1: `sdd/tools/governance_inventory.py`, `sdd/tools/sddtask.py`, `sdd/tools/closure.py`, `sdd/tools/validate.py` e `sdd/tools/governance_legacy.json`.
- Material M-2: `sdd/tasks/SDD-ESCOPO-20261130/base-pre-implementacao.json` e `sdd/tasks/SDD-ESCOPO-20261130/base-r1.json`.
- Material M-3: `sdd/workflow.md`, `sdd/templates/task.md`, `sdd/specs/fechamento-por-inventario.md` e `sdd/specs/README.md`.
- Material M-4: as dez cópias literais `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/<ID>.md.txt`. Origem: os registros vivos `sdd/tasks/<ID>.md`, copiados byte a byte em 2026-11-30 antes da abertura da r4 de REVISOR-VISUAL, com identidade conferida contra `governance_legacy.json`. As cópias preservam a extensão original acrescida de `.txt` e evitam dependência futura dos registros vivos que devem evoluir.
- Oráculo O-1: `sdd/tasks/SDD-ESCOPO-20261130/verificacao/independent_probe_initial.py.txt` na rodada integral; `independent_probe.py.txt` na reobservação dos dois ensaios de legado, após trocar somente a leitura dos registros vivos pelas cópias M-4 e acrescentar seleção de casos. Asserções independentes derivadas dos ACs, com `test_validate.py` usado somente como construtor da fixture. Os comandos de abertura, revisão, fechamento e releitura executam a CLI em subprocessos reais. Os três checks externos são programas controlados nas fixtures; não equivalem aos checks globais reais.
- Oráculo O-2: `sdd/tasks/SDD-ESCOPO-20261130/verificacao/base_adoption.py.txt`, que compara a coleta original identificada antes da edição e as entradas adotadas.
- Oráculo O-3: `sdd/tools/tests/`, `tools/governance/scripts/check-ox.py`, `tools/governance/scripts/run-tests.py` e os contratos do workflow/spec. O runner real inclui `tools/governance/tests`, `sdd/tools/tests` e `scripts/tests`.
- Configuração: Python 3 do host, Linux, stdlib, sem instalação/download; fixtures descartáveis em `/tmp`. A execução dos checks globais ocorreu na raiz efetiva `/home/rodrigo/Projetos/ec`.

## Observações por AC

| AC | Método executado | Inputs com papel | Resultado observado | Estado |
|---|---|---|---|---|
| AC-01 | O-1, casos `opening` e `orphan`: CLI `new`, repetição e falha injetada depois de salvar a base | M-1 material; O-1 oráculo | Arquivo não rastreado binário, modo e link registrados; destinos não seguidos; caches/tasks excluídos. Repetição saiu 2 preservando registro/base; falha saiu 2 e preservou base órfã identificada; nova tentativa não a sobrescreveu | APPROVED |
| AC-02 | O-1, `omissions` e `directory_declaration`: adicionar/remover/alterar, declarar com e sem `--governance`, reconciliar e verificar limite de componente | M-1 material; O-1 oráculo | Seis omissões recusadas com exit 1 e caminho exato, sem mudar registro. Caminho reconciliado ainda exigiu `--governance`; declaração autorizada saiu 0. Diretório cobriu descendente; prefixo de nome de arquivo não cobriu irmão | APPROVED |
| AC-03 | O-1, `preexisting141` e `concurrent_check`: 141 arquivos de entrada e mutação normativa por programa externo durante check | M-1 material; O-1 oráculo | Delta continha somente a edição posterior; 141 conteúdos anteriores preservados e fechamento saiu 0. Mutação durante check recusou declaração com exit 1, preservou bytes do terceiro e registro anterior. A fixture prova o intervalo do inventário, sem depender de estado Git | APPROVED |
| AC-04 | O-1, `invalid_manifests` e `races`: digest/schema/traversal/JSON duplicado/link/FIFO e substituição entre stat/open; mudança entre capturas | M-1 material; O-1 oráculo | Seis manifestos inválidos recusados pela CLI com exit 1. Troca arquivo→FIFO falhou sem bloquear; diretório→symlink falhou na abertura sem seguir destino; diferença entre scans foi recusada. As injeções atingiram a fronteira real de `os.open` | APPROVED |
| AC-05 | O-1, `legacy_revision`, `legacy_prose_migration` e `revision_omission`: dez identidades legadas, revisão nova, legado visual real em cópia descartável e omissão r2 | M-1 e M-4 material; O-1 oráculo | Dez identidades originais reconhecidas; um byte adicional invalidou cada identidade. Revisão aberta recusou recaptura com exit 2. Revisão de estado fechado criou base r2 e atualizou metadado, preservando o restante do histórico/base r1. Legado visual r3 em prosa migrou para r4 com base e metadado r4; cópia com byte extra foi recusada sem base. Declaração r1 não cobriu omissão r2. Os dois ensaios que leem legado foram reexecutados com M-4, exit 0, depois da alteração do harness | APPROVED |
| AC-06 | O-1, `final_snapshot`: declarar, reler, mudar caminho próprio/alheio e alterar input de AC | M-1 material; O-1 oráculo | Declaração e releitura saíram 0 com uma referência final e manifesto preservado. Drift em caminho da revisão saiu 1; drift alheio permaneceu INFO e exit 0. Mudança do input `src/f.py` saiu 1 pelo mecanismo de frescor dos ACs, independentemente do inventário | APPROVED |
| AC-07 | O-1, `raw_exit` e `oracle_sensitivity`: três programas externos retornando 7/9/11 e defeito deliberado em cópia da ferramenta | M-1 material; O-1 oráculo | Três exits brutos apareceram e impediram declaração, exit 1, mesmo quando as linhas de validação apontavam só outra task; origem identificada. Registro/recibo não foram gravados. No controle negativo, mascarar exits na cópia fez a declaração sair 0 e a asserção independente falhou, detectando o defeito | APPROVED |
| AC-08 | Matriz; O-2; inspeção do contrato/template; `validate.py --root .`, `check-ox.py` e runner reais | M-1, M-2 e M-3 material; O-2 e O-3 oráculos | Matriz exit 0 com oito caminhos; 863 entradas originais idênticas na adoção, com roots/exclusions acrescentados. Template explica emissão automática da base. Validate e check-ox reais saíram 0. Runner saiu 0: 492 testes, 0 falhas, 0 erros, 1 skip por filesystem readonly no ensaio de prompt-input; os testes desta mudança não foram pulados | APPROVED |

## Comandos, exits e saídas preservadas

| Comando executado | Exit | Log |
|---|---|---|
| `python3 -B /tmp/ec_inventory_independent.py` | 0 — 14 casos | `independent-cli.log` |
| `python3 -B /tmp/ec_inventory_independent.py . legacy_revision legacy_prose_migration` | 0 — dois ensaios reobservados com legado preservado | `legacy-migration.log` |
| `python3 -B /tmp/ec_inventory_adoption.py` | 0 | `base-adoption.log` |
| `python3 -B sdd/tools/validate.py --root . --task SDD-ESCOPO-20261130 --matrix` | 0 | `matriz.log` |
| `python3 -B sdd/tools/validate.py --root .` | 0 — 11 tasks e 3 specs | `validate.log` |
| `python3 -B tools/governance/scripts/check-ox.py` | 0 | `check-ox.log` |
| `python3 -B tools/governance/scripts/run-tests.py` | 0 — 492 testes, 127,968 s | `runner-governanca.log` |

As cópias versionadas dos scripts preservam os bytes executados nas rodadas indicadas. O diff entre os probes inicial e atual limita-se à fonte dos materiais legados e à seleção dos casos, sem alterar asserções dos demais ensaios. Replay atual: `python3 -B sdd/tasks/SDD-ESCOPO-20261130/verificacao/independent_probe.py.txt .` e `python3 -B sdd/tasks/SDD-ESCOPO-20261130/verificacao/base_adoption.py.txt .`.

O log integral do runner registra 474 testes fast e 18 integration, distribuídos em 106 de governança, 186 do SDD e 200 de scripts. O único skip foi `test_codex_prompt_input.CodexPromptInput.test_rendered_prompt_loads_root_instructions_profiles_and_skills`: `codex debug prompt-input` saiu 1 porque o ambiente não permite escrita necessária (`Read-only file system`, os error 30). Esse ensaio de ambiente permanece sem observação; não foi convertido em aprovação de carregamento real de prompts/perfis.

## Limites

Os testes de corrida usam substituições determinísticas em fixtures; não afirmam transação global contra escritores não cooperantes. Inventários locais não autenticam executor. Checks de governança e fixtures não aprovam o produto. Não houve commit, rede, download nem verificação completa. A integração de observações/hashes e o fechamento real desta task pertencem ao escritor do registro; a declaração executará novamente os três checks conforme o protocolo vigente.
