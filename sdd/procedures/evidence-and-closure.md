# Evidência, fechamento e auditoria

Procedimento subordinado às [etapas 8 e 9](../workflow.md#8-validar); consultar ao
registrar uma observação, declarar fechamento ou responder a uma auditoria.

### 8. Validar

1. Receber o retorno da sessão definida no [papel verificador](../workflow.md#papel-verificador).
   A revisão de cobertura compara cada parte aplicável do pedido literal com entrega, ACs e
   evidência. Registrar também omissão sem AC existente: ACs passando não liberam aceite se o
   pedido não estiver coberto. Distinguir inspeção, execução própria e teste repetido, com o
   oráculo que decide. Teste relatado pelo executor não é observação independente.
   O verificador confronta a declaração de impacto com a mudança efetiva
   e registra as superfícies consideradas e o fundamento. Extensão de arquivo é sinal de inspeção:
   refatoração interna de Vue pode manter “não” se não muda o resultado renderizado; mudança de
   composição por token compartilhado exige “sim” mesmo sem editar CSS. Descoberta tardia exige
   corrigir declaração, acrescentar/atualizar AC visual e conferir a qualificação antes do aceite.
   AC de layout aplicável não vira NOT APPLICABLE para dispensar parecer.
   Executa os métodos e devolve, por AC, método executado,
   inputs com papel, resultado observado e estado, sem hashes, além de comandos, exits e lacunas.
   Toda task que cria ou altera layout também exige o parecer do
   [revisor visual](../workflow.md#papel-revisor-visual) sobre o resultado renderizado antes do aceite.
2. O escritor do registro grava as linhas, roda `python3 sdd/tools/sddtask.py evidence --task <ID>`
   com `--write` e depois com `--check --require-all`. A coordenação inspeciona o resultado,
   os inputs/hashes e as lacunas de cobertura. Em pendência corrigível, aplica o retorno à
   análise definido na [etapa 8](../workflow.md#8-validar), antes de repetir planejamento,
   execução, testes e validação em sessão nova. Uma omissão exige completar o aceite a partir
   do pedido autorizado, sem enfraquecê-lo. Evidência desatualizada exige localizar os inputs
   alterados e preservar as observações válidas. Não basta substituir hashes. Se faltar
   pré-requisito externo ou autorização para corrigir, registrar o impedimento por pendência
   conforme o [gate terminal](#interrupção-terminal) e continuar as correções independentes. Registrar o contexto de cada rodada no campo da seção 8, com seus limites.

- Inputs mínimos: registre só o que sustenta o AC — o `material` julgado, o `oráculo` que decide
  (teste, script ou referência) e `configuração` (lockfile, perfil, flags) apenas quando altera o
  resultado. Um `I-n` serve a vários ACs da mesma camada; a saída de `evidence` mostra o próximo
  livre. O próprio registro da task não é input. Escopo se prova por base identificada (SHA e
  estado de entrada), diferença reproduzível e oráculo; inventário integral só quando o critério
  cobre o que o Git não registra. Teste executado cita comando, resultado, exit e log versionado.
  Exemplos: [material mínimo por AC](../../docs/development/local-artifacts.md#material-mínimo-por-ac).
- A célula `Caminho ou saída` tem três formas, cada uma com seu diagnóstico em `evidence`:
  um único `caminho` entre crases (relativo à raiz) ou um link, conferido por bytes;
  ``derivado `<extrator>:<argumento>` de I-n``, com extrator `linhas`, `secao` ou `json` e I-n
  na primeira forma, que a ferramenta confere repetindo a extração sobre os bytes atuais, sem
  executar comando (POL-10); e qualquer outra (comando com digest, caminho fora da raiz), que fica
  como digest sem conferência automática e não conta como input conferido. Método e resultado
  nunca ficam vazios.
- `--write` preenche só células vazias ou `<…>`, com o sha256 da linha do AC, dos bytes de cada
  input e da saída de cada derivado; nunca renova hash registrado. `--check` sai com 1 se algum
  estiver desatualizado e mostra os ACs que dependem de cada input divergente; `--require-all`
  exige observação atual para cada AC e, nos decididos, ao menos um input conferido.
- Estados (GOV-05): `NOT APPLICABLE` exige motivo. APPROVED/REJECTED citam ao menos um input
  `material` e um `oráculo`, ou `sem oráculo separado: <motivo>`.

### 9. Fechar

1. Conferir a cobertura integral exigida pela [etapa 9](../workflow.md#9-fechar), incluindo
   eventuais omissões detectadas fora dos ACs existentes. Registrar a documentação e o
   `sdd/project.md` atualizados na etapa 7.
   O fechamento compara a árvore normativa com a base da revisão. Cada caminho alterado
   precisa constar em `Arquivos alterados`, na seção 7 vigente; diretório declarado cobre seus
   descendentes por limite de caminho. Omissão exige reconciliação e recusa a declaração,
   inclusive com `--governance`. Adição, remoção e alteração observadas exigem os checks abaixo.
2. Se a task mudou autoridades (`AGENTS.md`, `sdd/`), perfis e skills (`.codex/`), templates
   (`sdd/templates/`) ou checks (`sdd/tools/`, `tools/governance/`), três checks rodam uma única
   vez, por `close --declare --governance` (passo 3), na raiz do checkout efetivo (a árvore com a
   mudança, não cópia nem fixture): `python3 sdd/tools/validate.py --root .`,
   `python3 tools/governance/scripts/check-ox.py` e `python3 tools/governance/scripts/run-tests.py`.
   A saída mostra a linha de comando e o exit bruto de cada um. Exit diferente de 0 em qualquer
   deles impede a conclusão, também quando as linhas `FAIL:` vêm só de outros registros de task;
   essas linhas aparecem como `INFO`, com o registro de origem, para diagnóstico.
3. Com a seção 9 preenchida, salvo `Estado final`, e os hashes gravados ([etapa 8](#8-validar),
   passo 2), `python3 sdd/tools/sddtask.py close --task <ID> --declare` avalia o registro como
   concluído e só então grava `Estado: concluída` e `Estado final: concluída`. Com mudança de
   governança (passo 2), acrescentar `--governance`; sem a opção, a declaração é recusada, também
   em registro já `concluída`. Com os três exits 0, a declaração grava, logo antes da última
   `- Estado final:`, o recibo `- Declaração:` com a data e o exit de cada check. Falha até a
   troca não grava nada. Releitura reprovada, inclusive por exceção ou interrupção, com o disco
   ainda igual aos bytes gravados, volta aos bytes anteriores (exit 1; a interrupção propaga
   depois da reversão). Registro removido, ilegível ou alterado por outro autor depois da troca é
   conflito: nada é revertido nem recriado (POL-05), o exit é 1 e o disco pode ficar com
   `concluída`. Se a reversão falha, o exit é 2 e o disco pode ficar com `concluída` não
   verificada; conferir com o passo 4.
4. `python3 sdd/tools/sddtask.py close --task <ID>` relê o registro gravado sem repetir os checks
   do passo 2; em task de governança `concluída`, exige o recibo `- Declaração:` no último bloco
   de fechamento e, sem ele, sai 1 com retomada `close --declare --governance`. O recibo é texto
   do registro (registro operacional da declaração) e não prova a execução dos checks. A saída
   separa `estrutura`, `observação` (frescor dos hashes e parecer assinado do
   [revisor visual](../workflow.md#papel-revisor-visual)) e `veredito` por AC, cada falha com alvo e retomada;
   `outra task` só aponta retomada de outros registros fechados e não muda o exit. Erro
   inesperado de leitura ou do parser sai 2 com diagnóstico. Sem exit 0, corrigir cada falha pela
   retomada dela e repetir o passo 3. Reprovação corrigível retorna à etapa 2 e não autoriza
   marcar `incompleta` ou `bloqueada`. Para interromper o trabalho dependente, cumprir o
   [gate terminal](#interrupção-terminal) e continuar as correções independentes. Em seguida, responder ao usuário com o
   resultado, os checks realmente executados e as pendências, incluindo a auditoria independente
   ainda pendente ([Evidência e retomada](#evidência-e-retomada)).

**Regra de conclusão:** a da divisão `5 - Entrega`, verificada pelo passo 4 com exit 0. Se um AC
obrigatório não está APPROVED/NOT APPLICABLE, a task não está concluída. Pendência corrigível
exige continuação; **incompleta** ou **bloqueada** exigem o contrato de interrupção abaixo.

A declaração captura a árvore normativa antes e depois dos checks e da gravação para detectar
instabilidade, incluindo mudanças nas próprias ferramentas executadas. Divergência recusa o
fechamento e preserva conteúdo concorrente. O snapshot final fica em manifesto imutável por
conteúdo, vinculado ao último fechamento. Falha após gravar esse manifesto pode deixá-lo órfão;
o comando conserva o arquivo para inspeção. Na releitura, mudanças posteriores em caminhos
alterados por essa revisão pedem retomada; caminhos alheios são informativos. O frescor dos
inputs de cada AC continua sendo conferido pela etapa 8. Inventários e recibos locais não
autenticam o executor, e capturas entre etapas não oferecem uma transação global contra
escritores não cooperantes. O validador estrutural confere referências presentes; a exigência
de base fora do legado é também gate obrigatório de `close`.

## Interrupção terminal

O gate compartilhado `sdd/tools/terminal_gate.py` confere a camada ativa nas leituras de
`validate.py`, em `close` antes de gerar o candidato concluído e em `begin-revision` antes
de gravar base ou revisão. Estado terminal manual inválido é recusado. Remover o marcador de
base, omitir o Estado final, cercar a tabela ou acrescentar descrição ao estado não dispensa
o gate. `close` permanece exit 0 exclusivamente para conclusão aceita; uma interrupção válida
não aprova AC nem transforma execução malsucedida em aceite. Para retomar um terminal válido,
abrir revisão; `begin-revision` marca o cabeçalho `Estado: aberta`, preservando o corpo histórico.

A finalidade de retomada de `begin-revision` distingue divergência posterior de arquivo de
uma observação antes aceita da ausência de impedimento para uma reprovação já registrada.
A abertura admite somente input direto por arquivo regular interno, sem symlink, com hash
registrado válido e estado `stale`, vinculado a critério ainda atual e anteriormente APPROVED
ou NOT APPLICABLE justificado, ou a impedimento já declarado e estruturalmente válido. A
condição registrada pode ter mudado para permitir a retomada; sua evidência deve ser reobservada.
A estrutura terminal e os demais requisitos dos impedimentos declarados continuam sendo conferidos; arquivo ausente, derivado, digest inconferível, critério alterado ou terminal
estruturalmente inválido exigem correção antes de abrir. O comando informa os inputs e ACs
que exigem reobservação. Os hashes e o corpo histórico são preservados, e a evidência herdada
permanece desatualizada até nova observação. `validate` e `close` mantêm a conferência estrita
sobre o estado terminal; a abertura de revisão não concede aceite.


Em `incompleta` ou `bloqueada`, a seção 9 ativa lista em `Pendências` os IDs separados por vírgula
(`AC-02, P-01`), e contém exatamente uma tabela com este cabeçalho:

| Pendência | Tipo | Condição | Inputs | Retomada |
|---|---|---|---|---|
| AC-02 | dependência externa | perfil externo indisponível no host observado | I-09 | disponibilizar perfil e reobservar AC-02 |
| P-01 | autorização ausente | publicação depende de pedido explícito | I-10 | obter autorização e executar o passo dependente |

Exemplo ilustrativo: I-09 e I-10 precisam existir na seção 8 da mesma camada e apontar a
material atual conferível. Tipo aceita somente `dependência externa` ou `autorização ausente`;
condição e retomada não aceitam vazios ou marcadores. Toda referência precisa ser atual, dentro
da raiz, fora de `.local/`, sem apontar ao próprio registro: arquivo por bytes ou derivado
repetido com dependência atual da mesma camada. Digests sem caminho conferível não bastam.

Cada AC obrigatório não aceito, sem observação ou com evidência inválida/desatualizada exige
linha própria, inclusive quando ainda declara APPROVED. Toda pendência adicional da linha
`Pendências` exige linha P-n própria. Um impedimento de AC-02 nunca cobre a correção viável de
AC-01. Se faltar cobertura, corrigir a causa e continuar na etapa 2; não encerrar para contornar
a reprovação. Tabelas e inputs de camadas antigas não são herdados para justificar interrupção.

Compatibilidade é uma lista fechada em `sdd/tools/terminal_legacy.json`: identidade da task,
revisão, tamanho e SHA-256 da camada terminal congelada no corte do ADR-009. Para r1 somente
as linhas globais `Estado` e `Revisão atual`, anteriores à seção 1 e alteradas ao revisar, ficam
fora do digest; os demais bytes ficam vinculados. Nenhum novo ID ou nova revisão recebe
isenção, inclusive RETOMADA-REPROVACAO-20261204. Ausência de marcador e datas antigas não
concedem legado. Não editar históricos para obter dispensa nem regenerar o manifesto para
absorver falhas novas.

O gate confere estrutura, cobertura, referências e frescor. Não autentica a verdade da condição
externa, a autorização ou o autor do texto; cabe ao verificador confrontá-las com a evidência.
Também não controla o fim do modelo fora desses comandos. Aceite, execução e autorização
continuam separados (POL-06); o estado de cada AC continua um dos cinco estados da GOV-05.

## Evidência e retomada

- Log ou artefato citado na seção 8 é versionado em `sdd/tasks/<ID>/`, até 1 MiB por arquivo;
  acima disso, a seção guarda comando, sha256 e motivo. `.local/tasks/<ID>/` (ignorado pelo Git)
  só guarda saída não citada; o `validate.py` reprova input ali.
- Cópia literal de Markdown ou código guardada como evidência recebe a extensão original
  seguida de `.txt` (por exemplo, `.md.txt` ou `.py.txt`); os bytes da cópia são preservados.
- Observação substituída (GOV-05) vai, com o motivo, para uma subseção `### … (obsoletas)`.
- Após o fechamento, correções entram ao final como `## Revisão rN — <data>`, com uma linha
  `Motivo:` e as etapas afetadas como subseções `### <n>. <nome>`. Por ID vale a revisão mais
  recente. IDs `I-n` são únicos no registro inteiro. Blocos cercados e comentários HTML não contam
  como estrutura.
- Retomada (GOV-03, GOV-05): `close --task <ID>` e `evidence --check` listam os ACs e inputs a
  reobservar, que ficam UNVERIFIED até a nova observação. Em task fechada (`concluída`,
  `incompleta` ou `bloqueada`), input alterado depois do fechamento exige retomada. Para
  estado terminal, a abertura qualificada acima permite continuar mesmo quando o gate estrito
  identifica o frescor perdido; a nova observação entra numa revisão `rN` e a etapa 9 se repete. Só os ACs
  indicados recebem linha nova, com novos `I-n`; as linhas antigas ficam como estão.
- Auditoria independente: toda task fechada aguarda o parecer externo, feito por outra IA sem
  contato com o executor.
  - O executor não prepara, não seleciona e não instrui o material do auditor; quem monta o
    pacote é o mantenedor.
  - O parecer chega pelo mantenedor como cópia em `sdd/tasks/<ID>.review.md`, regenerada das
    rodadas congeladas; o executor não altera esse arquivo.
  - O executor responde numa revisão `rN` do registro, com uma linha por correção `C<n>`:
    **ACEITA** (correção mínima e o teste que falharia sem ela) ou **CONTESTADA** (evidência
    técnica). A contestação é decidida pelo usuário, não pelo auditor.
  - Cabem no máximo 2 reauditorias por task; o que restar depois disso é decidido pelo usuário.
  - Commit ou tag da task só depois de parecer APROVADA ou APROVADA COM RESSALVAS, ou de
    decisão registrada do usuário.
