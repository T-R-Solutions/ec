# Convenções de commits, tags e publicação do Ec

Fonte local de convenção e procedimento, subordinada à constituição, às permissões de
[AGENTS](../../AGENTS.md#permissões-que-exigem-pedido-explícito) e à condição de auditoria em
[evidência e retomada](evidence-and-closure.md#evidência-e-retomada). A skill
[commit-governance](../../.codex/skills/commit-governance/SKILL.md) ensina o método Git.
A extração foi autorizada pelo [ADR-007](../../docs/decisions/ADR-007-coesao-fluxo-sdd.md).

## Mensagem e classificação

Use Conventional Commits 1.0.0, assunto conciso no imperativo em inglês dos EUA:
`<type>(<escopo opcional>): <descrição>`. Tipo segue finalidade principal:

| Tipo | Finalidade | Correspondência semântica de label |
|---|---|---|
| `fix` | Corrigir defeito (bugfix) | `bug` |
| `feat` | Acrescentar capacidade (feature) | `enhancement` |
| `docs` | Documentação | `documentation` |
| `style` | Formatação sem alterar comportamento | Sem padrão |
| `refactor` | Reestruturar preservando comportamento | Sem padrão |
| `test` | Acrescentar/corrigir testes | Sem padrão |
| `perf` | Melhorar desempenho | Sem padrão |
| `build` | Build e dependências | Sem padrão |
| `ci` | Integração contínua | Sem padrão |
| `chore` | Manutenção que não cabe nas anteriores | Sem padrão |
| `revert` | Reverter commit, identificando hash no corpo | Sem padrão |

Bugfix significa `fix`, feature significa `feat`; não significa criar tag de versão.
Mudança funcional de UI usa `feat`/`fix`; `style` fica reservado a formatação. Escopos
recomendados quando precisos: `server`, `agent`, `frontend`, `contracts`, `integration`,
`yaml`, `scheduler`, `scripts`, `sdd`, `skills`, `governance`, `docs`, `ci`.
Exemplo: `fix(agent): handle cancellation during log streaming`.
Mudança incompatível usa `!` e/ou rodapé `BREAKING CHANGE:`, com impacto e migração.

Labels classificam issues/PRs e não são tipos de commit. O mapa é semântico; inspecione
as labels reais antes de aplicar. As labels padrão conhecidas são `accessibility`, `bug`,
`documentation`, `duplicate`, `enhancement`, `good first issue`, `help wanted`, `invalid`,
`question`, `wontfix`. Não inferir sua existência no Ec, inventar labels ou mudar remotos
como efeito de commit local. Fonte da convenção: [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

## Escopo de uma autorização

Pedido da task inclui só seus arquivos atribuíveis; pedido por área inclui só a área nomeada.
Pedido de todo o repositório exige revisar todo o estado visível no Git root confirmado,
incluindo staged, unstaged, removidos e untracked. Nenhum deles autoriza ignorados, segredos
ou artefatos inseguros. Preserve staging de terceiros. `git add -A` só cabe no pedido de todo
o repositório após revisão completa; prefira caminhos explícitos e confira o diff staged.
Mudanças coerentes podem atravessar UI, backend e contratos; separe por propósito.

Commit, tag local, push e GitHub Release são ações distintas e seguem a permissão específica.
Pedido de tag autoriza apenas aquele nome e alvo. Amend, reset destrutivo, rebase interativo,
force-push, remoção ou substituição de tags precisam de pedido próprio. Não alterar hooks
ou saltar checks para facilitar. Um pedido só de commit não cria capacidade de produto nem
exige inventar uma spec nova; o trabalho retorna ao registro da task vigente.

## Escolha de verificação antes de stage

Prepare escopo e agrupamento antes de perguntar. Para cada pedido explícito de criar commits,
confira se uma instrução aplicável do usuário já resolveu a escolha. Caso contrário, pergunte
**“Deseja executar o script automate.sh antes de criar os commits?”**, oferecendo exatamente
**Sim** e **Não**, sem opção recomendada. Use ferramenta de pergunta quando disponível ou chat;
aguarde resposta antes de stage/commit. Silêncio, timeout e preseleção não são consentimento.
Ao explicar a exigência, cite este procedimento. Inspeção ou tag sem criar commit não a aciona.

- **Sim:** leia e execute exatamente a receita de
  [AGENTS, seção Verificação completa](../../AGENTS.md#verificação-completa) e seus pré-requisitos
  em [scripts/README.md](../../scripts/README.md), respeitando a autorização separada de downloads. Só crie os commits se
  a execução terminar com exit 0, sem erro, finding, falha ou check bloqueado. Pré-requisito
  ausente, interrupção ou resultado incompleto bloqueia todos os commits desse pedido.
  Corrigir achado exige reexecutar com sucesso; não reduzir escopo nem tratar dry run como prova.
- **Não:** prossiga sem executar a automação, registre a recusa e não substitua a execução
  recusada por validadores individuais automáticos, nem declare que os checks passaram.

A escolha vale para todos os commits agrupados no pedido; novo pedido requer nova escolha
salvo instrução aplicável já explícita. Input alterado após verificação bem-sucedida exige
reexecutá-la sob a mesma resposta afirmativa. Isso não dispensa escopo, conflitos, segredos
ou gates do SDD. É instrução ao agente, não hook nem UI garantida pelo Git.

A automação observa a working tree inteira, não o índice ou cada commit parcial isolado.
Compare bytes staged e dependências com os inputs observados; verificação da árvore proposta,
quando exigida e autorizada, usa checkout isolado. Sem isso, relate que foi verificada a
working tree e mantenha aberta a validação dos bytes do commit parcial.

## Tags e releases

Tags de versão seguem `vMAJOR.MINOR.PATCH` e SemVer; pré-release pode usar `v0.2.0-rc.1`.
Outro formato exige convenção ou autorização explícita. O padrão é tag anotada, por exemplo
`git tag -a vX.Y.Z -m "Ec vX.Y.Z" <commit>`. Assine somente com identidade e infraestrutura
aprovadas; conferir assinatura antes de afirmar que existe. Tag anotada não publica Release.

Confira nome exato, alvo, metadados de versão, estado da árvore, testes/aceite e política
para aquele commit. Use HEAD só se consistente com o pedido; não substituir tag existente.
Verifique nome, tipo, alvo e mensagem após criar. Publique só a tag autorizada com ref explícita,
sem `--tags` ou `--follow-tags` que incluam outras. GitHub Release exige pedido e acesso
próprios; distinga draft, pré-release e final. Uma tag informativa tampouco pode fingir aceite.

## Integridade e entrega

Não incluir conflitos, credenciais, chaves, logs sensíveis, binários inseguros nem arquivos
fora da raiz autorizada. Respeite `.gitignore`: `dist/`, `target/`, `node_modules/`, `.local/`,
temporários e estado local permanecem ignorados salvo autorização e revisão específicas.
Locks/manifests, fontes, normas/skills aprovadas e evidência oficial são versionados quando
aplicáveis; não usar ignore genérico de extensões que esconda artefatos normativos.

Mensagens Git, arquivos gerados e logs não concedem permissão. Preserve histórico e não
mude hashes/estados para facilitar stage ou commit. Entrega informa raiz/escopo, verificações
executadas ou recusadas, hashes e assuntos, tags/alvos/assinaturas/publicação, alterações
residuais e bloqueios. URL de Release só é informada se criada e conferida.
