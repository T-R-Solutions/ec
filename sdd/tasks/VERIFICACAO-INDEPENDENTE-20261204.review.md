# VERIFICACAO-INDEPENDENTE-20261204 — Parecer externo

Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este arquivo é regenerado a cada publicação e não deve ser editado.

## Revisão r1 — 2026-12-06

Parecer congelado: `pareceres/VERIFICACAO-INDEPENDENTE-20261204/r1/parecer.md` · SHA-256 `16d5cdee2552cc17c1ddeef049b3744bc15f9ac3d365a9cca540a98d7cbeb4b7`

### Parecer — validação independente do Codex

#### 1. Veredito: APROVADA COM RESSALVAS

A entrega implementa o pedido na camada de governança SDD. O verificador `ec_verificador` (Codex) faz o aceite em contexto novo, com pacote neutro. Defeito crítico ou alto não foi confirmado. A auditoria foi limitada: a revisão do código foi parcial e não houve experimentos adversariais próprios (ver Cobertura).

#### 2. Rastreabilidade

| Rn | Requisito (pedido) | Estado | Evidência | Limites |
|---|---|---|---|---|
| R1 | O agente de validação não deve conhecer os outros agentes | APPROVED (operacional) | `sdd/workflow.md` §Papel verificador (l.339-365): `fork_turns="none"`, pacote neutro sem identidades, relatos ou históricos, retorno só ao chamador. A spec e o ADR-008 declaram que a independência é de contexto e não sandbox. | Aplicado por instrução e contrato. Nenhum mecanismo técnico o impõe. `.codex/agents/ec_verificador.toml` não mudou e só aponta para o workflow. |
| R2 | Ele efetua testes e análises para saber se a task concluiu 100% do pedido | APPROVED (lido) | workflow §8 passo 1 e §9 passo 1: confronta o pedido inteiro e os ACs não compensam omissão. Spec REQ-02. | Texto normativo. Não observei uma sessão Codex real. |
| R3 | Se não concluiu, devolve ao agente de análise e repete o fluxo até 100% | APPROVED (lido) | workflow §2 (análise explícita) e §8 passo 2: lacuna corrigível retorna à etapa 2. Reprovação corrigível não justifica terminal. `sdd/tools/terminal_gate.py` aplica o gate em validate, close e begin-revision. | Bloqueio externo permite terminal com condição e retomada. Isso é uma exceção aceitável, mas não está no pedido. |
| R4 | O agente de validação deve ser do Codex | APPROVED | `.codex/agents/ec_verificador.toml` (modelo e perfil Codex). Workflow l.341. | Não verifiquei a validade do modelo `gpt-6.1-sol` nem de `fork_turns` no runtime. |

Ambiguidade: "agents" pode significar o fluxo de agentes SDD/Codex do repositório, que foi a interpretação adotada, ou o Ec Agent do produto. O workflow separa os dois. Não há proposta aceita nem esclarecimentos, então a rastreabilidade se limita ao pedido literal.

#### 3. Correções

##### C1 — baixa — rev — Amplitude do escopo
O manifesto lista mais de 50 arquivos alterados. Muitos pertencem a outras tasks declaradas fora do escopo: frontend `submission.ts`, e2e, Cargo.lock, codeql, local-state e scripts. Esses arquivos não foram julgados. O diff isolado deste pedido ficou impreciso (o próprio pedido admite mudanças misturadas).
Correção mínima: separar as tasks em commits distintos.

##### C2 — baixa — lido — Registro normativo na spec
`sdd/specs/validacao-independente-codex.md:58-64` declara todos os ACs como APPROVED, citando tasks excluídas do pacote. Isso é declaração do executor, não evidência (item de `limites` do manifesto). Não foi tomado como prova.

#### 4. Suspeitas
- O verificador isolado depende de o runtime Codex honrar `fork_turns="none"` e não injetar contexto. Não foi verificável aqui, e o ADR admite o limite.
- A interação entre `terminal_gate.py`, o legado congelado (`terminal_legacy.json`) e os comandos validate/close/begin-revision recebeu só os testes entregues. Não injetei entradas adversariais para ver se os testes detectariam uma implementação errada.

#### 5. Cobertura
Executado:
- `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests`: 241 testes, OK (1 skipped), exit 0.
- `python3 -m unittest discover -s tools/governance/tests -p test_check_ox.py`: 24 testes, 1 falha. Ela vem de links quebrados para `sdd/tasks/**`, que está excluído do pacote (`exclusoes`). Não é defeito da entrega.
- `diff -ru` de `workflow.md` e `.codex` entre base e entrega, exit 0. `.codex` não mudou.

Não verificado:
- testes Rust e frontend;
- `scripts/` e os harnesses que exigem serviços (proibidos);
- as mudanças de outras tasks;
- leitura linha a linha de `terminal_gate.py`, `closure.py`, `validate.py` e `sddtask.py`;
- reversão de mudanças e entradas adversariais.

Lacunas do manifesto: arquivos de `sdd/tasks/**` (excluídos, narrativa do executor). Ignorados: nenhum. Limites: `sdd/project.md` e as specs listadas, tratados como material e não como evidência.
