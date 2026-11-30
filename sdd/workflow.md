# Workflow do Ec

Contrato de execução do Ec (GOV-02). Cada etapa diz **o que** entrega e **quando** está pronta; o
**como** técnico vem da skill. Permissões: POL-10 e
[AGENTS.md](../AGENTS.md#permissões-que-exigem-pedido-explícito).

## Rotas

Toda etapa é contabilizada; a rota muda o método, não a existência da etapa. Etapa que não se
aplica aparece como `NOT APPLICABLE — <motivo em uma linha>`, salvo as que a tabela declara
inferidas da rota, que ficam sem seção.

| Rota | Quando | Registro |
|---|---|---|
| **Consulta** | Pergunta, explicação, diagnóstico ou status, sem alterar arquivos do projeto | Nenhum arquivo e nenhuma skill obrigatória. A resposta cita fontes e limites |
| **Local** | Objetivo e aceite claros, superfície e consumidores conhecidos, mudança reversível, sem risco material | Seções 1, 2, 4 (só **Skills lidas**), 7, 8 e 9; etapas 3, 5 e 6 e o contexto do validador (a raiz) inferidos da rota. Registro anterior com essas seções em `NOT APPLICABLE — rota Local` continua válido |
| **Completa** | Decisão material em aberto, mudança de contrato/autorização, dados persistidos, concorrência, migração, compatibilidade ou recuperação incerta | Todas as seções |

Risco material é o que pode alterar autorização, evidência/gates, integridade, concorrência,
migração, compatibilidade ou recuperação; tamanho do diff não classifica e incerteza relevante
conta como risco. Risco novo reclassifica para a rota Completa. Em registro aberto,
`python3 sdd/tools/sddtask.py elevate --task <ID> --reason "<motivo>"` troca a rota e insere, do
template, as seções 3, 5 e 6, a tabela de decisões e o contexto do validador, sem alterar IDs,
critérios, observações nem hashes; as etapas 3–6 são cumpridas antes de seguir. Registro fechado
não é elevado: a correção segue [Evidência e retomada](#evidência-e-retomada).

## Identificação e revisões

`<ID>` = `<TEMA>-<AAAAMMDD>` em maiúsculas, ex.: `IDE-SHELL-20261123`; sufixo `-2`, `-3` se
repetir no mesmo dia. Correção do usuário sobre o **mesmo escopo** é uma revisão `r2`, `r3` no
mesmo arquivo. Escopo novo (objetivo ou requisito novo) é task nova, que cita a anterior.
`python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"` cria o
registro da rota a partir do [template](templates/task.md) e nunca sobrescreve um existente.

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
atualiza `Revisão atual` na mesma gravação, preserva o estado até o novo fechamento e mantém
as seções e observações anteriores.
A base de cada revisão é preservada. Manifesto gravado sem registro após uma falha é órfão
identificado no diagnóstico; a repetição não o sobrescreve. Inspecionar os bytes e a origem
antes de recuperar a abertura. Registros anteriores têm dispensa limitada à identidade
congelada no corte de migração; data retroativa ou ausência de marcador não cria isenção.

## Etapas

Cada etapa preenche a seção de mesmo número do registro; não avance sem o gate. Os blocos agrupam
a leitura; cada gate continua valendo sozinho.

| Bloco (papel) | Etapa | Gate |
|---|---|---|
| A. Entender (raiz) | 0. Entrada | escopo autorizado identificado no pedido ou em `project.md` |
| | 1. Prompt | cinco divisões, regra de conclusão, AC com método e esperado ou `PENDENTE: Q-n` |
| | 2. Esclarecer | nenhum AC `PENDENTE` usado pela etapa seguinte |
| B. Planejar (planejador) | 3. Especificar | todo AC liga-se a um REQ; todo REQ tem AC |
| | 4. Planejar | todo REQ tem decisão; nenhuma decisão viola a constituição |
| | 5. Itens | todo item tem teste, condição de pronto e skill; todo D é coberto |
| | 6. Coerência | matriz sem falha (exit 0) |
| C. Executar (implementador) | 7. Executar | teste de cada item passando, ou falha registrada; documentação atualizada |
| D. Validar (verificador observa; escritor do registro grava) | 8. Validar | todo AC com estado; evidência atual para todos (exit 0) |
| E. Fechar (raiz ou orquestrador) | 9. Fechar | regra de conclusão cumprida |

### 0. Entrada

Ler [constitution.md](constitution.md) e [project.md](project.md); conferir `git status` (POL-05).
Outras fontes só quando a task as toca. Todo registro novo declara no cabeçalho
`Impacto de layout: sim — <superfícies>` ou `não — <motivo>`. A exceção fechada abrange apenas
`ADOCAO-SDD-20261126` e `SKILLS-CATALOGO-20261127`; data ou ID retroativo não concede isenção.
Quando sim, o cabeçalho lista `ACs visuais: AC-n`, existentes na seção 1.

### 1. Prompt

Converter o pedido, com a skill `prompt`, nas cinco divisões do template:

1. `1 - Objetivos`: resultado pretendido, público e insumos.
2. `2 - Requisitos`: comportamento e entregáveis concretos.
3. `3 - Restrições`: guardrails — o que **não** fazer, escopo, permissões, o que preservar.
4. `4 - Critérios de Aceitação`: uma linha por critério,
   `- AC-01: <condição observável> | método: <comando ou inspeção> | esperado: <resultado>`.
5. `5 - Entrega`: arquivos/saídas e a regra de conclusão do template.

Toda task que cria ou altera layout inclui ao menos um AC visual obrigatório, vinculado às
superfícies e estados afetados, à regra visual aplicável e ao método de observação do resultado
renderizado pelo [revisor visual](#papel-revisor-visual). Se o impacto visual for descoberto
durante a execução, atualizar os critérios antes da etapa 8.

Substituições obrigatórias de termos subjetivos (GOV-09):

| Proibido | Escreva em vez disso |
|---|---|
| bonito, elegante, moderno, limpo | aderência a seção nomeada do `DESIGN.md` do frontend ou das regras de telas; contraste ≥ valor; tokens usados |
| sem erros, robusto, estável | quais testes/checks, com exit 0; quais casos de erro são cobertos |
| rápido, performático, leve | operação, cenário, métrica, unidade e limite (ex.: p95 < 200 ms em N itens) |
| completo, tudo, exaustivo | lista enumerada do que entra |
| simples, intuitivo, fácil | número de passos/cliques, atalho de teclado, estado vazio/erro definidos |
| adequado, correto, bom | o oráculo que decide (teste, spec, comando) |

Não invente números. Métrica, método ou esperado essencial e desconhecido vira AC provisório,
`- AC-02: <condição> | PENDENTE: Q-1`, com a pergunta na seção 2.

### 2. Esclarecer

Perguntas da GOV-09: 1 a 3 por rodada, com opções quando útil, registradas com a resposta.
Lacuna menor vira `SUPOSIÇÃO:` rotulada. Cada resposta reescreve o AC pendente na forma completa.
O trabalho que não depende de AC pendente segue. A etapa 8 nunca começa com AC pendente.

### 3. Especificar (o quê e por quê)

Registrar motivação, atores, cenários normais e rejeitados, requisitos `REQ-n` e ligar cada AC
a um REQ (`- AC-01 → REQ-01`). Spec viva (GOV-10): criar ou atualizar
`sdd/specs/<capacidade>.md` ([template](templates/spec.md)), citá-la na task e registrar a task na
tabela de estado da spec.

### 4. Planejar (decisões técnicas)

Arquitetura, modelo de dados, módulos e interfaces, bibliotecas e versões. Cada decisão `D-n`:
escolha, alternativa descartada e motivo, REQ atendido.

### 5. Quebrar em itens de trabalho

Cada item `T-n`: decisão atendida, arquivos e seu dono (um por arquivo), dependências, teste que o
verifica (cita os AC), condição de pronto e skill (nome do catálogo entre crases ou
`nenhuma: <motivo>`). Cada item pode ser implementado e testado sozinho.

### 6. Verificar coerência

`python3 sdd/tools/validate.py --root . --task <ID> --matrix` deriva a matriz `REQ → D → T → AC`
das seções 3–5 e falha em órfão, item sem teste ou decisão que não atende o REQ do AC testado.
A seção 6 registra o exit e os conflitos com POL/GOV/RQ; a matriz não é redigida à mão.

### 7. Executar

Implementar item a item, na ordem das dependências, com a skill do item. Registrar por item:
arquivos alterados, teste executado, exit code, falhas e tentativas abandonadas. O último item
atualiza a documentação afetada e `sdd/project.md`, ou registra o motivo de não impacto.

### 8. Validar

1. O verificador (na rota Local, a raiz) confronta a declaração de impacto com a mudança efetiva
   e registra as superfícies consideradas e o fundamento. Extensão de arquivo é sinal de inspeção:
   refatoração interna de Vue pode manter “não” se não muda o resultado renderizado; mudança de
   composição por token compartilhado exige “sim” mesmo sem editar CSS. Descoberta tardia exige
   corrigir declaração, acrescentar/atualizar AC visual e conferir a qualificação antes do aceite.
   AC de layout aplicável não vira NOT APPLICABLE para dispensar parecer.
   Executa os métodos e devolve, por AC, método executado,
   inputs com papel, resultado observado e estado, sem hashes, além de comandos, exits e lacunas.
   Toda task que cria ou altera layout também exige o parecer do
   [revisor visual](#papel-revisor-visual) sobre o resultado renderizado antes do aceite.
2. O escritor do registro grava as linhas, roda `python3 sdd/tools/sddtask.py evidence --task <ID>`
   com `--write` e depois com `--check --require-all`; exit 1 devolve os ACs indicados ao passo 1.

- Inputs mínimos: registre só o que sustenta o AC — o `material` julgado, o `oráculo` que decide
  (teste, script ou referência) e `configuração` (lockfile, perfil, flags) apenas quando altera o
  resultado. Um `I-n` serve a vários ACs da mesma camada; a saída de `evidence` mostra o próximo
  livre. O próprio registro da task não é input. Escopo se prova por base identificada (SHA e
  estado de entrada), diferença reproduzível e oráculo; inventário integral só quando o critério
  cobre o que o Git não registra. Teste executado cita comando, resultado, exit e log versionado.
  Exemplos: [material mínimo por AC](../docs/development/local-artifacts.md#material-mínimo-por-ac).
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

1. Registrar a documentação e o `sdd/project.md` atualizados na etapa 7.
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
   [revisor visual](#papel-revisor-visual)) e `veredito` por AC, cada falha com alvo e retomada;
   `outra task` só aponta retomada de outros registros fechados e não muda o exit. Erro
   inesperado de leitura ou do parser sai 2 com diagnóstico. Sem exit 0, corrigir cada falha pela
   retomada dela e repetir o passo 3; só quando a condição não puder ser satisfeita, marcar à mão
   `incompleta` ou `bloqueada`, com condição e retomada. Em seguida, responder ao usuário com o
   resultado, os checks realmente executados e as pendências, incluindo a auditoria independente
   ainda pendente ([Evidência e retomada](#evidência-e-retomada)).

**Regra de conclusão:** a da divisão `5 - Entrega`, verificada pelo passo 4 com exit 0. Se um AC
obrigatório não está APPROVED/NOT APPLICABLE, a task é reportada como **incompleta** ou
**bloqueada**, com a condição que falta e o passo de retomada.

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
  `incompleta` ou `bloqueada`), input alterado depois do fechamento é retomada, não falha do
  `validate.py`; a nova observação entra numa revisão `rN` e a etapa 9 se repete. Só os ACs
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

## Skills

Catálogo e mapa etapa → skill da GOV-04, com as skills em `.codex/skills/<nome>/SKILL.md`. Esta
tabela é a única fonte de seleção por etapa; o `SKILL.md` traz o método.

- Uma skill primária por assunto; auxiliares só para questão distinta, sem carregamento recursivo.
- Assuntos próximos: a primária é a dona do que muda; a vizinha que o gatilho nomeia não entra
  como auxiliar para o que a primária já cobre.
- Skill indisponível: registrar a lacuna; o AC dependente fica UNVERIFIED.

| Skill | Área | Etapa | Usar quando |
|---|---|---|---|
| `prompt` | Prompt | 1–2 | `prompt`: Toda task com registro; criar ou revisar um prompt |
| `domain-modeling` | Domínio | 3 | `domain-modeling`: Conceitos, invariantes ou estados de domínio novos |
| `software-architecture`<br>`software-design`<br>`database-engineering`<br>`software-evolution` | Estrutura e persistência | 4 | `software-architecture`: Alternativa estrutural, fronteira entre Server, Agent e frontend, migração<br>`software-design`: Responsabilidades, APIs internas, acoplamento<br>`database-engineering`: Esquema PostgreSQL, persistência, migração de dados<br>`software-evolution`: Mudança de contrato, migração ou rollout com Server e Agents em versões distintas |
| `rust`<br>`http-api-contracts`<br>`cli-engineering`<br>`software-delivery` | Código e interfaces | 4, 7; exceções: `http-api-contracts`: 4 | `rust`: Código Rust do Server, do Agent ou dos contratos<br>`http-api-contracts`: Recursos, métodos, representações, erros e compatibilidade da API HTTP<br>`cli-engineering`: Comandos administrativos, saída para máquina, exit codes e retries<br>`software-delivery`: Build, pipeline, empacotamento e release do próprio Ec |
| `software-testing`<br>`property-based-testing`<br>`ec-product-contract-test-harness`<br>`api-testing` | Contratos e testes | 5, 7, 8; exceções: `property-based-testing`: 5, 7; `api-testing`: 5, 8 | `software-testing`: Caminho feliz e infeliz, oráculos, sensibilidade do teste<br>`property-based-testing`: Entradas geradas, testes metamórficos ou de máquina de estados<br>`ec-product-contract-test-harness`: Harness entre camadas para configuração, autorização, revisão e execução<br>`api-testing`: Contratos HTTP testáveis, autorização e compatibilidade consumidor/provedor |
| `ec-declarative-resource-schemas`<br>`ec-semantic-configuration-projections`<br>`ec-configuration-publication`<br>`ec-project-hierarchy-management` | Configuração e hierarquia | 4, 7 | `ec-declarative-resource-schemas`: Schema YAML, limites do parser, validação e diagnósticos<br>`ec-semantic-configuration-projections`: Projeções YAML/Formulário/Visual sem perda e sincronização de rascunho<br>`ec-configuration-publication`: Publicação, revisões imutáveis, conflitos e reconciliação<br>`ec-project-hierarchy-management`: Árvore de projetos, herança e mutações de hierarquia |
| `ec-effective-permissions`<br>`ec-people-and-access-administration`<br>`identity-federation` | Identidade e acesso | 4, 7 | `ec-effective-permissions`: Autorização efetiva, grants herdados, proveniência e delegação<br>`ec-people-and-access-administration`: Usuários, times, grupos e administração de papéis<br>`identity-federation`: Sessão, OIDC/OAuth e interoperabilidade com provedores de identidade |
| `cicd-pipeline-graph`<br>`cicd-scheduler` | Grafo e alocação | 4, 7 | `cicd-pipeline-graph`: Validação do grafo de dependências, ciclos, ordem determinística<br>`cicd-scheduler`: Elegibilidade, fila, reservas de capacidade, leases e recuperação |
| `cicd-agent-runtime`<br>`ec-agent-control-protocol`<br>`cicd-execution-runtime`<br>`agent-runtime-engineering` | Agent e execução | 4, 7 | `cicd-agent-runtime`: Ciclo de vida do Agent, capacidades anunciadas com origem e frescor, capacidade local; o modelo dessas observações é desta skill, sem `domain-modeling`<br>`ec-agent-control-protocol`: Autenticação Agent/Server, negociação de versão, heartbeats, leases e recibos<br>`cicd-execution-runtime`: Execução de etapas, drenagem de saída, prazos, cancelamento e isolamento<br>`agent-runtime-engineering`: Supervisão de processos, ordem de eventos e retomada quando as skills CI/CD deixam questão distinta |
| `cicd-logs-and-test-results`<br>`cicd-artifacts-and-retention`<br>`cicd-build-cache` | Logs, artefatos e cache | 4, 7 | `cicd-logs-and-test-results`: Chunks de log, replay, redação e ingestão de relatórios de teste<br>`cicd-artifacts-and-retention`: Ingestão, integridade, proveniência e retenção de artefatos<br>`cicd-build-cache`: Chaves, escopos de confiança, integridade e despejo de cache de build |
| `cicd-vcs-event-processing`<br>`cicd-release-and-deployment`<br>`ec-environments-and-approvals`<br>`ec-integrations-and-webhooks` | Eventos e promoção | 4, 7 | `cicd-vcs-event-processing`: Webhooks VCS, normalização de eventos, resolução de revisão e triggers<br>`cicd-release-and-deployment`: Promoção de artefatos, gates de rollout e estado de implantação<br>`ec-environments-and-approvals`: Ambientes, pedidos de promoção e gates de aprovação<br>`ec-integrations-and-webhooks`: Administração de conectores, referências de credencial e webhooks |
| `ec-plugin-manifests-and-compatibility`<br>`ec-plugin-isolation-and-lifecycle`<br>`plugin-protocol-engineering` | Plugins | 4, 7 | `ec-plugin-manifests-and-compatibility`: Manifests de plugin, contratos de extensão e compatibilidade<br>`ec-plugin-isolation-and-lifecycle`: Confiança de artefato de plugin, isolamento, capacidades e ciclo de vida<br>`plugin-protocol-engineering`: Protocolo host-plugin versionado e negociação de capacidades |
| `ec-run-execution-operations`<br>`ec-agent-pool-console`<br>`ec-pipeline-authoring-workspace`<br>`ec-operations-and-administration-console` | Consoles e autoria | 4, 7 | `ec-run-execution-operations`: Estado de run/job/tentativa para o operador, cancelamento, retry e diagnóstico<br>`ec-agent-pool-console`: Administração de Agents e pools e elegibilidade explicável<br>`ec-pipeline-authoring-workspace`: Canvas, inspector e coordenação Formulário/YAML do pipeline<br>`ec-operations-and-administration-console`: Telas de saúde, auditoria, diagnóstico e operações administrativas |
| `vue3-engineering`<br>`typescript-engineering`<br>`frontend-routing`<br>`frontend-state-and-cache` | Frontend e estado | 4, 7 | `vue3-engineering`: Componentes e composables Vue 3, reatividade e limpeza de ciclo de vida<br>`typescript-engineering`: Tipos, fronteiras, APIs públicas e configuração do compilador TypeScript<br>`frontend-routing`: URL, navegação, histórico e guards do Vue Router<br>`frontend-state-and-cache`: Dono do estado, cache de consultas remotas, invalidação e otimismo |
| `frontend-form-engineering`<br>`web-realtime-streaming`<br>`internationalization` | Formulários e comunicação | 4, 7 | `frontend-form-engineering`: Estado, validação, envio e recuperação de formulários<br>`web-realtime-streaming`: SSE/WebSocket no navegador, replay e buffer limitado<br>`internationalization`: Locale, recursos de mensagem, formatação, plural e bidi |
| `design-system`<br>`design-review`<br>`css-layout-engineering`<br>`information-architecture` | Design e navegação | 4, 7; exceções: `design-review`: 4, 8; `information-architecture`: 4 | `design-system`: Direção visual de tela, tokens e componentes compartilhados (núcleo em `references/layout-core.md`)<br>`design-review`: Crítica de fluxo e superfície visual (RQ-01); método do revisor visual<br>`css-layout-engineering`: Tamanho, Grid/Flexbox, responsividade, overflow e reflow de regras locais; valor ou consumo de token compartilhado é `design-system`<br>`information-architecture`: Navegação, taxonomia, rótulos e busca |
| `frontend-testing`<br>`web-accessibility` | Qualidade do frontend | 4, 7, 8; exceções: `frontend-testing`: 5, 7, 8 | `frontend-testing`: Testes unitários, de componente, de navegador e ponta a ponta; capturas visuais<br>`web-accessibility`: Semântica, teclado, foco, percepção e tecnologia assistiva (RQ-01) |
| `application-security`<br>`reliability-engineering`<br>`distributed-systems` | Segurança e falhas | 4; exceções: `application-security`: 4, 7, 8 | `application-security`: Segurança, permissões, entrada não confiável, segredos<br>`reliability-engineering`: Falhas, retries limitados, degradação, retomada<br>`distributed-systems`: Processos com falhas independentes, ordenação, replay; HTTP por si só não basta |
| `observability-and-diagnostics`<br>`performance-engineering` | Diagnóstico e desempenho | 4, 7; exceções: `performance-engineering`: 4, 8 | `observability-and-diagnostics`: Logs, métricas, diagnóstico<br>`performance-engineering`: Desempenho medido |
| `workspace-integrity-engineering`<br>`autonomous-verification-engineering`<br>`tool-output-engineering` | Integridade e evidência | 4, 7 | `workspace-integrity-engineering`: Workspaces com vários autores, precondições de conteúdo, conflitos e recuperação<br>`autonomous-verification-engineering`: Gates de aceite por critério com oráculos independentes<br>`tool-output-engineering`: Saída de ferramentas e parsers do runner, preservando bytes e exit |
| `ai-engineering`<br>`engineering-productivity` | IA e produtividade | 4, 7; exceções: `engineering-productivity`: 4, 8 | `ai-engineering`: Só para recurso de IA explicitamente aprovado<br>`engineering-productivity`: Avaliação de fluxo humano com baseline; não performance de jobs |
| `technical-documentation`<br>`readme-lifecycle-engineering` | Documentação | 7 | `technical-documentation`: Documentação afetada além do registro<br>`readme-lifecycle-engineering`: README de entrada |
| `commit-governance` | Commits e tags | fora do fluxo | `commit-governance`: Só com pedido explícito de commit ou tag |

Fora do perfil: `agent-usage-accounting`, `code-context-engineering`,
`code-knowledge-graph-engineering` e `iced-engineering` não são instaladas.

## Agentes

Perfis em `.codex/config.toml` (raiz) e `.codex/agents/ec_*.toml`, separados do Ec Agent do produto
e carregados por sessão nova `codex --strict-config`. Modelo e esforço vivem só nos TOML;
cada perfil aponta para o seu papel abaixo.

| Papel | Perfil | Alternativa e quando |
|---|---|---|
| Raiz (controlador) | sessão raiz | — |
| Orquestrador | `ec_orquestrador_normal` | `ec_orquestrador_alta` ([Triagem](#triagem)) |
| Planejador | `ec_planejador` | — |
| Implementador | `ec_implementador` | `ec_implementador_extra_alto` ([Papel implementador](#papel-implementador)) |
| Verificador | `ec_verificador` | — |
| Revisor visual | Subagente em ambiente restrito ([papel](#papel-revisor-visual)) | Selecionar o mecanismo que comprove a restrição de acesso antes da delegação |

### Triagem

Feita pela raiz antes da etapa 1, em três eixos que não se compensam: complexidade não rebaixa
a rota nem o perfil que o risco escolheu, e falta de capacidade não muda a rota; só bloqueia o
trabalho que depende dela.

| Eixo | Pergunta | Decide |
|---|---|---|
| Risco da mudança | Ambiguidade, alcance, reversibilidade, dependências, verificabilidade; há risco material ([Rotas](#rotas))? | Rota; na Completa, o perfil do orquestrador |
| Complexidade da execução | O item exige comparar alternativas, sustentar invariante difícil ou depurar falha intermitente? | Perfil do implementador, item a item |
| Capacidade disponível | Há contexto independente, vaga, perfil carregável, ferramenta, skill e mecanismo visual qualificado? | Bloqueio do trabalho dependente e condição de retomada |

| Situação | Quem executa |
|---|---|
| Rota Consulta | A raiz, diretamente, com fontes e limites |
| Rota Local | A raiz, no escopo autorizado, com verificação focada |
| Rota Completa sem risco material | `ec_orquestrador_normal` |
| Risco material | `ec_orquestrador_alta` |
| Item com dificuldade registrada | `ec_implementador_extra_alto` só nesse item; os demais com `ec_implementador` ([papel](#papel-implementador)) |
| Contexto independente indisponível | Concluir análise e plano; bloquear a execução dependente e registrar a condição de retomada |

Em qualquer rota com criação ou alteração de layout, a raiz ou o orquestrador também delega
a revisão ao [revisor visual](#papel-revisor-visual). A rota Local mantém essa exigência.
Antes da etapa 1, com declaração “sim”, conferir a qualificação vigente do mecanismo.
Sem qualificação, anotar no início do registro “aceite visual bloqueado” e avisar o usuário
na mesma resposta, antes da etapa 1, nomeando o pré-requisito ausente (autoridade protegida,
adaptador de sessão real ou ensaios reais) e a retomada
([procedimento](../tools/governance/visual-review/README.md#autoridade-e-retomada-real)).
O trabalho independente continua: etapas 1–7, verificação técnica e ACs não visuais. O
diagnóstico shell isolado não substitui a fase da sessão real.

Exemplos do Ec:

1. **Consulta**: “quem é a autoridade da fila de tentativas?” A raiz responde com a POL-03 e
   seus limites, sem registro.
2. **Local**: corrigir um link quebrado em `docs/development/publication.md`; objetivo e aceite
   claros, um arquivo, reversível.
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
   de sessão real, qualificação com ensaios reais) e a retomada: o comando do procedimento
   acima e o AC visual reobservado na etapa 8. As etapas 1–7 seguem; sem parecer, a task fecha
   **bloqueada**.
7. **Verificador indisponível**: o host não abre o contexto novo do verificador (sem vaga ou
   perfil carregável). Segue o que não depende dele; os ACs da verificação independente ficam
   UNVERIFIED e a task é reportada **bloqueada**, com a retomada “contexto novo do verificador
   com os insumos da delegação”.

### Delegação

- Vagas: a raiz mais `max_concurrent_threads_per_session` de `.codex/config.toml`, contando o
  orquestrador; limite menor do host prevalece. Com 1 vaga, implementar e verificar em sequência,
  cada um em contexto novo.
- Toda delegação recebe por escrito: ID da task, pedido e permissões, itens `T-n` com a skill,
  arquivos de que é dono, critérios, fatos e hipóteses, resultado esperado. Não depender de
  histórico implícito. O revisor visual recebe os insumos permitidos pelo seu
  [papel](#papel-revisor-visual), em contexto novo sem histórico da implementação.
- Paralelizar só itens com escrita disjunta. O orquestrador (ou a raiz, na rota Local) é o único
  escritor de `sdd/tasks/<ID>.md`.
- Especialistas não subdelegam. O mesmo perfil não torna independente um contexto que implementou.
  Não finalizar com trabalho delegado ativo.

### Papel orquestrador

Recebe a triagem e coordena as etapas 3–9 até aceite ou bloqueio: atribui itens e arquivos,
integra os retornos (etapa 8, passo 2), reavalia a rota e escolhe o perfil do implementador. Não
cria outro orquestrador nem simula troca de modelo; para trocar de perfil (ex.: risco material
novo no perfil normal), devolve à raiz um resumo de continuidade.

### Papel planejador

Etapas 3–6: lê autoridades, contratos, consumidores e as skills do assunto; devolve REQ, decisões
com alternativas, itens com donos, dependências, testes e skill, e a saída da etapa 6. Não edita
código nem decide política nova.

### Papel implementador

Etapa 7: edita só os arquivos atribuídos (POL-05) e devolve arquivos, comandos, exits e
pendências. Não altera critérios nem evidência. Item que exige esforço extra alto volta com a
evidência da dificuldade e um resumo de continuidade; o orquestrador usa o perfil extra alto só no
item cuja dificuldade registrou.

### Papel verificador

Revisão, testes e etapa 8 (passo 1), em contexto independente do implementador: examina o código
real contra os REQ (consumidores, invariantes, segurança, falhas) com `software-testing` e a skill
do item, usa oráculos independentes e confronta cada AC com a evidência. Não
edita implementação, critérios, entradas do gate nem o registro; rejeição volta ao orquestrador.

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
[mecanismo e procedimento operacional](../tools/governance/visual-review/README.md)
separam diagnóstico, emissão protegida e sessão real; a implantação da autoridade é do mantenedor.

O revisor recebe somente insumos identificados e armazenados conforme
[Evidência e retomada](#evidência-e-retomada): objetivo, ACs, superfícies/estados, regras aplicáveis,
[DESIGN.md](../application/server/frontend/DESIGN.md),
[regras de telas e imagens](../docs/EC-REGRAS-CRIACAO-DE-TELAS-E-IMAGENS.md), `design-review`
e referências necessárias, com origem e versão dos trechos. Fontes fornecidas incluem origem
registrada em `docs/design/sources/`. Coleta de evidência, sanitização, metadados de capturas,
rubrica de severidade e relato seguem
[design-review](../.codex/skills/design-review/references/review-method.md#evidência-visual-e-relato).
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
[etapa 8](#8-validar), calculando e conferindo hashes por `sddtask.py evidence`.
