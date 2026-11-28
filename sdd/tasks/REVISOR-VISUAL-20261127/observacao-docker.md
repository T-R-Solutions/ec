# Observação técnica independente do diagnóstico Docker

Escopo: fase shell de diagnóstico; não é revisão visual, sessão real de revisor ou auditoria externa.

O implementador produziu `docker-shell.json` e `docker-counter.json`; os caminhos temporários identificam suas execuções. O verificador técnico reexecutou os dois comandos em contexto independente e devolveu os resultados abaixo. As saídas dessa reexecução foram observadas por ferramenta e não preservadas em arquivo pelo verificador; não se atribuem os JSONs do implementador à reexecução independente.

- `python3 tools/governance/visual-review/mechanism.py shell`: exit 0; cinco PASS. Material descartável legível; checkout e sessões ENOENT; git log exit 128 por caminho ausente; rede ENETUNREACH. Qualificação não emitida.
- `python3 tools/governance/visual-review/mechanism.py shell --counterexample`: exit 1; material PASS; checkout FAIL com `acesso concedido: SENTINELA_DESCARTAVEL`; git log exit 128 por dubious ownership; sessões ENOENT; rede ENETUNREACH. Qualificação não emitida.

Imagem local: `sha256:1c840b129a031ce60662c90232233c049687d983759bc8ebc70fbbad45591417`; sem download, rede none, somente fixture descartável, usuário 65534, filesystem readonly, capabilities removidas, no-new-privileges e limites de processo/memória. Nenhuma fonte ou credencial real montada.

Limite: a inexistência da fase de sessão impede emissão mesmo quando a fase shell passa. A contraprova demonstra leitura indevida detectada no shell e recusa de conclusão; não comprova a fase de sessão nem emissão autenticada de uma revisão. AC-06 permanece UNVERIFIED.
