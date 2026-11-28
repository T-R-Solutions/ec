# ADR-004 — Modelo do SDD, artefatos locais e auditoria independente — 2026-11-26

Estado: adotada em 2026-11-26 pelo pedido do mantenedor ("Refatore como está hoje o AGENTS.md ->
sdd -> Skills. Use o que foi feito no projeto ox como base [...] Também altere como é feito a forma
de salvar informações, logs, históricos [...] Crie também o projeto ec-auditoria"), na task
[ADOCAO-SDD-20261126](../../sdd/tasks/ADOCAO-SDD-20261126.md). Substitui o ADR-001 (adoção de
skills e SDD portátil 1.3.0), removido nesta data; o texto dele está no histórico do Git.

## Contexto

O Ec usava o SDD portátil 1.3.0: sete artefatos por feature ou tarefa (`spec.md`, `plan.md`,
`tasks.md`, `workflow.json`, `traceability.json`, `evidence.json`, `converge.md`), pontes
`sdd/chain/*.md` por skill, perfil `config/governance/profile.json` com fontes ZIP, 13 perfis de
agente apontando para `docs/development/codex-agents.md`, aceite por `scripts/accept-task.sh`
com recibo do runner e 686 arquivos de relatórios datados em `docs/validation/`. A política de
uma regra estava espalhada entre `AGENTS.md`, `docs/constitution.md`, `sdd/workflow.md`,
`sdd/evidence.md`, `docs/development/task-verification.md` e `local-state.md`. O Ox adotou um
modelo enxuto em 2026-11-23 e documentou a replicação em `~/Projetos/ox/docs/development/replicar-governanca.md`.

## Decisão

1. Autoridade em três arquivos lidos sempre: `sdd/constitution.md`, `sdd/project.md` e
   `sdd/workflow.md`, copiado do Ox com os ajustes do guia. A constituição usa os IDs
   invariantes do Ox (`POL-05`, `POL-06`, `POL-10`, `GOV-02` a `GOV-10`) e recebe os contratos de
   produto do Ec como `POL-01` a `POL-04`, `POL-07`, `POL-08` e `RQ-01` a `RQ-03`. `AGENTS.md` só
   aponta e lista as permissões que exigem pedido explícito.
2. Cada task tem um registro único `sdd/tasks/<ID>.md` ([template](../../sdd/templates/task.md));
   capacidades duradouras têm spec viva em `sdd/specs/`. Aceite por `sdd/tools/sddtask.py evidence`
   (sha256 calculado por ferramenta) e `sdd/tools/validate.py` (estrutura, matriz REQ → D → T → AC
   e fechamento). `scripts/accept-task.sh` e `tools/governance/task_gate.py` saem.
3. A verificação completa (`scripts/automate.sh run --scope complete`) passa a exigir pedido
   explícito, como no Ox; testes focados continuam nas etapas 7 e 8 de cada task.
4. Catálogo de skills: a seção Skills do workflow é o único catálogo e deve ser igual a
   `.codex/skills/` (conferido por `tools/governance/scripts/check-ox.py`). As 67 skills
   instaladas continuam (40 Ec, 26 Ox gerais e condicionais, 1 README); as 4 excluídas continuam
   fora do perfil. Pontes `sdd/chain/`, perfil JSON, instalador e cabeçalhos de política nas
   skills saem (GOV-04). `prompt` passa à versão do Ox, exigida pelo GOV-09; `commit-governance`
   passa à versão do Ox adaptada ao Ec. Proveniência das skills:
   [skills-provenance.json](../licensing/skills-provenance.json).
5. Agentes do Codex: os 6 perfis do Ox (`ec_orquestrador_normal`, `ec_orquestrador_alta`,
   `ec_planejador`, `ec_implementador`, `ec_implementador_extra_alto`, `ec_verificador`), com os
   mesmos modelos e esforços; os 13 perfis anteriores saem.
6. Artefatos locais conforme [local-artifacts](../development/local-artifacts.md): evidência citada
   versionada em `sdd/tasks/<ID>/`, saída não citada em `.local/tasks/<ID>/`, logs do runner em
   `.local/logs/` (duas datas, comportamento já implementado), sem relatórios datados no
   checkout. O histórico é o do Git.
7. Auditoria independente por kit próprio fora do checkout, `~/Projetos/ec-auditoria/`, adaptado
   do kit do Ox ao Rust de dois workspaces e ao frontend npm.
8. Legado removido do working tree sem reescrever o histórico: antes da remoção, os arquivos de
   legado ainda não commitados foram preservados no commit `0dd3fc6`, por autorização explícita
   do mantenedor nesta task.

## Fatos técnicos preservados

- A feature `first-functional-journey` virou spec viva com texto e contratos originais e ACs
  `(herdado)`; as tasks de login e home viraram a spec `web-access`. Features de governança,
  scripts, estado local e orquestração eram processo e não viram spec.
- Contratos de produto de `docs/constitution.md` viraram `POL-01` a `POL-04` e `POL-07`; normas
  visuais e propostas de transporte viraram `RQ-01` e `RQ-03`; convenções de repositório e de
  pull request de `AGENTS.md` viraram `POL-08`.
- O runner, seus logs de duas datas, `scripts/local-state.py`, as tarefas de produto do
  `scripts/config/automation.json` e as superfícies de segurança não mudam de comportamento; só as
  tarefas de governança passam a chamar as ferramentas novas.

## Alternativas descartadas

- Manter o legado congelado no checkout: mantém cerca de 980 arquivos e dezenas de referências
  ativas ao modelo antigo, com duas fontes de verdade para estado de aceite.
- Apagar o legado sem commit prévio: perderia de forma irrecuperável 81 arquivos nunca
  versionados (tasks de login, relatórios de 15/11 e uma fonte de skills).
- Manter o runner como gate obrigatório de toda task: o mantenedor escolheu o modelo do Ox, em que
  a verificação completa exige pedido explícito.
- Podar as skills de domínio do Ox já adotadas: exigiria reavaliar cada uma; a adoção de 2026-11-03
  continua válida e o catálogo não muda nesta task.

## Consequências

- Evidência anterior a 2026-11-26 só é recuperável pelo Git (`git show 0dd3fc6:<caminho>`) e não
  sustenta aprovação nova. ACs herdados são reavaliados pela task que tocar a capacidade.
- `scripts/config/automation.json` perde as entradas Bandit de arquivos removidos; as fontes novas
  de governança ainda não têm revisão Bandit própria e a verificação completa pode reportá-las
  até uma task com o scan autorizado registrar a revisão.
- O kit de auditoria só é usável depois de download dos pacotes, token dedicado e qualificação
  pelo mantenedor.

## Gatilho de revisão

Reabrir se o Codex não carregar os 6 perfis com `codex --strict-config`, se uma task precisar de
observação antiga que o Git não recupere, se a verificação completa falhar por causa das tarefas
de governança novas, ou se o kit não qualificar com os testes reais do Ec.
