# Skills para design e frontend

## Núcleo de layout vigente

Para composição e decisões visuais, carregue o
núcleo compartilhado em
`.codex/skills/design-system/references/layout-core.md` (caminho desde a raiz Ec)
pela skill pertinente. A precedência entre métodos é **ui-ux-pro-max →
frontend-design → impeccable → taste e outras regras**. Instruções vigentes,
permissões, normas Ec e requisitos de acessibilidade continuam governando o produto.
Aplique somente a parte necessária ao problema; uma correção CSS não exige novo
sistema visual nem execução de outras skills.

A [análise das quatro fontes online](../validation/layout-skills-20261115/report.md)
registra revisões, licenças, contribuições, conflitos e limitações. Os métodos
foram integrados nas quatro skills existentes; os CLIs e hooks externos não foram
instalados.

## Integração anterior

A manutenção de 11/11/2026 incorpora métodos úteis do pacote
SKILLS-DESIGN-v4.0.0 em quatro skills existentes. O catálogo continua com 67
skills. Nenhuma das 11 entradas Ox foi instalada como skill adicional.
[Análise, plano e resultado](../validation/frontend-skills-20261111/report.md).

## Selecionar pelo problema

| Problema concreto | Skill / referência a carregar |
| --- | --- |
| Direção visual de uma tela ou composição | `design-system` → `references/layout-core.md`, respeitando o contrato existente |
| Tokens, aliases, overrides, categorias ou estados de componentes | `design-system` → `references/visual-token-migration.md` |
| Fontes, pesos, fallback, ícones ou acabamento | `design-system` → `references/typography-and-finish.md` |
| Tarefa confusa, hierarquia ou decisão de design | `design-review` → `references/review-method.md` |
| Conteúdo comprimido, inspector, densidade e rolagem | `css-layout-engineering` → `references/responsive-shells-and-overflow.md` |
| Captura, comparação ou regressão visual | `frontend-testing` → `references/visual-capture-evidence.md` |
| Semântica, teclado, foco, reflow ou tecnologia assistiva | `web-accessibility` → referência pertinente existente |

Os caminhos de referência são relativos à skill em `.codex/skills/<nome>/`.
Leia seu SKILL.md efetivo primeiro. Não carregar a lista inteira nem executar
skills auxiliares por encadeamento obrigatório. Formulários, cache e projeções
só requerem seus métodos especializados quando a tarefa altera esses contratos.

## Aplicação no Ec

As duas normas Ec em `docs/` e o
[DESIGN.md do frontend](../../application/server/frontend/DESIGN.md) contêm a
identidade, paleta, fontes, composição e decisões do produto. As skills contêm
método reutilizável: não fixam IBM Plex, frameworks, cores, medidas ou nove áreas
como requisito universal. A proveniência do material recebido e sua adaptação pertencem ao contrato frontend.

Exemplos de uso, não ensaios executados:

- Antes de remover `--accent`, localizar aliases, regras vencedoras e consumidores;
  distinguir ação, seleção e foco mesmo que seus valores coincidam.
- Antes de dizer que IBM Plex carregou, identificar assets/pesos e fonte observada;
  uma declaração CSS ou screenshot com fallback não confirma o carregamento.
- Antes de comparar capturas, registrar fixture, estado, tema, densidade, viewport
  CSS, zoom, renderer e prontidão; a imagem deve existir e ser inspecionada.
- Antes de compactar um inspector, conservar campos, estados e acesso à reabertura;
  testar o comportamento real quando a execução estiver autorizada.

Métodos de captura não autorizam scripts ou downloads. Seguir
[verificação de tarefas](task-verification.md). Disponibilidade da skill,
conteúdo instalado, integridade dos bytes, execução do método e eficácia
observada são afirmações diferentes.

## Manutenção e origem

O ZIP recebido foi preservado e copiado sem modificação para
`config/governance/sources/SKILLS-DESIGN-v4.0.0.zip`, a partir da raiz. O perfil
registra a fonte suplementar e as adaptações dos quatro destinos; `origin` e
`source_files` continuam descrevendo suas fontes originais. A instalação, atualização e recuperação seguem o
[procedimento de manutenção](skill-installation.md); retenção segue a
[política de estado local](local-state.md).
