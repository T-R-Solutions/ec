# TESTES-PACOTE-20261201 — Testes de sdd/tools independentes de sdd/tasks

- Data de abertura: 2026-12-01
- Rota: Completa — altera oráculos dos gates de evidência e fechamento (risco material: evidência/gates)
- Revisão atual: r2
- Impacto de layout: não — testes Python de governança, sem componente, estilo ou token de produto
- ACs visuais: nenhum
- Spec(s): NOT APPLICABLE — correção transitória de testes; nenhuma capacidade duradoura nova nem alteração de comportamento de spec existente
- Estado: concluída
- Base de governança: `sdd/tasks/TESTES-PACOTE-20261201/base-r1.json` | SHA-256: `b6ed88b3a6808d3536c35ebb0dc9eeae00e49ae0c47337df1adf9440682b2081`

## 1. Prompt

Pedido original (literal): "Sim" — resposta à proposta da raiz: "Corrigir no Ec (recomendo). Abro uma task SDD para tornar os três testes independentes de `sdd/tasks/`: copio as entradas congeladas para `sdd/tools/tests/fixtures/` com os mesmos SHA-256. O `test_real_task_record_passes` passaria a usar um registro fechado de exemplo, sem ser pulado em silêncio. Depois disso, rodo a requalificação de novo." Contexto: pedido anterior "execute a auditoria do projeto"; a bateria `bin/isolamento.sh --fase todas` de 2026-12-01 (`~/Projetos/ec-auditoria/isolamento/20261201-164623/relatorio.md`) reprovou só no I-2 (`py=falha`).

### 1 - Objetivos

Permitir que o kit `~/Projetos/ec-auditoria/` volte a ser qualificado, para o mantenedor executar a auditoria independente. A suíte `sdd/tools/tests` deve passar no pacote do kit, que exclui `sdd/tasks/**` por desenho, sem perder a capacidade de detectar defeitos.

### 2 - Requisitos

- Os testes `test_governance_inventory.InventoryTests.test_legacy_exact_identity_and_new_revision_without_base` e `test_visual_gate.VisualGateTests.test_old_validators_accept_absent_rules_contraproof` leem entradas congeladas de fixtures versionadas em `sdd/tools/tests/fixtures/`, com bytes idênticos às fontes atuais em `sdd/tasks/`.
- `test_validate.ValidatorTests.test_real_task_record_passes` continua conferindo os registros fechados reais quando `sdd/tasks/` existe; sem esse diretório, o teste é reportado como pulado, com motivo, e um teste novo confere um registro fechado congelado (com manifestos de base e final) em toda execução.
- Rodar de novo a bateria do kit depois da correção.

### 3 - Restrições

- NÃO alterar o kit `~/Projetos/ec-auditoria/` (código, regras de inclusão, bateria) nem incluir `sdd/tasks/` no pacote.
- NÃO alterar o código de produção de `sdd/tools/` (validate.py, sddtask.py, governance_inventory.py, visual_gate e afins) nem enfraquecer asserções existentes.
- NÃO alterar nem mover arquivos existentes em `sdd/tasks/` de outras tasks; as fontes continuam onde estão.
- NÃO criar pulo configurável por variável de ambiente.
- Permissões: edição local, testes focados, checks de governança do fechamento e a bateria do kit (autorizada pelo mantenedor nesta conversa). Commit, push, downloads e verificação completa fora do escopo.

### 4 - Critérios de Aceitação

- AC-01: suíte sdd/tools/tests passa sem sdd/tasks | método: copiar para diretório temporário os arquivos rastreados e não rastreados fora do .gitignore, excluindo `sdd/tasks/**`, e rodar `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests -v` | esperado: exit 0; nenhum FAIL/ERROR; `test_real_task_record_passes` como único pulado, com motivo citando `sdd/tasks`; `test_frozen_closed_record_passes` executado e aprovado
- AC-02: no checkout os registros reais continuam conferidos | método: `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests -v` na raiz | esperado: exit 0, zero pulados, `test_real_task_record_passes` executado
- AC-03: fixtures têm bytes idênticos às fontes | método: SHA-256 de cada fixture contra a fonte em `sdd/tasks/` e, para o legado, contra `bytes`/`sha256` de `sdd/tools/governance_legacy.json` | esperado: todos iguais, nenhuma fonte ausente
- AC-04: oráculos alterados continuam sensíveis | método: em cópias descartáveis, mutar uma fixture de legado, o registro congelado, o manifesto base congelado e um validador antigo, e esvaziar os registros fechados reais do checkout copiado | esperado: cada mutação faz o teste correspondente falhar (exit 1); versão sem mutação passa
- AC-05: kit requalificado | método: `bin/isolamento.sh --fase todas` no kit e `bin/impressao.py conferir qualificacao.json` | esperado: I-2 PASS, todos os resultados PASS (I-10-auditor LIMITE), qualificação emitida e `conferir` com exit 0

### 5 - Entrega

- Arquivos/saídas: `sdd/tools/tests/fixtures/` (legado, validadores antigos, registro fechado), `sdd/tools/tests/test_governance_inventory.py`, `sdd/tools/tests/test_visual_gate.py`, `sdd/tools/tests/test_validate.py`, `sdd/project.md`, registro e evidências em `sdd/tasks/TESTES-PACOTE-20261201/`; relatório da bateria no kit.
- Regra de conclusão: a task está concluída quando AC-01…AC-05 estiverem APPROVED
  ou NOT APPLICABLE, com observação de verificador em contexto independente, os checks de governança do fechamento com exit 0 e a seção 9 preenchida; `sddtask.py close --task TESTES-PACOTE-20261201` com exit 0.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Corrigir os testes no Ec (opção 1) ou ajustar o I-2 do kit (opção 2)? | "Sim" à opção 1, recomendada | REQ-01–03 |

Suposições: SUPOSIÇÃO: o pulo visível com motivo, só quando `sdd/tasks/` não existe, atende a "sem ser pulado em silêncio": o teste congelado roda sempre e substitui a cobertura do parser no pacote; a regressão dos registros reais não é observável sem eles.

## 3. Especificação

Motivação: o empacotador do kit exclui `sdd/tasks/**` para o auditor não ver o registro do executor. Três testes de `sdd/tools/tests`, criados ou alterados entre 2026-11-28 e 2026-11-30, depois da qualificação de 2026-11-27, passaram a ler arquivos dessa árvore. Por isso, a suíte falha no pacote (1 FAIL e 2 ERROR em 214 testes) e o I-2 reprova. No checkout e numa cópia com `sdd/tasks/` a suíte passa.

Atores: mantenedor (autoriza e roda auditorias), kit de auditoria (empacotador e sala de testes), raiz (executor), verificador independente.

- REQ-01: Entradas congeladas usadas pelos testes de legado e de validadores antigos ficam em fixtures versionadas fora de `sdd/tasks/`, com bytes idênticos às fontes.
- REQ-02: A cobertura de regressão de registros fechados se mantém: registros reais no checkout e registro congelado com manifestos em toda execução; ausência de `sdd/tasks/` é pulo visível com motivo, não aprovação.
- REQ-03: O kit volta a ser qualificado sem alteração do próprio kit.

- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-01
- AC-04 → REQ-02
- AC-05 → REQ-03

Cenários normais: checkout com registros → todos os testes rodam; pacote sem `sdd/tasks/` → suíte passa com um pulo nomeado; fixture adulterada → teste falha.

Cenários rejeitados: `sdd/tasks/` existe sem registro fechado → falha (não pula); variável de ambiente para pular; teste que aprova sem conferir nada; fixture divergente da fonte.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02 | Copiar as 10 fontes de `sdd/tasks/SDD-ESCOPO-20261130/verificacao/legado/*.md.txt` para `sdd/tools/tests/fixtures/legado/` e `sdd/tasks/REVISOR-VISUAL-20261127/antes-{sddtask,validate}.py` para `sdd/tools/tests/fixtures/validadores-antigos/` com sufixo `.txt` (não são módulos importáveis nem alvos de lint); os testes leem dali | Incluir `sdd/tasks/` no pacote quebra o isolamento do auditor (I-4); ler o histórico Git falha na sala de testes, que cria um Git novo; pular os testes sem as fontes perde cobertura no pacote |
| D-02 | REQ-01, REQ-02 | `test_real_task_record_passes` chama `skipTest` com motivo só quando `REPO/sdd/tasks` não é diretório, mantendo `assertGreater(checked, 0)`; novo `test_frozen_closed_record_passes` monta raiz temporária com `SDD-ESTADO-20261130.md`, `base-r1.json` e `final-r1-*.json` congelados de `sdd/tools/tests/fixtures/registro-fechado/` e exige `task_errors == []` | Só fixture congelada perde a regressão dos registros reais; pulo por variável de ambiente é desvio configurável; registro legado como exemplo não exercitaria o caminho de manifestos |
| D-03 | REQ-03 | Rodar `bin/isolamento.sh --fase todas` sem alterar o kit e conferir a qualificação | Excluir os testes no I-2 enfraquece a qualificação e muda a impressão do kit |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios com método e esperado, guardrails, regra de conclusão |
| `.codex/skills/software-testing/SKILL.md` | etapas 5, 7, 8 | oráculo independente, pulo não vira aprovação, sensibilidade por mutação em cópia isolada |

ADR: NOT APPLICABLE — sem mudança de política; regras de inclusão do kit e gates preservados.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/tools/tests/fixtures/legado/`, `sdd/tools/tests/fixtures/validadores-antigos/`, `sdd/tools/tests/test_governance_inventory.py`, `sdd/tools/tests/test_visual_gate.py` (raiz) | — | AC-01, AC-03, AC-04: suíte com e sem `sdd/tasks/`, SHA-256 das fixtures, mutação de fixture | Os dois testes não leem `sdd/tasks/` e falham com fixture adulterada | `software-testing` |
| T-02 | D-02 | `sdd/tools/tests/fixtures/registro-fechado/`, `sdd/tools/tests/test_validate.py` (raiz) | — | AC-01, AC-02, AC-03, AC-04: suíte com e sem `sdd/tasks/`, mutações do registro e do manifesto congelados, checkout sem registro fechado | Registros reais conferidos no checkout; pulo nomeado só sem `sdd/tasks/`; registro congelado conferido sempre | `software-testing` |
| T-03 | D-03 | `sdd/project.md` (raiz); relatório no kit (somente saída da bateria) | T-01, T-02 | AC-05: `bin/isolamento.sh --fase todas` e `bin/impressao.py conferir` | Qualificação emitida com I-2 PASS; `project.md` registra o estado | nenhuma: execução de bateria existente do kit, sem método técnico novo |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task TESTES-PACOTE-20261201 --matrix`): exit 0, três cadeias REQ → D → T → AC (primeira tentativa exit 1: D-01/D-02 declaravam um REQ só; corrigido para REQ-01, REQ-02).

Conflitos com POL/GOV/RQ: nenhum
## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/tools/tests/fixtures/` (diretório novo), `sdd/tools/tests/fixtures/legado/`, `sdd/tools/tests/fixtures/validadores-antigos/`, `sdd/tools/tests/test_governance_inventory.py`, `sdd/tools/tests/test_visual_gate.py` | `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests` no checkout e em cópia sem `sdd/tasks/` | 0 | 10 fixtures de legado e 2 validadores antigos (`.py.txt`) copiados com `cp -p`; os dois testes leem só as fixtures |
| T-02 | `sdd/tools/tests/fixtures/registro-fechado/`, `sdd/tools/tests/test_validate.py` | mesma suíte, checkout e cópia sem `sdd/tasks/` | 0 | checkout: 215 testes, OK, nenhum pulado; cópia: 215 testes, OK (skipped=1, `test_real_task_record_passes` com motivo); `test_frozen_closed_record_passes` ok nos dois |
| T-03 | `sdd/project.md`, `sdd/tasks/TESTES-PACOTE-20261201/isolamento-relatorio.md`, `sdd/tasks/TESTES-PACOTE-20261201/isolamento-resultados.txt`, `sdd/tasks/TESTES-PACOTE-20261201/isolamento-reprovado-relatorio.md`, `sdd/tasks/TESTES-PACOTE-20261201/qualificacao-conferir.log` | `bin/isolamento.sh --fase todas` (kit, 20261201-165945) e `bin/impressao.py conferir qualificacao.json` | 0 | 29 resultados: I-2 PASS (py=ok, 215 testes; cargo=ok; npm=ok), I-10-auditor LIMITE, demais PASS; qualificação gravada; relatórios copiados com `cp -p` (SHA-256 igual ao original) |

Falhas e tentativas abandonadas: primeira bateria (20261201-164623, antes da correção) reprovou só no I-2 com `py=falha`; reprodução local identificou 1 FAIL e 2 ERROR por leitura de `sdd/tasks/`, e a contraprova com `sdd/tasks/` restaurado passou (214 testes). Kit sem qualificação entre as duas baterias. Primeira `close --declare --governance` recusada (exit 1, nada escrito; três checks com exit 0) porque o diretório novo `sdd/tools/tests/fixtures` não constava com o caminho exato; T-01 reconciliado. Documentação: `sdd/project.md` atualizado; sem outro documento afetado (o README do kit pertence ao mantenedor e fica fora do escopo).

## 8. Validação

Conferência de impacto de layout: o verificador confrontou a declaração "não" com a mudança: só testes Python, fixtures `.txt`/`.md`/`.json` e `sdd/project.md`, sem componente, estilo, token ou superfície renderizada. Lacuna declarada por ele: a base de governança não cobre `application/`; a ausência de mudança ali foi inferida da lista de entregas e do `git status`.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tools/tests/test_validate.py` | material | `3fad17e28a1c70c8a36903584fcae823f259b5e26f355c510a8eeae31e561dff` |
| I-02 | `sdd/tools/tests/test_visual_gate.py` | material | `2852b5b37941cd52eeed631bddf7807457f585501563a846385813e77d50fc3c` |
| I-03 | `sdd/tools/tests/test_governance_inventory.py` | material | `c1d70e0b38b14246a49b988efff925e9fd6a062b5282fbbaf11821c072780415` |
| I-04 | `sdd/tools/tests/fixtures/legado/ADOCAO-SDD-20261126.md.txt` | material | `b71bd42ca2050e30a00cebfaa5bb575419939a85b588ad7d8d478d4efd8ba6e7` |
| I-05 | `sdd/tools/tests/fixtures/legado/AUDITORIA-KIT-20261128.md.txt` | material | `8868266ceafe9d5b54846c90f7e23f7af5f92c2eafc0a85d18df9fe224d10d68` |
| I-06 | `sdd/tools/tests/fixtures/legado/GOV-CONTRATO-20261128.md.txt` | material | `daa274efbf5df2c7e027c5bb049c481b72103d2211fd8187afb8d86e43ce90a5` |
| I-07 | `sdd/tools/tests/fixtures/legado/PILOTO-FLUXO-SDD-20261128.md.txt` | material | `53b2eb2280b2467f26ee91ebbbb32f7e7d1e8c51d4d56f4f663f1407be97eaa3` |
| I-08 | `sdd/tools/tests/fixtures/legado/PLANO-FLUXO-SDD-20261128.md.txt` | material | `9806bf6d27485f66da8da47a349f9dd6ec857e9656fe8b2211d73ec3ddbd55a5` |
| I-09 | `sdd/tools/tests/fixtures/legado/REVISOR-VISUAL-20261127.md.txt` | material | `03c072d7cd8fdb61f088517bed1d609cb29b70bc006289013687bc3638886c31` |
| I-10 | `sdd/tools/tests/fixtures/legado/SDD-EVIDENCIA-20261128.md.txt` | material | `9b5472a12108b3284b133a10a47ffbce95ae0f79f4f70f20113c3ded53405e58` |
| I-11 | `sdd/tools/tests/fixtures/legado/SDD-FECHAMENTO-20261128.md.txt` | material | `5d3ec9f05c970d5294e4e5fd2238d88955bb0c78701e7e3559b12ef5e6884bb1` |
| I-12 | `sdd/tools/tests/fixtures/legado/SKILLS-CATALOGO-20261127.md.txt` | material | `a2eac99f6a8ebfbc049c4b2ac09401f9aa4098b0dd453fa588de89c5859da15e` |
| I-13 | `sdd/tools/tests/fixtures/legado/SKILLS-TRIAGEM-20261128.md.txt` | material | `7a19f80f72b474e705964d39dced1c9a87ec0ce36bf25cb4a14bf60dce047706` |
| I-14 | `sdd/tools/tests/fixtures/registro-fechado/SDD-ESTADO-20261130.md` | material | `497e8d4d2a333846cc7ca9ee9f5c39e72828646aecc19393446acb26a6639213` |
| I-15 | `sdd/tools/tests/fixtures/registro-fechado/SDD-ESTADO-20261130/base-r1.json` | material | `eeee8490e34ca8e82ab4c09f49fcb0f8852b5da403e58b50cfc22117bf68f817` |
| I-16 | `sdd/tools/tests/fixtures/registro-fechado/SDD-ESTADO-20261130/final-r1-c911777afa4c4cd08059c5c66a535c81.json` | material | `146ace4e038f97ce71b2ddb6de7fe04df694abfce870dad2506a2cd62880175a` |
| I-17 | `sdd/tools/tests/fixtures/validadores-antigos/antes-sddtask.py.txt` | material | `09b626af60d3ecf77153016eb03093c3ea2595f690b613bd7f0d9551292563e2` |
| I-18 | `sdd/tools/tests/fixtures/validadores-antigos/antes-validate.py.txt` | material | `3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503` |
| I-19 | `sdd/tools/governance_legacy.json` | oráculo | `8f120e8c8e5b89b4c44434de9c23fa039bb36de60d956816317a9898eab490ec` |
| I-20 | `.gitignore` | configuração | `3f07446df008a6fe70587e64d23e564eea6f3ae4cf881979f0e354818565bfac` |
| I-21 | `sdd/tasks/REVISOR-VISUAL-20261127/antes-sddtask.py` | oráculo | `09b626af60d3ecf77153016eb03093c3ea2595f690b613bd7f0d9551292563e2` |
| I-22 | `sdd/tasks/REVISOR-VISUAL-20261127/antes-validate.py` | oráculo | `3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503` |
| I-23 | `sdd/tasks/SDD-ESTADO-20261130.md` | oráculo | `497e8d4d2a333846cc7ca9ee9f5c39e72828646aecc19393446acb26a6639213` |
| I-24 | `sdd/tasks/SDD-ESTADO-20261130/base-r1.json` | oráculo | `eeee8490e34ca8e82ab4c09f49fcb0f8852b5da403e58b50cfc22117bf68f817` |
| I-25 | `sdd/tasks/SDD-ESTADO-20261130/final-r1-c911777afa4c4cd08059c5c66a535c81.json` | oráculo | `146ace4e038f97ce71b2ddb6de7fe04df694abfce870dad2506a2cd62880175a` |
| I-26 | `sdd/tools/validate.py` | oráculo | `3befb79fc4fd1d2379548ea6467dbbfab9a9cc6e7a3bf5f1036e682e0b5c082d` |
| I-27 | `sdd/tools/sddtask.py` | oráculo | `d86742860cdbd9d27c9842eefd8fed02996bac3b1c832ffd528a8e16534b6f2b` |
| I-28 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/ac01-sem-tasks.log` | material | `7464ae4168874f0bc06d64d82e41ccbc32c73e728f6fce57c4e428c941f6c95f` |
| I-29 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/ac02-checkout.log` | material | `677fb4ae39aa7866fb332cff6334c616f9d1ef4ec06ba3f5c84fb0082aa4d01b` |
| I-30 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/ac03-sha256.log` | material | `b834d2fa3fab8a56e4cc1f7b116709d8b6846e50ef25d4977254664d3ddff6e2` |
| I-31 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/ac04-mutacoes.log` | material | `7ab204b1f1d93d0b525534bf89f3a2a6a06ce3da1665761c153fca39c6974acf` |
| I-32 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/mutacoes-mut.py.txt` | oráculo | `45e417e633f48a5584a84b27f268d9cf205b09bafd1451a17682ac55cba5a297` |
| I-33 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/mutacoes-mut2.py.txt` | oráculo | `f9e25c8e81ce1107bf9567b08de596db2aff1812af2b8fb294a7b5f91faf1699` |
| I-34 | `sdd/tasks/TESTES-PACOTE-20261201/verificacao/ac05-kit.log` | material | `5a4ffb1e4d86b6ab34a3c872603fb215f0500245220eb2da28ee2a626067d95a` |
| I-35 | `sdd/tasks/TESTES-PACOTE-20261201/isolamento-relatorio.md` | material | `a28b0c69f1e7d1082fc5e501a034270cfd105398ad257d6a826c69fc8e0b0555` |
| I-36 | `sdd/tasks/TESTES-PACOTE-20261201/isolamento-resultados.txt` | material | `4311ee3fb2d5424a0ac0fe6ab007a57b6010bbb79d5042ea4e5d5718ecbb5c5a` |
| I-37 | `sdd/tasks/TESTES-PACOTE-20261201/isolamento-reprovado-relatorio.md` | material | `76e5ccd09b5b85fa14211f84054de43be54d42841135923ea10481af9b4ec438` |
| I-38 | `sdd/tasks/TESTES-PACOTE-20261201/qualificacao-conferir.log` | material | `19eaf43821a7660ec323a87c8457bf74823beb296c39f5e01aa8a683aa50f061` |
| I-39 | ~/Projetos/ec-auditoria/qualificacao.json (fora da raiz; conferido pelo verificador com `bin/impressao.py conferir`, exit 0) | oráculo |`374a5658a3134bffdcae19355d133097df19f73f1f316c298eb8f94dd324c856` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `5e1c0e016849d054f24dcb02049c80ae09b1d8aac6ce4bc61f6fd9a833303d82` | Cópia `git ls-files -co --exclude-standard` sem `sdd/tasks/**` (2.889 arquivos) e pacote pelas regras do kit; `unittest discover -v`; contraprova com os três testes de HEAD | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-28 | exit 0, 215 testes, OK (skipped=1): só `test_real_task_record_passes`, motivo citando `sdd/tasks/`; `test_frozen_closed_record_passes` ok; contraprova HEAD: exit 1, 1 FAIL e 2 ERROR | APPROVED |
| AC-02 | `88ea00110102a195a8e3473c7bbdcdf79709ce10e398fbd999f90b88325e9712` | `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests -v` na raiz do checkout | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-29, I-26, I-27 | exit 0, 215 testes, OK, zero pulados; `test_real_task_record_passes` executado sobre 13 registros concluídos | APPROVED |
| AC-03 | `f6536defd00e03c83ca473243306aa201aaadf35058ba7f5733922571f742f79` | Script `python3 -I` de SHA-256 das 15 fixtures contra as fontes e das 10 de legado contra `bytes`/`sha256` do JSON | I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-21, I-22, I-23, I-24, I-25, I-30 | 15 de 15 iguais; 10 de legado conferem com o JSON; nenhuma fonte ausente nem fixture sem par; exit 0 | APPROVED |
| AC-04 | `f7ed3ed02598d6e59e9760cb081eb4f9e94e6fe5d37450b9784e7bb5f8862ef3` | Mutações em cópias descartáveis por teste focado: legado, registro e manifestos congelados, validadores antigos, registros reais; controles sem mutação | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-26, I-27, I-31, I-32, I-33 | controles exit 0; 21 mutações reprovaram com exit 1; `sdd/tasks/` vazio falha, não pula; M2c (rótulo Final no registro congelado) passa por regra do validador de produção, fora do escopo; bytes do manifesto final adulterados reprovam | APPROVED |
| AC-05 | `6bd3c03f29255fd1565d138c0bdd1f878a14e736eb4d8c09c2ae0567cf12dea4` | Inspeção: `cmp`/SHA-256 das cópias contra os originais no kit, contagem de resultados, `impressao.py conferir` com contraprova mutada; bateria não repetida pelo verificador | I-35, I-36, I-37, I-38, I-34, I-39 | cópias idênticas; 29 resultados: 28 PASS e I-10-auditor LIMITE; I-2 PASS (py=ok, 215 testes; cargo=ok; npm=ok); conferir exit 0, cópia mutada exit 1 | APPROVED |

Limites declarados pelo verificador: AC-05 por inspeção (a bateria do kit não foi repetida por ele; se for exigida observação própria da execução, o estado é UNVERIFIED); `qualificacao-conferir.log` só traz o exit, suprido pela execução independente em `ac05-kit.log`; o casamento das regras de inclusão do kit foi reproduzido por aproximação; as fixtures dos validadores antigos não têm hash fixado no teste (deriva conferida só pelo AC-03); o I-2 do kit aceita `py=ok` com pulado; o validador de produção não exige a referência Final em registro fechado (fora do escopo).

Contexto do validador: independente — subagente em contexto novo, sem histórico da implementação, sem edição do checkout além dos logs em `verificacao/`; a raiz gravou o registro e copiou os scripts de mutação do verificador para `verificacao/` com `cp -p`.

## 9. Fechamento

- Documentação: `sdd/project.md` (seção Auditoria independente: requalificação de 2026-12-01); comentários nos três testes explicam a origem das fixtures; sem outro documento afetado.
- `sdd/project.md`: atualizado
- Inputs da seção 8 alterados no fechamento: nenhum
- Checks de governança: `python3 sdd/tools/validate.py --root .`, `python3 tools/governance/scripts/check-ox.py` e `python3 tools/governance/scripts/run-tests.py` por `sddtask.py close --declare --governance`
- Pendências: commit das fixtures não rastreadas junto com os testes → sem elas a suíte quebra num clone → pedido explícito de commit do mantenedor; auditoria independente desta task → aguarda o mantenedor (pedido.md e rodada do kit); hash fixado para as fixtures dos validadores antigos e exigência da referência Final em registro fechado → riscos baixos apontados pelo verificador, fora do escopo → task própria se o mantenedor quiser.
- Final de governança: `sdd/tasks/TESTES-PACOTE-20261201/final-r1-8b3f949db31c419aa2c19f2e2930618d.json` | SHA-256: `42dd14417dcdee852de003d00a3ab50c307106825c468ea9aaf043b7658a59c6`
- Declaração: close --declare --governance em 2026-12-01; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída

## Revisão r2 — 2026-12-01

Motivo: Correção autorizada da sensibilidade das fixtures de validadores antigos e esclarecimento do alcance de check_ox; parecer externo bruto ainda não publicado

- Base de governança: `sdd/tasks/TESTES-PACOTE-20261201/base-r2.json` | SHA-256: `8afdda9c56d53c666e9c6be56fd353ad102f90c294bdf635f335173635f6e0dd`

### 1. Prompt

Pedido literal: "crie um planejamento e execute as correções desses itens". Frente desta revisão: C1 e C2 do parecer bruto em `~/Projetos/ec-auditoria/execucoes/TESTES-PACOTE-20261201-r1/saida/parecer.md`. O mantenedor ainda não publicou a cópia do parecer; esta revisão registra diagnóstico e correção autorizados, sem resposta formal ACEITA/CONTESTADA nem congelamento da rodada.

#### 1 - Objetivos

Corrigir a sensibilidade da contraprova dos validadores antigos à deriva dos bytes e delimitar a observação sobre `check_ox` à luz do I-2 real. É o mesmo escopo de REQ-01 e AC-03/AC-04: identidade das fixtures e rejeição de adulteração já exigidas na r1.

#### 2 - Requisitos

- Fixar no teste os SHA-256 das duas fixtures, confrontados com os originais, e conferir os bytes antes de copiar/importar/executar o código histórico.
- Demonstrar em cópia descartável que mudança inofensiva de bytes em cada fixture passa no teste anterior e falha no teste corrigido.
- Reobservar AC-01, AC-02 e AC-04, dependentes de `test_visual_gate.py`; preservar AC-03 e AC-05 e seus inputs inalterados. Não renovar alegação de qualificação do kit: AC-05 continua a observação histórica da r1.
- Explicar C1 com o script I-2 e seu resultado; manter `check_ox` obrigatório no checkout efetivo.

#### 3 - Restrições

Preservar autoridades e critérios da r1, o trabalho preexistente e os bytes de todas as fixtures e fontes. Não alterar kit, código de produção dos validadores, `.codex/config.toml`, registros CODEX-MODELO nem `sdd/project.md`. Sem commit, push, publicação, downloads, congelamento de parecer ou verificação completa do produto. Autorizados testes focados e checks canônicos de governança pelo fechamento.

#### 4 - Critérios de Aceitação

AC-01…AC-05 mantêm o texto da seção 1 da r1. Para AC-04, a nova contraprova usa comentários acrescentados separadamente aos dois validadores, sem alterar sua semântica; esperado: controle anterior exit 0 e teste corrigido exit 1 com diagnóstico de SHA-256. Os outros cenários de AC-04 serão reexecutados conforme o plano.

#### 5 - Entrega

Arquivo `sdd/tools/tests/test_visual_gate.py`, esta revisão e suas evidências. Regra de conclusão: os cinco ACs continuam APPROVED ou NOT APPLICABLE justificado, com observações atuais dos dependentes em contexto independente; checks canônicos via `close --declare --governance` e releitura `close --task TESTES-PACOTE-20261201` com exit 0. Auditoria externa da correção permanece pendente do mantenedor.

### 2. Esclarecimentos

Nenhuma lacuna essencial. SUPOSIÇÃO: o pedido de correção autoriza cumprir a identidade e a sensibilidade já especificadas, sem criar requisito novo. C1 será esclarecido por inspeção, sem mudar o escopo do gate.

### 3. Especificação

REQ-01…REQ-03 e vínculos AC → REQ preservados. REQ-01 passa a ser assegurado também pelo próprio teste, independentemente de `sdd/tasks/`. REQ-02 mantém registros reais/congelados e suas contraprovas. REQ-03 mantém o kit e distingue sua qualificação histórica dos checks no checkout integral.

Cenário adicional de AC-04: comentário inofensivo em cada validador, separadamente, em cópia sem tasks → teste anterior passa; teste corrigido falha por identidade. Nenhuma capacidade duradoura nem política nova: spec e ADR NOT APPLICABLE.

### 4. Plano

Planejador: subagente `ec_planejador`, contexto novo, somente leitura. Implementação de dificuldade comum: `ec_implementador`; verificação em contexto novo `ec_verificador`.

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-04 | REQ-01, REQ-02 | Fixar SHA-256 das duas fixtures no teste existente, ler e conferir ambas antes de copiar os bytes conferidos para execução histórica; manter os seis casos existentes | Conferir só no registro não detecta deriva futura; esperado calculado da fixture é circular; consultar tasks quebra independência; mudar produção amplia escopo |
| D-05 | REQ-03 | Delimitar C1 pelo script e resultado I-2 históricos; manter checks canônicos no checkout efetivo | Pular check_ox enfraquece cobertura; mudar I-2 altera kit; nova bateria está fora desta revisão |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | orquestrador, etapas 1–2 | prompt objetivo e limites; referências evidence-policy e evaluation-and-trust |
| `.codex/skills/software-testing/SKILL.md` | planejador/orquestrador, etapas 5, 7, 8 | oráculo independente, mutações inofensivas e exits brutos; planejador leu case-design |
| `/home/rodrigo/.cache/JetBrains/IntelliJIdea2026.3/ai-agent-extensions/agents/air-views/0b3c948d23c4f07e53dea0043f9e2efd/codex/4304b47c0aadc29a/.agents/skills/command-monitor/SKILL.md` | acompanhamento operacional do fechamento | sandbox workspace-write: executor nativo, espera acompanhada; nenhuma permissão adicional |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-04 | D-04 | `sdd/tools/tests/test_visual_gate.py` (implementador) | matriz coerente | AC-01, AC-02, AC-03, AC-04: teste focado; suíte no checkout e cópia sem tasks; comparação 15 fixtures/fontes; controles e mutações | Ambos SHA-256 fixos conferidos antes da cópia/execução; duas derivas inofensivas detectadas; demais cenários preservados | `software-testing` |
| T-05 | D-05 | registro e `sdd/tasks/TESTES-PACOTE-20261201/r2/` (orquestrador) | T-04 na integração | AC-05: inspeção do I-2 literal e resultado histórico, sem nova bateria | C1 delimitado, AC-05 histórico preservado e gate integral mantido | nenhuma: delimitação documental com fontes identificadas |

AC-04: cópia limpa por mutação de legado, registro congelado, manifesto base, comentário em cada validador e diretório real sem registros fechados. Exigir exit 1 de cada mutação e 0 nos controles; cada comentário também deve passar com o teste anterior preservado. Diagnóstico do teste corrigido deve identificar fixture e SHA-256. AC-03/05 permanecem com observação r1 porque seus inputs não mudaram. Logs brutos e scripts executados serão preservados; o resultado agregado 000005 do auditor não substitui exits individuais.

### 6. Coerência

`python3 sdd/tools/validate.py --root . --task TESTES-PACOTE-20261201 --matrix`: exit 0 após gravar D-04/D-05 e T-04/T-05, antes da edição do teste; três cadeias derivadas, sem órfãos. Conflitos com POL/GOV/RQ: nenhum; autoridades, critérios e evidências anteriores preservados.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-05 | `sdd/tasks/TESTES-PACOTE-20261201.md`, `sdd/tasks/TESTES-PACOTE-20261201/r2/` | Inspeção do script I-2 e resultado histórico preservados | 0 | C1 delimitado abaixo; nenhum arquivo do kit nem check alterado |
| T-04 | `sdd/tools/tests/test_visual_gate.py` | `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests -p test_visual_gate.py -k test_old_validators_accept_absent_rules_contraproof -v`; `git diff --check -- sdd/tools/tests/test_visual_gate.py` | 0; 0 | 1 teste OK; implementador conferiu hashes contra originais; ambas fixtures verificadas antes da primeira cópia histórica; bytes conferidos reutilizados. Log `r2/implementador-focado.log` |

C1: `~/Projetos/ec-auditoria/bin/isolamento.sh:157–177` (cópia literal `r2/kit-isolamento.sh.txt`) executa `unittest discover` em `sdd/tools/tests`, Cargo offline e testes/typecheck do frontend. Não chama `check_ox`. O resultado `isolamento-resultados.txt` da r1 registra I-2 PASS com `py=ok cargo=ok npm=ok`, 215 testes Python; é a qualificação histórica `20261201-165945`, não uma execução desta revisão. `tools/governance/tests/test_check_ox.py:234–240` chama o check integral; a ausência de `sdd/tasks/` e os links rompidos no pacote recortado explicam a falha observada pelo auditor. Essa falha não implica reprovação de I-2. Preservado o gate obrigatório de `check-ox.py` no checkout efetivo, que será executado pelo fechamento.

C2: o resultado bruto `000005` preservado em `r2/auditor-000005-saida.txt` mostra o sobrevivente “validador antigo corrompido → OK”. Seu exit agregado 0 não conserva os exits individuais; a nova contraprova registra cada subprocesso diretamente. A sensibilidade r1 a mudanças semânticas não provava detecção de deriva inofensiva. Esta revisão é uma correção local autorizada; ainda não constitui resposta formal ao parecer externo.

Documentação afetada: comentário do teste e esta revisão. `sdd/project.md` sem impacto: nenhuma mudança de estado do produto, capacidade ou qualificação do kit; mantém a referência histórica à requalificação.

Após a implementação, `python3 sdd/tools/sddtask.py evidence --task TESTES-PACOTE-20261201 --check --require-all` retornou exit 1 esperado: somente I-02 divergente, indicando exatamente AC-01, AC-02 e AC-04 para reobservação. Nenhum input de AC-03/05 foi invalidado. O próximo input livre é I-40.

### 8. Validação

Contexto do validador: independente — subagente `ec_verificador` em contexto novo, sem histórico da implementação; checkout somente para leitura, scripts/logs temporários copiados pelo orquestrador. AC-03 e AC-05 mantêm as observações da r1; AC-05 não alega requalificação nesta revisão.

Conferência de layout: diff do teste contra a base preservada contém só importação de hashlib e verificação de bytes, sem componente, estilo, token ou alteração de superfície renderizada. Declaração “não” confirmada. C1 conferido pelo verificador em `r2/verificacao/c1-inspecao.log`: I-2 histórico sem check_ox e PASS; teste integral preservado.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-40 | `sdd/tools/tests/test_visual_gate.py` | material | `fb006af80ef8fbf52bc9abdb71b9d58cfe6e627acccad3eff7ad24d354840c5d` |
| I-41 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/verificar.py.txt` | oráculo | `0e2ae691a22e9f50db2a2b80e50079c0a66fe9e4b5fa0df41ea895bc22e23402` |
| I-42 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/ac01-sem-tasks.log` | material | `7d648e99ab9d1c4cd4636185f902e6bdb87d4f14cfa1aea8e0ac4f5114841a5d` |
| I-43 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/ac04-mutacoes.log` | material | `ae751d4a4ea7ed97fc979ce3e43130b9ec5261b6790c45ed3dde99d73c222caa` |
| I-44 | `sdd/tasks/TESTES-PACOTE-20261201/r2/antes-test_visual_gate.py.txt` | oráculo | `2852b5b37941cd52eeed631bddf7807457f585501563a846385813e77d50fc3c` |
| I-45 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/ac02-checkout.log` | material | `f6efac833ed6d3fbc9d0bf4c382c1649b1765ba333587d83bd012bfdc207488a` |
| I-46 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/ac04-controle-real.log` | material | `0e135d3ac3f9589c92aa8269f9e0a7d898877060b56479e81d890d4ae2d5a062` |
| I-47 | `sdd/tasks/TESTES-PACOTE-20261201/r2/verificacao/retry-real.py.txt` | oráculo | `685c43914e185316afd4cfa6c8efad8ea4558e06c96efbb826a0fcb0c6607d12` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `5e1c0e016849d054f24dcb02049c80ae09b1d8aac6ce4bc61f6fd9a833303d82` | Cópia de `git ls-files -co --exclude-standard -z`, excluindo tasks; suíte unittest discover com -v via script independente `--without-real` | I-01, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-40, I-41, I-42 | 2.889 arquivos copiados, tasks ausente; 215 testes exit 0, único pulo real com motivo sdd/tasks; frozen executado e aprovado | APPROVED |
| AC-02 | `88ea00110102a195a8e3473c7bbdcdf79709ce10e398fbd999f90b88325e9712` | `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests -v` no checkout, após estabilização do registro concorrente | I-01, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-26, I-27, I-40, I-45, I-47 | 215 testes exit 0, zero pulos; real/frozen/validadores antigos executados e aprovados | APPROVED |
| AC-04 | `f7ed3ed02598d6e59e9760cb081eb4f9e94e6fe5d37450b9784e7bb5f8862ef3` | Controles e mutações em cópias limpas via script independente; comentário com AST idêntico em cada validador pareado contra baseline; retry do controle real após estabilização | I-01, I-03, I-04, I-14, I-15, I-17, I-18, I-19, I-21, I-22, I-26, I-27, I-40, I-41, I-43, I-44, I-46, I-47 | Controles legado/registro/manifesto/old/real exit 0; mutações legado/registro/manifesto/tasks vazio exit 1; comentários em ambas fixtures passam no anterior (exit 0) e falham no corrigido (exit 1, nome + SHA-256, sem erro de sintaxe) | APPROVED |

Integridade adicional: logs `ac03-antes.log`/`ac03-depois.log` e snapshots de inputs confirmam 15/15 fixtures iguais às fontes e 10/10 registros iguais ao JSON de legado, antes/depois. `ac03-ac05-preservacao-r1.log` confere todos os inputs históricos de AC-03/05, inclusive o arquivo de qualificação externo, sem mudança. AC-03/05 preservados. O primeiro ensaio de AC-02 falhou por registro concorrente CODEX-MODELO ainda sem observação AC-02; log bruto preservado em `r2/verificacao/ac02-tentativa-concorrente.log`, exit 1. Os cenários independentes prosseguiram sem alterar ou dispensar esse critério. Após a raiz estabilizar aquele registro, o retry passou e os snapshots confirmaram mesmos inputs da execução independente anterior e estabilidade antes/depois do retry.

### 9. Fechamento

- Documentação: comentário de origem no teste e revisão r2 deste registro.
- `sdd/project.md`: sem impacto; teste e esclarecimento não alteram estado do produto nem renovam qualificação do kit.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Evidência: `evidence --write` e `evidence --check --require-all` com exit 0; 40 inputs conferidos, um externo sem conferência automática (qualificação histórica conferida diretamente pelo verificador), nenhum AC a reobservar.
- Checks de governança: por `python3 sdd/tools/sddtask.py close --task TESTES-PACOTE-20261201 --declare --governance`, na raiz efetiva.
- Pendências: parecer externo bruto ainda não publicado/congelado pelo mantenedor; auditoria independente da correção pendente. Retomada externa: mantenedor publica o parecer e encaminha a correção para decisão/reauditoria. Commit e publicação dependem de pedido explícito; exigência da referência Final em registro fechado permanece fora do escopo, como na r1.

- Tentativa de declaração: exit 2 por ausência da linha Estado final na camada r2; nenhum registro gravado. Manifesto órfão preservado: `sdd/tasks/TESTES-PACOTE-20261201/final-r2-912ef48dd4fb44e59fd382f9c3e90000.json`. Retomada: restaurar a linha com o estado atual do cabeçalho para satisfazer validação estrutural, repetir a declaração e exigir exit 0 antes de anunciar conclusão. Log bruto `r2/close-declare.log`.
- Final de governança: `sdd/tasks/TESTES-PACOTE-20261201/final-r2-ab34fe52a6484162a5df2a1f86835965.json` | SHA-256: `097419bc9205b51e6c8d6649af0b94e15a8eb05ba1d46e72dacc8f1002811392`
- Declaração: close --declare --governance em 2026-12-01; validate.py exit 0; check-ox.py exit 0; run-tests.py exit 0
- Estado final: concluída
