# Revisão visual: restrição, pacote e parecer

Procedimento subordinado ao [papel revisor visual](../workflow.md#papel-revisor-visual).
O [guia do mecanismo](../../tools/governance/visual-review/README.md) trata da instalação
e da operação protegida; este texto orienta a coordenação e a entrega de insumos.

### Papel revisor visual

Subagente obrigatório na etapa 8 de toda task que cria ou altera layout, inclusive Local.
Atua em contexto independente do implementador e julga exclusivamente o resultado visual
com a skill `design-review`. A verificação técnica e a auditoria independente posterior
seguem seus gates e evidências próprios.

Antes da delegação, a raiz ou o orquestrador registra o mecanismo e a evidência de restrição
que impedem acesso ao checkout, código, diffs, decisões e histórico de implementação e de
sessões, por ferramentas, arquivos, rede, pontes e canais de mensagens (POL-10). O contexto
começa sem histórico herdado. Instruções textuais, `fork_turns="none"` e checkout somente leitura
são insuficientes. Só entram capturas, fixtures, ACs e regras entregues; a rede só alcança
destinos explicitamente necessários no plano. Sem ambiente restrito qualificado, bloquear
o aceite visual e registrar condição de retomada, prosseguindo trabalho independente.

A qualificação exige ensaio positivo de leitura do material e negativos de checkout,
`git log`, diretório de sessões, montagens e destino de rede fora da lista, nas fases shell e na própria
sessão do revisor, com mesmo cliente, ferramentas e configuração. Configuração alterada
(imagem, montagens, rede, cliente, ferramentas ou comando) invalida a qualificação.
Destinos permitidos exigem também ensaio positivo de rede. A sonda negativa usa listener
controlado com disponibilidade demonstrada; erro interno do Git não prova negação de leitura.
Ausência de ferramenta não é acesso negado demonstrado. O
[mecanismo e procedimento operacional](../../tools/governance/visual-review/README.md)
separam diagnóstico, emissão protegida e sessão real; a implantação da autoridade é do mantenedor.

O revisor recebe somente insumos identificados e armazenados conforme
[Evidência e retomada](../workflow.md#evidência-e-retomada): objetivo, ACs, superfícies/estados, regras aplicáveis,
[DESIGN.md](../../application/server/frontend/DESIGN.md),
[regras de telas e imagens](../../docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md), `design-review`
e referências necessárias, com origem e versão dos trechos. Fontes fornecidas incluem origem
registrada em `docs/design/sources/`. Coleta de evidência, sanitização, metadados de capturas,
rubrica de severidade e relato seguem
[design-review](../../.codex/skills/design-review/references/review-method.md#evidência-visual-e-relato).
Navegação necessária usa instância isolada com fixtures/API simulada/Server de teste;
editor, terminal, DevTools, diálogos e pontes impedem acesso às fontes do Ec.

O parecer usa o identificador opaco fornecido pela coordenação, sem detalhes de implementação,
e atribui por AC um estado do SDD conforme o método da skill.

Falha Média, Alta ou Crítica (rubrica da `design-review`), ou qualquer
não conformidade com regra obrigatória aplicável independentemente da severidade, produz
`REJECTED` e pedido de refatoração. A raiz ou o orquestrador encaminha o parecer, mantém o
aceite bloqueado e atribui a correção ao implementador responsável. O revisor observa e emite
parecer; não edita implementação, critérios nem registro.

Evidência ausente deixa o AC `UNVERIFIED`. Evidência insuficiente ou conflitante resulta em
`INCONCLUSIVE`. `NOT APPLICABLE` exige motivo vinculado ao escopo; não dispensa parecer de
AC de layout aplicável. `APPROVED` exige observação atual suficiente e ausência de achado
bloqueante. Todos os ACs visuais obrigatórios precisam de `APPROVED` ou `NOT APPLICABLE`
justificado antes do fechamento.

Na seção 8, cada observação visual APPROVED registra os inputs renderizados como `material`,
a configuração e a qualificação como `configuração`, e recibo e parecer como `oráculo`.
A tabela `AC visual | Configuração | Qualificação | Recibo | Parecer` vincula caminhos também
citados nos inputs do AC. `validate.py` e `sddtask.py evidence` conferem qualificação vigente,
assinatura de autoridade externa protegida, procedência da emissão, task, revisão, IDs e hashes
dos critérios, configuração, materiais e parecer. O recibo é emitido pelo supervisor que
observa a sessão real; o parecer precisa atribuir APPROVED ao mesmo AC. Um arquivo escrito
pelo executor com hashes coincidentes não comprova emissão; chave escolhida pelo executor
não concede autoridade. Qualificar o mecanismo não comprova execução de uma revisão específica.

Após refatoração, o responsável produz nova evidência renderizada. A raiz ou o orquestrador
reencaminha somente insumos permitidos, preservando restrição e observação anterior. Repete
a etapa 8 até aceite ou bloqueio documentado. Mudança nos inputs invalida o parecer dependente
(GOV-05). O escritor integra os pareceres/inputs e executa a sequência canônica da
[etapa 8](../workflow.md#8-validar), calculando e conferindo hashes por `sddtask.py evidence`.


## Fechamento do pacote permitido

A coordenação resolve as dependências antes da sessão, sem conceder navegação ao checkout:

| Insumo de método | Quando integra o pacote | Destino permitido |
|---|---|---|
| `design-review/SKILL.md` | Toda revisão | `rules/design-review.md` |
| `design-review/references/review-method.md` | Evidência, condições e severidade | `rules/review-method.md` |
| `design-system/references/layout-core.md` | Composição, densidade ou direção visual | `rules/layout-core.md` |
| `frontend-testing/references/visual-capture-evidence.md` | Condições de captura exigidas pelo núcleo | `rules/visual-capture-evidence.md` |
| `frontend-testing/references/test-evidence-and-reporting.md` | Limites por camada referidos pelo método de captura | `rules/test-evidence-and-reporting.md` |
| `design-review/references/decision-communication.md` | Apenas decisão/comunicação incluída no objetivo | `rules/decision-communication.md` |

Os destinos são nomes de cópias permitidas, não caminhos a abrir no host pelo revisor.
Inclua também o objetivo, ACs, superfícies/estados, trechos das regras de produto aplicáveis
e as capturas/fixtures. Registre no brief a origem, versão ou commit, SHA-256 e seção de
cada trecho, inclusive referências compartilhadas. O brief mapeia explicitamente cada
origem para seu destino achatado em `rules/`; a sessão usa esse mapa para resolver referências,
preservando os bytes das cópias em vez de reescrever links para caminhos do host. Mantenha os nomes e extensões da
allowlist do guia do mecanismo. Nenhuma referência concede acesso ao repositório original;
se um trecho indispensável faltar, complete o pacote pela coordenação antes de revisar.
Não empacote skills vizinhas inteiras ou fontes históricas só porque foram mencionadas.
