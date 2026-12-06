import sys,pathlib,json,tempfile,shutil,datetime
sys.path.insert(0,'/home/rodrigo/Projetos/ec')
from tools.quality.codeql_rust import validate_status
from tools.quality.native_gates import AUTOMATION
A=pathlib.Path(__file__).parent
F=pathlib.Path('/home/rodrigo/Projetos/ec/sdd/tasks/REPARO-AUTOMACAO-20261205/full-mWOgMCS6')
out=[]
with tempfile.TemporaryDirectory(prefix='ec-codeql-status-') as tmp:
 for component in ['server','agent']:
  for tool in ['cargo','rustc']:
   shutil.copyfile(F/f'41-security-codeql.{component}-{tool}.stderr.status.jsonl.log',pathlib.Path(tmp)/f'{component}-{tool}.stderr.status.jsonl')
  validate_status(tmp,component,AUTOMATION['runtime']['native_log_bytes'])
  counts=[]
  for tool in ['cargo','rustc']:
   rows=[json.loads(x) for x in (pathlib.Path(tmp)/f'{component}-{tool}.stderr.status.jsonl').read_text().splitlines()]
   counts.append({'tool':tool,'count':len(rows),'critical_count':sum(x['critical'] for x in rows),'critical_nonzero':sum(x['critical'] and x['returncode']!=0 for x in rows),'noncritical_nonzero':sum(not x['critical'] and x['returncode']!=0 for x in rows)})
  out.append({'component':component,'validate_status':'passed','counts':counts})
run=json.loads((F/'automate.results.log').read_text())
stamp=datetime.datetime.fromtimestamp(run['finished_at'],datetime.UTC)
for name,date in [('Trivy','2026-12-04T01:00:32.428471+00:00'),('Grype','2026-12-04T00:27:45+00:00')]:
 age=(stamp-datetime.datetime.fromisoformat(date)).total_seconds()
 out.append({'tool':name,'age_at_run_finish_seconds':age,'maximum_seconds':AUTOMATION['databases']['scanners']['maximum_age_seconds'],'expired':age>AUTOMATION['databases']['scanners']['maximum_age_seconds']})
(A/'runtime-e-bases-observacoes.json').write_text(json.dumps(out,indent=2)+'\n')
print('runtime e bases: observações gravadas')
