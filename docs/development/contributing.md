# Contribuir com o Ec

Guia para mudanças no código, pesquisa e governança. As regras vivem no SDD; este guia só
indica onde editar. Preparação e limites dos componentes estão nos guias de publicação,
orquestração, Agent e frontend.

## Leitura visual

[![Como conduzir uma mudança neste checkout? Inspecione fontes e consumidores, escolha a rota pelo risco, implemente e verifique. Registre resultados e limites antes da entrega; a extensão documental não exige criar uma feature artificial.](../assets/diagrams/contribution.svg)](../assets/diagrams/contribution.svg)

Inspecione fontes e consumidores, escolha a rota pelo risco, implemente e verifique. Registre resultados e limites antes da entrega; a extensão documental não exige criar uma feature artificial.

[Ampliar figura](../assets/diagrams/contribution.svg) · [Fonte Mermaid](../assets/diagrams/contribution.mmd)

## Preparar a mudança

1. Siga o [workflow](../../sdd/workflow.md) a partir da etapa 0: leia a
   [constituição](../../sdd/constitution.md), o [estado do projeto](../../sdd/project.md) e o
   `git status`; preserve alterações existentes (POL-05).
2. Escolha a rota (Consulta, Local ou Completa) pelo risco, não pelo tamanho do diff. Toda rota
   com registro cria `sdd/tasks/<ID>.md` com `python3 sdd/tools/sddtask.py new`.
3. Selecione a skill pelo [catálogo](../../sdd/workflow.md#skills) e registre a leitura na tabela
   **Skills lidas**. Disponibilidade não comprova uso.

## Editar no lugar certo

| Mudança | Onde |
| --- | --- |
| Estado, fase, escopo ou comandos | [Estado do projeto](../../sdd/project.md) e guia do componente |
| Regra de processo, gate, papel de agente ou catálogo de skills | [Workflow](../../sdd/workflow.md); política nova exige ADR |
| Princípio ou requisito inegociável | [Constituição](../../sdd/constitution.md), por ADR |
| Capacidade duradoura do produto | Spec viva em [sdd/specs/](../../sdd/specs/README.md) |
| Responsabilidade ou dependência de módulo | [Mapa físico](../architecture/application-layout.md) e READMEs consumidores |
| Contrato de produto | Normas e ADR pertinentes, [catálogo](../architecture/contracts.md) e spec afetada |
| Localização ou execução de testes | [Política de testes](testing.md) e README da suíte |
| Pacote de skill | `.codex/skills/<nome>/` e linha da tabela do workflow, por ADR (GOV-04) |
| Scanners, dados, imagens ou catálogo do runner | [Contrato Toolbox/Ec](../../scripts/README.md) e `scripts/config/automation.json` |
| Nova referência vigente | [Índice documental](../README.md) |

Convenções de idioma, código e pull request: POL-08 da constituição. Cada README introduz seu
escopo e aponta para as fontes canônicas, sem copiar regras comuns.

Diagramas técnicos usam fonte Mermaid editável e explicação textual adjacente. Identifique o que
é planejado, a fonte da figura e o que foi renderizado ou inspecionado. Imagem não prova
comportamento (RQ-01).

## Verificar e fechar

Os testes de cada item rodam na etapa 7; a validação por AC, com sha256 calculado por
`sddtask.py evidence`, na etapa 8; o fechamento, na etapa 9. Mudança em `AGENTS.md`, `sdd/`,
`.codex/` ou skills roda também `python3 sdd/tools/validate.py --root .` e
`python3 tools/governance/scripts/run-tests.py`. A suíte completa do runner exige pedido
explícito ([AGENTS.md](../../AGENTS.md#verificação-completa)). Ferramenta ausente bloqueia o AC
dependente, nunca o aprova.

Evidência citada vai para `sdd/tasks/<ID>/`; saída não citada para `.local/tasks/<ID>/`
([artefatos locais](local-artifacts.md)).

## Entregar

Responda com o resultado, os checks realmente executados e as pendências, inclusive a auditoria
independente ainda pendente. Commit, tag, push e pull request exigem pedido explícito e a skill
`commit-governance`; commit de task só depois do parecer da auditoria ou de decisão registrada
do usuário ([workflow](../../sdd/workflow.md#evidência-e-retomada)).
