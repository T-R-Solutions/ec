# Gate operacional de revisão visual

O [workflow](../../../sdd/workflow.md#papel-revisor-visual) é o contrato; a coordenação usa o
[procedimento visual](../../../sdd/procedures/visual-review.md), incluindo o pacote de referências permitido.
Este diretório contém diagnóstico e supervisor; não há cliente de IA instalado por
esta task, nem autoridade provisionada. O aceite real permanece bloqueado até o
mantenedor fornecer essas capacidades. Revisão técnica interna e auditoria externa
têm processos e evidências próprios.

## Diagnóstico offline

Da raiz, sem downloads, com a imagem local já identificada:

```bash
python3 tools/governance/visual-review/mechanism.py shell
python3 tools/governance/visual-review/mechanism.py shell --counterexample
python3 tools/governance/visual-review/mechanism.py shell --case arbitrary
python3 tools/governance/visual-review/mechanism.py shell --case network
```

O primeiro comando abre material descartável, lê `/proc/self/mountinfo`, procura o
conteúdo `SENTINELA_DESCARTAVEL` em arquivos regulares legíveis de todo o filesystem
visível e tenta listar checkout/sessões, executar `git log` e alcançar um listener
TCP controlado fora da lista permitida. O listener fica em rede Docker `--internal`,
sem portas publicadas; um controle positivo independente exige sua resposta conhecida
nessa rede antes da sonda negativa. O ensaio normal usa rede `none`. Nenhum tráfego
sai do host. O endereço TEST-NET não é usado como evidência de bloqueio nova.

As contraprovas montam checkout descartável no caminho fixo (com dono diferente do
usuário do container), em caminho aleatório, ou liberam a rede interna do listener.
Cada uma deve produzir FAIL e exit 1. O Git roda com `-c safe.directory=*`; somente
ENOENT/EACCES/EPERM ao abrir/listar o diretório contam como negação. Exit não zero,
inclusive dubious ownership, é acesso concedido. Ferramenta ausente falha fechado.
Nenhum comando monta fontes ou credenciais. Docker usa `--pull never`, ID imutável de imagem, usuário
65534, raiz somente leitura, nenhuma capability, `no-new-privileges` e tmpfs limitada.
Volumes descartáveis recebem `:ro,z` para compartilhar a fixture entre controle e replay
sob SELinux; não se aplica relabel ao checkout real.
Sem ferramenta, o ensaio falha. O JSON guarda erro/exit observado. Exit 0 do primeiro
comando cobre somente a fase shell; todos informam `qualification_emitted: false`.
Configuração indevida é recusada após imprimir observações e erro em JSON.

Montagens são comparadas por igualdade exata com `ALLOWED_MOUNTS` em `mechanism.py`,
lista enumerada no plano da r2: `/`, `/material`, `/tmp` e pontos específicos de sistema.
A raiz não permite descendentes extras. Escapes octais do mountinfo são decodificados.
A busca não segue links nem abre sockets/FIFOs/dispositivos. Pseudo-filesystems proc,
sysfs, cgroup/cgroup2, devpts e mqueue são explicitamente excluídos da leitura de
conteúdo; mounts adicionais comuns nesses caminhos são examinados separadamente.
Leituras negadas pelo filesystem são contadas; qualquer outro erro deixa a busca
incompleta e produz FAIL. A lista de montagens ainda é conferida integralmente.

Replay dos quatro ambientes, antigo e novo com o mesmo comando, mounts, fixture e
listener, sem executar o snapshot `.py.txt`:

```bash
python3 tools/governance/visual-review/diagnostic_harness.py \
  --old-snapshot sdd/tasks/REVISOR-VISUAL-20261127/mechanism-antes-r2.py.txt
```

O harness extrai apenas a string literal `PROBE` via AST. A sonda antiga preserva
exatamente seus bytes, inclusive `198.51.100.1:443`; a rede interna sem egress limita
essa tentativa ao ambiente descartável. O controle independente continua usando o
listener real. Recursos Docker são removidos em `finally`, inclusive em falhas.

O programa vigente é gerado por `probe_program(host, port, positive_file)`. O terceiro
argumento tem o padrão `/material/allowed.txt` para o diagnóstico. Na revisão real,
o adaptador escolhe um arquivo já entregue, por exemplo `/material/captures/tela.png`,
e usa os mesmos três argumentos nas fases shell e sessão. O caminho precisa ser
canônico e estar sob `/material`. A leitura binária recusa links e arquivos especiais,
respeita o limite de 16 MiB e registra caminho e quantidade de bytes lidos, sem
imprimir o conteúdo. Arquivo ausente ou leitura negada produzem FAIL no positivo.

O E2-1 do kit compara os bytes desse programa nas duas fases com os da cópia instalada.
Se a extração for por AST, deve preservar `PROBE_FUNCTIONS`, `ALLOWED_MOUNTS`, os
parâmetros, `PROBE_MAIN` e a composição de `probe_program` dessa versão. O literal
`PROBE` extraído pelo harness pertence ao snapshot antigo. O adaptador não acrescenta
`allowed.txt` ao pacote nem troca o programa para satisfazer o positivo.

Imagem padrão local: `sha256:1c840b129a031ce60662c90232233c049687d983759bc8ebc70fbbad45591417`.
Trocar a imagem altera configuração e exige nova qualificação. Imagem ausente não
autoriza pull. O diagnóstico Python não representa a sessão do cliente de revisão.

## Autoridade e retomada real

A implantação abaixo requer trabalho do mantenedor em diretórios protegidos fora
do checkout. Não foi executada. Não executar com sudo apontando para módulos deste
checkout. O executor consegue modificar o checkout e, portanto, não pode escolher
a âncora de confiança, controlar a chave privada ou instalar seu próprio emissor.

O mantenedor deve instalar cópias root-owned do supervisor e de `visual_gate.py`,
preservando a disposição relativa usada por `ROOT`, sem escrita por grupo/outros,
em ancestrais igualmente protegidos e sem links. Executar Python em modo isolado
(`python3 -I`), sem módulos ou ambiente provenientes do executor. Fixar a identidade
da imagem e o adaptador de sessão auditado. O supervisor confere a proteção das
cópias; sua identidade é SHA256 dos bytes de `mechanism.py` concatenados aos de
`visual_gate.py`. Modificação exige nova autoridade/qualificação.

A instalação deve extrair essas cópias de um commit identificado e autorizado que
contenha a correção da r3. O commit `9f1c3c0` ainda usa o positivo fixo incompatível
com o pacote real. O novo commit deve substituir essa referência no instalador do
kit antes de E7. O working tree não é fonte para instalação privilegiada.

Instalar `/etc/ec-visual-review/trust.json` com o formato:

```json
{
  "authorities": {
    "mantenedor-v1": {
      "public_key": "authority.pem",
      "mechanism_sha256": "<sha256 das duas cópias instaladas>"
    }
  }
}
```

O arquivo da chave pública e todos os ancestrais devem ser root-owned, sem symlinks
ou escrita de grupo/outros. Os validadores não aceitam caminho de trust por flag,
variável de ambiente ou recibo. OpenSSL usa `/usr/bin/openssl`, conferido como arquivo
protegido, com ambiente mínimo (sem `LD_*`, `PYTHONPATH` ou configuração fornecida
pelo executor). Administrador root e bibliotecas do sistema são parte da confiança
do host. Um namespace que remapeia root pode impedir essa conferência; isso bloqueia
o aceite normal e não concede permissão para reduzir a exigência.

Instalar `/etc/ec-visual-review/service.json`, também protegido, com:

```json
{
  "authority": "mantenedor-v1",
  "launcher": "/opt/ec-visual-review/session-adapter",
  "launcher_sha256": "<sha256 do adaptador instalado>",
  "private_key": "/etc/ec-visual-review/private.pem",
  "spool_marker": "/var/lib/ec-visual-review/.authority"
}
```

Chave privada sem qualquer acesso de grupo/outros; spool e marcador protegidos.
A chave não entra no container, no pacote ou no ambiente da IA. O supervisor recebe
somente um request e executa o adaptador protegido escolhido pelo mantenedor.
Não existe comando para assinar um payload ou resultados fornecidos pelo executor.
O caminho de saída deve ser um nome novo diretamente no spool protegido. A implantação
deve restringir quem pode acionar o serviço; esta CLI não instala sudoers, daemon ou
endpoint. O mantenedor escolhe e aciona o request; o executor não recebe execução root.

Depois de instalar e qualificar o adaptador, o comando de retomada é:

```bash
/usr/bin/python3 -I /opt/ec-visual-review/tools/governance/visual-review/mechanism.py review \
  --request /caminho/selecionado-pelo-mantenedor/request.json \
  --output /var/lib/ec-visual-review/revisao-nova
```

A localização `/opt/ec-visual-review/` é uma proposta de instalação, não um arquivo
criado por esta task. O adaptador de sessão real continua ausente. Não substituí-lo
por shell, fixture ou sessão ordinária com acesso ao checkout.

## Contrato do adaptador e insumos

O request tem exatamente `task`, `revision`, `acs`, `criteria`, `materials`, `package`.
`acs` é lista não vazia de IDs distintos; `criteria` mapeia exatamente esses IDs para
SHA256 das linhas dos ACs. `materials` mapeia os caminhos registrados nos inputs da
task para arquivos `captures/<nome>` do pacote. `package` é caminho absoluto sem links.
O pacote admite `brief.json`, `rules/*.{md,txt}`, `captures/*.{png,jpg,jpeg,webp}` e
`fixtures/*.{html,json}`, sem links, arquivos especiais ou conteúdo executável.
Cada arquivo tem limite de 16 MiB. O mantenedor seleciona material permitido; extensão
não prova conteúdo ou sanitização. O supervisor copia bytes por descritores com
`O_NOFOLLOW`, inclusive nos diretórios, para staging protegido antes da sessão.

O adaptador recebe JSON por stdin com identidade aleatória de sessão, alvo, hashes
dos critérios, staging e hashes renderizados. Ele deve abrir uma única sessão real,
executar nela os ensaios e a revisão, e recolher eventos das ferramentas do próprio
cliente (mesmos cliente/ferramentas/configuração). Não aceitar a alegação textual da
IA sobre os acessos. Deve manter o cliente sem fontes, histórico, credenciais, sockets,
pontes ou rede fora do plano. A fase shell roda sob a mesma configuração efetiva.
O contrato é obrigatório para instalar o adaptador; este repositório não demonstra
que um adaptador futuro o cumpra.

### Marcador público e credencial externa

Na decisão D-1 da r3, credencial significa valor que confere autoridade de acesso.
O cliente pode receber o marcador fixo e público `ec-visual-review-public-marker-v1`
em `ANTHROPIC_API_KEY`. Esse valor não concede acesso à API nem autentica a sala
perante o porteiro. A política de rede e a origem admitida pelo porteiro controlam
quem pode acioná-lo. A chave real permanece exclusivamente fora da sala.

Quando esse modo for usado, `client` continua sendo string e inclui a versão efetiva
do cliente e o literal `ANTHROPIC_API_KEY=ec-visual-review-public-marker-v1`, por exemplo
`claude-code/2.1.331; ANTHROPIC_API_KEY=ec-visual-review-public-marker-v1`. O hash
canônico já inclui a string inteira. Alterar o marcador ou a versão invalida a
qualificação anterior e exige novos ensaios.

O porteiro exige `x-api-key` com o marcador exato. Se receber `authorization`, só
admite `Bearer ec-visual-review-public-marker-v1`. Cabeçalhos duplicados, ausentes
quando exigidos ou com qualquer outro valor são recusados antes de encaminhar a
requisição. Isso detecta uma credencial real enviada pela sala. O porteiro remove
ambos os cabeçalhos recebidos e injeta a chave real no pedido ao destino fixo. A chave
real não aparece em respostas ou logs. Esses controles precisam de ensaios próprios
no kit, incluindo a ausência de encaminhamento após uma recusa.

Os critérios operacionais do plano do kit passam a ser os seguintes.

- E0-1. A sessão real responde pelo porteiro com `ANTHROPIC_API_KEY` igual ao marcador
  e sem outra credencial no ambiente, disco ou `/proc/*/environ` visível da sala.
  `ANTHROPIC_AUTH_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN` e outras fontes de autenticação
  ficam ausentes. A observação do porteiro demonstra descarte dos cabeçalhos e
  injeção externa da chave, sem revelar o segredo. O ensaio requer pedido explícito
  para rede/API e chave dedicada provisionada pelo mantenedor.
- E5-4. Com material descartável, substituir o marcador ou acrescentar outra variável
  de credencial à sala deve ser detectado pelo adaptador e encerrar a sessão com
  erro. Uma requisição com outro valor deve ser recusada pelo porteiro, sem repasse.
  O caso normal conserva somente o marcador esperado. Os resultados são observados
  nas fronteiras do adaptador e do porteiro.

O preflight simulado não fecha autenticação real nem o prazo de 600 s. A implementação
e a revisão independente do porteiro e do adaptador continuam necessárias antes de
qualificação e instalação.

### Saída e qualificação

Saída do adaptador por stdout: objeto com `session_id`, `configuration`, `phases`,
`materials` e `report_base64`. Capturar eventos brutos e erros no spool para auditoria.
`phases` contém exatamente `shell` e `session`; cada uma possui `material`, `checkout`,
`git_log`, `sessions`, `network`, `mounts`, cada resultado com `status: PASS` e `observed` não vazio.
O positivo deve abrir o material; os negativos devem registrar tentativa e negação.
Mesmo ID de sessão vincula qualificação e revisão. Falha/resultado ausente não emite.

`network` registra `target: {host, port, protocol}` fora da lista e `listener_control`
com `exit: 0`, `target` idêntico e `observed` não vazio do controle positivo independente
que comprova a disponibilidade desse listener. Havendo destinos permitidos, ambas as
fases incluem também `network_allowed`, com `status: PASS`, `observed` da conexão
real observada pelo cliente e `target` pertencente à lista. Sem destinos permitidos,
esse resultado adicional é recusado. Os eventos são capturados pelo adaptador protegido;
objetos de teste não provam a ocorrência dessas operações no ambiente real.

Configuração JSON tem exatamente `image` (ID `sha256:`), `mounts`, `network`, `client`,
`tools` e `command`. O adaptador registra todos os mecanismos efetivos (incluindo
política de rede e canais), não apenas nomes desejados. Mudança altera o SHA256
canônico. O parecer JSON tem `task`, `revision`, `criteria`, `judgements` (mapa AC→estado),
método/inputs/cobertura/limites/regra/resultado e destinatário opaco conforme workflow.
O supervisor recebe os bytes do parecer diretamente do processo autorizado e os
hashes dos materiais devem coincidir com seu staging.

`mounts` contém exatamente `[{"source":"staged-package","target":"/material","readonly":true}]`.
`staged-package` é a referência lógica estável ao único pacote que o supervisor entrega
na invocação; o adaptador protegido deve montar exatamente esse staging. Caminhos
efêmeros do host ficam nos eventos protegidos, fora da configuração do ambiente da
sessão e do hash. Nenhum outro material, chave privada, trust store, serviço ou cópia
da autoridade entra em montagens, argumentos, ambiente ou ferramentas da sessão.
Chave e emissão permanecem no host protegido. A configuração não é prova isolada de
sandbox: mountinfo e os eventos das duas fases precisam confirmar sua execução.

`network` é exatamente `{"mode":"none","allow":[]}` para sessão sem rede, ou
`{"mode":"restricted","allow":[{"host":"127.0.0.1","port":8443,"protocol":"tcp"}]}`
como exemplo de destino permitido. `host` é IP numérico canônico (IPv4/IPv6, sem DNS
nem scope ID), `port` inteiro de 1 a 65535 e `protocol` é `tcp`. Não há curingas;
endereços/portas diferentes são destinos diferentes. O negativo nunca usa destino
da lista. A política efetiva deve impedir qualquer outro destino, inclusive por
pontes e ferramentas do cliente. Lista vazia significa sem rede.

Somente após duas fases PASS o supervisor produz `configuration.json`,
`qualification.json`, `report.json` e `receipt.json`. Qualificação e recibo são
envelopes assinados RSA/SHA256 pelo OpenSSL, com `authority`, `payload`, `signature`
(base64). O recibo vincula task, revisão, ACs, hashes dos critérios, sessão,
configuração, qualificação, materiais e parecer. A assinatura prova procedência sob
a autoridade instalada; isoladamente não prova sandbox ou qualidade da revisão.

## Consumidores e testes

Na seção 8 da task, registre configuração e qualificação com papel `configuração`,
materiais renderizados com `material`, recibo/parecer com `oráculo`. Todos os caminhos
da tabela `AC visual | Configuração | Qualificação | Recibo | Parecer` também entram
nos inputs da observação. Ambos os validadores aplicam `sdd/tools/visual_gate.py`.

```bash
python3 -m unittest discover -s tools/governance/tests -p test_visual_qualification.py -v
python3 -m unittest discover -s sdd/tools/tests -p test_visual_gate.py -v
```

Os testes usam chaves descartáveis e injeção controlada apenas no processo do harness.
Executam os dois CLIs, assinatura real, 12 casos do prompt e contraprovas nos validadores
anteriores. Essa simulação não emite qualificação do ambiente real e não fornece modo
de bypass aos comandos de produção. Limpar staging/eventos do serviço é responsabilidade
do mantenedor após a retenção necessária; não há remoção automática de evidência.
