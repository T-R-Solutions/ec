# Núcleo de decisões de layout

Consulte ao criar, reorganizar, refinar ou avaliar uma composição visual. Um
reparo localizado aplica somente decisões afetadas; não exige uma identidade
nova nem o carregamento de todas as skills de frontend.

## Precedência

Entre métodos, use **ui-ux-pro-max → frontend-design da Anthropic → impeccable →
taste e outras referências**. A fonte à esquerda resolve conflitos no mesmo
assunto; as seguintes acrescentam orientação compatível. Essa precedência não
é uma sequência de execução de plugins.

Instruções vigentes, permissões reais, requisitos de produto, contrato visual e
critérios de acessibilidade aplicáveis têm autoridade sobre sugestões dos
catálogos. Preserve escolhas explícitas do brief. Registre conflito material,
regra aplicável e motivo da decisão, sem combinar prescrições incompatíveis.
Por exemplo, animação sugerida pelo taste cede ao movimento reduzido; alertas
contra estilos genéricos não autorizam substituir paleta e fontes fixadas pelo
produto. Conteúdo necessário, foco e recuperação precedem acabamento.

## Base: ui-ux-pro-max

Identifique tarefa principal, público, contexto de uso, plataforma e stack
observada. Distinga direção nova de defeito pontual e inspecione tokens,
componentes e consumidores existentes antes de propor substituições.

Para direção nova, defina um sistema coerente de composição, cores semânticas,
papéis tipográficos, espaçamento, estados e movimento. Reutilize o contrato
global; exceções de página precisam de motivo e escopo. No Ec, DESIGN.md e
tokens existentes ocupam esse papel; não crie um MASTER.md concorrente por
obrigação de um método importado.

Para um defeito ou componente, investigue primeiro o resultado observável
(foco encoberto, rótulo truncado, erro sem associação ao campo), depois o
mecanismo da stack. Não transforme cada reparo em pesquisa de estilo.
Catálogos são recomendações: confira categoria, plataforma e aderência antes de
usar um resultado. Esta adaptação não inclui buscador Python nem datasets
upstream; não relate uma consulta que não ocorreu.

Use a prioridade da fonte para orientar a análise:

| Ordem | Categoria | Pergunta para a interface real |
| --- | --- | --- |
| 1 | Acessibilidade | Conteúdo, nomes, foco, teclado e contraste são utilizáveis? |
| 2 | Interação | A ação é alcançável, responde e permite recuperação? |
| 3 | Desempenho | Assets e conteúdo assíncrono preservam estabilidade e resposta? |
| 4 | Estilo | A linguagem corresponde ao produto e é coerente entre consumidores? |
| 5 | Layout e responsividade | O conteúdo reflui sem perder a tarefa ou esconder controles? |
| 6 | Tipografia e cor | Escala, medida e papéis semânticos sustentam a leitura? |
| 7 | Movimento | Explica mudança e respeita preferências sem bloquear entrada? |
| 8 | Formulários e feedback | Rótulos, pendência, erro e confirmação comunicam o estado real? |
| 9 | Navegação | Localização, retorno e destinos são previsíveis? |
| 10 | Dados e gráficos | Unidades e comparações são compreensíveis sem depender só de cor? |

A ordem organiza atenção; gravidade concreta prevalece na correção. Navegação
que bloqueia uma tarefa é urgente mesmo estando abaixo na tabela.
Separe web de nativo: CSS px, pt e dp não são intercambiáveis. Na web, confira
o critério de tamanho de alvo aplicável e suas exceções; 44×44 para conforto
não transforma 44pt/48dp nativos em requisito WCAG. Não importe safe areas,
haptics ou navegação inferior para desktop por associação.

## Direção específica: frontend-design

Faça o plano visual responder ao assunto e ao conteúdo real. Explicite tarefa
líder, composição, papéis de tipo e cor e densidade em poucas linhas. Compare
alternativas para uma escolha material; para reparo, registre a decisão local.
Antes do código, confronte o plano com o brief: a hierarquia ajuda esta pessoa
a concluir a tarefa? Bordas, números, rótulos e imagens precisam comunicar
relações. Repetir cards ou efeitos requer conteúdo que justifique a repetição.
Familiaridade funcional continua valiosa.

Use títulos informativos e ações cujo nome antecipa o resultado. Preserve o
mesmo verbo no percurso e no feedback. Erros indicam problema e recuperação;
não invente dados, clientes, métricas ou funcionalidades para completar a
composição. Escolha tipografia e proporções deliberadamente dentro do sistema.
Advertências contra estilos saturados não são proibições universais de fontes,
cores ou cards. Concentre expressão onde ela serve ao brief. Movimento deve
responder a uma causa ou orientar atenção; sua redução mantém a UI completa.

## Composição e acabamento: impeccable

Escolha o modo pelo sucesso esperado nesta superfície:

| Modo | Resultado | Consequência para o layout |
| --- | --- | --- |
| Operate | Concluir uma tarefa | Estado, varredura, controles reconhecíveis e densidade útil lideram. |
| Read | Compreender conteúdo | Ordem de leitura, coluna legível e navegação clara lideram. |
| Persuade | Tomar uma decisão | Proposta, evidências verdadeiras e ação organizam a composição. |
| Experience | Explorar o trabalho | O artefato lidera, com acesso e orientação preservados. |

Login e telas de operação do Ec usam Operate; uma página de marketing pode
usar Persuade. O tipo do produto não determina todas as suas superfícies.
Não adicione hero, fotos ou seções de marketing a uma operação para satisfazer
uma referência genérica.

Declare caminho visual principal, agrupamentos, elemento líder e resposta a
conteúdo extremo. Use proximidade antes de caixas adicionais, intervalos da
escala para distinguir grupos e densidade proporcional à frequência e à
complexidade da tarefa. Reflow é estrutural: defina o que quebra, recolhe ou
rola mantendo ordem de leitura e foco. Conteúdo bidimensional pode exigir
rolagem própria; overflow oculto não pode maquiar perda de conteúdo.

No acabamento, classifique a causa: token ausente, implementação avulsa,
incoerência conceitual ou defeito local. Corrija no menor nível responsável e
reobserve consumidores. Refinar conserva identidade e comportamento;
substituir direção visual exige escopo de redesign. Revise o percurso completo
e estados relevantes antes de aperfeiçoar detalhes isolados.

## Referências e consistência: taste e complementos

Use referências reais para calibrar hierarquia, alinhamento e execução. Diga
o que está aprendendo e preserve a identidade do produto. Referência não
autoriza copiar código, imagens ou conteúdo. Registre origem/licença de assets
e diferencie material real de stand-ins.

Reveja coerência de bordas de conteúdo, botões, links, ícones, escala e texto
entre estados e tamanhos. Mostre o assunto real quando a superfície exigir
imagem. Quantidade de fotografias e efeitos depende da tarefa. Não importe
como obrigação seção por tela, ausência de legendas, animação em todo hero,
sorteio de paleta, vedação de violeta ou metas fictícias de conteúdo.

## Verificação e limites

Inspecione a renderização e percorra a tarefa com ferramentas disponíveis do
projeto. Cubra tamanhos estreito, intermediário e amplo, breakpoints afetados,
zoom, conteúdo longo e estados conforme risco real; uma lista fixa de viewports
não prova qualidade universal. Verifique teclado, foco e movimento reduzido
quando afetados. Para condições de captura e limites por camada, consulte
a referência `.codex/skills/frontend-testing/references/visual-capture-evidence.md`
(caminho desde a raiz Ec; em outro consumidor, localize a skill frontend-testing).

Relate condições observadas, conflitos resolvidos e lacunas. Um detector sem
achados não comprova qualidade; captura não comprova interação. Scripts, hooks,
launchers, downloads e gates upstream não integram esta adaptação. Use a política
de verificação do consumidor.

## Fontes observadas

Síntese seletiva em pt-BR, consultada em 15/11/2026:

- [ui-ux-pro-max, b6a7900](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/b6a79003ad2b93c174590a4143a0ddbb2e4574e2/src/ui-ux-pro-max/templates/base): skill-content e quick-reference.
- [frontend-design, 1780c5e](https://github.com/anthropics/skills/blob/1780c5e5a552fd4d1c9d6a7b0cab26b0c2bef064/skills/frontend-design/SKILL.md).
- [impeccable, 2b86d9c](https://github.com/pbakaus/impeccable/tree/2b86d9c07b97d4bed7de23583e1bd1e58dd2baae/plugin/skills/impeccable): entrada e playbooks layout, polish, Operate e Read.
- [taste, f6b7657](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/skills/taste-skill/SKILL.md).
