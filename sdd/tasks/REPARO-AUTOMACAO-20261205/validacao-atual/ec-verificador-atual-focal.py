import os,sys,pathlib,tempfile,subprocess,hashlib,shutil,json
from unittest.mock import patch
ROOT=pathlib.Path('/home/rodrigo/Projetos/ec');sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
from tools.quality import prepare_automation as P
from tools.quality.automation_config import load_config
cfg=load_config();area=pathlib.Path(tempfile.mkdtemp(prefix='ec-verificador-atual-'));obs=[]
for fail in ('none','update','fetch','missing-lock'):
 root=area/fail;ws=root/cfg['components']['server']['root'];ws.mkdir(parents=True);(ws/'Cargo.toml').write_text('[workspace]\n');lock=ws/'Cargo.lock';before=b'original-lock\n';after=b'resolution-preserved\n'
 if fail!='missing-lock':lock.write_bytes(before)
 calls=[]
 def command(argv,**kw):
  calls.append((argv,kw))
  if 'update' in argv:
   lock.write_bytes(after)
   if fail=='update':raise subprocess.CalledProcessError(101,argv)
  if fail=='fetch' and 'fetch' in argv:raise subprocess.CalledProcessError(101,argv)
 try:
  with patch.dict(os.environ,EC_RUST_TOOLCHAIN='active-fixture'),patch.object(P,'command',side_effect=command):P.prepare_cargo(cfg,root,'server')
 except (P.Unavailable,subprocess.CalledProcessError) as e:err=type(e).__name__
 else:err=None
 assert len(calls)==({'none':3,'update':2,'fetch':3,'missing-lock':0}[fail])
 assert all('--offline' in a for a,k in calls if 'update' in a or 'fetch' in a)
 assert all('--locked' not in a for a,k in calls)
 assert lock.read_bytes()==after if fail!='missing-lock' else not lock.exists()
 assert (err is None)==(fail=='none')
 obs.append({'case':fail,'calls':[a for a,k in calls],'exception':err,'preserves_resolution':True})
# Preparo Cargo real usa cópias e o cache instalado; nenhuma fonte do checkout é editada.
real=area/'real';sources=['application/contracts','application/server/backend','application/agents']
for rel in sources:
 shutil.copytree(ROOT/rel,real/rel,ignore=shutil.ignore_patterns('target','.cache'))
for component in ('server','agent'):
 ws=real/cfg['components'][component]['root'];lock=ws/'Cargo.lock';before=lock.read_bytes();results=[]
 for operation in ('update','fetch'):
  cmd=['cargo',operation,'--offline'];r=subprocess.run(cmd,cwd=ws,capture_output=True,timeout=60);(area/f'{component}-{operation}.stdout.log').write_bytes(r.stdout);(area/f'{component}-{operation}.stderr.log').write_bytes(r.stderr);results.append({'argv':cmd,'exit':r.returncode});assert r.returncode==0,(component,operation,r.stderr.decode(errors='replace'))
 assert lock.read_bytes()==before
 obs.append({'component':component,'real_offline':results,'lock_unchanged':True})
(area/'observacoes.json').write_text(json.dumps(obs,indent=2)+'\n');print(json.dumps({'area':str(area),'observations':obs},indent=2))
