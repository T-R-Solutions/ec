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
