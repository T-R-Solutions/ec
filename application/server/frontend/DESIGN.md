# Ec — contrato visual da entrada e área autenticada

Refatoração de 16/11/2026: login autônomo com foco no acesso ao Ec Server.
Assinatura definitiva ec (Trilha + Nexo) integrada ao painel central de acesso, com fundo contínuo. A composição usa o modo Operate de design-system e layout-core.

## Marca integrada — 16/11/2026

Assinatura vetorial definitiva em `public/brand/`, copiada sem alteração dos assets
fornecidos pelo usuário. `provenance.json` registra origens e hashes. Canvas de
160 × 60 px com respiro externo mínimo de 12,5 px (20 unidades do master 256 × 96),
assegurado pelo padding do painel e separação vertical,
variante apropriada para os temas claro e escuro. Imagem acessível com nome ec;
sem descritor repetido. Nexo ocupa os favicons.

Doca foi inspecionado; seu uso mínimo de 128 px e superfície clara acrescentariam
altura e um segundo foco à entrada compacta. A composição de acesso usa a
assinatura e reserva o personagem para contextos de comunicação/documentação.
A aplicação distribuída não depende da pasta `.inputs/assets/`.

## Identidade e composição

Tokens canônicos em `src/shared/ui/tokens.css` preservados. IBM Plex Sans para
títulos, campos e ações, com Arial/Helvetica/sans-serif como fallbacks;
IBM Plex Mono permanece disponível para conteúdo técnico. Nenhuma fonte baixada;
família declarada não comprova IBM Plex instalada.

Painel até 25rem com padding de 2rem, marca e título centralizados; rótulos e campos alinhados à esquerda. Título “Acessar sua conta”, campos com 1,25rem entre grupos e CTA de
largura total. Ajuda objetiva abaixo da ação; sem slogan, rodapé de marca ou
promessa de duração/isolamento de sessão. Foco de 2px com offset de 2px apenas
na entrada. Feedback ocupa uma célula Grid cuja altura é dimensionada por todas as mensagens
reais do consumidor (`feedback.ts`). O sizer invisível e `aria-hidden` conserva
a maior altura na largura/escala atuais; somente a camada ativa é anunciada.
Nenhuma distância muda ao alternar erro, vazio, pendência, aviso ou saída nesse
conjunto finito. Textos futuros devem integrar a mesma fonte e ser reobservados.
O rótulo “Entrando…” e o status textual comunicam a pendência sem spinner
em todos os tamanhos, evitando sobreposição sob ampliação de texto.

## Referências

TeamCity fornecido pelo usuário orienta foco e simplicidade; a coleção
[Muzli](https://muz.li/inspiration/login-screen/) orienta hierarquia compacta.
Ec mantém marca, conteúdo e paleta próprios. Assets de marca locais, sem marketing ou
indicadores operacionais sem autenticação. Não adicionar remember-me/SSO sem contrato.

## Estados e comportamento

Usuário usa autocomplete `username`; senha usa `current-password`. Controle
Mostrar/Ocultar senha tem nome acessível e estado pressionado. Credenciais seguem
no corpo de POST `/api/v1/session` `{login,password}`; resposta com token,
identidade e validade inicia o cliente Bearer existente. O segredo é limpo no
envio e não vai a URL, DOM de confirmação ou storages. Usuário permanece para
nova tentativa. Erro de credenciais é genérico; rede e excesso de tentativas
orientam recuperação; falhas de rede e limitação de tentativas não invalidam
as credenciais visualmente. A espera de 429 não inventa duração. Estado pendente bloqueia duplicação e campos. A área autenticada
mostra identidade/validade no menu do usuário e permite revogação; revalida a cada 30s e ao retomar
foco. Expiração conhecida ou 401 limpa o contexto, e falha de conexão mostra
confirmação desatualizada. Falha de revogação distingue saída local e confirmação
remota ausente. Acesso e senha são administrados fora desta tela.

## Reflow e evidência

Foco visível, skip link, espaço mínimo de feedback, quebra de textos, reduced-motion e
forced-colors preservados. A confirmação de sessão passa a integrar a barra superior da home.
Capturas/testes não certificam WCAG integral nem autenticação real.
Refinamento atual: `sdd/tasks/login-alignment-stability/`. Os registros
`login-focused` e `login-brand-assets` conservam observações das versões anteriores.
Política: `docs/development/task-verification.md`.


## Tela inicial autenticada — 16/11/2026

Home em modo Operate: navegação global à esquerda, barra superior com opções
pessoais/configurações e lista de projetos como ponto focal. Sidebar distingue
áreas disponíveis de destinos ainda não implementados. Busca filtra projetos
já autorizados pelo Server. Contagens refletem dados recebidos.

Projetos ativos precedem inativos em seções independentes recolhíveis por teclado.
O campo administrativo `active` vem do Server; não deriva de revisão ou execução
e não significa que jobs estejam pausados. Carregamento, erro com repetição e
vazio mantêm o contexto. Saída/expiração descartam dados de projeto.

TeamCity Sakura orienta listas e divulgação progressiva; GitLab orienta separação
entre navegação e ações pessoais no topo. Marca, tokens, fontes e conteúdo são Ec.
Temas claro/escuro e reflow conservam controles. Sem métricas fictícias ou novos
fluxos de criação/publicação. Contratos e evidências: `sdd/tasks/post-login-home/`.


## Jornada de projeto, YAML e execuções — 02/12/2026

As rotas hash compartilham a home como shell: sidebar e barra superior mantêm
identidade, sessão e preferências da aba. Breadcrumb e abas nativas levam à visão
geral, configuração e execuções; Back/Forward recuperam o contexto, e o título
recebe foco ao entrar no projeto ou mudar de seção. O skip link continua sendo
âncora de foco e conserva a rota atual.

Modo Operate: projeto lidera nome e ponteiros publicada/efetiva; YAML lidera o
rascunho e sua base; execução lidera estado observado e revisão imutável. Ações
ficam próximas ao texto/estado que afetam. Estado textual acompanha cores dos
tokens, com conteúdo técnico em Mono e quebra de hashes/caminhos. Tabs e ações
refluem; editor e logs têm rolagem própria, mantendo os controles no fluxo.

O editor nativo preserva a string da revisão e oferece validação remota. A vista
somente de leitura apresenta realce lexical de chave/comentário e números de
linha; o seletor de campos ausentes insere uma chave por ação explícita. Schema e
campos vêm do contrato v1. Diagnóstico aponta mensagem e localização recebidas.
Comparação por posição mostra base/remota e rascunho com sinais −/+, sem merge
automático; não é um algoritmo de diff mínimo nem um parser YAML local. Histórico
consulta revisões publicadas por número sem substituir o rascunho. Preview mostra
a projeção do texto validado; referências e permissões ainda são decididas na
publicação. O autocomplete fica limitado à inserção explícita de chaves; não há
completação contextual de valores nem editor de código de terceiros.

Publicação e submissão conservam snapshot do pedido enviado, independente das
edições atuais. Resposta perdida mantém confirmação pendente com consulta de
recibo/reenvio do mesmo ID. Conflito mantém texto e exige escolha de base e nova
validação. Recibo confirma publicação ou execução; só a consulta do Server informa
os ponteiros. Nenhum clique declara aplicação efetiva.

Execuções exibem lista, tentativas, agente, lease e logs da etapa 1 com sequência e
canal. Estados literais vêm do Server. Atualização é sequencial, com limpeza ao
navegar/sair; falha de consulta informa observação desatualizada. Staging,
truncamento, erro de artefato e saída ainda ausente têm mensagens distintas.
Download requer recibo de upload e verificação de sequência/tamanho/SHA-256. URLs
de Blob são revogadas ao trocar contexto. Cancelamento/retry e os modos de edição
Formulário/Visual não integram este incremento.

O gate AC-07 continua dependente do revisor isolado qualificado e sua autoridade
protegida. Testes e capturas técnicas não substituem esse parecer nem certificam
WCAG integral ou leitura por tecnologia assistiva.


## Formulário de pipeline — 02/12/2026

A configuração inicia em YAML e oferece os modos por botões nativos com estado pressionado.
O Formulário apresenta os nove campos do contrato; identidade do recurso fica somente de
leitura, valores editáveis conservam seu tipo textual. Rótulos e ajuda identificam os
campos e o estado da projeção. YAML inválido e última projeção válida são identificados
separadamente; não se oferece substituição silenciosa do texto inválido.

A comparação apresenta original e candidato antes da ação **Aplicar ao rascunho**, com
aviso explícito sobre comentários, aspas e quebras CRLF. **Cancelar alteração** conserva a
fonte. Textos técnicos quebram linhas preservando espaços e têm rolagem local quando
necessária; controles permanecem no fluxo e usam os tokens e foco existentes. Validação,
aplicação local e publicação são ações e estados distintos.

O AC-06 de FORMULARIO-PIPELINE-20261202 cobre essas superfícies e estados. Seu aceite visual
permanece bloqueado até parecer isolado qualificado; observações técnicas não certificam
WCAG integral, leitor de tela ou zoom nativo.
