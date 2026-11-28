# ADR-006 — Gate verificável de revisão visual

- Data: 2026-11-28
- Estado: adotado no escopo autorizado; qualificação operacional pendente
- Task: [REVISOR-VISUAL-20261127](../../sdd/tasks/REVISOR-VISUAL-20261127.md)

## Motivo

O [contrato do workflow](../../sdd/workflow.md#papel-revisor-visual) exigia uma revisão
independente, mas a declaração de isolamento e a igualdade de hashes não comprovavam
a execução nem a procedência de um parecer. A revisão precisa ser vinculada à sessão
efetivamente qualificada, aos critérios e ao material renderizado observado.

## Decisão

Declarar impacto de layout em todo registro novo, com superfícies ou motivo. Apenas
os dois registros anteriores identificados no contrato são isentos; datas retroativas
não ampliam a exceção. Conferir a declaração na triagem e contra a mudança efetiva na
etapa 8. Layout aplicável exige AC visual e parecer; falta de qualificação bloqueia o
aceite, preservando execução de trabalho independente.

Qualificar o mecanismo em duas fases: shell e a própria sessão que fará a revisão,
com ensaios positivos/negativos reais. A configuração canônica cobre imagem, montagens,
rede, cliente, ferramentas e comando. Recibo emitido pelo supervisor protegido liga
task, revisão, ACs e seus hashes, sessão, configuração, materiais, qualificação e
parecer. `validate.py` e `sddtask.py` compartilham o contrato de verificação e exigem
APPROVED para o mesmo AC no parecer.

A procedência depende de autoridade provisionada pelo mantenedor fora do controle
do executor. A âncora protegida é fixa; chave entregue pelo próprio recibo não concede
confiança. O supervisor e o adaptador devem ser instalados como cópias protegidas,
com chave privada fora da sessão. O [procedimento](../../tools/governance/visual-review/README.md)
documenta implantação, contratos e retomada. A implantação não foi executada nesta task;
diagnóstico shell e fixtures assinadas não representam uma sessão de IA isolada.

O workflow conserva obrigação, restrições, limiar, estados e encaminhamento; rubrica,
metadados e relato vivem na skill genérica `design-review`, após a migração autorizada
e conferida contra a base da skill na r2. O contrato do adaptador exige mounts e
positivo de rede condicional nas duas fases; só o pacote pode ser montado. A fonte
lógica `staged-package` referencia o staging entregue pela autoridade, sem expor
caminhos do host na sessão nem tornar o hash dependente de diretórios efêmeros.
O diagnóstico usa listener local disponível por controle positivo, mountinfo com
lista explícita e busca de sentinela por conteúdo; erro interno do Git não é negação.

A r3 parametriza o arquivo positivo de `probe_program`, com leitura binária de um
arquivo já entregue sob `/material`. As fases shell e sessão usam os mesmos bytes
gerados. O padrão `allowed.txt` permanece no diagnóstico. O pacote real conserva a
allowlist e os negativos continuam obrigatórios.

A decisão D-1 interpreta credencial como valor com autoridade de acesso. Admite o
marcador fixo público `ec-visual-review-public-marker-v1` em `ANTHROPIC_API_KEY`, sem
autoridade, registrado junto da versão efetiva na string `client` da configuração.
O porteiro valida o marcador e recusa outros valores antes de qualquer repasse,
descarta `x-api-key` e `authorization` recebidos e injeta a chave real externa.
E0-1 exige somente o marcador esperado na sala e E5-4 verifica a detecção de outra
credencial. O [procedimento](../../tools/governance/visual-review/README.md#marcador-público-e-credencial-externa)
define os cabeçalhos, as observações e a retomada dos ensaios reais.

## Alternativas

- Instrução textual, contexto sem histórico ou checkout somente leitura: não impede
  ferramentas, rede e pontes de revelar fontes ou histórico.
- Hashes ou assinatura com chave escolhida pelo executor: identificam bytes e permitem
  autoatestação, sem provar emissão pelo mecanismo.
- Só fase shell ou cliente simulado: não cobre as ferramentas efetivas da sessão real.
- Reutilizar a qualificação da auditoria externa: fronteiras e permissões diferentes;
  não comprova a revisão visual.
- Instalar autoridade/cliente automaticamente: extrapola diretórios e permissões desta
  task. Falhar fechado e registrar retomada preserva o contrato.
- Reescrever a sonda no kit ou acrescentar material fora do pacote: rompe a igualdade
  de programas ou a fronteira de insumos. Parametrizar o positivo no Ec preserva ambas.
- Colocar a chave real na sala: concede autoridade ao cliente. O marcador público e
  a injeção externa condicionam a integração a controles verificáveis do porteiro.

## Consequências

O gate pode rejeitar aprovação falsa antes da disponibilidade do revisor real. Aceite
visual depende de provisionamento separado e qualificação observada; a task permanece
incompleta com AC obrigatório UNVERIFIED. Tests simulados verificam decisão e vínculos,
não isolamento de uma IA. OpenSSL e administrador do host integram a fronteira de confiança.
Namespaces que ocultam a propriedade real dos arquivos podem bloquear a conferência;
não justificam reduzir proteção. Retenção do spool e rotação de autoridade pertencem
ao mantenedor. Revisão técnica, revisão visual e auditoria externa seguem separadas.

A aceitação do marcador especifica obrigações para o kit. Autenticação real, ausência
de outra credencial na sala, restrição de rede e prazo total continuam pendentes de
ensaio. A instalação da r3 exige um novo commit identificado e autorizado, extraído
pelo mantenedor antes da qualificação. O supervisor de `9f1c3c0` precisa ser substituído
pela cópia que contém a parametrização. Alterar o marcador altera o hash qualificado.

## Gatilho de revisão

Rever este ADR se mudar a fronteira de autoridade, cliente/ferramentas, mecanismos de
rede/arquivos, formato assinado, política de confiança, ou se ensaio mostrar acesso
indevido/falso aceite. Qualquer mudança de configuração invalida qualificação anterior
e exige nova observação antes de aceitar parecer dependente.
Rever também se o marcador adquirir autoridade ou se o porteiro admitir credenciais
da sala, repassar cabeçalhos de autenticação recebidos ou expuser sua chave real.
