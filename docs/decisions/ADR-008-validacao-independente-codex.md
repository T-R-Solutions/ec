# ADR-008 — Validação independente do Codex e retorno à análise

- Data: 2026-12-04
- Estado: decisão operacional adotada no escopo autorizado e verificação na task
- Task: [VERIFICACAO-INDEPENDENTE-20261204](../../sdd/tasks/VERIFICACAO-INDEPENDENTE-20261204.md)

## Motivo

O aceite Local era feito pela raiz que podia ter implementado a entrega. Na Completa,
contexto distinto não especificava a omissão dos relatos e identidades dos participantes.
Uma lista de ACs satisfeita também podia ocultar parte do pedido sem critério. Devolver uma
reprovação diretamente à execução pulava a análise da causa e da cobertura do pedido.
O gatilho de revisão de rotas e responsabilidades do ADR-007 exige registrar essa mudança.

## Decisão

O [workflow](../../sdd/workflow.md#papel-verificador) passa a reger o aceite por sessão nova
do perfil Codex existente nas duas rotas. A análise é explícita antes do planejamento e
novamente diante de lacunas corrigíveis, incluindo omissões do aceite e evidência inválida.
A coordenação preserva as observações válidas, encaminha o retorno à análise e controla os
gates de evidência e fechamento. O pacote e o canal de retorno do verificador seguem o
contrato canônico, sem copiar política para os TOMLs.

A Local conserva sua estrutura reduzida, com contexto explícito nas novas tasks. Elevação
preserva contexto e evidências, inserindo o campo ausente no legado. Registros antigos não
perdem validade por esta mudança. A [spec](../../sdd/specs/validacao-independente-codex.md)
vincula a capacidade à evidência e a atualização normativa não equivale a observação aprovada.

## Alternativas

- Aceite Local pela raiz: mantém o acoplamento de produção e aceitação.
- Reutilizar verificador com histórico ou apenas trocar o nome do perfil: não fornece outra
  observação sem os relatos anteriores.
- Aprovar somente pelos ACs existentes ou pelos testes relatados: pode omitir parte do pedido.
- Reencaminhar direto ao executor: não reavalia cobertura, causa e plano.
- Criar outro perfil ou duplicar o contrato nos TOMLs: multiplica fontes sem prover isolamento.
- Exigir o novo campo retroativamente: invalida registros anteriores sem nova observação.

## Consequências

Cada rodada tem custo de sessão e verificações próprias. Ausência de contexto adequado,
capacidade ou autorização bloqueia o aceite dependente com retomada explícita. A separação
operacional de contexto não prova sandbox: ferramentas e checkout compartilhados continuam
acessíveis. Conhecimento genérico das regras não significa conhecer a interação ou a
identidade de quem entregou. O gate visual mantém o mecanismo de restrição já exigido.
Os cinco estados, o escopo autorizado, as permissões e a auditoria externa são preservados.

## Gatilho de revisão

Rever se o runtime mudar a herança ou a injeção de contexto, se houver comunicação indevida
entre participantes e verificador, se as rotas ou os campos do registro mudarem, ou se o ciclo
permitir aceite com pedido omitido ou evidência inválida. Mudança para isolamento técnico
exige decisão e demonstração próprias e este ADR não o declara.
