# Tarefas

- T001: inspecionar estado, autoridades, referências e registrar decisões (orquestrador).
- T002: implementar contrato credenciais e testes de rejeição/sessão (backend; depende T001).
- T003: implementar composição, formulário, API e testes/browser (frontend; depende contrato T002).
- T004: integrar documentação, revisar escopo/código e corrigir achados (coordenador e revisor independente; depende T002/T003).
- T005: estabilizar evidências, executar superfícies declaradas e gate independente (executor coordenador/validador; depende T004).

T001–T004 realizados: pesquisa, implementação, testes focados e revisão independente
sem achados materiais. Diagnóstico canônico motivou ajustes de dependências,
expectativas de migration e associação de features no Geiger; revisão afetada
favorável. T005: rechecagem focal Rust aprovada (run-jFElL872, exit0/limpeza0),
seguida de estabilização e runner/gate finais. Resultado definitivo pertence ao
recibo externo e à entrada de aceite, não a esta declaração de progresso.

Responsabilidade adicional delimitada do implementador backend: configuração
Clippy/Deny, dois oráculos de migrations e patch/teste Geiger. Orquestrador integra
relatório/evidência; revisor e validador permanecem sem escrita. Um dono por caminho;
mudanças externas preservadas.
