# Plano de correção do fluxo SDD do Ec

Proposta para execução futura. Público: mantenedor, raiz do Codex e responsáveis por implementar e verificar as mudanças. A referência de partida é o Ec em `0d9faef`, comparado com o Ox em `f38a31c` e com a política visual local do Ox observada em 28/11/2026. O [workflow vigente](../../sdd/workflow.md) rege cada task de execução. Mudanças de política exigem ADR conforme a [constituição](../../sdd/constitution.md).

## Escopo e condição de sucesso

Corrigir todos os achados enumerados abaixo. O programa termina quando cada achado tiver evidência do critério associado, o piloto tiver sido avaliado pelo mantenedor, a task visual tiver encerrado o `AC-06` com revisão real e o tratamento de auditoria das entregas estiver registrado conforme o workflow. Incertezas sobre permissões, resultados do piloto e ensaios reais são condições de execução a verificar nas respectivas tasks.

Preservar o núcleo `AGENTS.md → SDD → skills`, as três rotas, os seis perfis, o catálogo vigente, os cinco estados de evidência, a independência da verificação e a obrigatoriedade do parecer em alterações de layout. Qualquer remoção de skill, mudança de política de auditoria ou redução de obrigação exige decisão própria. O plano cobre governança e o kit. Código e configuração do produto entram apenas se um pedido posterior autorizar um caso de piloto real no seu escopo.

## Matriz de cobertura

| Achado | Problema observado e efeito | Frente e critério |
|---|---|---|
| A01 | Ec tem os seis perfis do Ox, mas perdeu os testes que verificam as ligações entre `AGENTS.md`, TOMLs, papéis, âncoras, workflow e templates. Um contrato pode divergir mesmo com os testes atuais verdes. | F1, C01 e C02 |
| A02 | A etapa 9 não exige explicitamente o checker de catálogo, links, IDs e inspeção do checkout real quando a governança muda. Os testes do checker usam fixtures. | F1, C01 |
| A03 | O fechamento de uma task comum pode se apoiar no check de frescor. Um AC `UNVERIFIED` com hashes atuais pode passar esse check, embora impeça a conclusão. | F2, C03 |
| A04 | A rota Local exige seções vazias, marcadores e preenchimentos de uma task maior. | F2, C04 |
| A05 | O catálogo agrupado é mais denso, e a formulação “sem SDD” aparece em 42 skills da base analisada. A fronteira entre métodos próximos fica a cargo da interpretação do agente. | F3, C05 e C06 |
| A06 | Risco, esforço e disponibilidade do ambiente aparecem próximos na triagem. O carregamento das instruções foi observado no Ox. Falta um ensaio do Ec que observe a escolha e o uso dos perfis no runtime. | F3 e F7, C06 e C13 |
| A07 | Os registros históricos têm inputs com bytes posteriores ao fechamento. O diagnóstico mistura o estado histórico e a vigência da evidência quando lido fora do contexto. | F2 e F4, C03 e C07 |
| A08 | A task visual tem 101 arquivos de evidência e cerca de 4,7 MiB. Seis inventários completos representam cerca de 80% dos bytes. Outputs derivados sem arquivo legível recebem `unverifiable`. | F4, C07 e C08 |
| A09 | O kit de auditoria geral do Ec passou na conferência de identidade, e o seu README ainda indica qualificação pendente. Falta um parecer externo versionado no Ec que demonstre o ciclo integral atual. | F5, C09 e C10 |
| A10 | O kit visual tem um plano com referências e ordenação a reconciliar. O Ec já tem a r3 em `0d9faef` e o kit já tem um commit inicial em `56b738d`. O launcher do kit ainda precisa ser entregue, revisado e fixado por SHA. | F6, C11 e C12 |
| A11 | O AC-06 tem evidência atual do bloqueio. Faltam autenticação real, medição de duração, isolamento em sessão, instalação protegida e recibo real aceito pelos dois consumidores. | F6, C11 e C12 |
| A12 | Há custo de leitura e volume conhecidos. O efeito sobre tempo ativo, espera, reobservação e custo da auditoria das Locais segue sem medição comparável. | F7, C13 e C14 |

## Frentes de execução

| Frente | Superfície principal | Responsável | Dependências |
|---|---|---|---|
| F1 — Contrato executável das instruções | `tools/governance/`, integração dos checks, `sdd/workflow.md` no trecho de fechamento | Orquestrador coordena. Implementador de governança escreve. Verificador independente observa. | Baseline do Ec registrada |
| F2 — Registro Local e fechamento | `sdd/templates/`, `sdd/tools/`, `sdd/workflow.md` e testes | Implementador do SDD e verificador independente | F1 para consolidar a entrada de verificação. Pode preparar fixtures em paralelo. |
| F3 — Triagem e seleção de skills | Trechos de triagem e catálogo do workflow, `.codex/skills/` e casos de seleção | Implementador do catálogo e verificador independente | F1 para usar as guardas. Coordenar a integração com F2 por arquivo. |
| F4 — Evidência e retomada | `sdd/tools/`, seção 8, guia de artefatos e fixtures | Implementador do SDD e verificador independente | F2 para o contrato de fechamento |
| F5 — Auditoria geral | Kit `~/Projetos/ec-auditoria/`, referência no Ec e rodada externa | Mantenedor seleciona e prepara o pacote. Auditor executa. Executor responde aos achados recebidos. | Conferência inicial do kit pode ocorrer em paralelo. A rodada depende de uma task fechada e de autorização aplicável. |
| F6 — Revisão visual real | Plano do kit, autoridade e sessão protegidas, revisão em `REVISOR-VISUAL-20261127` | Executor do kit constrói. Sessão independente revisa. Mantenedor provisiona e instala. Coordenação do Ec registra a evidência. | Preparação offline em paralelo. Autorizações e pré-requisitos conforme E0–E8. |
| F7 — Piloto e avaliação | Tasks piloto e decisão de adoção | Mantenedor escolhe os casos. Raiz executa a triagem e registra métricas. Verificador revisa a comparação. | Linha de base antes de F1–F4. Casos após F1–F4. Caso visual depende de F6. |

Abrir tasks de implementação conforme a triagem vigente. F1 a F4 alteram contratos de governança e exigem planejamento e verificação independentes. Definir um escritor por arquivo compartilhado e um escritor por registro. Atualizações concorrentes do mesmo trecho entram sequencialmente. Novas observações do AC-06 entram como revisão da [task visual existente](../../sdd/tasks/REVISOR-VISUAL-20261127.md), preservando as anteriores. O plano do kit governa os passos operacionais de E0 a E8.

### F1 — Proteger instruções, perfis e fontes canônicas

Portar as asserções úteis de `test_instruction_routes.py` do Ox com fixtures do Ec. Verificar TOMLs válidos, correspondência exata dos nomes de perfis, âncoras existentes, modelo e esforço com fonte única nos TOMLs, ligação de `AGENTS.md` à triagem, ordem de gravação e conferência dos hashes e reconhecimento das tabelas vigentes pelo parser. Usar mutações pequenas em cópias temporárias. Tratar coincidências textuais como sinal de revisão editorial. A repetição de um link ou título de coluna deve ter o mesmo tratamento de outras referências legítimas.

Integrar `check-ox.py` ao fechamento de mudanças nas autoridades, catálogo, perfis, templates ou checks, sobre o checkout efetivo. Conferir que o runner de governança seleciona os testes pertinentes e reporta exit e escopo. Preservar a [receita e as permissões da verificação completa](../../AGENTS.md#verificação-completa). A verificação de governança local usa ferramentas e fixtures já disponíveis.

- **C01.** Em fixtures, quebrar separadamente catálogo, link, âncora e TOML ou nome do perfil. O check responsável rejeita cada mutação e o checkout íntegro passa. Uma execução registrada comprova que o checker foi aplicado à árvore real.
- **C02.** Inverter a sequência de escrita e conferência num fixture e substituir uma tabela obrigatória por outra incompatível. A suíte detecta ambas as regressões. Incluir teste de carregamento das instruções do Codex, conforme capacidades do CLI e do ambiente. O perfil efetivamente usado será observado em C13.

### F2 — Fechamento por task e formato Local

Reutilizar a lógica de `validate.py`, `sddtask.py evidence` e `visual_gate.py` numa entrada de fechamento focada no ID corrente. Definir a interface na task de implementação. O resultado distingue estrutura, observação atual e veredito dos critérios. Assinatura visual continua verificada pelo contrato compartilhado. Uma falha deve apontar o AC ou input e a ação de retomada. Separar escrita de hashes, declaração de fechamento e verificação. Se houver edição do estado pelo comando, tratar falha intermediária sem deixar a task concluída. O check final observa o estado persistido.

Usar formato Local explícito e compatível com os registros existentes. Conter escopo, restrições aplicáveis, critérios e regra de conclusão, skills consultadas, alteração, observações e estado. Inferir as etapas inaplicáveis a partir da rota. Preservar impacto de layout e a elevação para Completa com os ACs e as observações da Local. Documentar como abrir, elevar e retomar, apontando para o workflow.

- **C03.** Testar conclusão de uma task com todos os ACs aceitos e rejeição de casos com AC ausente, `UNVERIFIED`, `REJECTED`, `INCONCLUSIVE`, critério pendente, input desatualizado ou layout sem prova. `NOT APPLICABLE` com motivo é aceito onde cabível. O diagnóstico distingue drift de outra task histórica de falha da task corrente.
- **C04.** Gerar, preencher, validar e fechar a Local nova sem seções vazias. Exercitar promoção Local → Completa preservando IDs, revisões e evidências. Ler os formatos anteriores e o formato Completa. Para uma Local de layout, comprovar que a exigência de parecer continua aplicada.

### F3 — Triagem e skills por assunto

Listar as ocorrências das formulações ambíguas na base atual, corrigir as confirmadas e manter cada `SKILL.md` focado em método técnico. No mapa de skills, explicitar gatilhos e fronteiras que aparecerem ambíguos nos casos de seleção. Manter uma fonte para seleção por etapa e facilitar a leitura por área. O método de verificação deve confrontar nomes, etapas efetivas e gatilhos, além da igualdade do inventário.

Distinguir na triagem **risco da mudança** para escolher rota, **complexidade da execução** para escolher esforço e **capacidade disponível** para localizar bloqueios. Adicionar exemplos do Ec para Consulta, Local, Completa normal, Completa de risco material, elevação durante a execução, layout e verificador indisponível. Preservar os valores de modelo e esforço nos TOMLs. Um bloqueio de revisão visual deve informar cedo o pré-requisito ausente e permitir o trabalho que independe dele.

- **C05.** Comparar o inventário e o mapa de etapas antes e depois. Todas as formulações confirmadas que sugerem dispensa do SDD são corrigidas. Cada skill conserva uma indicação técnica de uso. Mudanças intencionais de gatilho ficam justificadas.
- **C06.** Rodar casos de seleção com expectativa predefinida e independentemente revisada. Cobrir no mínimo protocolo Agent/Server, ciclo do Agent, scheduler, processo de execução, mudança de autorização, token de layout compartilhado e refatoração Vue sem impacto renderizado. Para cada caso, reportar rota, perfil quando aplicável, skill primária, auxiliares justificadas e condição de retomada quando houver bloqueio.

### F4 — Evidência proporcional e retomada seletiva

Definir com exemplos o tamanho mínimo de material que responde a cada AC. Para mudanças de escopo, usar base identificada e diferenças reproduzíveis. Para execução de teste, registrar o comando, resultado, exit e artefato necessário para repetir ou auditar a observação. Compartilhar um input entre ACs da mesma camada quando ele sustenta cada um. Preservar inventário completo quando ele for o material exigido pelo critério. Evitar cópias repetidas de inventários sob o limite atual de tamanho.

Dar diagnósticos distintos para **bytes conferidos**, **saída derivada conferível por repetição**, **resumo com digest sem verificação automática** e **input alterado após o fechamento**. Para trecho derivado que será usado como evidência, registrar dependências e extração determinística, ou versionar artefato verificável. O fechamento mantém o vínculo a material atual e oráculo adequado. Histórico permanece consultável. Ao reabrir, localizar ACs dependentes e escrever novas observações apenas para eles.

- **C07.** Em fixtures, alterar um input relevante, um arquivo alheio ao critério, um output derivado e um input histórico. Confirmar a distinção nos diagnósticos, sem alterar observações anteriores nem promover um digest sozinho a prova verificada.
- **C08.** Repetir o mesmo cenário de controle de escopo com inventários integrais e com base, diferença e oráculo apropriados. Registrar arquivos, bytes e capacidade de detectar uma mudança indevida. A forma escolhida reduz volume para esse cenário e preserva o poder de detecção. Repetir a coleta no piloto, sem reescrever o histórico.

### F5 — Auditoria externa com estado verificável

Conferir o estado e a impressão atual do kit geral. Se a conferência passar, alinhar as referências e o README à qualificação observada, registrando data e limite de rede de saída da sala auditora. Se falhar, registrar o componente divergente e a requalificação necessária. Registrar o estado em fonte operacional única com referências do Ec. A qualificação geral demonstra as fronteiras previstas para a auditoria de entrega e tem escopo distinto da revisão visual assinada.

Em uma task fechada representativa do Ec, o mantenedor prepara e aciona o pacote pelo kit quando autorizado. Outra sessão emite o parecer e o mantenedor preserva a rodada congelada e encaminha a cópia. O executor responde em revisão por achado recebido. Havendo reauditoria ou contestação, seguir o [tratamento vigente](../../sdd/workflow.md#evidência-e-retomada). A terceira sessão de conferência do registro é opcional quando houver parecer congelado e interesse do mantenedor.

- **C09.** `python3 -I bin/impressao.py conferir`, da raiz do kit, retorna 0 para a qualificação apresentada como vigente. Fonte do estado e referências concordam. Uma alteração de componente de teste torna a qualificação anterior inválida.
- **C10.** Há uma rodada real do Ec, com pacote preparado pelo mantenedor, parecer congelado e cópia encaminhada conforme o SDD. Se houver achados, a revisão do executor registra tratamento com evidência. O estado de auditoria fica visível até o parecer aceito ou decisão registrada.

### F6 — Retomar AC-06 e tornar o visual operacional

Reconciliar `~/Projetos/ec-auditoria/planos/revisor-visual.md` com a r3 e o estado dos dois repositórios. `0d9faef` é candidato à fonte Ec da instalação. O mantenedor identifica o SHA aprovado. O commit inicial `56b738d` do kit não contém, por si só, a entrega revisada que E7 exige. Ajustar a sequência publicada sem perder as dependências do ensaio.

| Etapa | Entrega observável e dependência |
|---|---|
| **E0 — Viabilidade** | Mantenedor provisiona chave dedicada de API do porteiro separada do OAuth do auditor e autoriza a execução real com rede/API para o escopo acordado. Porteiro mínimo reaproveitável de E3 viabiliza autenticação, leitura de captura e eventos. Registrar sucesso real para D-2 e primeira medição para D-6. |
| **E1 — Imagem** | Preparar a imagem da sala com versão e digest identificados, processo de montagem offline e inventário. A imagem não contém segredos. A preparação pode andar enquanto E0 aguarda autorização. |
| **E2 — Sonda** | Integrar a ferramenta MCP com o mesmo programa gerado para shell e sessão a partir do Ec r3, sem entradas livres e com material positivo do pacote. Conferir paridade das duas fases. |
| **E3 — Porteiro** | Completar a implementação mínima iniciada para E0. Ensaiar destino fixo, validação e recusa de credencial imprópria da sala, substituição de cabeçalhos e ausência da chave real no material, na sala e nos logs. Pode preparar ensaios simulados junto a E1/E2. |
| **E4 — Adaptador** | Integrar E1–E3, registrar configuração efetiva e eventos das duas fases, testar a leitura do staging como usuário da sala e a montagem exclusiva somente leitura. Falha parcial termina com diagnóstico e limpeza. |
| **E5 — Ensaios reais** | Após integração e autenticação, repetir as duas fases com autorização aplicável. Demonstrar leitura positiva, bloqueios de checkout, Git, histórico de sessões e montagens, destino fora da lista com listener disponível e acesso restrito ao IP/porta do porteiro. Rodar contraprovas em fixtures descartáveis. Medir a sessão completa contra o limite de 600 s. Se o prazo falhar, retomar D-6 antes de E6. |
| **E6 — Revisão do adaptador** | Sessão independente e mantenedor conferem o contrato e os resultados. Corrigir achados impeditivos e reensaiar. Fixar o SHA do kit revisado após autorização de commit aplicável. |
| **E7 — Instalação protegida** | Mantenedor instala da revisão aprovada do Ec e da revisão aprovada do kit, com imagem identificada e autoridade protegida. Conferência observa proprietários, modos, hashes e falha fechada para configuração inválida. |
| **E8 — Fixture e recibo real** | Preparar fixture renderizada com impacto de layout e AC visual aplicável. Mantenedor aciona o supervisor instalado. Preservar configuração, qualificação, parecer e recibo. Um AC visual `APPROVED` da fixture precisa passar nos checks de assinatura e vínculo de `validate.py` e `sddtask.py evidence`. Reobservar AC-06 em revisão da task visual e encaminhar o fechamento à auditoria externa. |

Para a rotina, prover uma consulta de prontidão que diga se a instalação e a qualificação aplicáveis estão disponíveis e como retomar quando estiverem ausentes. Usar uma entrada operacional documentada para a revisão por task. O preflight lê o ambiente e reporta as dependências. A evidência de cada parecer continua vinculada à sessão, aos critérios e aos materiais julgados. Imagem, cliente, montagem, rede, ferramentas ou comando alterados exigem a requalificação prevista no contrato.

- **C11.** Registrar autenticação, duração, isolamento e contraprovas de E0/E5, revisão de E6 e identidade da instalação de E7. Ausência de credencial, autorização, instalação ou ensaio real deixa o critério em aberto, com condição exata de retomada.
- **C12.** Ambos os validadores aceitam a fixture real. Casos de recibo ausente, incompatível com o material ou inválido são rejeitados nos ensaios de governança já previstos. A consulta de prontidão distingue instalação ausente, qualificação incompatível e mecanismo pronto. O registro do Ec sustenta o novo estado do AC-06, preservando suas observações anteriores.

### F7 — Piloto, avaliação e adoção

Fixar linha de base antes da mudança. Selecionar casos comparáveis entre fluxo vigente e proposto no Ec, incluindo Consulta, Local, Completa sem layout e alteração de layout. Cobrir triagem, escolha e carregamento real do perfil apropriado na Completa. Usar casos descartáveis ou tasks autorizadas e observar o host e a versão do cliente usados. Registrar por caso tempo ativo, espera por subagentes, espera pelo mantenedor, reobservações, quantidade de campos manuais, arquivos e bytes de evidência. Identificar diferenças de risco, tamanho e permissões antes de comparar. Obter a observação de layout assinada depois de F6. A ausência de sessão real fica registrada como lacuna do piloto.

Avaliar com o mantenedor se o fluxo novo reduz preenchimento e repetição e preserva a detecção dos casos negativos. Na ausência de comparação suficiente, manter a política vigente de auditoria e registrar o que falta medir. Se a espera de auditoria das Locais for recorrente, comparar adoção da regra atual com uma política proporcional ao risco. Mudança de política depende de ADR e decisão do mantenedor. Até essa decisão, aplicar o workflow atual.

- **C13.** Registrar os quatro tipos de casos, com resultado esperado, rota, critérios, perfis acionados na execução autorizada, duração e evidência por fase. Em ambiente sem contexto independente, observar bloqueio do trabalho que depende dele. Um teste de configuração fica registrado como tal. A execução real demonstra a escolha de perfil.
- **C14.** O mantenedor tem comparação com tempos, espera, campos e bytes, contraprovas ainda detectadas e uma decisão registrada sobre adoção, ajustes e eventual política de auditoria das Locais. Provar efeito somente para os casos observados.

## Ordem de entrega e recuperação

1. Capturar a linha de base de F7 e iniciar F1. F5 pode confirmar o kit de auditoria geral e F6 pode reconciliar o plano e fazer a preparação offline em paralelo. Alterações no kit dependem de autorização para aquele workspace.
2. Integrar F2 e F3 com escrita coordenada nas áreas compartilhadas. Integrar F4 depois do contrato de fechamento. Rodar testes locais e contraprovas sobre o próprio checkout autorizado, além das verificações focadas de cada task.
3. Concluir F6 conforme autorizações e dependências reais. O mantenedor autoriza o uso da rede e da API para os ensaios pertinentes, provisiona a chave dedicada e opera a instalação protegida. Downloads, verificação completa, commit, tag ou publicação seguem as permissões de `AGENTS.md`. Decisões para E0, E5 e E8 valem no escopo expressamente autorizado.
4. Rodar F7 e encaminhar as tasks fechadas à auditoria de F5. Verificar cada critério C01–C14 em sua task. Para mudanças de contrato, usar casos negativos e verificador independente. Documentar as referências no workflow e no estado do projeto conforme a entrega de cada frente.

Se a mudança de formato ou de CLI falhar, recuperar pelo fluxo anterior de leitura dos registros até corrigir e revalidar a migração. Preservar os registros e a evidência já observada. Se a implantação visual falhar, manter bloqueado o aceite visual dependente, preservar o último estado protegido conhecido e retomar somente após requalificação. O trabalho independente continua sob o workflow vigente.

O mantenedor encerra a iniciativa com **12 achados rastreados a 14 critérios verificados**, a decisão do piloto e o fechamento da task visual após E8. O estado de auditoria de cada entrega é conferido separadamente conforme a política vigente. Um critério bloqueado mantém o achado aberto e informa responsável, dependência e próximo ensaio.
