# ADR-009 — Retomada de reprovação corrigível

- Data: 2026-12-04
- Estado: aceito no escopo de RETOMADA-REPROVACAO-20261204
- Autoridades: POL-05, POL-06, GOV-02, GOV-03 e GOV-05

## Contexto

REPARO-AUTOMACAO-20261204 r1 registrou bloqueio após REJECTED por quatro BLE001 em
`closure.py`, embora a correção estivesse autorizada e não dependesse de condição externa.
O workflow já exigia retornar à análise; a leitura estrutural permitia registrar terminal sem
representar o impedimento. Converter o texto para candidato concluído antes de avaliá-lo
poderia ocultar esse terminal. Um impedimento verdadeiro de outro AC também não justifica
interromper correções independentes.

## Decisão

Reforçar as etapas 8 e 9 com gate compartilhado por validate, close e begin-revision, aplicado
ao texto original antes da conversão de estado e de qualquer escrita de revisão. Terminais
`incompleta` e `bloqueada` exigem, por pendência obrigatória, tipo (`dependência externa` ou
`autorização ausente`), condição, input atual conferível da camada e retomada. Evidência inválida
é pendência mesmo com APPROVED registrado. Continuar todo trabalho independente corrigível.

Preservar os cinco estados de aceite. Interrupção válida não aprova AC; close só sai 0 para
conclusão aceita. Begin-revision abre com Estado aberta na mesma troca que altera a revisão,
preservando corpos e observações históricas. O formato canônico está no
[procedimento](../../sdd/procedures/evidence-and-closure.md#interrupção-terminal).

Preservar camadas anteriores por lista fechada de identidade, revisão, tamanho e digest em
`terminal_legacy.json`. O digest de r1 exclui somente Estado/Revisão atual globais, mutáveis ao
retomar; os demais bytes são congelados. Não migrar históricos, conceder dispensa por marcador
ausente, data retroativa, novo ID ou nova revisão, nem regenerar a lista para absorver falhas.

## Alternativas

- Só orientar por mensagem: permite repetir a interrupção terminal sem condição verificável.
- Aceitar um único impedimento global: encobre pendências corrigíveis de outros critérios.
- Criar estado de aceite novo ou aprovar bloqueio: mistura autorização, execução e aceitação.
- Exigir migração de todos os históricos: altera material preservado e foge ao escopo.

## Consequências e limites

Novos terminais inválidos falham sem escrita de fechamento ou revisão e apontam retorno à
etapa 2. Reprovação técnica retorna à correção e nova validação com materiais atuais. Bases,
observações e hashes anteriores são preservados; renovar digest não substitui reobservação.

O gate valida estrutura, cobertura e frescor; não autentica texto, condição externa, autor ou
permissão, nem controla o encerramento do modelo fora dos comandos SDD. O verificador precisa
investigar o impedimento declarado. Não há autorização de download, suíte completa, publicação
ou auditoria externa nesta decisão. A auditoria independente do mantenedor permanece separada.

## Gatilho de revisão

Novo comando que permita registrar ou enterrar terminal, mudança na estrutura de camadas ou
evidência de pendência corrigível encoberta exige reavaliar a cobertura do gate e seus testes.
