# Ec

Estado observado em 2026-11-05: Server e Agent Rust executáveis, publicação/fila/saída em PostgreSQL via HTTP v1 e frontend Vue 3/TypeScript/Pinia. Os guias de [publicação](docs/development/publication.md), [orquestração](docs/development/orchestration.md), [Agent](docs/development/agent.md) e [frontend](docs/development/frontend.md) delimitam os incrementos locais Linux confiáveis. Segredos por referência e aceite agregado da primeira jornada permanecem pendentes; não há release/implantação remota demonstrada.

**Engenharia de entrega contínua, da configuração ao resultado.**

Plataforma independente de CI/CD planejada para administrar projetos, pipelines, execuções, agentes e entregas de software. Ec Server e Ec Agent são monólitos modulares Rust; a interface usa Vue 3, TypeScript e Pinia.


## Uma plataforma, responsabilidades explícitas

[![Onde ficam autoria, controle e execução? Arquitetura alvo: o Server coordena e mantém estado operacional; os Agents executam trabalho autorizado. YAML representa configuração desejada. As setas indicam relações conceituais, sem definir endpoints ou topologia implantada.](docs/assets/diagrams/ec-system.svg)](docs/assets/diagrams/ec-system.svg)

Arquitetura alvo: o Server coordena e mantém estado operacional; os Agents executam trabalho autorizado. YAML representa configuração desejada. As setas indicam relações conceituais, sem definir endpoints ou topologia implantada.

[Ampliar figura](docs/assets/diagrams/ec-system.svg) · [Fonte Mermaid](docs/assets/diagrams/ec-system.mmd)

## Comece pela sua tarefa

| Quero… | Caminho de leitura |
| --- | --- |
| Conhecer funcionalidades e jornada | [Visão funcional e técnica](docs/architecture/application-overview.md) |
| Entender o que existe e o que falta | [Estado do projeto](sdd/project.md) |
| Localizar uma responsabilidade | [Mapa da aplicação](application/README.md) |
| Fazer e verificar uma mudança | [Guia de contribuição](docs/development/contributing.md) |
| Conferir requisitos e decisões | [Índice da documentação](docs/README.md) e [autoridades](sdd/constitution.md) |

## Da autoria à entrega

[![Qual é a jornada de uma mudança? Jornada planejada: configurar, publicar, submeter, alocar, executar e promover quando aplicável. As revisões de configuração e código são fixadas por execução; gates e políticas precisam de implementação.](docs/assets/diagrams/delivery-journey.svg)](docs/assets/diagrams/delivery-journey.svg)

Jornada planejada: configurar, publicar, submeter, alocar, executar e promover quando aplicável. As revisões de configuração e código são fixadas por execução; gates e políticas precisam de implementação.

[Ampliar figura](docs/assets/diagrams/delivery-journey.svg) · [Fonte Mermaid](docs/assets/diagrams/delivery-journey.mmd)

| Área do produto | Capacidade prevista |
| --- | --- |
| Projetos e configuração | Hierarquia, repositórios, templates e edição equivalente em Visual, Formulário e YAML |
| Pipelines e execuções | Dependências, gatilhos, fila, tentativas, retry e cancelamento explícitos |
| Agentes e infraestrutura | Pools, capacidades, elegibilidade e execução autorizada |
| Resultados e entregas | Logs, testes, artefatos, ambientes, aprovações e deployments |
| Acesso e administração | Pessoas, permissões, integrações, plugins, saúde e auditoria |

As responsabilidades e lacunas de cada área estão na [visão do produto](docs/architecture/application-overview.md). Ec Agent é um executor de CI/CD; seu nome não implica IA.

## Contratos que orientam a implementação

| Tema | Requisito vigente |
| --- | --- |
| Configuração desejada | YAML canônico; Visual, Formulário e YAML preservam a mesma semântica |
| Estado e comunicação | PostgreSQL como autoridade operacional planejada; HTTP versionado entre componentes |
| Publicação e execução | Validação, autorização, revisões imutáveis, leases/fencing e retries explícitos |
| Segurança e experiência | Autorização no backend, segredos por referência, isolamento demonstrado e WCAG 2.2 AA como critério |

O [catálogo de contratos](docs/architecture/contracts.md) detalha fontes, rejeições e especificações pendentes. gRPC/Protobuf e SQLite local continuam propostas. Metas de escala não são capacidade comprovada; efeitos externos não têm garantia de execução exatamente uma vez.

## Verificar este checkout

Cada pedido segue o [workflow SDD](sdd/workflow.md): os testes focados de cada item rodam nas
etapas 7 e 8 da task. A suíte completa do runner exige pedido explícito e usa o comando de
[AGENTS.md](AGENTS.md#verificação-completa):

```bash
bash scripts/automate.sh plan --scope complete   # descreve, sem executar
```

Dependências ausentes bloqueiam, não aprovam. A integração de scanners usa
[comandos nativos da Toolbox](scripts/README.md), com regras e aprovação no Ec; a
[configuração do consumidor](docs/development/verification-tools.md) descreve ambiente,
proveniência de bases e Checks Bundle.

## Agentes de desenvolvimento

A configuração em `.codex/config.toml` e os seis perfis em `.codex/agents/` apontam para os
[papéis do workflow](sdd/workflow.md#agentes). A auditoria independente de cada task usa o kit
`~/Projetos/ec-auditoria/`, fora deste checkout. Esses assistentes são distintos do Ec Agent do
produto.

## Explore o repositório

| Entrada | Conteúdo |
| --- | --- |
| [application/](application/README.md) | Mapas do Agent, Server, frontend e testes entre componentes |
| [docs/](docs/README.md) | Produto, contratos, arquitetura, decisões e guias |
| [sdd/](sdd/workflow.md) | Constituição, estado, workflow, specs vivas e registros de task |
| [tools/governance/](tools/governance/scripts/check-ox.py) | Conferência de governança e testes Python |
| [reverse_engineering_teamcity/](reverse_engineering_teamcity/README.md) | Pesquisa histórica e protótipo de referência |

As **67 skills** instaladas em `.codex/skills/` formam o [catálogo do workflow](sdd/workflow.md#skills); a proveniência está em [skills-provenance.json](docs/licensing/skills-provenance.json) e a decisão no [ADR-004](docs/decisions/ADR-004-sdd-model.md). A [ADR-002](docs/decisions/ADR-002-application-layout.md) trata da organização documental.

O produto completo ainda exige contratos e capacidades além dos incrementos descritos nos guias; isolamento de workloads não confiáveis, segredos por referência e implantação remota não estão demonstrados. O código próprio do Ec usa [GPL-3.0-only](LICENSE), conforme a [declaração de licenciamento](docs/development/licensing.md). Não há canal de suporte de produto definido por esta integração.

As figuras descrevem o planejamento. Cada uma possui acesso à imagem ampliada e à fonte editável. O registro da revisão visual documenta renderização, verificações e manutenção dos assets.

Logs, evidências e retenção: [artefatos locais](docs/development/local-artifacts.md).
