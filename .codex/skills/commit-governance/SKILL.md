---
name: commit-governance
description: Classify and organize authorized Git commits, inspect staged scope, distinguish labels from commit types, and create explicitly requested tags or releases under the consumer repository policy.
---

# Governança de commits

Use para criar, organizar, verificar ou inspecionar commits e tags quando isso fizer parte
do pedido. Descubra as permissões, convenções, validações e política de publicação do
repositório consumidor antes de stage; esta skill fornece método e não concede autorização.

## Descubra escopo e convenção

1. Confirme a raiz com `git rev-parse --show-toplevel`; diferencie monorepo, repositórios
   aninhados e submódulos. Leia instruções aplicáveis e a convenção local. Não presuma idioma,
   tipos, scopes, esquema de versão, tipo de tag ou uma receita de automação.
2. Observe `git status --short --branch`, `git diff`, `git diff --cached` e untracked/ignored
   pertinentes. Classifique caminhos por autoria atribuível, escopo autorizado, geração,
   sensibilidade, conflito e incerteza. Staging existente não prova autorização.
3. Distinga pedido de commit, tipo de commit, label de issue/PR, tag Git e release publicada.
   Bugfix normalmente corresponde a `fix` numa convenção Conventional Commits; uma label
   remota customizada não muda essa semântica. Inspecione labels reais antes de aplicá-las;
   não invente disponibilidade nem altere configuração remota como efeito de commit local.
4. Agrupe por propósito e dependências, preservando trabalho de outros autores. Um commit
   coerente pode atravessar UI, backend e testes. Resolva a escolha de validação exigida pelo
   consumidor antes de stage; se já houver instrução aplicável do usuário, respeite-a.

## Prepare e confira os bytes

Prefira `git add -- <caminhos>` e confira o diff staged. Inclusão global requer escopo global
explícito e revisão de todo o estado visível; não arraste staging alheio. Conflitos, credenciais,
logs sensíveis e artefatos inseguros exigem resolução antes de incluí-los. Respeite os ignores
mantidos; não force inclusão ou altere hooks para contornar verificações.

Uma execução na working tree não valida automaticamente o índice ou cada commit parcial.
Compare bytes e dependências observados com a árvore proposta. Quando necessário e autorizado,
verifique essa árvore em checkout isolado; sem isso, delimite a evidência à working tree.
Input alterado pode invalidar a verificação dependente. Preserve registros, observações e
hashes anteriores; uma mensagem de commit não comprova aceite.

Use a convenção local para assunto, corpo, mudança incompatível e migração. Não crie commit
vazio, amend, rebase, reset destrutivo ou force-push como efeito incidental do pedido. Após criar,
confira hash, assunto, arquivos e estado residual com `git show --stat --oneline HEAD` e status.

## Tags e publicação

Confirme nome exato, alvo e escopo. Use o HEAD revisado somente se consistente com o pedido.
Inspecione tags existentes, metadados de versão e validação do alvo; não substitua uma tag
existente. Aplique o tipo de tag exigido pelo consumidor e verifique nome, tipo, alvo e mensagem.
Afirme assinatura somente após conferi-la com identidade aprovada.

Criar tag local, publicar tag e criar Release têm efeitos distintos; confirme autorização
para cada efeito. Publique uma ref explícita, evitando flags que incluam tags adicionais.
Diferencie draft, pré-release e final; não publique notas ou mensagens externas sem permissão.

## Entrega

Informe raiz e escopo, verificações executadas/recusadas, hashes e assuntos, tags/alvos,
assinatura e estado de publicação, alterações residuais e bloqueios. URL só é resultado se
criada e conferida. Preserve a distinção entre implementado, verificado e autorizado.
