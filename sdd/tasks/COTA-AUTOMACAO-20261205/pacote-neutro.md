# Pacote neutro de validação — COTA-AUTOMACAO-20261205

Pedido literal — “É a terceira vez que inicio uma task para corrigir os erros. Corrija tudo”. Insumo do pedido é a saída de `scripts/automate.sh run --scope complete`, run Wc1Esbpg, interrompida em agent:coverage por “Cota da disco excedida”, seguida de erro 122 na finalização. A autorização posterior foi “Autorizar a renovação das três bases”, abrangendo Trivy, Grype e OSV para esta verificação.

Escopo autorizado — diagnosticar, reparar armazenamento/finalização e erros verificáveis da automação, rodar testes e execução canônica --scope complete. Downloads adicionais, manutenção central, commit/tag/push/publicação exigem autorização própria. Preservar alterações preexistentes e evidências históricas. Gates, limiares e exigências de frescor vigentes são oráculos.

Autoridades — AGENTS.md, sdd/constitution.md, sdd/workflow.md (papel-verificador), sdd/project.md, scripts/README.md e docs/development/local-artifacts.md. Leia software-testing e skills pertinentes ao material inspecionado.

### 4 - Critérios de Aceitação

- AC-01: A interrupção e o acúmulo dos runs estão ligados a causas observadas, com recuperação conservando os dados | método: inspeção dos logs, inventário dos diretórios preservados e observação do filesystem | esperado: diagnóstico distingue cota do usuário, espaço disponível e efeitos na finalização.
- AC-02: Temporários volumosos usam diretório privado no filesystem do projeto, mantendo lock cooperativo e rejeitando caminhos inválidos | método: testes de criação, concorrência, symlink, ownership e contenção de limpeza | esperado: exit 0 nos testes, exclusão mútua preservada e nenhum diretório externo removido.
- AC-03: Falha de escrita ou de serviço na finalização mantém tentativas independentes de limpeza e publicação, com erro observável | método: testes de regressão do supervisor e finalizador, incluindo falha de persistência de metadados | esperado: exit 2 sem aprovação indevida, limpeza normal descarta somente o run e logs preservam o resultado observado.
- AC-04: A execução atual de `--scope complete` atinge todos os checks e finalização com aprovação | método: execução do comando de AGENTS.md pela raiz e inspeção dos recibos nativos, estabilidade de entradas e limpeza | esperado: exit 0, complete=true, zero resultados error/blocked/findings, sem alterações de inputs durante o run.
- AC-05: Documentação e delta da entrega refletem o comportamento verificado e preservam os arquivos preexistentes | método: confronto com preimages, revisão dos guias e checks de governança aplicáveis | esperado: documentação consistente, nenhuma sobrescrita alheia e checks aplicáveis exit 0.


## Requisitos

- REQ-01: Registrar causa verificável do EDQUOT, distinguindo cota do usuário, espaço global e runs órfãos.
- REQ-02: Manter builds, cobertura, snapshots, caches e capturas em workspace privado no filesystem do projeto, com lock cooperativo estável e rejeição de symlink, proprietário ou identidade incompatível.
- REQ-03: Tentar restauração de serviços e publicação mesmo após falha de escrita; devolver exit 2 sem aprovação indevida. Exportação bem-sucedida remove o run próprio; exportação malsucedida conserva-o para recuperação.
- REQ-04: Concluir a execução `--scope complete` autorizada sobre entradas finais, com exit 0 e resultados aprovados.
- REQ-05: Atualizar contratos operacionais e preservar mudanças preexistentes.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

## Materiais

- Código e testes atuais do runner em scripts/local-state.py, scripts/stacks/ec/runtime.sh, scripts/tests/test_local_state.py e scripts/tests/test_shell.py. Consumidores relevantes em scripts/stacks/ec/reports/summarize.sh e tools/quality/prepare_automation.py.
- Guias atuais em scripts/README.md e docs/development/local-artifacts.md.
- Bases de comparação de código em .local/cota-preimages-20261205/ e manifesto de hashes em sdd/tasks/COTA-AUTOMACAO-20261205/preimages-manifest.json.
- Log original byte-preservado em sdd/tasks/COTA-AUTOMACAO-20261205/original-agent-coverage.stderr.log e observações de armazenamento em storage-current.json e recuperacao.json do mesmo diretório.
- Resultados nativos da execução final serão informados no encaminhamento da sessão.

Impacto declarado de layout — não, a superfície alterada é supervisão CLI/armazenamento e documentação. Confronte com a entrega real.

Execute verificações próprias e inspecione consumidores, invariantes e falhas. Não leia a task integral, relatos de implementação, conversas ou pareceres anteriores. Não edite código, critérios ou registro. Devolva ao chamador observação por AC, método, inputs/papéis, resultado, estado, comandos/exits, lacunas e limites do contexto. Independência operacional e de contexto, sem alegar isolamento técnico.
