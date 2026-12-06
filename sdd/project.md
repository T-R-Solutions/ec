# Ec — estado do projeto

Estado atual apenas. Autorizações anteriores estão no histórico do Git e não renovam permissões.

## Identidade e fase

- Produto: Ec — plataforma CI/CD com Ec Server, Ec Agent e frontend web, para equipes que
  configuram, publicam e executam pipelines.
- Fase: `implementation-incremental`. Estado do produto: primeira jornada parcial; entrada com
  login e senha, home, detalhe do projeto, configuração YAML/Formulário e execuções implementados no
  recorte de uma etapa; jornada YAML verificada tecnicamente em Chromium/Firefox reais e aceite visual bloqueado.

## Escopo autorizado vigente

| Data | Task | Escopo | Exclusões |
|---|---|---|---|
| 2026-11-26 | [ADOCAO-SDD-20261126](tasks/ADOCAO-SDD-20261126.md) | Governança AGENTS → SDD → skills no modelo do Ox, política de artefatos locais e kit `~/Projetos/ec-auditoria/` | Código da aplicação, verificação completa, downloads, qualificação do kit e commits além do commit de preservação do legado |

Pedidos novos definem o próprio escopo no prompt da task; o pedido original é o
limite de permissão.

## Auditoria independente

Kit do mantenedor fora deste checkout: `~/Projetos/ec-auditoria/` (uso, isolamento em Docker e
limites no README do kit). Regra para o executor: [workflow](workflow.md#evidência-e-retomada).
O kit foi requalificado em 2026-12-01 (fases shell e claude; I-10 do auditor como LIMITE) depois
que [TESTES-PACOTE-20261201](tasks/TESTES-PACOTE-20261201.md) tornou os testes de `sdd/tools`
independentes de `sdd/tasks/`, que o pacote exclui.
A rodada externa F2 r1 de [SDD-FECHAMENTO-20261128](tasks/SDD-FECHAMENTO-20261128.md)
foi publicada em 2026-11-30 como **APROVADA COM RESSALVAS**, referente ao commit `8b5f0b5`;
o [parecer publicado](tasks/SDD-FECHAMENTO-20261128.review.md) delimita cobertura e ressalvas.
A revisão r4 corrige C1 (inventário dos marcadores do template) e C2 (escrita atômica dos
hashes), com verificação local. A reauditoria independente dessas correções permanece pendente
da rodada do mantenedor. O percurso da rodada e o requisito de publicação da cópia estão em
[AUDITORIA-KIT-20261128](tasks/AUDITORIA-KIT-20261128.md).

## Adoção do fluxo SDD

A decisão do mantenedor após o [piloto](tasks/PILOTO-FLUXO-SDD-20261128.md) adota o fluxo
nas tasks sem layout e mantém a auditoria da rota Local. A execução de uma mudança representativa
com o orquestrador normal segue pendente no piloto. O [diagnóstico operacional](../docs/development/coesao-sdd-operacao.md)
conta cinco registros Locais rastreados na base observada, quatro concluídos e um incompleto;
não há tempo ativo/espera por revisão nem base para estimar ganho de produtividade. O
[plano original](../docs/development/plano-correcao-fluxo-sdd.md) preserva a linha de base e a divisão
do trabalho.

A [validação independente do Codex](specs/validacao-independente-codex.md), definida no
[ADR-008](../docs/decisions/ADR-008-validacao-independente-codex.md), estende o aceite por
sessão nova à Local e explicita o retorno à análise. A task
[VERIFICACAO-INDEPENDENTE-20261204](tasks/VERIFICACAO-INDEPENDENTE-20261204.md) concentra a
verificação dessa mudança; a r2 reobservou inputs alterados. O reforço do fechamento em
[RETOMADA-REPROVACAO-20261204](tasks/RETOMADA-REPROVACAO-20261204.md) distingue reprovação
corrigível de impedimento externo e retomou o reparo de automação. Aceite atual depende das
observações vinculadas aos inputs vigentes; pareceres anteriores permanecem preservados.

## Stack e organização

Caminhos a partir da raiz. Versões e comandos vivem nos manifests (`Cargo.toml`, `Cargo.lock`,
`rust-toolchain.toml`, `package.json`, `package-lock.json`) e nos guias dos componentes.

| Área | Local | Estado e referência |
|---|---|---|
| Contrato público v1 | `application/contracts/` | Campos e limites únicos, consumidos por Server, Agent e frontend. [ADR-003](../docs/decisions/ADR-003-public-journey-contract.md) |
| Agent Rust | `application/agents/` | Workspace próprio; sessão, execução, entrega de saída e artefatos no recorte da primeira jornada. [Guia](../docs/development/agent.md) |
| Server Rust | `application/server/backend/` | Parsing/schema, publicação, sessões e autorização HTTP, login com senha, PostgreSQL e fila/tentativas. [Publicação](../docs/development/publication.md) e [orquestração](../docs/development/orchestration.md) |
| Frontend Vue 3/TypeScript/Pinia | `application/server/frontend/` | Login, home, detalhe, YAML/Formulário e execuções de uma etapa; verificações técnicas e limites nas tasks, aceite visual bloqueado. [Guia](../docs/development/frontend.md) |
| Testes entre componentes | `application/integration/tests/` | Harnesses de integração e ponta a ponta. [Guia](../docs/development/testing.md) |
| Verificação | `scripts/`, `tools/quality/` | Runner com a Toolbox; disponibilidade externa não é presumida. [Guia](../scripts/README.md) |
| Governança | `sdd/`, `.codex/`, `tools/governance/` | Python 3.11+ stdlib; não valida o produto |
| Pesquisa | `reverse_engineering_teamcity/` | Referência histórica (POL-07) |

- Plataforma: Linux x86_64; toolchain Rust `stable` com perfil mínimo nos dois workspaces.
- Visual: RQ-01; revisão de layout conforme [papel revisor visual](workflow.md#papel-revisor-visual).
- Gate visual: [ADR-006](../docs/decisions/ADR-006-gate-revisor-visual.md) e
  [procedimento](../tools/governance/visual-review/README.md); validadores conferem declaração,
  qualificação e recibo de procedência protegida. Autoridade e cliente de revisão isolado
  não provisionados; diagnóstico shell e fixtures não liberam aceite visual real.
  Contrato do adaptador fechado na r2: mounts, listener controlado, positivo de rede
  condicional e pacote único; método de revisão migrado à `design-review`.
  A r3 parametriza o positivo binário de material e admite marcador público sem
  autoridade sob as condições do procedimento, incluído em `client` e no hash.
  E1 e a parte offline de E3 estão preparadas no kit. E0 requer autorização de rede/API
  e chave dedicada. Autenticação real, prazo de 600 s, revisão do adaptador e instalação
  protegida aguardam a sequência E0–E8. O [AC-06](tasks/REVISOR-VISUAL-20261127.md) permanece
  UNVERIFIED até a sessão real e a aceitação do recibo pelos validadores. Em 2026-12-01,
  o diagnóstico local registrou ausência de autoridade/instalação e de adaptador/sonda no kit;
  a rodada offline fornecida passou 86 testes, sem API real. Pré-requisitos, responsáveis e
  limites da sequência E0–E8 estão no [plano operacional](../docs/development/coesao-sdd-operacao.md#plano-de-retomada-com-responsáveis-e-limites).
- Artefatos locais, logs e retenção: [artefatos locais](../docs/development/local-artifacts.md).

## Estado das capacidades

Specs vivas em [specs/](specs/README.md). As migradas em 2026-11-26 têm ACs `(herdado)`: o estado
vem do modelo anterior e a evidência bruta foi removida (recuperável no Git em `0dd3fc6`).

- `first-functional-journey`: AC-07 APPROVED pela jornada real de JORNADA-WEB-20261202;
  AC-08 APPROVED (herdado); AC-01 a AC-06 UNVERIFIED, incluindo segredos por referência,
  equivalência dos três modos e revisão visual qualificada.
- Incremento [JORNADA-WEB-20261202](tasks/JORNADA-WEB-20261202.md): projeto → YAML → execução
  verificado tecnicamente com Server/PostgreSQL/Agent/Git locais nos dois browsers,
  com 64 testes frontend e 10 testes de fronteiras. Recibos e saída usam HTTP v1. Aceite
  visual bloqueado pelos pré-requisitos protegidos; Visual e Console de Agents pendentes.
- Incremento [FORMULARIO-PIPELINE-20261202](tasks/FORMULARIO-PIPELINE-20261202.md): Formulário
  de uma etapa com projeção do Server, comparação e confirmação antes de reserializar;
  AC-01 a AC-05 verificados na rodada `run-JZz7LqmE` em Chromium/Firefox reais, com 87 testes
  frontend e 10 testes de fronteiras. Parecer visual AC-06 segue bloqueado.
- `web-access`: entrada com login e senha e home pós-login com ACs APPROVED (herdado) das tasks
  do modelo anterior; sem certificação WCAG integral nem leitor de tela.
- Transporte gRPC/Protobuf, SQLite no Agent, isolamento e capacidade: propostas (RQ-03).

## Comandos

Do SDD: no [workflow](workflow.md), com detalhes operacionais em seus procedimentos.
Consulta de revisão, origem e pendências: `python3 sdd/tools/sddtask.py view --task <ID>`;
a [spec](specs/visao-de-retomada.md) delimita leitura e aceite. Do produto, offline, da raiz:

```bash
cargo test --manifest-path application/agents/Cargo.toml --locked --offline
cargo test --manifest-path application/server/backend/Cargo.toml --locked --offline
npm --prefix application/server/frontend run typecheck
npm --prefix application/server/frontend test
```

Harnesses com PostgreSQL, Docker ou navegador: [testes](../docs/development/testing.md) e
[Agent](../docs/development/agent.md). Verificação completa:
[AGENTS.md](../AGENTS.md#verificação-completa).

## Decisões pendentes

- Proposta de [comunicação e validação](../docs/ec-arquitetura-comunicacao-e-validacao.md)
  (RQ-03): transporte, banco local no Agent e ensaios de escala.
- Segredos por referência e sua resolução (POL-04), pré-requisito de jobs com credenciais.
