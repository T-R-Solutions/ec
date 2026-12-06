import sys,pathlib,json,hashlib,copy
sys.dont_write_bytecode=True;ROOT=pathlib.Path('/home/rodrigo/Projetos/ec');sys.path.insert(0,str(ROOT))
from tools.quality import native_gates as G
from tools.quality.automation_config import codeql_projects
from tools.quality.sarif_report import evaluate
from tools.quality.secret_history import snapshot_digest_identities,history_blob_identities
F=ROOT/'sdd/tasks/REPARO-AUTOMACAO-20261205/full-mWOgMCS6';L=ROOT/'.local/logs/2026-12-05';A=pathlib.Path('/tmp/ec-verificador-atual-erywr8du');read=lambda p:json.loads(p.read_text());obs=[]
sources=read(F/'41-security-codeql.sources.log');ext={'rust':('.rs',),'python':('.py',),'javascript-typescript':('.ts','.tsx','.vue','.js','.jsx','.mjs','.cjs')}
for p,idx in zip(codeql_projects(G.AUTOMATION),[2,5,8,11]):
 targets=[n for n in sources if (p['source']=='.' or n.startswith(p['source']+'/')) and n.endswith(ext[p['language']])];r=evaluate(read(F/f'41-security-codeql-{idx:02}-codeql.native.sarif.log'),targets,p['source'],p['language']);obs.append({'check':'sarif','target':p['name'],'target_count':len(targets),'result':r})
receipts=[read(F/f'41-security-codeql-{i:02}-codeql.diagnostic.log') for i in range(12)]
for d in receipts:G.diagnostic(d,'codeql',0)
assert len({(d['image'],d['version']) for d in receipts})==1;assert all(d['cleanup']=='removed' for d in receipts);obs.append({'check':'codeql-12-receipts','stable_identity':True,'cleanup':True})
report=read(L/'run-mWOgMCS6-43-security-bandit-00-bandit.native.json.log');sources=read(L/'run-mWOgMCS6-43-security-bandit.sources.log');targets=read(L/'run-mWOgMCS6-43-security-bandit.targets.log');native=G.basic_report('bandit',report,1,targets);triage=G.AUTOMATION['tools']['bandit']['triage'];review=G.bandit_review(report,sources,triage);assert review['finding_count']==0 and len(report['results'])==565
bad=copy.deepcopy(sources);one=report['results'][0];key=G.relative(one['filename']);bad[key]['sha256']='0'*64;contra=G.bandit_review(report,bad,triage);assert contra['finding_count']>0
obs.append({'check':'bandit','native':native,'triaged':{k:review[k] for k in ['state','finding_count','native_finding_count','reviewed_count']},'changed_digest_fails':contra['finding_count']})
# Reproduzir triagem dos dois relatórios Gitleaks, sem revelar conteúdo ou digest privado.
sources=read(L/'run-mWOgMCS6-36-security-secrets.sources.log');triage=G.AUTOMATION['tools']['gitleaks']['triage'];report=read(L/'run-mWOgMCS6-36-security-secrets-00-gitleaks.native.json.log');proofs=snapshot_digest_identities(ROOT,ROOT,report,G.AUTOMATION['runtime']['probe_timeout'],G.AUTOMATION['runtime']['native_log_bytes']);tree=G.gitleaks_review(report,sources,triage,digest_sources=proofs)
hist=read(L/'run-mWOgMCS6-36-security-secrets-01-gitleaks.native.json.log');hs=history_blob_identities(ROOT,hist,G.AUTOMATION['runtime']['probe_timeout'],G.AUTOMATION['runtime']['native_log_bytes']);history=G.gitleaks_history_review(hist,hs,triage,[c['root'] for c in G.AUTOMATION['tools']['yara-x']['catalogs']]);assert not tree['pending'] and not history['pending'];assert '.env' not in sources
obs.append({'check':'gitleaks','tree':{k:tree[k] for k in ['state','finding_count','native_finding_count','reviewed_count']},'history':{k:history[k] for k in ['state','finding_count','native_finding_count','reviewed_count']},'origin_absent_from_sources':True})
for stem,tool in [('40-security-trivy-00-trivy','trivy'),('42-security-grype-00-grype','grype'),('44-security-syft-00-grype','grype')]:
 d=read(F/(stem+'.diagnostic.log'));data=d.get('database_metadata',{});obs.append({'check':'database','tool':stem,'data_timestamp':data.get('data_timestamp'),'metadata_keys':list(d),'state':'expired_expected'})
(A/'gates-observacoes.json').write_text(json.dumps(obs,indent=2)+'\n');print(json.dumps(obs,indent=2))
