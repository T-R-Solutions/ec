# configuration — Edição e publicação de configuração

O domínio implementa o rascunho de `ProjectPipeline ec/v1alpha1` de uma etapa, os modos
YAML/Formulário, validação remota, comparação, publicação e recuperação por recibo.
O [guia frontend](../../../../../../docs/development/frontend.md) descreve o uso, as
permissões e os limites. O modo Visual permanece pendente.

## Responsabilidades e integração

`src/index.ts` é a entrada pública consumida pela composição. Componentes, modelo e store
ficam privados ao domínio; dependências técnicas usam `shared`, sem importar `app` ou
implementações privadas de outros domínios. O guard de fronteiras verifica esses limites.

YAML é canônico. O Formulário recebe os nove campos textuais de `/validation`, conserva o
texto original ao alternar e só substitui o rascunho após candidato validado, comparação e
confirmação explícita. Diagnóstico atual, última projeção válida e alterações preparadas
são estados distintos. Base e snapshot do pedido de publicação pertencem ao store;
edições posteriores não alteram consulta/reenvio do pedido já enviado.

## Verificação e limites

Testes de modelo, store e componente em `src/` usam oráculos e respostas simuladas; não
comprovam persistência real. O harness em `application/integration/tests/e2e/` observa
navegador, Server e PostgreSQL com os contratos reais. Execute comandos focados conforme o
[guia](../../../../../../docs/development/frontend.md#verificação), a partir da raiz do Ec.

A [task do Formulário](../../../../../../sdd/tasks/FORMULARIO-PIPELINE-20261202.md)
registra critérios e resultados próprios. Aceite visual depende de parecer isolado qualificado;
capturas técnicas não o substituem. Não há parser YAML alternativo no navegador nem suporte
adicional de schema, DAG, segredos ou administração de Agents.

[Voltar ao componente](../../../README.md) · [Autoridades](../../../../../../sdd/constitution.md).
