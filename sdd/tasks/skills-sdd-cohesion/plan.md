# Plano de coesão

Rota completa e perfil alto: contratos de seleção, autoridade e evidência transversais.

- D-01 / R-01: inventariar todo o conjunto e combinar leitura semântica com busca de repetições; contagem/hashes não provam análise semântica.
- D-02 / R-02: manter políticas nas fontes canônicas e métodos no pacote responsável; não unificar responsabilidades distintas por mera semelhança textual.
- D-03 / R-03: preservar metadados exigidos, fontes importadas e registros históricos; atualizar apenas contratos vigentes e seus consumidores afetados.
- D-04 / R-04: revisão independente por cenários e auditores existentes; gate atual, sem redução de critérios para passar.

Primária skill-creator, lida no caminho /home/rodrigo/.codex/skills/.system/skill-creator/SKILL.md;
auxiliar technical-documentation, lida em .codex/skills/technical-documentation/SKILL.md,
ponte sdd/chain/technical-documentation.md versão 1, para fontes canônicas e navegação.
Identidades/hashes das entradas lidas serão registrados na evidência.

Orquestrador é dono das alterações e documentos comuns. Dois analistas independentes
leem skills e SDD sem escrever. Revisão e validação serão atribuídas a novos contextos
sem participação na implementação. Vagas observadas: quatro na árvore, perfis e
mensagens disponíveis; criação bem-sucedida confirma reutilização de vaga.
Mudanças anteriores da integração de layout serão preservadas.

Superfície prevista docs: mudanças de métodos/contratos Markdown e catálogo JSON;
se houver código de ferramenta alterado, incluir scripts e testes pertinentes.
Estabilizar documentos e evidências antes do runner e entregar recibo ao validador.

Entradas metodológicas efetivamente lidas:

- `/home/rodrigo/.codex/skills/.system/skill-creator/SKILL.md` — SHA-256 `6656e54755638e8efcf275a472b9672eaa8a9a1b9e59dc210e275b03b59e1e66`.
- `.codex/skills/technical-documentation/SKILL.md` — SHA-256 `60c83c5c34472fcfb0c3c6ede11253ecb14f0eb2e1ea550de3fede94db68ccf7`.

Mudanças protegidas em .codex são preparadas em scripts estreitos com allowlist e
precondições por conteúdo, executados pela raiz sob permissão real. Os analistas
não escrevem no checkout; observações são integradas pelo orquestrador.
