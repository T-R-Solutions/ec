# ADR-007 — Coesão de autoridades, leitura e retomada do SDD

- Data: 2026-12-01
- Estado: adotado no escopo autorizado; verificação e fechamento registrados na task
- Task: [COESAO-SDD-20261201](../../sdd/tasks/COESAO-SDD-20261201.md)

## Motivo

A cadeia desenhada como AGENTS → SDD podia sugerir precedência da entrada sobre a
constituição. GOV-09 e a etapa 3 pareciam impor prompt e spec até à Consulta. A convenção
de commits e trechos de estado do Ec estavam nas skills, contrariando GOV-04. O workflow
concentrava operação e contrato e sua leitura não distinguia detalhes condicionais. A
retomada exigia reunir manualmente revisões, origem e frescor das observações.

## Decisão

A constituição é a autoridade normativa local; AGENTS é sua entrada operacional e recebe
uma atribuição específica de permissões. As fontes restantes têm função explícita,
subordinadas à constituição e à autorização efetiva. Consulta termina após entrada e
triagem, sem edição nem conversão/registro obrigatório. Specs descrevem capacidades
duradouras de produto **ou governança**; trabalho transitório justifica ausência de nova
spec na task e mantém a existente quando afetada.

A política de commits fica em [commits.md](../../sdd/procedures/commits.md); a skill retém
método Git reutilizável. As 17 seções de aplicação local nas skills deixam de duplicar
stack, propostas e autorização; ensinamentos técnicos pertinentes continuam no método.
POL-01–04, RQ-03, GOV-07 e project continuam fontes de arquitetura, propostas e estado.

O workflow conserva rotas, etapas, gates, mapa de skills e âncoras dos papéis. Detalhes
são procedimentos subordinados, vinculados no ponto de uso. Seleção decorre da pergunta
técnica concreta; referências compartilhadas não ativam automaticamente skills vizinhas.
O pacote visual resolve dependências antes da sessão e identifica origem/versão, mantendo
as fontes vedadas inacessíveis. Isso detalha o ADR-006 sem dispensar qualificação ou recibo.

A CLI recebe `view`, somente leitura, que reutiliza parser, observações efetivas e frescor
vigentes. Estado registrado, origem e necessidade de reobservação permanecem distintos.
Ler com pendências sai 0; erro de leitura ou uso sai 2. A visão não concede aceite, não
executa comandos recuperados e não substitui as etapas 8 e 9.

## Alternativas

- Repetir política no ponto de uso: mantém divergências e custo de atualização.
- Spec por pedido: confunde artefato transitório e capacidade duradoura.
- Transferir todo o workflow ou seu mapa: rompe entrada, consumidores e papéis existentes.
- Cortar detalhe sem procedimento: perde garantias de evidência, auditoria e isolamento.
- Carregar especialidade por palavra-chave: aciona segurança para qualquer campo de senha
  ou observabilidade para qualquer log, sem questão especializada.
- Outro parser ou usar fechamento como visão: cria semântica paralela ou mistura leitura
  com decisão e efeitos. Uma nova UI ou banco não é necessária ao contrato.

## Consequências

O leitor encontra contrato e mapa na entrada, consultando operação quando precisa.
Procedimentos exigem manutenção coordenada e links verificados. A habilidade portátil
não impõe convenção de outro projeto. Evidência, cinco estados, inventários, auditoria,
autorização e qualificação visual mantêm suas exigências. Mudança textual não demonstra
ganho de tempo; o diagnóstico operacional registra medições existentes e lacunas.
O ADR-004 conserva seu histórico; este ADR esclarece a aplicação corrente de suas regras.

## Gatilho de revisão

Rever ao mudar competências normativas, rotas, critérios de spec, política de commits,
consumidores do mapa/âncoras, parser ou schema da visão; também se um procedimento deixar
de preservar um gate ou uma dependência visual permitir acesso às fontes vedadas.
