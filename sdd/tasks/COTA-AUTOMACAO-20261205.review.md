# COTA-AUTOMACAO-20261205 — Parecer externo

Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este arquivo é regenerado a cada publicação e não deve ser editado.

## Revisão r1 — 2026-12-06

Parecer congelado: `pareceres/COTA-AUTOMACAO-20261205/r1/parecer.md` · SHA-256 `00a4c834722f1e26b58708c6cfaf4a8eb3ca70b93d03492963cc551e7b369873`

### Parecer de auditoria — COTA-AUTOMACAO-20261205

#### 1. Veredito
**APROVADA COM RESSALVAS.** Não confirmei defeito crítico ou alto. O núcleo do pedido (a execução completa deixar de falhar por cota de disco e de terminar em erro 122) depende de `scripts/`, que a regra do projeto me proíbe de executar. Por isso ele não pôde ser verificado por experimento. Só o li (`✔ lido`).

#### 2. Rastreabilidade
Requisitos, só do pedido e dos esclarecimentos (não há proposta aceita, então a rastreabilidade da proposta não se aplica):
- R1: "Corrija tudo" — os erros da execução run-Wc1Esbpg (`cat: erro de escrita: Cota da disco excedida` em `agent:coverage` e erro 122 na finalização). Ambíguo: "tudo" não é delimitado além do que a saída fornecida mostra.
- R2: autorizar a renovação das bases Trivy, Grype e OSV.
- R3: autorizar a revisão por ocorrência dos 15 resultados CodeQL.
- R4: autorizar a revisão dos dois avisos (imports sem uso em evidências históricas).

| Rn | Estado | Evidência | Limites |
|---|---|---|---|
| R1 | UNVERIFIED (leitura favorável) | `scripts/local-state.py:60-110`, `:159-181` e `:309-338`: o workspace sai de `/tmp` e vai para `.cache/ec/automation-runtime`. Os recibos são abertos sem buffer, e a remoção só ocorre depois de todas as escritas. Em falha, os recibos são invalidados e o exit é 2. `runtime.sh:205-250` tenta limpar serviços e exportar mesmo após falha. O fluxo de `agent:coverage` não foi observado. | Tudo isso está em `scripts/`, proibido de executar. Uma cota no filesystem do projeto continua possível; isso não foi testado. |
| R2 | UNVERIFIED | O diff de `scripts/config/automation.json` mostra mudanças de triagem e de SHA. Nenhuma renovação de base foi observada. | Exige rede e Toolbox. |
| R3 | UNVERIFIED | `sdd/specs/codeql-occurrence-reviews.md` e `tools/quality/codeql_workspace.py` são arquivos novos. Em `limites`, a spec é declaração do executor, não evidência. | Exige CodeQL. |
| R4 | UNVERIFIED | Alterações em `tools/quality/secret_history.py` e `native_gates.py` (`_digest_proof_for`). | Não executado. |

Escopo: a entrega mistura mudanças de outras tasks (terminal_gate, ADR-008/009, visual_gate, frontend `submission.ts`, entre outras). O pedido as declara fora de escopo, e nenhum Rn as justifica. Não as julguei. Lacunas do manifesto: apenas `sdd/tasks/**` (registros do executor, não lidos). Ignorados: nenhum.

#### 3. Correções
**C1 — baixa — ✔ lido** — `scripts/local-state.py:328-338`
- Esperado: se a cota ainda estiver esgotada ao regravar o diagnóstico, os recibos devem continuar sem aprovar a execução.
- Observado: o `except` trunca os dois recibos e depois escreve de novo, sem proteção. Uma segunda `OSError` sobe ao `main`, que retorna 2 (`:364-366`). Os recibos ficam vazios ou parciais e o exit continua 2. Isso é seguro e coerente com `docs/development/local-artifacts.md`, que diz que recibos ausentes ou truncados não aprovam. Falta teste que prove isso, e `scripts/tests` não pôde ser lido ou executado por mim.
- Como conferir: simular EDQUOT na segunda escrita e checar exit 2 e recibos sem `exit_code` 0.
- Correção mínima: nenhuma obrigatória; considerar um teste.

**C2 — baixa — ✔ lido** — `docs/development/local-artifacts.md`
- Observado: o documento move o armazenamento do runner para `.cache/ec/`, dentro do checkout. Se a cota for do filesystem do projeto, o problema pode se repetir. A entrega não registra limite de espaço nem verificação prévia de espaço livre.

#### 4. Suspeitas
- Não verificado: a execução real de `agent:coverage` com cota baixa. Faltaria rodar `scripts/automate.sh`, que é proibido.
- `progress.sh:49` cria um `coproc` por fase. Faltaria rodar o runner para checar vazamento de descritores e processos, e se o `wait` em `progress_end` pode travar.
- Triagens de `automation.json`: as linhas B101 de `frontend_browser.py` foram renumeradas em bloco (centenas de linhas). A correção delas depende de executar o Bandit via Toolbox, o que não pude fazer.

#### 5. Cobertura
Executado (detalhes em `/saida/verificacoes/README.md`):
- `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests`: exit 0, 241 testes OK, 1 ignorado.
- `python3 -m unittest discover -s tools/governance/tests -p test_check_ox.py`: 1 falha em 24 testes. São links `sdd/specs/web-access.md` → `../tasks/*.md`, cujo alvo está em `sdd/tasks/**`, excluído do pacote. Não é defeito da entrega.
- `npm run typecheck` e `npm test` no frontend: OK, 88 testes.
- `diff -u` de base contra entrega dos arquivos centrais, com saída truncada em 20000 caracteres; a parte lida foi a de `local-state.py`, `runtime.sh` e `progress.sh`.

Não verificado:
- Testes Rust (cargo) não foram executados. A única mudança em Rust é `Cargo.lock` do backend, que não li.
- `scripts/` e `scripts/tests` (proibidos).
- Integração, CodeQL, Trivy, Grype, OSV (exigem rede, Docker ou Toolbox).
- Não testei se os testes entregues detectariam uma implementação errada. Não houve reversão nem entradas adversariais, porque os testes relevantes estão em `scripts/tests`.
- Não li o diff completo de `native_gates.py`, `secret_history.py`, `sarif_report.py`, `codeql_workspace.py`, `terminal_gate.py` nem o das demais tasks.

`limites` do manifesto (estados declarados pelo executor, tratados como material): `sdd/project.md`, `sdd/specs/README.md`, `sdd/specs/codeql-occurrence-reviews.md`, `sdd/specs/fechamento-por-inventario.md`, `sdd/specs/first-functional-journey.md`, `sdd/specs/validacao-independente-codex.md`, `sdd/specs/visao-de-retomada.md`, `sdd/specs/web-access.md`.
