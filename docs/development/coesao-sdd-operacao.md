# Coesão do SDD: diagnóstico e retomada operacional

Leitor: mantenedor e coordenação do Ec. Data da observação: 2026-12-01. Este relatório
registra o alcance do histórico disponível e os pré-requisitos para a próxima operação;
o registro de execução e aceite é [COESAO-SDD-20261201](../../sdd/tasks/COESAO-SDD-20261201.md).
Responsável pela atualização deste relatório: coordenação da task; novas rodadas ou mudança
nos artefatos citados exigem atualizar somente as conclusões dependentes.

## Fontes e método

A [observação Local](../../sdd/tasks/COESAO-SDD-20261201/observacao-local.txt) usa o parser
vigente sobre arquivos rastreados no primeiro nível de `sdd/tasks/`, exceto pareceres,
na base Ec `3edcf09f6c741cca15c6d1a9b8d0417d3d6f013e`. As cinco tasks encontradas constituem
a população descrita, não uma amostra aleatória de trabalho de equipes. A comparação do
piloto vem de [PILOTO-FLUXO-SDD-20261128](../../sdd/tasks/PILOTO-FLUXO-SDD-20261128.md).
Os dados recebidos foram copiados sem transformar seus bytes.

A [observação visual](../../sdd/tasks/COESAO-SDD-20261201/observacao-visual.txt) registra o
host e a rodada offline do kit em `~/Projetos/ec-auditoria/`. O HEAD observado do
repositório externo foi `56b738dfaf8c164c945a4af8a26dfa9622845f6e`; esse SHA identifica o
repositório, não os bytes de sua árvore local alterada. O README `revisor-visual/README.md`
e o plano `planos/revisor-visual.md` foram lidos da árvore local em 2026-12-01, incluindo
conteúdo não rastreado; não se atribui sua versão ao HEAD. Foram consultados para conferir
estágios e pré-requisitos. São fontes operacionais externas; não concedem autorização de rede,
instalação ou execução. A suíte unitária offline foi reexecutada no diagnóstico desta task. Esta implementação
não alterou o kit nem repetiu ensaios operacionais E0/E1/E5/E8.
A operação normativa do Ec está no [workflow](../../sdd/workflow.md) e no
[guia do mecanismo](../../tools/governance/visual-review/README.md).

## O que a rota Local sustenta

| Task | Estado registrado | Linhas | ACs vigentes | Cópia de parecer neste checkout |
|---|---|---:|---:|---|
| AUDITORIA-KIT-20261128 | incompleta | 147 | 3 | ausente |
| PILOTO-FLUXO-SDD-20261128 | concluída | 228 | 4 | ausente |
| PLANO-FLUXO-SDD-20261128 | concluída | 103 | 3 | ausente |
| SDD-CATALOGO-20261130 | concluída | 98 | 3 | ausente |
| SDD-ESTADO-20261130 | concluída | 80 | 1 | ausente |

São quatro registros concluídos e um incompleto, com 80–228 linhas e 14 ACs vigentes
somados. Estado registrado não substitui conferência de frescor ou auditoria. Ausência de
cópia de parecer no checkout não demonstra que nunca houve auditoria; é uma lacuna local.

| Ensaio do piloto | Duração de parede (s) | Comandos | Estado | Linhas | Bytes de evidência |
|---|---:|---:|---|---:|---:|
| C2 vigente | 182,7 | 12 | incompleta | 96 | 943 |
| C2 proposto | 182,7 | 9 | concluída | 83 | 942 |
| C3 vigente | 225,6 | 40 | incompleta, evidência anterior stale no gate global | 101 | 0 |
| C3 proposto | 366,0 | 14 | concluída | 89 | 11.412 |
| C4 proposto | 78,7 | 8 | bloqueada | 103 | 1.764 |

Há uma execução por variante. C2 teve menos comandos com a mesma duração; C3 proposto
teve menos comandos e maior duração, com estado e evidência distintos. Esses dados não
isolam efeito causal do fluxo. Não há tempos ativos, espera externa ou correções atribuíveis
por revisão; portanto não se calcula ganho de produtividade nem prazo futuro a partir deles.
C4 demonstra um bloqueio registrado, não uma revisão visual real qualificada.

Plano da próxima medição: mantenedor escolhe uma mudança representativa já autorizada;
coordenação registra início/fim, comandos e reexecuções, tempo ativo, espera externa,
causa de cada correção, bytes de evidência e estado/aceite com as mesmas definições.
Repetições e condições comparáveis são pré-requisitos para estimar efeito. A mudança
representativa com orquestrador normal e a auditoria da rota Local permanecem pendentes
no [piloto](../../sdd/tasks/PILOTO-FLUXO-SDD-20261128.md); este relatório não as executa.

## O que foi observado no mecanismo visual

Não foram encontrados `/etc/ec-visual-review`, `/opt/ec-visual-review`,
`/var/lib/ec-visual-review`, `revisor-visual/bin/session-adapter` ou
`revisor-visual/bin/sonda_mcp.py` no kit. Isso delimita a capacidade local observada.
A rodada fornecida `python3 -I -B -m unittest discover -s revisor-visual/tests`, no kit,
reportou **86 testes, 16,270 s, OK, exit 0**; usou destino TLS e credencial de teste,
sem API real. E1 e parte offline de E3 têm evidência no README. Esses resultados não
comprovam autenticação, prazo real, isolamento de uma sessão de IA ou instalação protegida.

A [task visual](../../sdd/tasks/REVISOR-VISUAL-20261127.md) conserva AC-06 UNVERIFIED.
Diagnóstico shell, fixtures e o sucesso offline não concedem qualificação nem produzem
o recibo E8. O limite de 600 s é requisito a ensaiar; não é uma duração já observada.

## Plano de retomada com responsáveis e limites

Ordem do plano externo: E0 real → E1 → E2 e E3 → E4 → E5 → E6 → commit identificado do kit
→ E7 → E8. E1/E3 offline já preparados não dispensam sua conferência na configuração final.
Falha de E0/E5 interrompe seus dependentes e reabre a decisão afetada. O plano externo ainda
contém premissa histórica de kit sem commit; o SHA observado acima é o estado atual, sem
provar que um futuro adaptador ou instalador tenha sido commitado ou revisado.

| Estágio | Responsável | Pré-requisito e entrega | Condição de avanço |
|---|---|---|---|
| E0 — viabilidade | Mantenedor e sessão do kit | Autorização explícita de rede/API e chave dedicada externa à sala; marcador público esperado | Resposta API, leitura da captura e eventos reais observados; medir duração, reabrir D-2/D-6 se necessário |
| E1 — imagem | Implementador do kit designado pelo mantenedor | Imagem local, dependências disponíveis e inventário; sem download implícito | Conferir imagem final e contraprovas; registrar novo ID se a sonda alterar a imagem |
| E2 — sonda MCP | Implementador do kit | Programa gerado pela r3 aprovada do Ec e positivo em arquivo já entregue | Mesmos bytes nas duas fases; nenhuma entrada livre ou material adicional |
| E3 — porteiro | Implementador do kit | Chave real fora da sala, destino TLS fixo e política de marcador | Recusas sem repasse, descarte de autenticação recebida, sigilo; E3-4 só com sessão real E5 |
| E4 — adaptador | Implementador do kit | E2/E3, staging protegido e contrato do mecanismo | Eventos reais decidem; configuração efetiva, duas fases, saída exata e limpeza em falha |
| E5 — ensaios reais | Mantenedor e executor designado | E0/E4 e material descartável; autorização API continua necessária | Positivos e negativos, rede permitida/negada, ausência de credencial na sala e prazo real <600 s |
| E6 — revisão independente | Revisor novo designado pelo mantenedor | Código, contrato e logs E5, sem histórico da construção | Nenhum achado médio ou superior aberto; reensaiar correções |
| E7 — instalação | Mantenedor com autoridade do host | Autorização própria; commits identificados Ec r3/kit, revisão e ensaios concluídos | Cópias/âncora/chaves/spool protegidos, donos/modos/hashes e contraprovas conferidos |
| E8 — revisão da task | Coordenação prepara; mantenedor executa; escritor integra | Pacote permitido, configuração qualificada e instalação E7 | Sessão real, parecer e recibo aceitos pelos validadores; reobservar AC-06 e seguir fechamento/auditoria |

O pacote E8 segue o [procedimento visual](../../sdd/procedures/visual-review.md#fechamento-do-pacote-permitido):
referências compartilhadas são cópias permitidas identificadas por origem, versão e hash,
resolvidas pela coordenação sem conceder acesso ao checkout. O mantenedor seleciona o pacote
e a autoridade; o executor não instala seu próprio emissor. Instalação usa commit identificado
com a r3, não working tree nem `9f1c3c0`, que ainda tem o positivo fixo.

A execução protegida e a sequência de evidência estão no
[guia de retomada real](../../tools/governance/visual-review/README.md#autoridade-e-retomada-real).
Antes de autorização e capacidades externas, continuam possíveis análise, documentação,
preparo local reversível e verificações focadas autorizadas. Não há sessão real, instalação,
publicação ou estimativa de tempo concluídas por este relatório. A auditoria do mantenedor
continua independente da revisão técnica e visual internas.
