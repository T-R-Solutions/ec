# Entrada enterprise com login e senha

Pedido de 15/11/2026: refatorar completamente a página inicial apresentada, mantendo paleta e famílias do DESIGN.md, com login e senha e pesquisa de aplicações enterprise modernas/ThemeForest. A instrução atual substitui a restrição histórica de composição TeamCity/token da tarefa login-rebuild.

REQ-01: composição original operacional, responsiva, com identidade Ec preservada.
REQ-02: formulário login/senha autentica no Server real, sem autenticação fictícia ou senha tratada como token.
REQ-03: credenciais protegidas, rejeições não enumerantes, limites e sessões revogáveis/expiráveis.
REQ-04: pesquisa referenciada, interação acessível, documentação e evidência atual.

- AC-01 → REQ-01: Entrada substancialmente nova preserva cores e famílias canônicas, formulário lidera a tarefa, sem ações ou dados fictícios.
- AC-02 → REQ-02: Credencial provisionada autentica via POST /api/v1/session; credencial inválida é rejeitada e a sessão emitida funciona com consulta/revogação existentes.
- AC-03 → REQ-03: Senha usa KDF mantido com salt, não aparece em argv/log/YAML/storage do navegador; limites de entrada e tentativas rejeitam abuso sem enumerar identidade.
- AC-04 → REQ-04: Campos rotulados, teclado, foco, mostrar/ocultar senha, pendência, erros e recuperação funcionam; desktop, tablet e celular/reflow não cortam controles.
- AC-05 → REQ-04: Pesquisa enterprise e ThemeForest identifica contribuições e limites; renderização atual é inspecionada e registrada.
- AC-06 → REQ-04: Testes pertinentes, revisão independente e entrada de aceite sobre inputs estabilizados comprovam os critérios.

Escopo: entrada e autenticação mínima necessária. Cadastro, recuperação de conta, SSO e telas operacionais não são adicionados. Identidades/permissões existentes continuam provisionadas administrativamente. Nenhum commit/publicação está autorizado. Downloads requerem autorização específica. Cobertura parcial da primeira jornada (autenticação e entrada), sem aprovar autoria/execução ou feature agregada.
