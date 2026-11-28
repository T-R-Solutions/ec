# ADR-005 — Base normativa da inspeção de estudos externos — 2026-11-27

Estado: adotada pelo pedido do mantenedor na task
[SKILLS-CATALOGO-20261127](../../sdd/tasks/SKILLS-CATALOGO-20261127.md).

## Contexto

O [ADR-004](ADR-004-sdd-model.md) adotou as ferramentas de governança do Ox. O
[AC-06 da task de adoção](../../sdd/tasks/ADOCAO-SDD-20261126.md#4---critérios-de-aceitação)
exigiu a ausência de conteúdo externo proibido. O scanner
[check-ox.py](../../tools/governance/scripts/check-ox.py) e seu suporte
[governance_support.py](../../tools/governance/scripts/governance_support.py) já atribuem
à GOV-01 a inspeção dos três estudos externos, mas esse ID não aparece na constituição.
Essas fontes demonstram a responsabilidade adotada e a referência sem destino; não
estabelecem que uma regra homônima tenha existido antes na constituição do Ec.

## Decisão

Recriar a GOV-01 na constituição para dar base normativa explícita à inspeção existente,
sem ampliar seu alcance. Ela cobre os arquivos versionáveis retornados por
`governance_files`, excluídos os transitórios e os links simbólicos que o scanner não lê,
nas superfícies de `INSPECTED_PREFIXES` e `INSPECTED_ROOT`:

- Prefixos: `sdd/`, `docs/`, `.codex/`, `.claude/`, `tools/governance/` e `scripts/`.
- Arquivos na raiz: `AGENTS.md`, `DESIGN.md`, `README.md`, `NOTICE` e `LICENSE`.

O objeto da inspeção são apenas os três estudos identificados em `EXTERNAL_DOCUMENTS`
de `governance_support.py` e em
[external-fingerprints.json](../../tools/governance/config/external-fingerprints.json).
O scanner reconhece seus nomes, hashes de conteúdo e sequências de assinaturas de linhas,
inclusive nos arquivos compactados suportados, e rejeita os casos que não consegue
inspecionar conforme os limites implementados. Não se presume detecção de toda
ofuscação, de qualquer estudo externo ou de toda a árvore do repositório.

A POL-07 permanece vigente: `reverse_engineering_teamcity/` continua referência histórica,
sem reescrita de evidência para aparentar atualização. A GOV-01 não proíbe essa pesquisa.
Os IDs POL/GOV/RQ não são reaproveitados para outra regra, e lacunas são permitidas.
Recriar a GOV-01 mantém a responsabilidade que o scanner já cita.

## Alternativa descartada

Reatribuir a inspeção a um ID existente, como GOV-04: confundiria a inspeção de estudos
externos com o catálogo e o método das skills, além de mudar a responsabilidade já citada.
Remover a checagem também descartaria uma garantia exigida pelo AC-06 da adoção.

## Motivo e consequências

A decisão resolve a referência normativa ausente preservando o comportamento e a
rastreabilidade da adoção. As citações dos scripts passam a ter destino na constituição.
Nenhum estudo, fingerprint, superfície inspecionada ou formato suportado é acrescentado;
a verificação continua limitada ao reconhecimento implementado. O catálogo de skills,
os gates, as rotas, os estados, a evidência e as permissões efetivas não mudam por este ADR.

## Gatilho de revisão

Reabrir se mudarem os estudos ou fingerprints, `INSPECTED_PREFIXES`, `INSPECTED_ROOT`, a
seleção de arquivos ou os limites e formatos da inspeção, se um teste demonstrar uma
lacuna na detecção prometida, ou se a regra interferir na preservação histórica da POL-07.
