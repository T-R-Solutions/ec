# Abertura, revisão e retomada de tasks

Procedimento subordinado ao [workflow](../workflow.md). Consulte na abertura, elevação ou
revisão; a rota e a divisão de responsabilidades continuam no contrato.

## Identificação e revisões

`<ID>` = `<TEMA>-<AAAAMMDD>` em maiúsculas, ex.: `IDE-SHELL-20261123`; sufixo `-2`, `-3` se
repetir no mesmo dia. Correção do usuário sobre o **mesmo escopo** é uma revisão `r2`, `r3` no
mesmo arquivo. Escopo novo (objetivo ou requisito novo) é task nova, que cita a anterior.
`python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"` cria o
registro da rota a partir do [template](../templates/task.md) e nunca sobrescreve um existente.
Nas duas rotas, preencher o campo de contexto da validação a cada rodada segundo o
[contrato do verificador](../workflow.md#papel-verificador). Novas Locais mantêm esse campo e
registros antigos sem ele continuam válidos. Ao elevar, `elevate` preserva o contexto já
registrado e só o insere do template quando ausente, junto das seções faltantes.

Antes da primeira edição, `new` também captura a base normativa da árvore real e a vincula
ao registro por caminho e SHA-256. São cobertos `AGENTS.md`, `sdd/`, `.codex/` e
`tools/governance/`, exceto `sdd/tasks/` e caches explicitamente excluídos pelo módulo
`sdd/tools/governance_inventory.py`. A captura inclui arquivos não rastreados, tipo, modo e
conteúdo; links são identificados sem seguir seus destinos. Mudanças preexistentes ficam na
base. A comparação posterior identifica o intervalo da mudança, sem atribuir autoria.

Para iniciar uma revisão, antes de editar, usar
`python3 sdd/tools/sddtask.py begin-revision --task <ID> --reason "<motivo>"`.
A camada ativa deve ter fechamento registrado (`concluída`, `incompleta` ou `bloqueada`);
não se abre nova base para absorver mudanças de uma revisão ainda aberta. Registros da
identidade legada congelada aceitam o fechamento histórico em prosa na seção 9. O comando
confere o gate de [interrupção terminal](evidence-and-closure.md#interrupção-terminal) antes
de abrir revisão e atualiza `Revisão atual` e `Estado: aberta` na mesma gravação. As seções e
observações anteriores permanecem preservadas; falha do gate não grava registro nem base.
A base de cada revisão é preservada. Manifesto gravado sem registro após uma falha é órfão
identificado no diagnóstico; a repetição não o sobrescreve. Inspecionar os bytes e a origem
antes de recuperar a abertura. Registros anteriores têm dispensa limitada à identidade
congelada no corte de migração; data retroativa ou ausência de marcador não cria isenção.

## Pacote e sessão de validação

1. Extrair as partes normativas do pedido e do aceite e identificar os materiais atuais e a
   base de comparação e conferir o pacote contra a allowlist do
   [papel verificador](../workflow.md#papel-verificador). Encaminhar as skills pertinentes
   pela questão técnica, sem nomes ou relatos de quem produziu a entrega. Referenciar a
   autoridade canônica permite ler as regras gerais sem enviar o registro integral.
2. Abrir `ec_verificador` com `fork_turns="none"` e o pacote explícito. Conferir a configuração
   de contexto efetivamente disponível e registrar identificador da sessão/rodada, ausência de
   histórico herdado e eventuais limites. Não usar follow-up de uma sessão de validação anterior
   como outra rodada. O retorno é exclusivo ao chamador.
3. Gravar o retorno no registro e seguir a [etapa 8](../workflow.md#8-validar), inclusive o
   retorno à análise quando necessário. Para outra rodada, preparar novamente o pacote com
   os materiais atuais, sem repassar o parecer anterior e preservar o histórico no registro.

## Exemplos de triagem

Exemplos do Ec:

1. **Consulta**: “quem é a autoridade da fila de tentativas?” A raiz responde com a POL-03 e
   seus limites, sem registro.
2. **Local**: corrigir um link quebrado em `docs/development/publication.md`; objetivo e aceite
   claros, um arquivo, reversível. A raiz faz a análise e a execução. O aceite é delegado
   em contexto novo, com o pacote acima.
3. **Completa sem risco material**: o Agent anuncia as capacidades locais detectadas, com origem
   e instante, sem mudar o protocolo; o destino do anúncio é decisão em aberto.
   `ec_orquestrador_normal`.
4. **Completa de risco material**: negociação de versão no registro de sessão Agent/Server com
   Agents já implantados (compatibilidade). `ec_orquestrador_alta`, mesmo com diff pequeno.
5. **Elevação durante a execução**: uma Local que renomeia um campo interno do Agent descobre
   que ele vai no recibo enviado ao Server. O risco novo eleva o registro aberto com
   `sddtask.py elevate --task <ID> --reason "compatibilidade do recibo"`, e a raiz delega a
   `ec_orquestrador_alta`; se o risco surge com `ec_orquestrador_normal` em curso, ele devolve
   à raiz o resumo de continuidade. Item difícil sem risco novo muda só o perfil do implementador.
6. **Layout**: ligar `.project-row` da Home ao token `--ec-row` muda a altura renderizada;
   declaração “sim” com AC visual. Sem qualificação, a primeira resposta anota “aceite visual
   bloqueado” e informa o que falta (autoridade protegida instalada pelo mantenedor, adaptador
   de sessão real, qualificação com ensaios reais) e a retomada: o [comando de revisão protegida](../../tools/governance/visual-review/README.md#autoridade-e-retomada-real)
   e o AC visual reobservado na etapa 8. As etapas 1–7 seguem; antes de registrar **bloqueada**, concluir todo trabalho corrigível
   independente e representar cada impedimento restante no gate terminal.
7. **Verificador indisponível**: o host não abre o contexto novo do verificador (sem vaga ou
   perfil carregável). Segue o que não depende dele; os ACs da verificação independente ficam
   UNVERIFIED. Se não resta trabalho independente corrigível, registrar o impedimento atual
   por pendência no gate terminal e a retomada “contexto novo do verificador com os insumos
   da delegação”.

## Consulta da camada ativa

Da raiz, `python3 sdd/tools/sddtask.py view --task <ID>` apresenta a revisão declarada,
a camada estrutural ativa, os critérios e as observações efetivas, inclusive herdadas,
com origem, frescor e pendências. `--root <raiz>` escolhe outro checkout; `--json` fornece
um objeto com versão de schema. Os campos exatos estão na
[spec](../specs/visao-de-retomada.md).

Leitura concluída sai 0 mesmo com critérios pendentes; erro de argumento, alvo ou leitura/parser
sai 2 e escreve diagnóstico em stderr. A visão não executa comandos do registro, não grava
bytes nem concede aceite. Estado registrado e necessidade de reobservação são informações
distintas. Para agir sobre pendências, siga a etapa indicada e os gates 8 e 9 do workflow.
