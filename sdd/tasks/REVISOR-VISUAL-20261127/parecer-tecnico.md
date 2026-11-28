# Parecer técnico independente

Origem: retorno do agente `verify`, em contexto independente do implementador. Integrado pelo escritor único. Não é parecer de revisor visual isolado nem auditoria externa.

| AC | Estado | Método e observação |
|---|---|---|
| AC-01 | APPROVED | Comparação independente contra trecho de git show 5a5475a:sdd/workflow.md: 4.606 bytes iguais; cópias anteriores dos validadores iguais; baseline.json e registro indicam new exit0/data real 2026-11-28. |
| AC-02 | REJECTED | Inspeção baseline/mapa/workflow/skill: mapa cobre blocos, mas transferência real para skill não ocorreu. |
| AC-03 | UNVERIFIED | Diff da skill vazio; zero ocorrências não demonstra migração genérica ausente. |
| AC-04 | REJECTED | Limiar e quatro estados preservados; níveis ainda definidos no workflow, não na skill exigida. |
| AC-05 | APPROVED | Sete testes de decisão e inspeção adicional dos seis eixos de configuração passaram; simulação distingue shell de sessão. |
| AC-06 | UNVERIFIED | Adaptador, sessão real e autoridade não provisionados; review exit1 recusa supervisor editável. Nenhuma sessão real observada. |
| AC-07 | APPROVED | Docker real: contraprova lê SENTINELA_DESCARTAVEL, checkout FAIL, exit1 e nenhuma emissão; cobre shell, não sessão. |
| AC-08 | APPROVED | Dois CLIs: fixture assinada válida aceita, demais casos rejeitados; assinatura/chaves descartáveis e boundary instalado injetado só no harness. |
| AC-09 | APPROVED | Seis contraprovas exigidas aceitas por ambos validadores anteriores em subprocesso, comprovando ausência das regras antigas. |
| AC-10 | APPROVED | Inspeção triagem e fixture com bloqueio/retomada anterior ao prompt, UNVERIFIED aceito nos dois validadores. |
| AC-11 | REJECTED | validate exit0; run-tests exit1 por quatro links relativos da baseline literal. |
| AC-12 | APPROVED | Inventários 2.890→2.924 entradas;41diferenças;zero remoções/caminhos proibidos; autoartefatos posteriores explicitados. |
| AC-13 | APPROVED | Dois diffs inspecionados: renomeação interna preserva resultado; token muda composição sob premissa declarada, exige sim/AC visual/qualificação. |
| AC-14 | APPROVED | ADR-006 livre, motivo/alternativas/consequências/gatilho e vínculos presentes. |

Execuções finais observadas: gate10PASS; qualificação/intake10PASS; validate0; shell0; contraprova1 esperado; review1 esperado. Extras independentes: cinco cenários intake, seis eixos configuração, quatro cenários assinados adversos passaram. Logs finais copiados dos caminhos temporários do verificador para os arquivos `independente-*` deste diretório.

Runner geral:314 testes,1falha exclusiva em test_real_repository_passes por quatro links de secao-antes.md. Iniciou antes dos quatro testes finais; esses quatro passaram na rodada focada final. Discovery atual318, todos298nomes baseline preservados,20novos,zero excluídos. A saída bruta do runner independente foi observada por ferramenta e não preservada pelo verificador; este relato não se apresenta como log bruto. O escritor reproduziu o check de links separadamente em links-final.txt (exit1).

Legados: estrutura0→0 para ambos; evidencia adoção1→1; catálogo0→1 devido inputs workflow/sddtask/validate alterados. Nenhum registro histórico editado; bytes iguais ao HEAD. Não há falha nova da declaração de layout.

Achados corrigidos e exercitados: OpenSSL por PATH/ambiente; tipos de lista de ACs; hash textual do critério; symlinks em diretórios ancestrais e FIFO no intake. A aprovação de lógica não comprova isolamento de sessão real.

Limites e retomada: aplicar migração da skill após escrita permitida; decidir extensão da baseline sem alterar bytes; provisionar autoridade/adaptador protegidos e executar duas fases/revisão/recibo reais. Não reduzir critérios. Auditoria independente externa continua pendente.
