# Plano — rota completa

> Retomada: as seções datadas preservam decisões e observações da época.
> Execução, autorização e aceite atuais seguem a
> [política de verificação](../../../docs/development/task-verification.md).
> Instruções antigas de aguardar commit/pergunta ou usar comandos substituídos
> não regem novas execuções. Este aviso não renova evidências nem aprova critérios.

## Reparação do run-SNe1BAXu — 12/11/2026

Pedido vigente autoriza análise, implementação, testes e validação sem commit.
Retomar AC-39–42 e AC-36–38: preservar o alcance ampliado e a política única
em scripts/config/automation.json e suas políticas nativas referenciadas.

D-32/R-32: corrigir código e configuração comprovadamente incorretos, sem
excluir alvos para recuperar verde. Aplicar primeiro fixes
mecânicos seguros de Ruff/ShellCheck, revisar retornos mascarados, corrigir
os 17 achados CodeQL e os dez Opengrep; reexaminar Clippy após desbloquear
as primeiras bibliotecas. Triagem por conteúdo exige revisão nova; não renovar
hashes Bandit automaticamente. Exceções de segredos devem distinguir hashes e
assinaturas públicas de credenciais novas e ser exercitadas por controles
positivos/negativos. Imagens externas vulneráveis exigem remediação na Toolbox;
não criar receitas Ec paralelas nem dispensar os findings no consumidor.

Primária software-delivery; auxiliares application-security (contexto/triagem)
e rust (contratos e erros das bibliotecas). Entradas efetivas lidas em
.codex/skills/<nome>/SKILL.md; identidades no relatório desta reparação.
Alternativas rejeitadas: dispensa de grupos de segurança,
baseline opaca, atualização incompatível só para deduplicar dependências.

Adequação autorizada em 13/11/2026: o usuário pediu ajustar as regras ao código.
Substituir Ruff ALL/preview por grupos estáveis explícitos na política nativa
existente, preservando unittest, namespaces, CLI e Python 3.11. Remover os ignores
de docstring/formatter que só existiam por causa de ALL. Imports após bootstrap
recebem somente E402 em quatro caminhos concretos; erros de imports e demais
regras continuam ativos. Não impor unpacking de listas nem a regra UP038
depreciada; as duas exceções são explícitas na mesma política. Segurança S é
coberta pelo Bandit integral já existente,
com revisão exata por conteúdo, sem skips, exclusões ou baseline. Corrigir os
diagnósticos remanescentes de bugs/imports; não criar configurações por diretório.

Validação: regressões pelo runner autorizado, gates focais durante o diagnóstico
e suíte completa sobre entradas estabilizadas. Downloads e escrita externa
continuam sujeitos às permissões reais. Erros/achados remanescentes ficam
explicitamente reprovados, com localização e condição de retomada.

## D-26 / R-26 — ambiente automático, REQ-30

O pedido de 11/11/2026 exige configuração por execução em todos os escopos.
D-26 centraliza a descoberta local em `scripts/stacks/ec/environment.sh`,
chamada por `run_plan` antes das tarefas. Um array local fornece somente as
variáveis selecionadas a `env -i`; não há export no shell chamador nem arquivo
de perfil. Encerramento do processo elimina seu ambiente; não usar `unset` no
chamador, que apagaria valores anteriores. Recusar `source` antes de `set`/umask.

R-26: fallback silencioso de override inválido, seleção de base ambígua,
transporte de segredos e confusão entre caminho configurado e recurso preparado.
Preservar override definido inclusive vazio, descoberta limitada/determinística,
única base Git no cache ou caminho convencional, lista explícita de variáveis e
validação pelos consumidores. Docker conserva o contexto padrão e os overrides;
não inventar sockets, permissões, recursos ou credenciais. `plan` continua puro.
CodeQL conserva sua montagem limitada e cópia apenas de registry/git.

Skills lidas, pontes versão 1, sem delegação:
- Primária `.codex/skills/software-delivery/SKILL.md`, SHA-256 `c7b5a1b1dc347bf6fe7b6a0d4b40fdf5f64dedbbe75e58543fe670445645fb98`: seleção de instalações/caches e separação entre configuração e preparo.
- Auxiliar `.codex/skills/cli-engineering/SKILL.md`, SHA-256 `75ce12875adc3ee4c23910408c87a5475eb8b4d63d0445f23885f1e7391719c4`: precedência de overrides, efeitos no chamador e mensagens de pré-requisito.

T045 implementa e inspeciona; T046 exige execução posterior autorizada conforme
a política canônica. Nenhuma autorização histórica é reaproveitada.

## Correção do run-oUebC3O4 — 2026-11-07

D-13 / R-13 / REQ-04/09/10/11: corrigir causas demonstradas pelos logs sem reduzir
gates. Geiger 0.14.0 exige manifesto de pacote concreto (confirmado na fonte local
`cargo-geiger-0.14.0/src/main.rs`); percorrer todos os membros do metadata, preservando
relatório/exit individual, cobre inclusive membros fora da árvore do executável.
Fixtures devem criar AGENTS.md/README.md e relatórios completos Trivy/SARIF; a
rejeição de denominador vazio deve usar exit 2, preservando 1 para cobertura baixa.
Risco de falso aceite por fixtures incompletas ou supressões globais: manter
inventários, parsers e política de licenças; justificativas Ruff por ocorrência.
Preparo de ShellCheck divergente exige revisão/preparo explícito, sem editar hashes
do lock para contornar a rejeição. Downloads e licença própria dependem de decisão
do usuário; execução segue a política canônica e T014 permanece pendente.

T015 registra implementação/inspeção; T016 reúne os pré-requisitos pendentes.
Skill primária software-delivery, ponte versão 1, caminho efetivamente lido
`.codex/skills/software-delivery/SKILL.md`, SHA-256
`b0166f50c4532b55cae5ac7e4cde24c35767d56e7db142ea7001402fdd2b94a0`:
triagem dos inputs/artefatos, separação de preparo e execução e limites do resultado.
Não houve delegação. Evidências e originais em
`docs/validation/automation-run-oUebC3O4-20261107/`.

D-01 / R-01 / REQ-01: inventariar por conteúdo e preservar originais antes de remover.
Risco de fonte única/referência quebrada; cópia por arquivo em previous.zip, sem
modificar pesquisa/relatórios anteriores.
D-02 / R-02 / REQ-02: manter automate.py e execute/terminate; substituir configuração
genérica de pins absolutos/placeholder por plano Ec + ec.toml. Alternativa de preencher
exemplos manteria stacks sem consumidor e exigiria pins pessoais. Risco de perda de
exit/log, inferência de aprovação, downloads ou concorrência; testes negativos e lock.
D-03 / R-03 / REQ-03: política única, referências em entradas e só dois pacotes alterados.
Risco de drift; precondições e sincronização seletiva, preservação de source_files,
bundle e versões anteriores; autorização real para destino protegido.
D-04 / R-04 / REQ-04: comandos conforme manifests/guias, caches offline e harnesses
sequenciais em container dedicado; scanner ausente bloqueia. Risco de sobrescrever
histórico: Firefox grava por run, sem mudar cenários/oráculos de domínio.

## Skills consultadas e contribuição

- `.codex/skills/software-delivery/SKILL.md`, ponte versão 1; SHA-256 `86383b8494cab58e79cf2c31e2f0375a4851d6c60b9de23c89b8b066d3787e1f`. Primária: comandos/inputs reais e separação de preparo/verificação.
- `.codex/skills/cli-engineering/SKILL.md`, ponte versão 1; SHA-256 `530da9febf3cc02dad798db1c484a4dcffcdd40a5df3d660c755b197563ee466`. Auxiliar: plano, cwd, exit bruto/agregado e bloqueios explícitos.
- `/home/rodrigo/.codex/skills/.system/skill-creator/SKILL.md`; SHA-256 `6656e54755638e8efcf275a472b9672eaa8a9a1b9e59dc210e275b03b59e1e66`. Auxiliar para edição limitada das duas skills; software-testing foi lida como objeto de edição, sem ativar especialistas por catálogo.

Não houve delegação. Não foram carregadas todas as skills do catálogo. As versões
anteriores dos dois SKILL.md estão no backup; hashes atuais identificam os conteúdos
efetivamente usados após a revisão. Bibliotecas de aplicação não foram instaladas.

## Reintegração de Opengrep/OSV — rota completa

D-05 / R-05 / REQ-05: restaurar consumidores úteis, substituindo somente regras e
paths herdados. Ausência de configuração/instalação não fundamenta inaplicabilidade.
Opengrep 1.33.1 com regras locais e fixtures, fonte Rust/TS e inspeção textual de .vue;
OSV 2.7.0 offline nos três locks, inventário completo e bases registradas por hash.
Risco: falso aceite por skips/erro/ausência/base divergente; report parsers estritos,
versões e escopo explícitos. Sem coleta online do grafo nem download de executáveis.

Alternativas: scan OSV online enviaria dependências e dependeria de rede em cada
encerramento; offline separa preparo e observação, exigindo atualização explícita de
bases. Não inventar prazo de validade: registrar identidade/data e exigir revisão
operacional de atualidade. Fixtures de subprocesso testam o adapter; não comprovam
parsing/matching do motor, que continua bloqueado se a CLI estiver ausente.
Backups em docs/validation/scripts-security-20261105/previous.zip; relatórios
scripts-ec-20261105 permanecem intactos. Nenhuma skill instalada foi alterada.

Skills consultadas nesta reintegração (pontes versão 1):
- `.codex/skills/application-security/SKILL.md`, SHA-256 `0d992c0538df30bd5e0c6be689990184ec51671225809eac0f01759cc08257c4`. Primária: escopo de controles/scanners, limites, supressões e evidências sem falso aceite.
- `.codex/skills/cli-engineering/SKILL.md`, SHA-256 `530da9febf3cc02dad798db1c484a4dcffcdd40a5df3d660c755b197563ee466`. Auxiliar: wrappers, CLI, código bruto/agregado, diagnósticos e seleção parcial.

Não houve delegação, instalação global, mudança de produto, commit ou publicação.

## Migração shell — 2026-11-06

D-06 / R-06 / REQ-06: entrada automate.sh e bibliotecas Bash por responsabilidade,
jq para dados JSON, sem eval de políticas. Alternativa de wrappers sobre Python
violaria o pedido; cópia de todos os wrappers manteria duplicação e tarefas vazias.
Preservar fontes compactadas antes da remoção; atualizar callers. Manter pré-requisitos
separados do scan e não inventar thresholds/licenças. Linux com timeout/setsid/flock,
ambiente allowlist, runs privados e hashes antes/depois. Risco principal: regressão
de cancelamento/exit/relatório; testes negativos por subprocesso e validação estática.

Skills consultadas, pontes versão 1, sem delegação:

- Primária software-design, `.codex/skills/software-design/SKILL.md`, SHA-256
  `4e214fd5dbf141ee437814a5c817b6924a05e8ad75cf6bc208281155204f6143`:
  responsabilidades e consolidação de contratos repetidos.
- Auxiliar cli-engineering, `.codex/skills/cli-engineering/SKILL.md`, SHA-256
  `530da9febf3cc02dad798db1c484a4dcffcdd40a5df3d660c755b197563ee466`:
  migração de callers, seleção, stdout JSON e códigos de saída.
- Auxiliar software-testing, `.codex/skills/software-testing/SKILL.md`, SHA-256
  `fff974d6760dfae6f64837541beface3e16df32ba481b19830ec45e32365c1b9`:
  testes por subprocesso com oráculos para falhas e efeitos proibidos.

## Configuração de ferramentas — 2026-11-06

D-07 / R-07 / REQ-07: consumir a CLI toolbox existente com snapshots privados e
configuração somente da ferramenta selecionada; preservar relatórios/exit/imagem.
Não modificar adapters compartilhados nem executar Dockerfiles sem os locks reais.
Ausência de adapter é bloqueio; não habilitar fallback online nem instalar plugins.
PATH preserva executáveis do operador e acrescenta binários globais; CARGO_HOME
continua cache de dependências separado. Risco de falso aceite: testes negativos,
configuração explícita, rejects de omissão e inspeção de relatórios.
D-08 / R-08 / REQ-08: política conservadora de origens/licenças sem exceções,
falha por warnings RustSec, inventário de dependências e lints Python de segurança.
Duplicidade de versões é aviso, não vulnerabilidade automaticamente. Validade
operacional proposta nesta configuração: OSV 24h desde registro do snapshot,
RustSec sete dias desde último commit; os hashes não demonstram atualidade upstream.
Playwright autocontido usa API simulada; Firefox real continua obrigatório no E2E.
Não há certificação de segurança, aprovação legal de licenças ou limiar artificial
de cobertura/performance. Benchmarks sem produtor/política continuam bloqueados.

Skills efetivamente consultadas, pontes versão 1, sem delegação:
- `.codex/skills/software-delivery/SKILL.md`: Primária: inputs, preparo e execução; SHA-256 `86383b8494cab58e79cf2c31e2f0375a4851d6c60b9de23c89b8b066d3787e1f`.
- `.codex/skills/application-security/SKILL.md`: Auxiliar: supressões, fronteiras e falhas fechadas; SHA-256 `0d992c0538df30bd5e0c6be689990184ec51671225809eac0f01759cc08257c4`.

Observações de execução de D-07/08: preparo autorizou correção do snapshot Debian
e suporte opt-in SELinux no toolbox compartilhado, com backups e testes próprios;
nenhum adapter bloqueado foi implementado. Gitleaks recebeu uma exceção estrutural
para hashes do perfil, validada contra credencial sintética no mesmo arquivo.
O E2E revelou espera do processo incorreto e remoção precoce do perfil Firefox;
handle explícito e cleanup ordenado corrigiram o defeito, com reexecução real.
Relatório atual: docs/validation/tooling-20261106/report.md.


## Correção das pendências — 2026-11-06

D-09 / R-09 / REQ-04/05/07/08: triagem individual dos 102 achados Ruff,
valores SQL como variáveis psql quoted, HTTP fixo em loopback sem redirects,
sentinela aleatória e exceções de subprocessos por ocorrência justificada.
PATH é fronteira de confiança do operador; nenhum input remoto seleciona executáveis.
ShellCheck 0.11.0 em receita separada tem digest oficial, preservando a 0.10.0.
Plugins Cargo ausentes na busca ampliada são preparados localmente com hashes
de release verificados, sem instalação global. Adapters compartilhados Opengrep
1.33.1 e OSV 2.7.0 executam em imagens readonly/network none, com preparo explícito,
bases por hash e prazo, inventário completo e rejeição de falhas/skips/supressões.
O pedido atual autoriza corrigir a integração compartilhada e substitui a restrição
anterior D-07 de não modificar adapters. Escrita externa exige permissão do sandbox.

Skills consultadas novamente, pontes versão 1, sem delegação:
- application-security primária, `.codex/skills/application-security/SKILL.md`,
  SHA-256 `0d992c0538df30bd5e0c6be689990184ec51671225809eac0f01759cc08257c4`:
  triagem contextual, redução de interpretadores e verificações negativas.
- software-delivery auxiliar, `.codex/skills/software-delivery/SKILL.md`,
  SHA-256 `86383b8494cab58e79cf2c31e2f0375a4851d6c60b9de23c89b8b066d3787e1f`:
  artefatos oficiais, preparo separado e motores reais.

Evidências: `docs/validation/tooling-remediation-20261106/`; registros anteriores
permanecem preservados. Testes de contrato não substituem execução dos scanners.


Ampliação observada de D-09: OSV real encontrou 15 ocorrências de advisories nas
ferramentas frontend; atualizar versões corrigidas e repetir frontend/OSV/E2E.
SAST identificou SQL cujo identificador vinha de duas constantes; consultas
literais preservam os mesmos parâmetros e transação, sem supressão da regra.
Opengrep precisa locale UTF-8 e desativação explícita dos ignores embutidos para
cobrir o inventário incluindo tests/validation.rs. OSV 2.7.0 exige também cache
SCALIBR, confirmado na fonte versionada e no motor real. Teste de validade de
exceções passa a usar UTC, conforme o validador, sem alterar a política de expiração.
Skill Rust auxiliar consultada em `.codex/skills/rust/SKILL.md`: preservar queries,
parâmetros, toolchain 1.99.1/edition 2024 e validar limites com integração real.
SHA-256 da skill Rust: `da7b9ada8326b2d2cb4288ac6f67864c7b9defb833641470904c6fe9221d8891`.


## Gates padrão — 2026-11-07

D-10 / R-10 / REQ-09: promover os checks já existentes ao catálogo padrão, mantendo
uma definição por tarefa e deduplicação. Não criar runners paralelos. Coverage usa
target privado por tarefa e precede harness-build; o supervisor preserva seus
contratos e acrescenta métricas observadas ao resultado. Risco: contaminação de
build ou omissão por filtro; oráculos de catálogo e seleções em test_quality.py.

D-11 / R-11 / REQ-10: gate de linhas >=80% por Server/Agent/frontend, solicitado
explicitamente. LCOV com contadores, inventário independente das fontes, diretório
novo e hashes antes/depois. Rust cargo-llvm-cov all-targets/all-features; frontend
Vitest/provider V8 4.1.12 e include de TS/Vue não importados. Não adotar média global
nem arredondamento; arquivos sem relatório não são excluídos para alcançar o gate.
Risco: fontes omitidas, relatório velho ou produtor falho; fixtures de fronteira e
omissão. A cobertura real permanece desconhecida e pode reprovar.

D-12 / R-12 / REQ-11: manter Trivy 0.61.1 do contrato existente; fixar CodeQL 2.27.3
e packs do bundle correspondente (Rust 0.1.45 e JavaScript 2.4.8), security-extended.
Trivy usa DB schema 2 e checks embutidos vinculados ao binário. DB tem hash e
validade operacional máxima de 24h desde UpdatedAt upstream e NextUpdate futuro,
sem renovar timestamp local. CodeQL exige três bancos finalizados, vinculados a
fontes/manifests/configs e ao bundle por hash. Preparo explícito compartilha lock;
scan copia os artefatos e usa bwrap sem rede/configuração pessoal.
Alternativas rejeitadas: preparar/atualizar em scan introduziria rede e inputs
mutáveis; deixar bancos apenas no frontend omitiria Rust suportado pela versão.
Bwrap ausente bloqueia; falha de namespace não habilita fallback. Conservadoramente,
qualquer aviso/erro em notificações SARIF reprova; todo resultado não suprimido é
finding. Sem zero unsafe, supressões automáticas ou contratação/publicação.
Riscos: licença/elegibilidade, limites do extractor, duração/disco/RAM e defaults
de regras embutidas; fontes/limites/preparo em scripts/security/native-scanners.md.

Skills lidas nesta alteração, pontes versão 1, sem delegação:
- Primária software-delivery, `.codex/skills/software-delivery/SKILL.md`, SHA-256
  `b0166f50c4532b55cae5ac7e4cde24c35767d56e7db142ea7001402fdd2b94a0`:
  separação de preparo/scan, dependências fixadas e inputs por run.
- Auxiliar application-security, `.codex/skills/application-security/SKILL.md`, SHA-256
  `322ad2397adeceb69bcb2215d2ee589512a11cfb2ed0d2bb17cce10c801ce3ac`:
  fronteira de rede/configuração, supressões, redação e classificação de falhas.
- Auxiliar software-testing, `.codex/skills/software-testing/SKILL.md`, SHA-256
  `67fb6565d48fbad42b6c58f48caeaf16c76bcb448f518fe835d2ab480564d6a8`:
  oráculos independentes de limite, inventário e relatórios inconsistentes.

Registros originais anteriores à edição em docs/validation/default-quality-20261107/previous.zip.
Inspeção manual não equivale a scripts executados; ACs afetados permanecem UNVERIFIED.

## Responsabilidades Toolbox/Ec — 2026-11-07

D-14 / R-14 / REQ-12: usar o catálogo e adapters reais da Toolbox compartilhada,
sem editá-los. Trivy Docker 0.76.2 é adicional porque seu adapter somente cobre
vuln; preservar o gate nativo 0.61.1 evita perder misconfig/secret. Grype, Bandit e
Syft têm configurações explícitas; snapshots e imagens sem preparo não ganham
hash fictício. YARA-X permanece bloqueado por adapter e regras ausentes. Gitleaks
history é recusado porque o snapshot não inclui histórico. OSV mantém os três locks.
Atualização de DB é comando explícito separado; Toolbox prepara e Ec adota seu hash.
Syft confirma geração de inventário, preservando measurement e resultado bruto.
Alternativas rejeitadas: substituir integralmente o Trivy perderia cobertura;
inventar regras YARA ou aceitar ausência promoveria lacunas a sucesso.
Riscos: primeira execução, bases/imagens não preparadas e incompatibilidade nativa
das configurações; testes de contrato preparados e scanners reais ainda não rodados.

Skill primária software-delivery, ponte `sdd/chain/software-delivery.md` versão 1,
path `.codex/skills/software-delivery/SKILL.md`, SHA256
`b0166f50c4532b55cae5ac7e4cde24c35767d56e7db142ea7001402fdd2b94a0`.
Contribuição: separar ambiente/dados de política/inputs e preservar identidade e
cobertura dos consumidores. Sem delegação, download, commit ou alteração externa.

## Planejamento de conclusão limitado ao Ec — 2026-11-07

O [plano de conclusão](toolbox-completion-plan.md) detalha D-15 a D-18, riscos,
dependências T019–T024 e critérios C-01 a C-06 para regras YARA-X, locks reais,
suíte padrão e migração Trivy. Planejado, sem implementação ou execução. Toda
escrita de filesystem deverá permanecer no Ec, incluindo estado da integração;
o projeto Toolbox não será alterado. REQ-13 a REQ-18 / AC-13 a AC-18 registram o destino; AC-12 preserva a etapa
intermediária. AC-16 exige checks padrão e AC-17 condiciona a migração Trivy. Este planejamento não renova evidências antigas.

## Sincronização documental e ignore — 2026-11-07

A documentação vigente aponta para o contrato atual e para o plano de conclusão,
sem apresentar T019–T024 como implementadas. `.gitignore` prevê estado local
Toolbox/ferramentas/relatórios, preservando configurações, regras, locks e evidências
oficiais. Sua alteração não redireciona o executor. Documentos de domínio históricos
continuam subordinados aos guias vigentes e observações datadas são preservadas.

Skill primária desta atualização: technical-documentation, ponte versão 1,
`.codex/skills/technical-documentation/SKILL.md`, SHA256
`784a09861f93774ce4a3ee43da709e698b7815645c9ee43c27c9e811aa00b166`.
Contribuição: navegação/autoridades, estado atual versus destino e rastreabilidade
sem renovar evidências. Sem delegação, alteração externa ou scripts de verificação.
Relatório: `docs/validation/toolbox-docs-20261107/report.md`.

## Correções para o pedido de commit — 2026-11-07

D-15 / R-15: índices/volumes locais e biblioteca externa somente leitura.
D-16 / R-16: regras e adapter YARA-X próprios do consumidor, ainda planejados.
D-17 / R-17: paridade das três categorias antes da migração Trivy, ainda planejada.
D-18 / R-18: suíte padrão e medição Syft sem duplicação, ainda planejadas.

O run-Oc8k3QwU demonstrou drift de evidências, IDs não declarados diretamente
neste plano e fixture Trivy que buscava o parser no diretório de fontes da fixture.
Observações antigas foram arquivadas sem renovar hashes. A ponte local necessária
para executar a suíte dentro do Ec é implementada nesta correção; seu aceite depende
de reexecução completa. O primeiro run foi interrompido após confirmar que a CLI
externa gravava relatórios em seus volumes. Nenhum código da Toolbox foi alterado.

## D-19 / R-19 — integração STIC e retirada de ferramentas locais

REQ-19 / AC-19 / T025–T027. Rota completa por mudança de contrato e armazenamento.
Primária: software-delivery, ponte sdd/chain/software-delivery.md versão 1,
skill .codex/skills/software-delivery/SKILL.md e referência build-inputs-and-trust.
Contribuição: separar wrapper/config de instalação, preservar locks e evidências,
inventariar downloads e não inferir equivalência de scanners. SHA256 efetivo e
fonte do template constam em docs/validation/scripts-stic-20261108/migration.json.

Alternativas: conservar a ponte manteria divergência e downloads proibidos pelo
pedido; importar internals ou copiar adapters recriaria a plataforma. Adotado:
wrapper exato, config deslocada, tarefas locais em stacks, eliminação de bridge,
downloaders e instalações. A ausência de APIs públicas mantém gates bloqueados.
Não editar plataforma externa nem gerar locks/IDs substitutos por inferência.

R-19: limpeza impede reutilizar instalações locais; recibo de hash não é backup.
Fontes e configurações anteriores ficam em /tmp/ec-stic-before-20261108, fora do Ec,
para revisão local; binários/bases não têm backup criado nesta tarefa. Reposição
exige aquisição explícita externa. Histórico e índices remanescentes são somente
observações, não locais ativos de execução. Nenhuma ACL foi alterada.

## D-20 / R-20 — transporte nativo, REQ-20 a REQ-26

Rota completa. Wrapper comum com guard adicional para override vazio, sem API
consumer. Scripts mantêm automate.sh como coordenador; Python stdlib em
tools/quality/native_gates.py trata JSON/argv/sinais do gate, reutilizando seleção
inputs.sh e parser Ec existente. Não é serviço, novo schema ou cópia do executor.
A Toolbox mantém controle de versões/imagens/bases/caches. Ec não prepara nem
ativa instalação central nesta tarefa. Risco: instalação vazia, formatos ainda
não homologados e runtime Rust ausente na imagem candidata; nenhum recebe aprovação.

Snapshot é política do Ec, sem staging/export da plataforma. /project ro e /out
selecionado. Base deve ter identidade do diagnóstico, validade de 24h e validação
nativa; RustSec mantém sete dias. Registros de DB já publicados são evidência,
não seleção independente. Segredos não vão em argv nem resumo, streams privados
podem conter dados impressos pelo motor. Supervisor remove argv de metadados e
reserva 120s para limpeza. Mudança central entre passos força repetição.

Playwright ESM absoluto usa Node/browser central, sem node_modules host; build
estático e servidor Node stdlib são Ec. Firefox continua separado. CodeQL usa
bundle/packs centrais, build-mode none e montagens explícitas Rust/Cargo; não
instalar scanner/runtime como contorno. Relatórios parciais nunca aprovam.

Recuperação: cópia completa anterior em .local/native-migration-20261108/before.zip,
manifesto SHA-256 e status Git inicial; comparar precondições antes de restaurar
apenas arquivos desta integração. Nenhum checkout reset/prune ou troca central.

Skills consultadas, pontes versão 1, sem delegação:
- software-delivery: `.codex/skills/software-delivery/SKILL.md`, SHA-256 `b0166f50c4532b55cae5ac7e4cde24c35767d56e7db142ea7001402fdd2b94a0`; primária: preparo separado, entradas, identidade e recuperação.
- application-security: `.codex/skills/application-security/SKILL.md`, SHA-256 `322ad2397adeceb69bcb2215d2ee589512a11cfb2ed0d2bb17cce10c801ce3ac`; auxiliar: fronteira de montagem, logs e supressões.
- cli-engineering: `.codex/skills/cli-engineering/SKILL.md`, SHA-256 `1d1e7d70435a6469bfb9981227ecf0774c723cb4aec2f0ca498078ba568a54b8`; auxiliar: argv, streams, códigos e cancelamento.

## Limpeza por evidência — 09/11/2026

Escopo, critérios L01–L05, skills/ponte/hash, riscos e tarefas no
[plano da limpeza](../../../docs/validation/cleanup-20261109/plan.md).
Nenhuma interface ou política de gate foi removida. G01 retira marcadores de
diretórios preenchidos, G02 caches derivados e G03 a consulta temporária erase.md
da raiz, com arquivo histórico integral e guias nativos mantidos. O mapa corrente
de scripts substitui instruções antigas somente para operação; os registros
anteriores e hashes históricos não são reescritos. Não houve testes nesta tarefa.

## Adequação ao contrato central — 09/11/2026

REQ-27/AC-27 → D-21/D-22, R-21/R-22 → T035–T037. D-21 mantém exec,
TOOLBOX_BIN/PATH e seleção explícita de ambiente Docker/TOOLBOX_STATE nas duas
camadas; R-21 impede transportar o ambiente inteiro ou inferir autorização de host.
D-22 usa database_metadata upstream, sem recibo externo OSV nem prepared_at, e
Checks Bundle externo Trivy observado/estável; R-22 rejeita base velha, futura,
parcial ou divergente, bundle ausente/escrita e identidades misturadas.
Primária software-delivery, ponte 1, pacote .codex/skills/software-delivery/SKILL.md,
SHA-256 b0166f50c4532b55cae5ac7e4cde24c35767d56e7db142ea7001402fdd2b94a0.
[Plano, fontes, alterações e limites](../../../docs/validation/toolbox-alignment-20261109/plan.md).

## Cinco bloqueios Geiger/cobertura — 09/11/2026, rota completa

REQ-09/10/28/29 → D-23/D-24/D-25, R-23/R-24/R-25 → T040–T043.
O pedido vigente permite correções e inspeções, sem executar verificações ou
criar commits. As autorizações históricas de outras tarefas não são reutilizadas.

D-23 / R-23: copiar o mesmo Geiger 0.14.0 já disponível e corrigir sua descoberta
dep-info em fontes versionadas, com licenças, lock e inventário de hashes upstream.
Build/testes específicos offline em target privado, sem instalação global. A AST
identifica dados incorporados; grupos dep-info atribuem fontes Rust geradas a um
único pacote e o motor original fornece os contadores. Não remover arquivos nem
filtrar stderr/exit. Alternativas rejeitadas: dispensar warnings, ignorar extensões
indiscriminadamente, modificar o registro Cargo ou usar outro scanner. Risco:
parser/atribuição incompletos; desconhecidos, ambiguidades e parsing falham.

D-24 / R-24: os harnesses HTTP/PG existentes têm asserções de negócio e exercitam
superfícies sem testes Cargo. Coletá-los antes do relatório, com binários do run
instrumentados e companheiros em targets privados; nenhum relatório histórico
entra na medição. Manter fontes completas e mínimo de 80%, sem exclusões novas.
Encerramento por EOF em stdin privada existe somente com test-failpoints e flag
explícita, para saída normal do Server e gravação dos perfis. O preflight de
integração e os deadlines existentes permanecem; falhas não produzem aprovação.
Alternativa de repetir somente testes Cargo deixaria a mesma lacuna de coleta.

D-25 / R-25: acrescentar testes Rust de contratos e testes Vue/Pinia de estado,
eventos e ciclo de vida, com oráculos de rejeição, bytes, replay e autoridade.
Sem biblioteca DOM instalada e sem autorização de downloads, usar renderer Vue
de teste e explicitar o compiler-dom já presente como devDependency. Isso não
comprova DOM, foco ou navegador; os harnesses existentes continuam obrigatórios.

Skills lidas/aplicadas, pontes versão 1, sem delegação:

- Primária `.codex/skills/software-testing/SKILL.md`, SHA-256
  `67fb6565d48fbad42b6c58f48caeaf16c76bcb448f518fe835d2ab480564d6a8`:
  particionamento dos comportamentos, oráculos e distinção cobertura/aceite.
- Auxiliar `.codex/skills/rust/SKILL.md`, SHA-256
  `a2926aaeee5df8492c86acd31b09df7ba3c33545b146e635506962f053759b12`:
  toolchain/locks, parser de fontes e composição dos testes Rust.
- Auxiliar `.codex/skills/frontend-testing/SKILL.md`, SHA-256
  `67b711a02c687c87d153c6037ca872d30be3900c0b0a582b86f2d2716daaca06`:
  testes de sessão/componentes, debounce, polling e descarte de respostas.
- Auxiliar `.codex/skills/tool-output-engineering/SKILL.md`, SHA-256
  `90108fc6932bb514bbaaf320117d3727358d3c98afd4130f70a6c21e328d3ad6`:
  logs brutos/códigos nativos e show-env interpretado como dados, sem shell.

[Inspeção e limitações](../../../docs/validation/geiger-coverage-remediation-20261109/report.md).

## Estado local — 10/11/2026

A retenção passa a executar após o encerramento, ainda sob o lock do runner. A mudança afeta a supervisão e exige reobservação dos critérios de concorrência, recuperação, saída e integridade das entradas. Não renovar evidências antigas; os testes de integração desta mudança permanecem UNVERIFIED. Decisões e tarefas em [local-state](../local-state/plan.md).


## D-27 / R-27 — locks atualizáveis, REQ-31

Instrução explícita de 11/11/2026: permitir atualizações durante as verificações.
D-27 retira `--locked` dos comandos Rust, inclusive Geiger/coletor LLVM, e o
requisito exato de `syn`. Mantém `--offline`: não há autorização de download.
Cargo pode reutilizar a resolução existente; remover a flag não força upgrade.

R-27: aprovar tarefas executadas sobre versões diferentes ou ocultar alteração
concorrente de fonte. O supervisor conserva o inventário inicial/final e registra
somente alterações de locks existentes nos três caminhos conhecidos como
`updated_lockfiles` (path/before/after). Não atribui a origem da escrita.
Essas mudanças exigem reexecução com `dependency-resolution`, exit agregado 2;
adição/remoção de lock e demais mudanças mantêm `input-stability`. Cobertura
continua exigindo entradas estáveis. Nenhum rollback automático de locks.

Alternativas descartadas: congelar locks contradiz o pedido; ignorar seu drift
aprovaria versões diferentes; atualizar dependências implicitamente pela rede
excederia a autorização. Os resultados anteriores permanecem históricos.

Skills efetivamente lidas e aplicadas, pontes versão 1, sem delegação:
- `.codex/skills/cli-engineering/SKILL.md`, SHA-256 `75ce12875adc3ee4c23910408c87a5475eb8b4d63d0445f23885f1e7391719c4`; ponte `sdd/chain/cli-engineering.md`: primária: contrato dos argumentos Cargo, saída estruturada e condição de reexecução.
- `.codex/skills/observability-and-diagnostics/SKILL.md`, SHA-256 `196dc48f5a13977f2ccebf5b2bf21ea6f842b088e8e9f757e8ee22654341f566`; ponte `sdd/chain/observability-and-diagnostics.md`: auxiliar: distinguir falhas observadas de hipótese e recursos ausentes de caminhos não selecionados.

T047 implementa e inspeciona; T048 permanece pendente de execução autorizada.


## D-28 / R-28 — preparo efêmero, REQ-32

Por pedido explícito, o runner define shared e habilita renovação Trivy, mantendo
overrides. Consulta o toolchain ativo na raiz e reutiliza RustSec nas gerações
locais do Ox após a migração .cache; não altera perfis do shell nem recursos
externos durante a descoberta. O Cargo resolve por update offline antes dos
checks, sem impor versões de locks históricos. Downloads de crates ausentes
foram autorizados condicionalmente pelo usuário; bibliotecas incompatíveis
não são substituídas apenas por estarem no disco.

A renovação Trivy usa exec/maintenance da Toolbox ativa, com diretório vazio,
rede somente nas duas aquisições e diagnóstico próprio por etapa. Somente
ausência/expiração dispara preparo; adulteração e futuro reprovam. A inspeção
seguinte precisa observar a última publicação; scans mantêm identidade estável.
R-28: publicação parcial, mudança concorrente, autorização de rede e confusão
entre variável efêmera e dado persistente. Uma segunda aquisição que falhe
não aprova o gate; próxima execução reavalia o estado central disponível.
Sem imports internos, downgrade, relaxamento de idade ou retry infinito.

A manutenção observada revelou cache Java nativo de três dias: download-only
retornou zero sem renovar o conteúdo. A Toolbox ganhou --refresh-database,
restrita a download-only em manutenção; remove apenas a cópia do subdiretório
selecionado no staging e publica somente após sucesso. O Ec usa essa opção
para ambas as bases. A base anterior permanece intacta em falha. Não limpar
o snapshot central antes de baixar, pois isso deixaria consumidores sem base.

Métodos: software-delivery (preparo e identidades), vue3-engineering (proxy do
rascunho). T049 implementa; T050 exige ensaio posterior pelo fluxo autorizado.

Deny também recebe a base selecionada, por link em diretório temporário no
layout derivado da URL RustSec. Uma política temporária acrescenta somente
db-path via EC_DENY_DB_ROOT; preserva regras, idade e restrições de rede.
Não altera o checkout compartilhado nem replica o banco. Referência de layout:
`url_to_db_path` em `cargo-deny/src/advisories/helpers/db.rs`, fonte oficial
consultada da ferramenta instalada; não há seleção de versão por esse caminho.

Entrada `.codex/skills/software-delivery/SKILL.md`, SHA-256 `c7b5a1b1dc347bf6fe7b6a0d4b40fdf5f64dedbbe75e58543fe670445645fb98`, ponte `sdd/chain/software-delivery.md`, versão 1.

Entrada `.codex/skills/vue3-engineering/SKILL.md`, SHA-256 `4a8a4602db93e0380421e194c865d055795334052c15d7924085edc18c4825f2`, ponte `sdd/chain/vue3-engineering.md`, versão 1.

## D-29 / R-29 — configuração responsável e executores, REQ-33/34/35

Consolidar em `scripts/config/automation.json` o catálogo, componentes, seleção,
recursos, limites, ambiente e referências às políticas nativas. Um carregador
stdlib valida o contrato e projeta plano/dados para consumidores Bash/Python.
Políticas que pertencem a uma ferramenta permanecem no seu formato nativo,
referenciado uma única vez; não manter cópias de cobertura/projetos CodeQL.
Evitar um framework de plugins: manter executores existentes com responsabilidades
distintas (Cargo host, npm host, scanners Toolbox, serviços/harnesses locais).

Preparo Cargo ocorre uma vez por workspace, antes dos checks, com cache local e
toolchain ativo. Não compilar nem testar uma cópia particular do Geiger. A fonte
vendorizada existente permanece como histórico de trabalho, sem participação no
gate. Recursos ausentes não são instalados implicitamente. Renovação de bancos
fica explícita antes do scan, separada do uso offline, com mesma política de
diagnóstico e identidade. Serviço PostgreSQL existente dedicado pode ser iniciado
e é parado somente quando o run o iniciou; não criar/substituir imagens ou volumes.

Riscos: mudança de ferramenta Geiger reexpõe limitações nativas; não ocultá-las.
Preparo não pode declarar check aprovado nem misturar resoluções sem registrar.
Configuração não deve executar shell interpolado, aceitar chaves desconhecidas,
perder dependências ou transportar ambiente arbitrário. Falha de limpeza reprova.
Relatórios preservados podem conter dados privados: manter modos 0700/0600 e
redação dos scanners de segredos antes de exportar.

Métodos já lidos: software-design (primária, responsabilidades e consumidores) e
software-delivery (auxiliar, recursos e proveniência), pontes versão 1. Sem
delegação. T051–T054 separam mudança, inspeção e evidência executada.

Após esclarecimento, todos os browsers passam para Docker. A Toolbox externa
recebe `exec --browser`: escolhe a variante registrada compatível com a versão
ativa, sem mudar o ponteiro global ou baixar imagens. Uma variante ausente ou
ambígua bloqueia. O harness real compartilha oráculos entre Chromium/Firefox;
Playwright e servidor/proxy do build estão no container, com rede host explícita
para os serviços loopback. Controle por arquivos privados evita publicar um
endpoint de automação. Credenciais/IPC/downloads são temporários; somente relatório
sanitizado e identidade do browser permanecem. A imagem Chromium foi observada;
Firefox não foi baixado. Método auxiliar lido: frontend-testing, ponte versão 1.
Risco adicional: mudanças de viewport/foco e driver exigem reexecução real, não
reaproveitamento da aprovação histórica do Firefox/Marionette.


## D-30/R-30 — qualidade dos gates e triagem autorizada, 12/11/2026

Aplicar REQ-36/37/38 por validação compartilhada SARIF, diagnóstico do extrator,
grafo resolvido no plugin instalado e triagem Bandit no JSON canônico. Rejeitar
baseline genérica, nosec, limiar reduzido e sucesso apenas por exit/arquivo citado.
Riscos: falso verde sem semântica, arestas omitidas e revisão reaproveitada após
mudança. Oráculos: casos negativos independentes, motores reais e suíte final.
Métodos: software-delivery primária; application-security para triagem/negações;
rust para o grafo do plugin. Pontes versão 1; sem delegação.
- `.codex/skills/software-delivery/SKILL.md`: SHA-256 `c7b5a1b1dc347bf6fe7b6a0d4b40fdf5f64dedbbe75e58543fe670445645fb98`.
- `.codex/skills/application-security/SKILL.md`: SHA-256 `3cc0f13461e849cf31e43db95ba3cbcf004881f0b7ade8e7f3dd7cd03d5f884f`.
- `.codex/skills/rust/SKILL.md`: SHA-256 `d027c1be9dbc5164168075427aa90a15a351202eb5021d2433ac0a016addf50a`.


## D-31/R-31 — ampliação coerente de cobertura, REQ-39–42

Manter catálogo/seleção/alvos no automation.json e cada política no formato nativo
já referenciado. Packs externos são dados de regras com licença e proveniência,
não perfis alternativos. O Ec define cobertura e aprovação; Toolbox mantém
runtimes/imagens e sua configuração única. Não atualizar versões por inferência.

Ativar conjuntos completos suportados, preservando os diagnósticos e a rejeição
de execução parcial. Ruff inclui preview; Clippy usa all/pedantic/nursery/cargo,
sem restriction em bloco, que a documentação declara contraditório. A ampliação
pode revelar achados; não corrigi-los ou dispensá-los automaticamente. Histórico
Git e dotenv permanecem privados e redigidos. Imagens são informadas pelo operador,
exportadas por identidade e lidas sem socket Docker no scanner.

Software-delivery continua primária e application-security auxilia limites de
segredos, proveniência e rejeições; entradas e hashes já registrados em D-30
foram relidos. Sem delegação. O usuário autorizou o download dos catálogos e
indicou a instalação shared-toolbox em dev_audit. Seletores públicos de imagens
usam a mesma autoridade de exec; os IDs resolvidos são evidência de cada execução,
não uma cópia dos ponteiros na configuração Ec. A execução foi autorizada na retomada e concluída com resultados
reprovados preservados; não houve promoção a aprovação de segurança.

Questão auxiliar de preservação de saídas extensas: tool-output-engineering,
entrada efetiva .codex/skills/tool-output-engineering/SKILL.md, SHA-256
7a90694410e0313a1993b4ed5eeeab85d9ad6f089322ef9f95879d53c47af26e.
Ponte SHA-256 1572d4815e84baebcb55c9b0ab7077d73586d3cccae6cb2aba00202b8abaacfa.
Aplicação: preservar recibos/bytes/exit por arquivo sem ARG_MAX, pares de
metadados YARA sem perda e descartes Grype como pendências, sem promover
saída desconhecida a aprovação. Referências de formatos/fallback e avaliações
foram lidas; não há alegação de economia de tokens nem execução de avaliação
de seleção de agentes. Regressões reais/simuladas são distinguidas. Sem delegação.


## D-33/R-33 — somente Ec, 13/11/2026

Instrução vigente retira qualquer auditoria da Toolbox do consumidor. Remover
inputs.images, exportação/resolução e ramos de análise de imagens; conservar
filesystem Ec, os três locks, regras, severidades e controles de integridade.
Não criar toggle ou configuração alternativa. T069 implementa; T070 valida
regressões e scans Ec pelo runner autorizado. A disponibilidade e identidade
dos executores continuam sendo pré-requisitos operacionais. Não executar testes
ou reconstruções da plataforma externa. Registros anteriores permanecem históricos.

Método: software-delivery primária (fronteira consumidor/ferramenta),
application-security auxiliar (preservar detecção Ec e rejeições). Pontes versão 1;
entradas efetivas e SHA-256 em scope-ec-only-method.json no relatório da reparação.

## D-34 / R-34 — Inventários e prova de conteúdo

REQ-43/AC-43: fonte de membros é cargo metadata; helper stdlib enumera produção e
não infere denominador do LCOV. O comparador de inventário e o limiar continuam.
Para falsos positivos históricos, ler blobs locais com ambiente Git restrito,
prazo e tamanho limitados, sem exportar conteúdo. Reutilizar o matcher existente
apenas depois de comprovar contexto histórico. Um mapa paralelo de exceções por
commit repetiria as revisões; allowlist de caminhos apagaria achados. Ambos
rejeitados. Digests de evidência devem coincidir com bytes do arquivo referenciado
no mesmo commit. Indicadores exigem catálogo verificado e identidade de conteúdo.

Métodos: software-testing para oráculos negativos e application-security para
fronteira de classificação. A instrução atual autoriza testes/reexecuções e
correções; não autoriza downloads, reescrita de histórico ou publicação.

Métodos efetivos D-34/R-34: software-testing e application-security, entradas e
hashes observados no resumo revisado da consolidação; pontes versão 1.
