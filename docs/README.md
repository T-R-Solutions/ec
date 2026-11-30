# Documentação do Ec

O Ec possui incrementos executáveis Rust Server/Agent e frontend Vue 3/TypeScript/Pinia.
Os guias de desenvolvimento delimitam implementação e pendências; o produto completo
não está aceito. Índice atualizado em 26/11/2026. Consulte o [README principal](../README.md)
e o [estado do projeto](../sdd/project.md).

## Leitura visual

[![Por onde começar a leitura? O README encaminha para produto ou contribuição. Normas conservam requisitos e guias mantêm procedimentos; observações de cada task ficam no registro da task.](assets/diagrams/documentation-map.svg)](assets/diagrams/documentation-map.svg)

O README encaminha para produto ou contribuição. Normas conservam requisitos e guias mantêm procedimentos; observações de cada task ficam no registro da task.

[Ampliar figura](assets/diagrams/documentation-map.svg) · [Fonte Mermaid](assets/diagrams/documentation-map.mmd)

## Conhecer o produto

| Documento | Use para |
| --- | --- |
| [Visão funcional e técnica](architecture/application-overview.md) | Entender públicos, funcionalidades, jornada e arquitetura alvo |
| [Estado e escopo](../sdd/project.md) | Distinguir conteúdo existente, planos e pendências |
| [Catálogo de contratos](architecture/contracts.md) | Consultar invariantes, rejeições esperadas e especificações ausentes |
| [Contexto arquitetural](architecture/context.md) | Ler a síntese dos componentes e decisões pendentes |
| [Organização física](architecture/application-layout.md) | Localizar módulos e dependências permitidas |

## Contribuir

| Documento | Use para |
| --- | --- |
| [Instruções do repositório](../AGENTS.md) | Entrada operacional e permissões que exigem pedido explícito |
| [Workflow SDD](../sdd/workflow.md) | Rotas, etapas, gates, skills, agentes e auditoria |
| [Guia de contribuição](development/contributing.md) | Onde editar e como fechar uma mudança |
| [Mapa da aplicação](../application/README.md) | Entrar no Agent, Server ou testes da plataforma |
| [Política de testes](development/testing.md) | Escolher categoria e local de um teste |
| [Ferramentas](development/verification-tools.md) e [contrato Toolbox/Ec](../scripts/README.md) | Runner, configurações e pré-requisitos |
| [Inventário de scripts](development/scripts-inventory.md) | Entradas, auxiliares e configurações do runner |
| [Artefatos locais](development/local-artifacts.md) | Onde ficam registros, evidências, logs e temporários |

Para consultar o catálogo canônico com uma linha por skill, execute na raiz:

```bash
python3 tools/governance/scripts/skills-view.py
```

## Autoridades e decisões

A [constituição](../sdd/constitution.md) estabelece a precedência e os requisitos inegociáveis.
As sínteses não substituem as [normas de produto](EC-REGRAS-DE-DESIGN-E-PRODUTO.md) nem as
[normas de telas e imagens](EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md).

| Referência | Estado e escopo |
| --- | --- |
| [ADR-002](decisions/ADR-002-application-layout.md) | Organização documental inicial e correções de caminhos |
| [ADR-003](decisions/ADR-003-public-journey-contract.md) | Fronteira do contrato público da primeira jornada |
| [ADR-004](decisions/ADR-004-sdd-model.md) | Modelo do SDD, artefatos locais, catálogo de skills e auditoria |
| [Comunicação e validação](ec-arquitetura-comunicacao-e-validacao.md) | Proposta: gRPC/Protobuf, SQLite local e ensaios de escala; sem adoção (RQ-03) |
| [Licenciamento](development/licensing.md) e [proveniência das skills](licensing/skills-provenance.json) | Licença do código próprio e origem das skills |

## Histórico e pesquisa

Relatórios datados (`docs/validation/`), features e tasks do modelo anterior saíram do checkout em
26/11/2026 e estão no histórico do Git (commit `0dd3fc6`); não sustentam aprovação nova. A
[pesquisa TeamCity](../reverse_engineering_teamcity/README.md) é referência histórica (POL-07):
caminhos antigos, JSON como configuração e UI tardia nela não alteram os contratos vigentes.

Mantenha este índice ao adicionar ou substituir uma referência vigente.
