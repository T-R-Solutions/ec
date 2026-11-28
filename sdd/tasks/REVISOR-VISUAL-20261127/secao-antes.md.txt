### Papel revisor visual

Subagente obrigatório na etapa 8 de toda task que cria ou altera layout, inclusive Local.
Atua em contexto independente do implementador e julga exclusivamente o resultado visual
com a skill `design-review`. A verificação técnica e a auditoria independente posterior
seguem seus gates e evidências próprios.

Antes da delegação, a raiz ou o orquestrador registra o mecanismo e a evidência de restrição
que impedem acesso ao checkout, código, diffs, decisões e histórico de implementação, por
ferramentas, arquivos, rede, pontes e canais de mensagens (POL-10). O contexto começa sem
histórico herdado. Instruções textuais, `fork_turns="none"` e checkout somente leitura são
insuficientes para demonstrar essa restrição. Sem ambiente efetivamente restrito, bloquear
a revisão dependente e registrar a condição de retomada. O registro do mecanismo e da
evidência de restrição entra como input de `configuração` dos ACs visuais na seção 8. O
escritor usa `sddtask.py evidence` para calcular e conferir os hashes desses inputs.

O revisor recebe somente os seguintes insumos, identificados para a observação e armazenados
conforme [Evidência e retomada](#evidência-e-retomada), inclusive a exceção para arquivos acima
de 1 MiB.

- Objetivo visual, ACs, superfícies e estados afetados, com as regras aplicáveis do SDD, o
  [DESIGN.md do frontend](../application/server/frontend/DESIGN.md) para composição e linguagem
  visual, as [regras de telas e imagens](../docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md) para os
  contratos das superfícies e `design-review` para o método de avaliação, com suas referências
  necessárias. Ao integrar fontes fornecidas, incluir a origem registrada em
  `docs/design/sources/`. Trechos preservam origem e versão.
- Capturas atuais do navegador, com estado, viewport CSS, zoom, escala e tema, cobrindo os
  critérios das superfícies afetadas. Sanitizar exposições de fontes e histórico conservando a
  evidência visual necessária ao julgamento.
- Quando necessária, navegação em instância isolada com fixtures, API simulada ou Server de
  teste e ferramentas restritas. Editor, terminal, DevTools com acesso a fontes, diálogos de
  arquivo e pontes devem impedir acesso às fontes do Ec.
  Evidência de uma captura sustenta apenas os critérios observáveis nessa captura.

O parecer identifica o implementador responsável por um identificador opaco fornecido pela
coordenação como destinatário das correções, sem detalhes técnicos da implementação, e devolve,
por AC, método, inputs, cobertura e limites, regra citada, resultado observado e estado do SDD.
Cada achado inclui superfície/estado, evidência, impacto e severidade justificada. Usar a
escala abaixo, vinculando o impacto à tarefa do usuário e aos critérios aplicáveis.

| Severidade | Impacto observado |
|---|---|
| Crítica | Impede concluir a tarefa principal ou oculta informação essencial para uma decisão |
| Alta | Compromete uma ação essencial ou a leitura de informação necessária, com recuperação restrita |
| Média | Prejudica leitura, hierarquia ou operação de uma parte do fluxo, com recuperação disponível |
| Baixa | Defeito localizado com impacto limitado no fluxo |

Falha média ou superior, ou qualquer não conformidade com regra obrigatória aplicável,
independentemente da severidade, produz `REJECTED` no AC afetado e pedido de refatoração ao
implementador responsável. A raiz ou o orquestrador encaminha o parecer, mantém o aceite
bloqueado e atribui a correção ao responsável. O revisor observa e emite parecer, sem editar
a implementação, os critérios ou o registro.

Evidência ausente deixa o AC `UNVERIFIED`. Evidência insuficiente ou conflitante resulta em
`INCONCLUSIVE`. `NOT APPLICABLE` exige motivo vinculado ao escopo. `APPROVED` exige observação
atual suficiente e ausência de achado bloqueante no critério. Todos os ACs visuais obrigatórios
precisam de `APPROVED` ou `NOT APPLICABLE` justificado antes do fechamento.

Após refatoração, o responsável produz nova evidência renderizada. A raiz ou o orquestrador
reencaminha apenas os insumos visuais e critérios permitidos ao revisor, preservando sua
restrição de acesso e a observação anterior. A etapa 8 é repetida para os ACs afetados até
veredito aceito ou bloqueio documentado. Mudança nos inputs invalida o parecer dependente
conforme GOV-05. O escritor do registro integra os pareceres e seus inputs e executa a
sequência canônica de evidência da [etapa 8](#8-validar).
