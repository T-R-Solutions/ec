# Instruções operacionais — Ec

Entrada operacional (GOV-03), subordinada à [constituição](sdd/constitution.md#governança-do-processo).
As permissões abaixo são a atribuição específica delegada a este arquivo; as demais regras
estão em [sdd/](sdd/).

## Para todo pedido

Siga [sdd/workflow.md](sdd/workflow.md) a partir da etapa 0. Use subagentes nos casos definidos
pela [triagem](sdd/workflow.md#triagem). Instruções de subdiretórios não podem contradizer
o SDD.

## Permissões que exigem pedido explícito

- Commit, tag, push ou publicação (inclusive pull request); para commit, consulte
  [commit-governance](.codex/skills/commit-governance/SKILL.md) e a
  [convenção local](sdd/procedures/commits.md) antes do stage.
- Downloads e manutenção central de ferramentas.
- Verificação completa (seção abaixo).

## Verificação completa

Quando a verificação completa for autorizada, use exatamente, da raiz do Ec:

```bash
TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox \
TOOLBOX_SELINUX_LABEL=shared \
  bash scripts/automate.sh run --scope complete
```

Não omita `TOOLBOX_BIN` nem presuma `toolbox` no PATH. Cargo e npm usam os caches já preparados
no host (`CARGO_HOME` ou `~/.cargo`); falta de dependência offline não autoriza download.
Com `EC_TRIVY_REFRESH=1` e `EC_GRYPE_REFRESH=1` (padrão do
[automation.json](scripts/config/automation.json)) os scans atualizam bases pela rede: isso é
download. Sem autorização de download no mesmo pedido, acrescente `EC_TRIVY_REFRESH=0` e
`EC_GRYPE_REFRESH=0` ao comando e registre a base usada. Operação e resultados do runner:
[scripts/README.md](scripts/README.md).

## Trabalho visual

[RQ-01 da constituição](sdd/constitution.md#requisitos-inegociáveis-do-produto).
