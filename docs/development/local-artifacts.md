# Artefatos locais: caminhos e retenção

Política vigente desde 2026-11-26 ([modelo do SDD](../decisions/ADR-004-sdd-model.md)). Substitui
a política de estado local de 11/11/2026 e os registros datados de `docs/validation/`, removidos
do checkout; o texto deles está no histórico do Git (commit `0dd3fc6`).

## Onde cada coisa fica

| Conteúdo | Caminho | Git | Retenção |
|---|---|---|---|
| Registro da task: prompt, plano, execução, validação e fechamento | `sdd/tasks/<ID>.md` | versionado | permanente; revisões `rN` no mesmo arquivo |
| Log ou artefato citado na seção 8 do registro | `sdd/tasks/<ID>/`, até 1 MiB por arquivo | versionado | permanente |
| Saída bruta de task que a seção 8 não cita | `.local/tasks/<ID>/` | ignorado | descartável; fora da rotação |
| Logs do runner `scripts/automate.sh` | `.local/logs/AAAA-MM-DD/` | ignorado | duas datas |
| Temporários do runner (builds, snapshots dos scanners, caches npm, capturas) | `.cache/ec/automation-runtime/run-ID/` | ignorado | removidos após exportação íntegra; conservados se ela falhar |
| Volume pesado CodeQL por alvo (base, arquivo-fonte, target e dependências Cargo) | `.cache/ec/codeql-runtime/<run-task-aleatório>/` | ignorado | efêmero; exportação e limpeza ao terminar o alvo |
| Caches operacionais, se surgirem | `.cache/ec/` | ignorado | sem garantia; não são backup |
| Insumos originais recebidos (referências, marcas, exportações) | `.inputs/` | ignorado | do mantenedor |
| Capacidade duradoura | `sdd/specs/<capacidade>.md` | versionado | spec viva |
| Parecer da auditoria independente | `sdd/tasks/<ID>.review.md` (cópia) | versionado | permanente; original no kit |

Acima de 1 MiB, a seção 8 guarda o comando, o sha256 e o motivo, e o arquivo fica em
`.local/tasks/<ID>/`. O `sdd/tools/validate.py` reprova input de AC que aponte para `.local/`:
evidência que sustenta aceite precisa estar versionada. Regras completas de evidência e retomada:
[workflow](../../sdd/workflow.md#evidência-e-retomada).

Não há `docs/validation/`, `sdd/history/`, backups, baselines duplicadas nem cópias de
recuperação no checkout. O histórico é o do Git: `git show <commit>:<caminho>` recupera um
registro antigo, que não sustenta aprovação nova. Recuperação de código usa Git, sem pressupor
que alterações não commitadas estejam no GitHub.

## Material mínimo por AC

A regra é a da [etapa 8](../../sdd/workflow.md#8-validar); aqui ficam os exemplos. Cada AC cita o
menor conjunto de inputs que decide o critério. `sddtask.py evidence --task <ID>` termina cada
linha com o diagnóstico (bytes conferidos, repetição conferida, digest sem conferência automática,
alterado após o fechamento, bytes ou repetição divergentes), conta as classes na linha
`classes:` e lista em `retomada AC-n ← I-m` e `ACs a reobservar:` só os ACs que citam um input
divergente, direto ou por uma saída derivada.

| Critério | Material mínimo | Linhas da seção 8 (exemplo) |
|---|---|---|
| Controle de escopo: a task só altera os caminhos permitidos | base por SHA do HEAD com o estado de entrada (`git status --porcelain=v1 -uall` vazio, ou os sujos com sha256); um arquivo com `git diff --name-status --no-renames <SHA>` e `git ls-files --others --exclude-standard` no fim; a lista de permissões como oráculo | `I-01` `sdd/tasks/<ID>/escopo.txt` material; `I-02` `sdd/tasks/<ID>/permitidos.txt` oráculo |
| Execução de teste | comando no método; no resultado, testes, falhas e exit; log versionado como material | método `python3 -B -m unittest discover -s sdd/tools/tests -t sdd/tools/tests`; resultado "134 testes, OK, exit 0"; `I-03` `sdd/tasks/<ID>/unittest.log` material; `I-04` o arquivo de teste como oráculo |
| Vários ACs da mesma camada sobre o mesmo arquivo | uma linha de input, citada por todos | AC-01 e AC-02 citam `I-05` `sdd/tools/sddtask.py`; se o arquivo mudar, a retomada indica os dois e nenhum outro |
| Trecho de documento ou de JSON | extração declarada sobre o arquivo, em vez de cópia do trecho ou do arquivo inteiro | `I-06` `sdd/workflow.md`; `I-07` ``derivado `secao:8. Validar` de I-06`` material; `I-08` ``derivado `json:/experimento/conferencia` de I-09`` oráculo, com `I-09` `sdd/tasks/<ID>/escopo.json` |
| Arquivo fora da raiz ou acima de 1 MiB | log versionado da conferência como material; o digest do comando fica em linha própria | `I-10` `sdd/tasks/<ID>/conferencia.txt` material; `I-11` "saída de `sha256sum` sobre …" oráculo, sem conferência automática |

Extratores da forma derivada, todos sem processo: `linhas:<a>-<b>` (linhas a até b, contadas a
partir de 1), `secao:<título>` (do cabeçalho com esse texto exato até o próximo de nível igual ou
maior, ignorando blocos cercados) e `json:<ponteiro>` (valor no ponteiro RFC 6901, serializado com
chaves ordenadas e sem espaços). A dependência é outra linha `I-n` com caminho dentro da raiz,
até 8 MiB; derivado de derivado, o próprio registro, symlink e extrator fora da lista são
recusados. Saída igual mantém o AC atual mesmo que outra parte do arquivo mude, com a nota
"dependência alterada fora do trecho"; trecho diferente, ausente ou repetido pede nova observação.
A gravação dos hashes preenche a dependência e a saída e recusa preencher a derivada quando o
sha256 já registrado da dependência difere dos bytes atuais.

`evidence --write` prepara o candidato a partir de um único snapshot de bytes do registro,
preserva finais de linha e modo de permissão e grava por temporário no mesmo diretório,
seguido de troca atômica. Falha ou interrupção antes da troca preserva o original e remove o
temporário criado pela operação. A comparação dos bytes imediatamente antes da troca recusa
conflito detectável e conserva a edição concorrente. Existe uma janela entre essa comparação
e `os.replace` contra escritores não cooperantes; não há lock global nem garantia de CAS.
Conflito sai 1; erro de escrita sai 2, com diagnóstico no stderr. O procedimento de observação,
gravação e conferência continua na [etapa 8 do workflow](../../sdd/workflow.md#8-validar).

Uma linha "saída de `<comando>`" com digest nunca é conferida pela ferramenta. AC `APPROVED` ou
`REJECTED` que só cita digests falha em `--require-all` e no `close` (`no-checked-input`); o caso
acima de 1 MiB continua válido quando o AC cita também um input versionado, como o log da
conferência.

Inventário integral de antes e depois continua necessário quando o critério cobre caminhos
ignorados pelo Git, modos além de 644/755 ou uma árvore sem commit de base. No experimento de
[SDD-EVIDENCIA-20261128](../../sdd/tasks/SDD-EVIDENCIA-20261128/escopo.json)
([script](../../sdd/tasks/SDD-EVIDENCIA-20261128/escopo.py.txt)), com 300 arquivos, a forma
integral usou 2 arquivos e 81.847 a 82.117 bytes, e a forma por base usou 1 arquivo com 111 a 127
bytes. As duas detectaram arquivo rastreado alterado, removido, com modo alterado e arquivo novo
não rastreado, e nenhuma acusou o caso sem injeção; só a integral detectou o arquivo novo em
caminho ignorado. Nas três rodadas do AC-12 de REVISOR-VISUAL-20261127, os inventários somaram
1.248.848, 1.266.567 e 1.460.390 bytes, e a diferença entre os commits das rodadas, 3.117, 3.013 e
1.594 bytes; essa diferença é entre commits, não entre capturas.

## Logs do runner

`scripts/local-state.py` (`runtime-path`, `prepare`, `create-workspace`, `finish`) é o auxiliar do runner; não é um
verificador. O runner escolhe a data local do host no início da execução e mantém no máximo
duas datas: antes de abrir a terceira, exclui a mais antiga. Várias execuções no mesmo dia não
se apagam; execução que atravessa a meia-noite fica na data de início; relógio anterior à
última data existente causa erro, sem apagar logs. Retenção de duas datas não é limite de bytes.

Os nomes incluem o identificador aleatório da execução, ordem, projeto e ferramenta:
`run-ID-05-server-clippy.stdout.log`, `.stderr.log` e `.result.log`. Saídas brutas ficam
separadas e sem alteração de bytes. `run-ID-automate.results.log`, `.inputs.log`,
`.inputs-after.log` e `.exit.log` registram classificação, hashes, código de saída e limpeza.
Relatórios nativos JSON/SARIF são exportados como `.log`; scanners de segredos exigem redação
antes da exportação. Diretórios são 0700 e arquivos novos 0600: logs podem conter informação
privada. Falha de exportação ou de limpeza é erro, nunca sucesso do check.

Para citar um log do runner como evidência, copie o arquivo para `sdd/tasks/<ID>/` antes que a
rotação o apague e registre o sha256 pela ferramenta (`sddtask.py evidence`).

## Temporários, lock e recuperação

O workspace do runner fica em `.cache/ec/automation-runtime/run-ID/` no filesystem
do projeto, incluindo builds, snapshots, cobertura, caches npm e capturas. O helper
cria `automation-runtime` e cada run com modo 0700 e confere UID e ancestrais sem
seguir symlinks; `.cache` e `.cache/ec` preexistentes não precisam mudar de modo.
O marcador `.automation-workspace.json` (0600) vincula root, caminho, dispositivo
e inode. Vínculo, dono, modo ou inode incompatível impede exportação/exclusão.

O lock cooperativo continua em `/tmp/ec-automation-UID-HASH/workspace.lock`, separado
das datas que expiram e do armazenamento volumoso. Manter esse caminho preserva
a exclusão mútua com runners anteriores; não apagar o lock enquanto processos
possam usar seu inode. O supervisor trata INT/TERM/HUP e faz a finalização no EXIT.
Mesmo que uma regravação de metadados falhe, tenta restaurar serviços e chamar o
helper de exportação. Erro de finalização retorna exit 2. O agregado exportado
usa o exit real, conserva as linhas das tarefas e inclui erro de finalização
quando necessário, sem manter `complete=true` de um estado anterior.

Com exportação íntegra, sucesso e falha de tarefa removem apenas o run próprio.
Falha de exportação conserva a árvore do run, sem poda seletiva, para recuperação.
Escrita parcial dos recibos finais é invalidada antes de tentar registrar erro;
se a cota também impedir o diagnóstico, recibos ausentes ou truncados não aprovam
a execução. SIGKILL, queda do host ou erro de filesystem podem deixar órfãos em
`.cache/ec/automation-runtime/`; versões antigas podem ter deixado runs em `/tmp`.
Para recuperar, obter o mesmo lock, conferir processos, marcador e identidade e
preservar os dados antes de remover somente o órfão identificado. Não excluir
todo o runtime nem usar a rotação de logs para limpar órfãos. Criação interrompida
antes do marcador deixa diretório para inspeção manual e recusa remoção automática.
A retenção recusa links, conteúdo inesperado e mounts nas datas; as garantias
protegem escritores cooperantes, sem alegar isolamento contra o mesmo usuário.

O CodeQL usa um volume por alvo em `.cache/ec/codeql-runtime/<run-task-aleatório>/`
para não armazenar bases e cópias grandes de Cargo no tmpfs de `/tmp`. Os diretórios
`codeql-runtime`, o volume e `task/codeql` são 0700; arquivos exportados são 0600.
Ancestrais são abertos sem seguir symlinks e conferidos por UID e identidade; `.cache`
e `.cache/ec` preexistentes não precisam mudar de modo. O volume tem marcador com
vínculo ao root/task e token aleatório. Só esse volume pode ser removido; diretórios
preexistentes ou com inode/vínculo trocado são preservados e produzem erro. O lock
cooperativo continua no mesmo caminho em `/tmp` e não é substituído pelo volume.

Ao terminar cada alvo, inclusive em falha e INT/TERM/HUP, o gate exporta stderr/status
Cargo/rustc completos para o diretório leve `task/codeql/`, e o supervisor os conserva
como `.log` nas duas datas. O recibo `codeql-<alvo>-storage.log` registra exportação e
limpeza. Falha de exportação não dispensa a tentativa de limpeza segura e impede
aprovação. SIGKILL ou queda do host também podem deixar volumes em `.cache/ec/codeql-runtime/`:
confira o marcador, os processos e o run correspondente antes de remover somente
o órfão identificado. A retenção de logs não remove esses órfãos. As garantias
protegem escritores cooperantes; processos hostis do mesmo UID estão fora desse limite.

Caches Cargo vêm de `CARGO_HOME` ou `~/.cargo`; CodeQL copia somente dependências
preparadas para seu volume efêmero, sem transportar configuração ou credenciais do host.
Downloads exigem pedido explícito ([AGENTS.md](../../AGENTS.md#permissões-que-exigem-pedido-explícito));
falta de dependência offline não autoriza download nem equivale a aprovação.

## O que não usar

Não usar `.local/` como destino de scripts avulsos, archives, screenshots citados, backups ou
builds. Não usar `.inputs/` para evidência: insumo não é observação. Fontes e alterações não
commitadas no checkout nunca são apagadas por limpeza de artefatos locais.

## Marcas originais

As marcas originais citadas em
`application/server/frontend/public/brand/provenance.json` ficam em `.inputs/assets/definitivo/`
(movidas de `.local/assets/definitivo/` sem alteração de bytes). O build não lê essa pasta: o
runtime usa só as cópias em `public/brand/`.
