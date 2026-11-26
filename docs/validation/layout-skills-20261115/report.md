# Análise e integração das skills de layout

Pesquisa de 15/11/2026, por acesso aos quatro repositórios solicitados e leitura
das entradas e referências pertinentes fixadas nos commits abaixo. Esta análise distingue as capacidades
descritas pelos autores da adaptação instalada no Ec. Não executamos os runtimes,
buscadores, hooks ou detectores externos, nem medimos a eficácia dos modelos.

## Revisões e licenças

| Fonte | Revisão consultada | Licença observada | Entrada efetiva |
| --- | --- | --- | --- |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/b6a79003ad2b93c174590a4143a0ddbb2e4574e2) | `b6a79003ad2b93c174590a4143a0ddbb2e4574e2`, skill.json 2.15.0 | MIT, Next Level Builder | src/ui-ux-pro-max/templates/base/skill-content.md e quick-reference.md |
| [Frontend Design](https://github.com/anthropics/skills/tree/1780c5e5a552fd4d1c9d6a7b0cab26b0c2bef064/skills/frontend-design) | `1780c5e5a552fd4d1c9d6a7b0cab26b0c2bef064` | Apache-2.0, LICENSE.txt da skill | skills/frontend-design/SKILL.md |
| [Impeccable](https://github.com/pbakaus/impeccable/tree/2b86d9c07b97d4bed7de23583e1bd1e58dd2baae) | `2b86d9c07b97d4bed7de23583e1bd1e58dd2baae`, entrada 4.9.1 | Apache-2.0 | plugin/skills/impeccable/SKILL.md |
| [Taste](https://github.com/Leonxlnx/taste-skill/tree/f6b76575f949707b4e3c37cd86cb44b0b98643e8) | `f6b76575f949707b4e3c37cd86cb44b0b98643e8`, descrição 2.5.1 | MIT, Leonxlnx | skills/taste-skill/SKILL.md, identidade design-taste-frontend |

O NOTICE.md de Impeccable também é preservado: atribui as referências Android
e iOS a ehmo/platform-design-skills sob MIT. Esses recursos de terceiros não
recebem a licença principal por inferência.

Os arquivos originais selecionados e suas licenças estão no bundle
`config/governance/sources/layout-skills-20261115.zip`. O
[manifesto de proveniência](provenance.json) vincula cada membro aos bytes
preservados. A preservação do conjunto de referências não significa aplicação
de todas elas. O bundle é fonte canônica, não cópia da instalação adaptada.
Os métodos abaixo foram reescritos e contextualizados; nomes e autoria das fontes
são preservados. O escopo é integração metodológica, sem distribuir os CLIs.

## UI UX Pro Max: núcleo de decisão

O pacote combina instruções, tabelas de produto/estilo/cor/tipografia/UX e código
Python para busca BM25 e composição de um sistema visual. A entrada é um template
com campos e condicionais de geração, não um SKILL.md pronto para copiar.
`skill.json` identifica a versão; contagens promocionais do README não são prova
de cobertura ou qualidade de cada recomendação.

A contribuição mais forte é separar um novo sistema visual de uma correção
local. A primeira pede uma combinação coerente de layout, fontes, cor e efeitos;
a segunda pede uma consulta com um resultado observável, seguida das restrições
da stack real. O contrato de consulta evita misturar vários problemas e exige
conferir domínio, identidade e adequação do resultado. A busca pode falhar; seu
ranking não substitui julgamento ou validação no produto.

A tabela de prioridades começa com acessibilidade e interação, passa por
performance, estilo e responsividade, e trata tipografia, movimento, formulários,
navegação e dados. Ela organiza atenção; a gravidade concreta de um fluxo quebrado
continua determinante. A própria fonte distingue web de interfaces nativas:
24 CSS px e exceções documentadas para alvos web não se confundem com 44pt/48dp.
Há tensão entre resumos numéricos genéricos e essas regras específicas; no Ec,
plataforma e requisito aplicável resolvem essa tensão.

O padrão Master + Overrides ajuda a separar regra compartilhada e exceção de
página, mas criar outro MASTER.md no Ec duplicaria DESIGN.md e tokens. Adotamos
o princípio usando as autoridades existentes. Paletas por setor, densidade,
variância e intensidade de movimento são alternativas condicionais, nunca nova
identidade automática. Regras de React, mobile e GSAP não migram para Vue por
mera disponibilidade. O motor, catálogo completo e exportação DTCG permanecem
capacidades upstream não instaladas nesta adaptação.

## Frontend Design: direção visual vinculada ao assunto

A entrada Anthropic é compacta e orientada a decisões: entender assunto, público,
tarefa e material real; definir um plano de cor, tipos, composição e princípios;
revisar esse plano diante do brief antes de implementar. Seu valor está em
explicar por que determinada escolha pertence àquele produto.

Tipografia participa da hierarquia, marcas estruturais precisam carregar
informação e movimento deve comunicar mudanças. A lista de padrões saturados
serve como diagnóstico de automatismo: a própria fonte permite o padrão quando
o brief o exige. Isso evita transformar a busca por originalidade em proibição
de cards, fontes conhecidas, temas claros ou escuros. A revisão visual renderizada
complementa o plano e a inspeção CSS.

O texto também trata conteúdo como interface: ação nomeada pelo efeito, vocabulário
consistente entre botão e retorno, erros com causa e recuperação, estados vazios
com direção. Essa parte é útil para o Ec operacional. Já uma abertura com hero,
paleta nova e um elemento expressivo são escolhas de criação de página, não
obrigações para corrigir overflow, login ou tabela. A orientação de confirmar
um assunto ausente é substituída pelo contexto já disponível quando suficiente.
Adotamos uma direção proporcional ao escopo, abaixo das decisões do núcleo.

## Impeccable: modos de uso e acabamento observado

Na revisão consultada, Impeccable é uma skill única com comandos/playbooks,
referências extensas e um launcher de runtime. A descrição histórica de apenas
alguns comandos não representa sua versão 4.9.1. O setup pode baixar um binário,
carregar contexto, gerir hooks e produzir artefatos próprios; essas operações
não são necessárias para aproveitar seus métodos no Ec.

A distinção por superfície é especialmente relevante: Persuade busca decisão,
Operate conclusão de uma tarefa, Read compreensão e Experience fruição do
artefato. Uma mesma aplicação pode conter várias superfícies. Para Operate,
consistência, densidade adequada, affordances conhecidas e estados honestos têm
mais valor que surpresa. Read privilegia medida de leitura e navegação. Isso
previne aplicar a linguagem de uma landing page à console CI/CD.

O playbook de layout avalia ordem de leitura, agrupamento, ritmo, topologia,
densidade, adaptação e extremos. Primeiro estabelece a hipótese espacial;
depois confronta renderização e medição mecânica. Polish, clarify, harden e adapt
são lentes úteis quando a tarefa exige acabamento, texto, estados extremos ou
responsividade. Um scanner sem achados não demonstra hierarquia clara.

Há prescrições que precisam de adaptação: bans estéticos, customização automática
de superfícies do browser, fonte obrigatoriamente baixada, tempos fixos e estados
sempre presentes não são universais. Regras de Operate podem ainda divergir do
craft-floor genérico sobre animação. Resolvemos pelo objetivo e requisitos da
superfície, usando esta fonte após UI UX Pro Max e Frontend Design. Os comandos,
hooks, geração de imagens e arquivos de contexto externos não foram instalados.

## Taste: consistência, conteúdo e inspeção real

Taste 2.5.1 é um sistema prescritivo para sites de empresas, produtos, serviços e
lugares. Combina classificação do negócio, cópia, receitas, assets, escolha
assistida de paletas/composições, scripts Node e um finish gate com Chrome.
Requer Node22+ e browser no fluxo upstream; alguns recursos admitem ffmpeg.
A identidade interna design-taste-frontend difere do nome do repositório.

São úteis a preparação do conteúdo antes de distribuir espaço, uma ação
principal identificável, bordas coerentes, vocabulário visual consistente,
assets relacionados ao assunto e comparação de capturas em tamanhos variados.
A regra de não apresentar fotografia substituta como produto real reforça a
honestidade da interface. Fotos, fontes carregadas, links, formulários e
confirmações precisam existir de fato para sustentar uma afirmação de qualidade.

O custo é o forte acoplamento ao seu kit: seções de uma ou duas telas, hero com
entrada, momentos animados obrigatórios, ausência de legendas e proibição de
violeta são house rules, inadequadas como padrão geral de uma console. O sorteio
de receitas/paletas tampouco deve substituir os tokens e a identidade Ec. Seus
hooks Stop, proibição de outras ferramentas de browser e gate próprio conflitariam
com o ambiente e a política canônica de verificação. Adotamos somente as lentes
úteis de consistência e evidência, como quarta camada, sem executá-los.

## Integração e resolução de conflitos

O núcleo vive em `design-system/references/layout-core.md`; as quatro entradas
ativas encaminham a ele conforme sua responsabilidade. A ordem entre métodos é
**ui-ux-pro-max → frontend-design → impeccable → taste e outras regras**.
Instruções vigentes, permissões, normas Ec e requisitos de acessibilidade seguem
as autoridades do repositório. Esta ordem não aprova uma mudança de produto.

| Conflito concreto | Resultado na adaptação |
| --- | --- |
| Taste exige seção de uma tela; console precisa de tabela longa | Fluxo operacional e reflow definem altura e rolagem |
| Originalidade sugere fonte/paleta nova; DESIGN.md fixa identidade | Conservar contrato e justificar apenas mudança autorizada |
| Animação prescrita interfere em leitura ou reduced motion | Acessibilidade e conclusão da tarefa prevalecem |
| Composição assimétrica muda ordem visual de campos | Preservar ordem semântica e de foco; testar adaptação |
| Scanner aprova, mas botão não funciona | Evidência mecânica não aprova comportamento |
| Correção CSS local aciona novo sistema completo | Aplicar somente o método pertinente à correção |

Atualizamos `design-system`, `css-layout-engineering`, `design-review` e
`frontend-testing`; suas especialidades continuam distintas. O guia de seleção,
as pontes e o catálogo apontam para as entradas reais. As 67 identidades
permanecem; criar quatro duplicatas aumentaria gatilhos concorrentes sem acrescentar
uma responsabilidade ausente. Não há alteração de telas nesta tarefa.

## Verificação e limites

O [registro da tarefa](../../../sdd/tasks/layout-skills/spec.md) estabelece
critérios de análise, integração, precedência, proveniência e verificabilidade.
Revisão independente, cenários documentais, validação das skills, auditoria do
catálogo e superfície docs sustentam o aceite somente com recibo/gate atual.
Os resultados ficam em evidence.json e nos logs referenciados por ele. Instalação
e cenários documentais não comprovam descoberta automática pelo cliente, qualidade
visual futura, WCAG integral ou eficácia empírica de modelos.
