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
| Temporários do runner (builds, snapshots dos scanners, caches npm, capturas) | `/tmp/ec-automation-UID-HASH/run-ID/` | fora do checkout | apagados no encerramento |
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

## Logs do runner

`scripts/local-state.py` (`runtime-path`, `prepare`, `finish`) é o auxiliar do runner; não é um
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

O lock cooperativo fica em `/tmp/ec-automation-UID-HASH/workspace.lock`, separado das datas
que expiram, e não é apagado enquanto processos possam usar seu inode. O supervisor trata
INT/TERM/HUP e faz exportação e limpeza no EXIT. SIGKILL, queda do host ou falha de
filesystem podem deixar temporários em `/tmp`; a recuperação exige inspecionar processos e
remover só o workspace órfão. A retenção recusa links, conteúdo inesperado e mounts nas datas;
protege escritores cooperantes, sem alegar isolamento contra o mesmo usuário.

Caches Cargo vêm de `CARGO_HOME` ou `~/.cargo`; não há cache Cargo duplicado no checkout.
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
