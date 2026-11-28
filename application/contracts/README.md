# Contrato público da primeira jornada

`pipeline-v1.json` é a fonte de campos e limites do protocolo v1, consumida pelo
frontend e pelo build deste pacote. `src/lib.rs` fornece nomes, request IDs e
codificação sem importar domínios. Server e Agent declaram dependência pública
por path em seus workspaces; não dependem um do outro. O pacote é membro do
workspace Server para usar seus checks e lock, sem um terceiro workspace. Ver [ADR-003](../../docs/decisions/ADR-003-public-journey-contract.md).

Não editar saídas geradas: ficam apenas no OUT_DIR do Cargo. JSON aqui descreve
um protocolo; o YAML continua a configuração desejada canônica. Mudanças de
contrato exigem revisar compatibilidade e os consumidores já implantados.

O descritor também fornece limites da entrada com senha: mínimo de 15 caracteres,
máximo de 1024 bytes, corpo HTTP até 8192 bytes e budgets de tentativas. O novo
`POST /api/v1/session` recebe exatamente `{login,password}` e retorna
`{token,identity,expires}`. GET/DELETE Bearer permanecem compatíveis; a UI deixa
de solicitar token manual. Login corresponde ao nome canônico da identidade.
