# Reobservação — consumidor da receita completa

Data: 2026-12-01. Contexto independente `/root/coesao/verificacao`.
Escopo solicitado: somente os deltas de `sdd/procedures/commits.md` e
`tools/governance/tests/test_complete_recipe.py`, após a declaração canônica
encontrar cinco testes que ainda esperavam a política local na skill.
O `parecer-final.md` e seus logs anteriores foram preservados.

| AC | Método | Material | Oráculo | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | Inspeção do ramo Sim e das condições preservadas; conferir links e executar oito testes da receita | `sdd/procedures/commits.md` | REQ-01/D-01; receita e permissões de AGENTS; guia scripts/README; `test_complete_recipe.py`; ac01-reobservacao-links.log | Política local continua no procedimento; ramo Sim aponta por links relativos para a seção exata de AGENTS e o guia; preserva autorização separada de downloads, sucesso exit 0 sem findings/falhas/bloqueios e bloqueio de todos os commits do pedido quando faltar pré-requisito ou execução | APPROVED |
| AC-02 | Comparar o consumidor anterior/atual e executar testes de controle/contraprova | `tools/governance/tests/test_complete_recipe.py` e `sdd/procedures/commits.md` | REQ-02/D-02; contrato anterior do teste na base; AGENTS como fonte única da receita; oito testes e ac01-reobservacao-recipe.log | Cinco casos originais mantidos; três novos rejeitam receita copiada ao procedimento, seção errada de AGENTS e retirada do link do guia. Leitura por shlex e env/argv completos continuam exigidos; procura de segundos donos agora também cobre procedimentos. Nenhuma redução de contrato identificada | APPROVED |

O checker passa a procurar o ramo Sim na autoridade local que recebeu a política.
A identificação das fontes usa destino e fragmento resolvidos dos links, em vez de
depender de palavras soltas. O comando continua com um único dono em AGENTS: env
exatamente TOOLBOX_BIN absoluto e TOOLBOX_SELINUX_LABEL=shared, argv exatamente
`bash scripts/automate.sh run --scope complete`. O conteúdo é analisado, nunca executado.

As permissões para commit, a escolha Sim/Não sem recomendação, a espera por resposta,
a recusa de consentimento por silêncio/timeout e a distinção entre working tree e
índice continuam presentes. O delta do procedimento acrescenta links explícitos;
não muda as condições materiais de autorização ou sucesso. Os demais ACs e a CLI
não foram alterados por estes deltas.

Comandos executados da raiz Ec:

- `python3 -B -m unittest discover -s tools/governance/tests -p test_complete_recipe.py -v`: exit 0, oito testes; log `ac01-reobservacao-recipe.log` neste diretório.
- Sonda Python stdlib somente leitura sobre links/âncoras e guardas do ramo Sim: exit 0, seis links locais conferidos; `ac01-reobservacao-links.log`. Destinos exigidos existem e seus fragmentos correspondem aos títulos.
- `git diff --check -- tools/governance/tests/test_complete_recipe.py sdd/procedures/commits.md`: exit 0.

Skills de método permanecem as já lidas e registradas no parecer anterior:
software-testing e technical-documentation. Não houve alteração de implementação,
critérios, registro ou inputs previamente hasheados; somente este parecer e dois
logs novos. Não houve execução da receita completa, runner global, rede, download,
stage, commit ou publicação. O escritor exclusivo deve registrar novos inputs e a
substituição da observação dependente sem renovar seus digests antigos.
