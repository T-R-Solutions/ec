#!/usr/bin/env python3
"""Serializa observações do verificador; não toca o registro nem entradas do gate."""
import json
from pathlib import Path

P = Path('sdd/tasks/SDD-FECHAMENTO-20261128/r4/verificacao')
prefix = P.as_posix() + '/'
T = 'sdd/tools/sddtask.py'
C = 'sdd/tools/closure.py'
V = 'sdd/tools/validate.py'
W = 'sdd/workflow.md'
TC = 'sdd/tools/tests/test_closure.py'
TT = 'sdd/tools/tests/test_sddtask.py'
E = 'sdd/tools/tests/test_evidence_diagnostics.py'
VG = 'sdd/tools/visual_gate.py'
def row(ac, method, material, oracle, result, outputs, config=None):
    return dict(ac=ac, metodo=method, material=material, oraculo=oracle, configuracao=config or [],
                resultado=result, estado='APPROVED', saidas=[prefix+p for p in outputs])
rows = [
row('AC-01','probes.py verdicts: 10 partições pela entrada de declaração, releitura dos aceitos; suite test_closure.VerdictTests',
    [C,T,V,VG],[prefix+'probes.py',TC,W],
    'APPROVED e NOT APPLICABLE com motivo declararam e releram com exit 0. Ausência de observação, NA sem motivo, UNVERIFIED, REJECTED, INCONCLUSIVE, pendência, input stale e layout sem prova deram exit 1, alvo AC indicado e bytes originais intactos.',
    ['probes.json','suite-closure.log']),
row('AC-02','suite test_closure.DiagnosticTests e UnreadableInputTests; releitura de tasks atuais com Popen interditado',
    [C,T,V],[TC,prefix+'releitura.py',W],
    '47 testes closure exit 0. Diagnósticos separam estrutura/observação/veredito; input alterado em outra task fechada aparece como outra task INFO sem mudar exit da corrente. Na própria task stale impede fechamento.',
    ['suite-closure.log','releitura-atual.json']),
row('AC-03','suite PersistenceTests e RecheckExceptionTests; probes hashes com fsync/replace e interrupção injetados',
    [T,C],[TC,prefix+'probes.py',W],
    'Falha até a troca mantém bytes originais e estado; releitura reprovada com candidato intacto reverte. Check lê o persistido. Conflito ou reversão falha têm a exceção expressa no workflow (exit 1/2 e concluída pode permanecer), sem alegação de transação global.',
    ['suite-closure.log','probes.json']),
row('AC-04','suite LocalEndToEndTests.test_new_local_end_to_end e NewCommandTests',
    [T,V,'sdd/templates/task.md'],[TC,TT,W],
    'Local gerada tem somente seções 1,2,4,7,8,9 e não contém seção vazia NA de rota. Fluxo preenche, valida, escreve/confere hashes, declara e relê com exit 0. Suites closure47 e sddtask47 exit0.',
    ['suite-closure.log','suite-sddtask.log']),
row('AC-05','suite ElevateCommandTests, incluindo preservação de IDs/hashes/observações e recusa de fechada/Completa',
    [T,V,'sdd/templates/task.md'],[TT,W],
    'ACs, I-n, hashes e observações preservados; inserções de Completa validadas; conflito recusado sem sobrescrita e rota/estado inelegíveis recusados. Suite sddtask47 exit0.',
    ['suite-sddtask.log']),
row('AC-06','evidencias.py chama evidence --check por cada task da entrada r4 e V.task_errors; suite test_validate',
    [T,C,V,'sdd/tasks/SDD-FECHAMENTO-20261128/r4/evidencias-entrada.json'],[prefix+'evidencias.py','sdd/tools/tests/test_validate.py',W],
    '13 registros comparados. Todas as avaliações estruturais por task sem erro; 44 testes validate exit0. Diferenças de evidence justificadas em parecer.md: sddtask/testes/project/local-artifacts mudaram. Na própria task a camada r4 ainda UNVERIFIED tem 18 hashes ausentes antes da integração, substituindo o diagnóstico stale r3; o escritor deve registrar as novas observações, gravar os novos hashes e conferir --require-all. Não foram renovados hashes históricos.',
    ['evidencias-pos.json','suite-validate.log']),
row('AC-07','suite LocalLayoutTests, SignedLocalLayoutTests e test_visual_gate',
    [C,V,VG],[TC,'sdd/tools/tests/test_visual_gate.py',W],
    'Local sem recibo/vínculo assinado, UNVERIFIED e NOT APPLICABLE visual rejeitam. Fixture Local com prova assinada válida declara/relê exit0; remoção do vínculo rejeita exit1. Closure47 e visual_gate10 exit0. Trata-se de teste do gate, sem nova superfície visual nesta revisão.',
    ['suite-closure.log','suite-visual-gate.log']),
row('AC-08','inspeção das seções Identificação/Rotas/etapas8–9/Evidência do workflow e docs; suite check_ox',
    [W,'docs/development/local-artifacts.md'],['tools/governance/tests/test_check_ox.py','tools/governance/scripts/check-ox.py'],
    'Abrir, elevar, observar, declarar e retomar apontam ao workflow; local-artifacts descreve a escrita e remete à etapa8. Os 22 testes check_ox passaram; test_real_repository_passes executou check-ox.py real uma vez e confirmou exit0/PASS, cobrindo links/âncoras.',
    ['suite-check-ox.log']),
row('AC-09','suite RecheckExceptionTests e PersistenceTests',
    [C,T],[TC,W],
    'OSError/decodificação/parser depois da troca revertem se o candidato ainda está no disco, exit1. Removido/ilegível/alterado é conflito sem recriação/sobrescrita, exit1. Reversão que falha sai2 com diagnóstico. Nenhum caso executado teve aceitação indevida; suite47 exit0.',
    ['suite-closure.log']),
row('AC-10','probes.py governance fixture; releitura.py atual e extração integral git archive 8b5f0b5',
    [C,T],[prefix+'probes.py',prefix+'releitura.py',TC,W],
    'Fixture: declaração sem governance recusada exit1 sem subprocesso; com governance exit0 e 1 execução de validate/check-ox/run-tests cada; releitura exit0 e zero subprocessos. GOV-CONTRATO, SKILLS-TRIAGEM e SDD-EVIDENCIA: exit0/0/0 no archive histórico; exit1/1/1 por drift atual; em ambas versões zero tentativas Popen. Declaração real r4 reservada à etapa9.',
    ['probes.json','releitura-8b5f0b5.json','releitura-atual.json'],['git archive 8b5f0b5 completo, sem remoção de sdd/tasks; Popen interditado somente durante T.main close; Python -B']),
row('AC-11','suite ModeTests e ElevateCommandTests; probes de hashes LF/CRLF × quatro modos',
    [T,C],[TC,TT,prefix+'probes.py',W],
    'Declaração, reversão e elevação preservam 0600/0640; testes também observaram modo no instante da troca. Hashes preservaram 0600/0640/0444/0755 com bytes exatos e LF/CRLF. Mutação que aplica modo só depois de replace foi rejeitada exit1 por dois subcasos.',
    ['suite-closure.log','suite-sddtask.log','probes.json','mutacoes.json']),
row('AC-12','suite ReceiptTests; leitura do passo4 workflow; fluxo próprio de governance',
    [C,W],[TC,prefix+'probes.py'],
    'Recibo ausente, não zero, malformado ou presente só em bloco anterior rejeita; normal grava no último bloco e relê sem checks. Workflow explicita que recibo é texto e não prova execução. Não se afirma autenticação nem detecção de recibo manual com formato válido. Suite closure47 exit0.',
    ['suite-closure.log','probes.json']),
row('AC-13','confronto estático workflow etapa9 passos2–4 com código e casos de GovernanceOnce/Receipt/RecheckException/UnreadableInput',
    [W,C,T],[TC,prefix+'probes.py'],
    'Não identifiquei contradição nas afirmações examinadas: check não zero impede declarar, erros próprios bloqueiam, outras tasks são informativas na releitura; conflito não restaura sobre autor concorrente, reversão falha sai2 e pode manter concluída; passo4 não repete checks. Suite closure47 exit0 e probes governance passaram.',
    ['suite-closure.log','probes.json']),
row('AC-14','suite InterruptAndParserTests; mutação isolada do modo no instante de replace',
    [C,T],[TC,TT,prefix+'mutacoes.py',W],
    'KeyboardInterrupt na releitura reverte antes de propagar; erro parser nos passos3/4 sai2 com erro inesperado sem traceback; modo tardio rejeitado por 2 falhas. Não houve ensaio novo de SIGINT real nem queda do host; contrato deste AC exige injeção.',
    ['suite-closure.log','mutacoes.json']),
row('AC-15','suite UnreadableInputTests e test_evidence_diagnostics.UnreadableInputTests sob uid1000',
    [C,T,V],[TC,E,W],
    'Permissão000 em input de outra task fechada vira outra task INFO e não muda exit; input da própria task gera falha observação/AC/input e exit1 sem traceback. Falhas de leitura do registro alheio viram findings. Suites closure47/evidence26 exit0; processo uid1000.',
    ['suite-closure.log','suite-evidence.log']),
row('AC-16','teste nominativo do inventário e mutacoes.py em cópia descartável',
    [TC,T,'sdd/templates/task.md'],[prefix+'mutacoes.py',W],
    'Inventário literal com Counter passa. Trocar motivo por marcador desconhecido ou uma ocorrência <…> por <condição> conserva contagem e reprova por identidade/multiplicidade. Repor assertLessEqual(23) faz a contraprova falhar por ausência da rejeição. Original restaurado passa. C1 ACEITA com correção e regressão observadas.',
    ['suite-closure.log','mutacoes.json']),
row('AC-17','probes.py hashes/CLI; suite EvidenceAtomicWriteTests; mutações isoladas direct-write/expected=None',
    [T],[prefix+'probes.py',prefix+'mutacoes.py',TT,'docs/development/local-artifacts.md'],
    'Só duas células elegíveis preenchidas; hash anterior e input não referenciado mantidos. LF/CRLF e modos600/640/444/755 preservados. Escrita curta/parcial/fsync/replace/KeyboardInterrupt preservam bytes/modo e removem temporário. Edição concorrente preservada; removido não recriado. CLI real sucesso0; CLI OSError2/conflito1 com stderr pertinente. Mutações de escrita direta (modo444) e precondição ausente (edição concorrente) rejeitadas; restauração passa. C2 ACEITA.',
    ['probes.json','suite-sddtask.log','mutacoes.json']),
row('AC-18','inspeção do parecer externo publicado, diff de project/local-artifacts, código/testes e observações r4',
    [T,TC,TT,'docs/development/local-artifacts.md','sdd/project.md'],['sdd/tasks/SDD-FECHAMENTO-20261128.review.md',prefix+'probes.py',prefix+'mutacoes.py',W],
    'Parecer externo r1 APROVADA COM RESSALVAS preservado; project distingue a versão8b5f0b5 e as correções locais da reauditoria pendente. C1/C2 corrigidos e contraprovas executadas; docs refletem snapshot/troca/limiteTOCTOU/exits. Novas observações têm material e oráculo. Aceite restrito à prova pré-declaração; evidence final e close real ainda são gate da etapa9 do orquestrador.',
    ['probes.json','mutacoes.json','suite-check-ox.log'])
]
(P/'observacoes.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
commands=[]
for name,count in [('closure',47),('sddtask',47),('evidence_diagnostics',26),('visual_gate',10),('check_ox',22),('validate',44)]:
    folder='tools/governance/tests' if name=='check_ox' else 'sdd/tools/tests'
    log={'evidence_diagnostics':'evidence','visual_gate':'visual-gate','check_ox':'check-ox'}.get(name,name)
    commands.append(dict(command=f"python3 -B -m unittest discover -s {folder} -p 'test_{name}.py' -v",exit=0,tests=count,log=prefix+'suite-'+log+'.log'))
metadata=dict(date='2026-11-30',root='/home/rodrigo/Projetos/ec',python='3.13.18',kernel='Linux 7.3.5-2-default',uid=1000,head='8b5f0b5',
    worktree='sujo, com alterações concorrentes preexistentes; preservado; código/documentos estáveis conforme aviso e observação final',
    commands=commands, independent_commands=[dict(command='python3 -B '+prefix+'probes.py .',exit=0),dict(command='python3 -B '+prefix+'mutacoes.py .',exit=0),dict(command='python3 -B '+prefix+'evidencias.py .',exit=0),dict(command='python3 -B '+prefix+'releitura.py .',exit=0),dict(command='python3 -B '+prefix+'releitura.py /tmp/ec-f2-8b5f0b5-tq7yu639',exit=0)],
    preparation_errors=['Primeira execução própria não interceptou escrita porque harness procurava tag hashing em vez de hashes; corrigido no probe, sem mudança no material.',
                        'Segunda execução própria encontrou gate visual na fixture CLI mínima sem declaração de impacto; acrescentado cabeçalho não visual; execução final passou.'],
    limitations=['Falhas de I/O e KeyboardInterrupt injetados; sem queda física do host, disco cheio real ou corrida probabilística.',
                 'Troca não autentica executor nem preserva ACL/xattr; janela TOCTOU final contra escritor não cooperante permanece documentada.',
                 'Não executados validate.py --root . nem run-tests.py reais pelo verificador. check-ox.py real executado uma vez pelo teste autorizado test_real_repository_passes.',
                 'Não executada declaração real r4, evidence --write no registro real, verificação completa, downloads, commits ou reauditoria externa.'])
(P/'execucao.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
