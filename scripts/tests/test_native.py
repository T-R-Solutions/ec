"""Contrato Ec/exec. Executor fixture não comprova scanner, CodeQL ou browser real."""

import copy
import datetime as dt
import errno
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("ec_native", ROOT / "tools/quality/native_gates.py")
native = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(native)
CodeQLWorkspace = native.CodeQLWorkspace

# Fronteira Toolbox simulada: recebe argv nativo e produz fixtures documentadas.
EXECUTOR = r"""
import datetime as dt
import json
import os
from pathlib import Path
import re
import signal
import sys
import time
a=sys.argv[1:]
assert 'PGPASSWORD' not in os.environ
def arg(flag): return a[a.index(flag)+1]
tool=arg('--tool')
root=Path(arg('--project-root'))
out=Path(arg('--results'))
argv=a[a.index('--')+1:]
diag=Path(arg('--diagnostic-file'))
out.joinpath('capture.json').write_text(json.dumps(a))
assert a[0]=='exec' and '--project-write' not in a
if '--maintenance' in a:
    assert arg('--network')=='bridge'
    assert list(root.iterdir())==[]
    if tool=='trivy':
        assert argv in (['filesystem','--download-db-only'], ['filesystem','--download-java-db-only'])
        label='java-db' if argv[-1]=='--download-java-db-only' else 'db'
        assert arg('--refresh-database')==label
        assert arg('--env')==('TRIVY_SKIP_JAVA_DB_UPDATE=false' if label=='java-db' else 'TRIVY_SKIP_DB_UPDATE=false')
    else:
        assert tool=='grype' and argv==['db','update']
    code=12 if MODE in ('refresh-failed','grype-refresh-failed') else 0
    if code==0 and (tool=='grype' or argv[-1]=='--download-java-db-only'): ORIGINAL.joinpath('refreshed-fixture').touch()
    value={'tool':tool,'outcome':'native','native_exit_code':code,'cleanup':'removed',
           'image':'sha256:'+'a'*64,'version':'fixture-1','oom_killed':False,
           'published_database':'c'*64}
    diag.write_text(json.dumps(value))
    sys.exit(code)
assert arg('--network')=='none'
if MODE in ('refresh-ok','refresh-failed','grype-refresh-ok','grype-refresh-failed'):
    MODE='ok' if ORIGINAL.joinpath('refreshed-fixture').exists() else 'expired'
code=0
data=None
target=lambda p: '/project/'+str(p.relative_to(root))
if tool=='ruff': data=[]
elif tool=='shellcheck': data={'comments':[]}
elif tool=='bandit':
    paths=[x for x in argv if x.endswith('.py')]
    data={'results':[],'errors':[],'metrics':{p:{'nosec':0} for p in paths}}
    if MODE=='bandit-unreviewed':
        data['results']=[dict(filename='/project/tools/a file.py',test_id='B603',line_number=1,issue_severity='LOW')]
        code=1
elif tool=='gitleaks':
    data=[]
    sample=root/'sample.txt'
    if root.name.endswith(('history-map-boundary', 'public-indicators-boundary')):
        sample=next(p for p in root.rglob('*') if p.is_file() and p.suffix in ('.yar', '.json') and 'ghp_' in p.read_text())
    if sample.exists() and any(token in sample.read_text() for token in ('ghp_', 'references/api-key.md')) and MODE!='ineffective':
        line=next((i+1 for i,text in enumerate(sample.read_text().splitlines()) if 'ghp_' in text),1)
        data=[{'RuleID':'github-pat','File':'/project/'+str(sample.relative_to(root)),'StartLine':line,'Secret':'***'}]
        code=10
elif tool=='opengrep':
    if '--test' in argv:
        ids=set()
        for p in root.joinpath('scripts/rules/opengrep').glob('*'):
            if not p.is_file(): continue
            ids.update(re.findall(r'ruleid: *(ec.[a-zA-Z0-9_.-]+)',p.read_text()))
        data={'config_missing_tests':[],'config_with_errors':[],'results':{'fixture':{
            'checks':{key:{'passed':True,'matches':{'file':{'expected_lines':[2],'reported_lines':[2]}}}
                      for key in ids}}}}
    else:
        paths=[p for p in argv if p.startswith('/project/') and (root/p.removeprefix('/project/')).is_file()]
        data={'results':[],'errors':[],'paths':{'scanned':paths[:-1] if MODE=='partial' else paths}}
elif tool=='osv-scanner':
    paths=[argv[i+1] for i,p in enumerate(argv) if p=='--lockfile']
    data={'results':[{'source':{'path':p,'type':'lockfile'},'packages':[{
        'package':{'name':'fixture','version':'1','ecosystem':'npm'}}]} for p in paths]}
elif tool=='trivy':
    if argv[0]=='image': raise AssertionError('scan de imagem externa proibido')
    if argv[0]=='version':
        stamp=dt.datetime.now(dt.timezone.utc)
        data={key:{'UpdatedAt':stamp.isoformat(),'NextUpdate':(stamp+dt.timedelta(hours=1)).isoformat()}
              for key in ('VulnerabilityDB','JavaDB')}
        if MODE=='expired': data['VulnerabilityDB']['UpdatedAt']='2000-01-01T00:00:00Z'
    else:
        data={'SchemaVersion':2,'ArtifactName':'/project/application','Results':[
            {'Target':'/project/'+p,'Packages':[{'Name':'fixture'}]} for p in LOCKS]}
        if root.name=='trivy-fixture-positive':
            data['Results'][0].update(Vulnerabilities=[{'VulnerabilityID':'fixture'}],
                                     Secrets=[{'RuleID':'fixture'}],
                                     Misconfigurations=[{'ID':'fixture','Status':'FAIL'}])
            code=1
elif tool=='grype' and argv[:2]==['db','status']:
    data={'built':dt.datetime.now(dt.timezone.utc).isoformat(),'valid':True,'error':None}
    if MODE=='expired': data['built']='2000-01-01T00:00:00Z'
    if MODE=='grype-future': data['built']='2999-01-01T00:00:00Z'
    if MODE in ('grype-invalid', 'grype-expired-invalid'): data['valid']=False
    if MODE=='grype-expired-invalid': data['built']='2000-01-01T00:00:00Z'
elif tool in ('grype','syft'):
    if any('docker-archive:' in arg or 'ec-image.tar' in arg for arg in argv): raise AssertionError('scan de imagem externa proibido')
    data={'artifacts':[{'name':'fixture','version':'1','type':'rust-crate' if p.endswith('Cargo.lock') else 'npm','locations':[{'path':'/project/'+p}]} for p in LOCKS],
          'matches':[],'ignoredMatches':[],
          'descriptor':{'db':{'built':dt.datetime.now(dt.timezone.utc).isoformat(),'valid':True}}}
    if tool == 'grype' and MODE == 'grype-finding':
        data['matches'] = [{'vulnerability': {'id': 'CVE-fixture'}}]
elif tool=='playwright':
    data={'errors':[],'stats':{'expected':4,'unexpected':0,'skipped':0,'flaky':0},
          'suites':[{'specs':[{'title':t,'tests':[{'expectedStatus':'passed','status':'expected',
                     'results':[{'status':'passed'}]}]} for t in ('one','two','three','four')]}]}
elif tool=='yara-x':
    def mapped(value):
        if value.startswith('/project/'): return root/value.removeprefix('/project/')
        for i,item in enumerate(a):
            if item!='--mount': continue
            host,destination,mode=a[i+1].rsplit(':',2)
            if value.startswith(destination+'/'): return Path(host)/value.removeprefix(destination+'/')
        raise ValueError('fixture path outside declared mounts')
    if argv[0]=='compile':
        mapped(argv[argv.index('--output')+1]).write_bytes(b'fixture compiled rules')
    else:
        paths=mapped(argv[-1]).read_text().splitlines() if '--scan-list' in argv else [argv[-1]]
        values=dict(item.split('=',1) for i,item in enumerate(argv) if i>0 and argv[i-1]=='--define')
        values={key:json.loads(value) for key,value in values.items()}
        for path in paths:
            body=mapped(path).read_bytes()
            rules=[]
            if argv[-2].endswith('content.yarc') and (b'EICAR-' + b'STANDARD-ANTIVIRUS-TEST-FILE') in body:
                rules=[dict(identifier='Ec_Eicar_Test_File',namespace='fixture',meta=[['author','fixture']])]
            if argv[-2].endswith('context.yarc') and b'EC-CONTEXT-PROBE' in body and values.get('filename')=='positive.fixture':
                rules=[dict(identifier='Ec_Context_Probe',namespace='fixture',meta=[['author','fixture']])]
            print(json.dumps(dict(path=path,rules=rules)))
elif tool=='codeql':
    assert argv[:2] != ['database','info']
    if argv[:2]==['resolve','database']: data={} if MODE=='partial' else {'fixture_metadata':True}
    if argv[:2]==['database','create'] and '--language=rust' in argv:
        mount=[a[i+1] for i,value in enumerate(a) if value=='--mount' and a[i+1].endswith(':/ec-codeql:rw')][0]
        directory=Path(mount.removesuffix(':/ec-codeql:rw'))
        name=argv[2].split('/')[-1]
        directory.joinpath(name+'-cargo.stderr.log').write_bytes(b'cargo raw\x00\xff')
        for executable in ('cargo','rustc'):
            directory.joinpath(name+'-'+executable+'.stderr.status.jsonl').write_text(json.dumps({
                'tool':executable,'operation':'check' if executable=='cargo' else 'compile',
                'critical':True,'returncode':101 if MODE=='rust-build-failed' else 0})+'\n')

    if argv[1]=='analyze':
        data={'version':'2.1.0','runs':[{'tool':{'driver':{'name':'CodeQL','rules':[{'id':'fixture'}]}},
            'invocations':[{'executionSuccessful':True}],'results':[],
            'artifacts':[{'location':{'uri':'/project/'+str(p.relative_to(root))}}
                         for p in root.rglob('*')
                         if p.suffix in ('.rs','.ts','.vue','.js','.mjs','.py')]}]}
        source=arg('--workdir').removeprefix('/project/')
        paths=[x for x in data['runs'][0]['artifacts'] if
               (source=='.' and x['location']['uri'].endswith('.py')) or
               x['location']['uri'].startswith('/project/'+source+'/')]
        run=data['runs'][0]
        run['artifacts']=paths
        run['tool']['driver']['notifications']=[{'id':prefix+'/diagnostics/successfully-extracted-files'} for prefix in ('rust','js','python')]
        run['invocations'][0]['toolExecutionNotifications']=[{
            'descriptor':{'id':('rust' if source.endswith(('agents','backend')) else 'python' if source=='.' else 'js')+'/diagnostics/successfully-extracted-files'},
            'level':'none', 'locations':[{'physicalLocation':{'artifactLocation':p['location']}}]}
            for p in paths]
        run['properties']={'metricResults':[
            {'ruleId':'rust/summary/number-of-files-extracted-with-errors','value':0},
            {'ruleId':'rust/summary/number-of-successfully-extracted-files','value':len(paths)}]}
        if MODE in ('codeql-findings', 'codeql-duplicate', 'codeql-analysis-failed') and source in ('.', 'application/server/backend'):
            path='tools/a file.py' if source=='.' else 'application/server/backend/src/lib.rs'
            run['results']=[{'ruleId':'fixture','ruleIndex':0,'message':{'text':'Individual fixture finding'},
                            'locations':[{'physicalLocation':{'artifactLocation':{'uri':'/project/'+path},
                                                            'region':{'startLine':1,'startColumn':1,'endColumn':3}}}]}]
            if MODE=='codeql-duplicate' and source=='.': run['results'].append(run['results'][0].copy())
            if MODE=='codeql-analysis-failed' and source=='application/server/backend': code=17
        out.joinpath('native.sarif').write_text(json.dumps(data))
        data=None
if MODE=='malformed':
    out.joinpath('native.json').write_text('{')
    print('{')
elif data is not None:
    out.joinpath('native.json').write_text(json.dumps(data))
    print(json.dumps(data))
value={'tool':tool,'outcome':'native','native_exit_code':code,'cleanup':'removed',
       'image':'sha256:'+'a'*64,'version':'fixture-1','oom_killed':False}
if tool in ('trivy','osv-scanner','grype'): value['database']='b'*64
if tool in ('trivy','grype') and ORIGINAL.joinpath('refreshed-fixture').exists(): value['database']='c'*64
if tool in ('trivy','osv-scanner'):
    stamp=dt.datetime.now(dt.timezone.utc).isoformat()
    sources=[]
    for label in (('crates.io','npm') if tool=='osv-scanner' else ('db','java-db')):
        source={'sha256':'d'*64,'data_timestamp':stamp}
        if tool=='osv-scanner':
            source.update(url='https://osv-vulnerabilities.storage.googleapis.com/'+label+'/all.zip',
                          generation='1234',timestamp_semantics='upstream_object_generation_created')
        else:
            source.update(url='https://github.com/aquasecurity/trivy-'+label,
                          metadata_file=label+'/metadata.json',timestamp_semantics='native_database_updated_at')
        sources.append(source)
    if MODE in ('expired','expired-corrupt'): sources[0]['data_timestamp']='2000-01-01T00:00:00Z'
    if MODE=='expired-corrupt': sources[1]['sha256']='invalid'
    value['database_metadata']={'schema':1,'snapshot':value['database'],'data_timestamp':sources[0]['data_timestamp'],
                                'timestamp_semantics':'oldest_required_source','sources':sources}
    if MODE=='missing-provenance': del value['database_metadata']
    if MODE=='divergent-database': value['database_metadata']['snapshot']='c'*64
    if MODE=='partial-provenance': value['database_metadata']['sources'].pop()
    if MODE=='wrong-oldest': value['database_metadata']['data_timestamp']=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(seconds=10)).isoformat()
if tool=='trivy' and argv[0]!='version':
    value['checks']={'checks':'e'*64,'image':value['image'],'version':value['version'],
                     'origin':'ghcr.io/aquasecurity/trivy-checks:2',
                     'native':{'MajorVersion':2,'Digest':'sha256:'+'f'*64,
                               'DownloadedAt':dt.datetime.now(dt.timezone.utc).isoformat()}}
    value['checks_runtime']={'network':'none','mount':{'Type':'bind','Destination':'/cache/policy','RW':False}}
    if MODE=='missing-checks': del value['checks']
    if MODE=='writable-checks': value['checks_runtime']['mount']['RW']=True
    if MODE=='networked-checks': value['checks_runtime']['network']='bridge'
    if MODE=='mismatched-checks': value['checks']['image']='sha256:'+'c'*64
    if MODE=='rotate-checks' and int(out.parent.name.split('-')[0])>1: value['checks']['checks']='f'*64
if MODE=='environment':
    for key in ('TOOLBOX_STATE','DOCKER_HOST','DOCKER_CONTEXT','DOCKER_CONFIG','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH'):
        assert os.environ[key]=='selected value '+key
if MODE=='rotate' and int(out.parent.name.split('-')[0])>0: value['image']='sha256:'+'c'*64
if MODE=='rotate-version' and int(out.parent.name.split('-')[0])>0: value['version']='fixture-2'
if MODE=='rotate-database' and int(out.parent.name.split('-')[0])>0: value['database']='c'*64
if tool=='codeql' and int(out.parent.name.split('-')[0])==0:
    if MODE=='first-missing-receipt': sys.exit(17)
    if MODE=='first-invalid-receipt': diag.write_text('{'); sys.exit(17)
    if MODE=='first-wrong-tool': value['tool']='ruff'
    if MODE=='first-cleanup-failed': value['cleanup']='failed'
    if MODE.startswith('first-'): value['image']='sha256:'+'d'*64
if MODE in ('infrastructure', 'infrastructure-cleanup'): value.update(outcome='infrastructure',native_exit_code=None); code=125
if MODE in ('cleanup', 'infrastructure-cleanup'): value['cleanup']='failed'
if MODE=='native125': value['native_exit_code']=125; code=125
if MODE=='timeout': value.update(outcome='timeout',native_exit_code=143); code=124
if MODE=='mutate': ORIGINAL.joinpath('README.md').write_text('changed')
if MODE=='cancel':
    def cancel(*_):
        value.update(outcome='cancelled',native_exit_code=143)
        time.sleep(0.3)
        diag.write_text(json.dumps(value))
        out.joinpath('cleanup-complete').touch()
        sys.exit(143)
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP): signal.signal(sig,cancel)
    out.joinpath('ready').touch()
    time.sleep(20)
diag.write_text(json.dumps(value))
sys.exit(code)
"""


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ec native with spaces ")
        self.root = Path(self.temp.name)
        self.task = self.root / "task"
        self.task.mkdir()
        self.env = dict(
            os.environ,
            EC_ROOT=str(self.root),
            EC_TASK_DIR=str(self.task),
            PYTHONDONTWRITEBYTECODE="1",
            EC_TRIVY_REFRESH="0",
            EC_GRYPE_REFRESH="0",
            EC_RUST_TOOLCHAIN="fixture-toolchain",
        )
        self.env.pop("EC_FRONTEND_BUILD_DIR", None)
        self.write("AGENTS.md", "fixture")
        self.write("README.md", "fixture")
        self.write("scripts/a file.sh", "#!/bin/bash\ntrue\n").chmod(0o755)
        self.write("tools/a file.py", 'print("public")\n')
        self.write("application/agents/src/lib.rs", "pub fn f() {}\n")
        self.write("application/server/backend/src/lib.rs", "pub fn f() {}\n")
        self.write("application/server/frontend/src/a.ts", "export const a = 1\n")
        for name in native.LOCKS:
            self.write(
                name,
                (
                    '[[package]]\nname="fixture"\nversion="1"\nsource="registry+https://example.invalid"\n'
                    if name.endswith("Cargo.lock")
                    else json.dumps({
                        "lockfileVersion": 3,
                        "packages": {"node_modules/fixture": {"version": "1", "dev": True}},
                    })
                ),
            )
        shutil.copytree(ROOT / "scripts/config", self.root / "scripts/config")
        shutil.copytree(ROOT / "scripts/rules", self.root / "scripts/rules")
        self.executor()

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def executor(self, mode="ok"):
        binary = self.root / "toolbox fixture"
        binary.write_text(
            "#!/usr/bin/python3\nMODE="
            + repr(mode)
            + '\nORIGINAL=__import__("pathlib").Path('
            + repr(str(self.root))
            + ")\nLOCKS="
            + repr(native.LOCKS)
            + "\n"
            + EXECUTOR
        )
        binary.chmod(0o700)
        self.env["TOOLBOX_BIN"] = str(binary)

    def invoke(self, check):
        return subprocess.run(  # Gate versionado e executor fixture explícito.
            ["/bin/bash", str(ROOT / "scripts/stacks/ec/scanner-gate.sh"), check],
            env=self.env,
            capture_output=True,
            timeout=30,
            check=False,
        )

    def classification(self):
        return json.loads((self.task / "classification.json").read_text())

    def test_snapshot_includes_dotenv_preserves_modes_and_excludes_generated_files(self):
        self.write("application/server/frontend/node_modules/secret.py", "excluded")
        self.write("application/server/frontend/.env.local", "private fixture")
        self.write(".env", "private root fixture")
        self.write("reverse_engineering_teamcity/old.py", "excluded")
        observed = native.inventory(self.root)
        self.assertIn("scripts/a file.sh", observed)
        self.assertLessEqual(set(native.LOCKS), observed.keys())
        self.assertIn("application/server/frontend/.env.local", observed)
        self.assertIn(".env", observed)
        self.assertFalse(any("secret.py" in p or "old.py" in p for p in observed))
        gate = native.Gate("shellcheck", self.root, self.task)
        gate.prepare()
        self.assertEqual((gate.snapshot / "scripts/a file.sh").stat().st_mode & 0o777, 0o755)
        self.assertEqual(gate.targets("shell"), ["scripts/a file.sh"])

    def test_missing_lock_and_empty_component_are_rejected(self):
        self.assertEqual(
            native.LOCKS,
            (
                "application/server/backend/Cargo.lock",
                "application/agents/Cargo.lock",
                "application/server/frontend/package-lock.json",
            ),
        )
        (self.root / native.LOCKS[1]).unlink()
        gate = native.Gate("dependencies", self.root, self.task)
        gate.prepare()
        with self.assertRaises(native.Rejected):
            gate.targets("dependencies")
        (self.root / "application/agents/src/lib.rs").unlink()
        other = self.root / "other-task"
        other.mkdir()
        gate = native.Gate("sast", self.root, other)
        gate.prepare()
        with self.assertRaises(native.Rejected):
            gate.targets("sast")

    def test_symlink_sources_rejected(self):
        self.write("scripts/link.py", "").unlink()
        (self.root / "scripts/link.py").symlink_to("/etc/passwd")
        self.assertEqual(self.invoke("ruff").returncode, 2)
        self.assertFalse(any(self.task.glob("??-*")))

    def test_native_gates_reach_executor_without_legacy_contract(self):
        for arguments in (
            ["init"],
            [
                "-c",
                "user.name=fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "commit",
                "--allow-empty",
                "-m",
                "fixture history",
            ],
        ):
            subprocess.run(
                ["git", "-C", str(self.root), *arguments], check=True, capture_output=True
            )
        for check in (
            "ruff",
            "shellcheck",
            "bandit",
            "sast",
            "sast-rules",
            "secrets",
            "secrets-rules",
            "dependencies",
            "trivy",
            "grype",
            "syft",
            "yara-x",
        ):
            with self.subTest(check=check):
                self.task = self.root / ("task-" + check)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                result = self.invoke(check)
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                classification = self.classification()
                self.assertTrue(classification["native_executions"])
                self.assertEqual(classification["state"], "passed")
                captures = list(self.task.glob("??-*/results/capture.json"))
                for capture in captures:
                    args = json.loads(capture.read_text())
                    self.assertEqual(args[0], "exec")
                    self.assertNotIn("consumer", args)
                    self.assertIn("--", args)
                    self.assertNotIn("--project-write", args)
                if check == "bandit":
                    self.assertIn("--ignore-nosec", json.loads(captures[0].read_text()))
                if check == "sast":
                    self.assertIn("--disable-nosem", json.loads(captures[0].read_text()))

    def test_operational_failures_never_approve_and_native_code_is_retained(self):
        for mode, state, expected, raw in (
            ("infrastructure", "blocked", 3, 125),
            ("infrastructure-cleanup", "error", 2, 125),
            ("cleanup", "error", 2, 0),
            ("native125", "error", 2, 125),
            ("timeout", "error", 2, 124),
            ("malformed", "error", 2, 0),
        ):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                self.assertEqual(self.invoke("ruff").returncode, expected)
                doc = self.classification()
                self.assertEqual(doc["state"], state)
                self.assertEqual(doc["native_executions"][0]["returncode"], raw)

    def test_native_124_125_130_are_not_infrastructure_by_number(self):
        for code in (124, 125, 130):
            value = dict(
                tool="ruff",
                outcome="native",
                native_exit_code=code,
                cleanup="removed",
                image="sha256:" + "a" * 64,
                version="fixture",
                oom_killed=False,
            )
            native.diagnostic(value, "ruff", code)
            for change in (
                {"outcome": "timeout"},
                {"cleanup": "failed"},
                {"native_exit_code": 0},
                {"oom_killed": True},
                {"image": "mutable-tag"},
            ):
                with self.assertRaises(native.Rejected):
                    native.diagnostic(dict(value, **change), "ruff", code)

    def test_partial_sast_and_ineffective_rules_rejected(self):
        self.executor("partial")
        self.assertEqual(self.invoke("sast").returncode, 2)
        self.task = self.root / "other-task"
        self.task.mkdir()
        self.env["EC_TASK_DIR"] = str(self.task)
        self.executor("ineffective")
        self.assertEqual(self.invoke("secrets-rules").returncode, 2)

    def test_expired_database_and_divergent_identity_rejected(self):
        for mode in (
            "expired",
            "missing-provenance",
            "divergent-database",
            "partial-provenance",
            "wrong-oldest",
        ):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                self.assertEqual(self.invoke("dependencies").returncode, 2)
        with self.assertRaises(native.Rejected):
            native.fresh("2099-01-01T00:00:00Z")

    def test_preparation_date_does_not_renew_expired_upstream_data(self):
        self.executor("expired")
        self.invoke("dependencies")
        value = json.loads(next(self.task.glob("??-*/diagnostic.json")).read_text())
        value["database_metadata"]["prepared_at"] = dt.datetime.now(dt.UTC).isoformat()
        with self.assertRaises(native.Rejected):
            native.database_metadata(value, "osv-scanner")

    def test_provenance_requires_source_generation_semantics_and_hash(self):
        self.assertEqual(self.invoke("dependencies").returncode, 0)
        value = json.loads(next(self.task.glob("??-*/diagnostic.json")).read_text())
        for key, replacement in (
            ("generation", ""),
            ("timestamp_semantics", "prepared_at"),
            ("sha256", "invalid"),
            ("data_timestamp", "2099-01-01T00:00:00Z"),
        ):
            broken = copy.deepcopy(value)
            broken["database_metadata"]["sources"][0][key] = replacement
            with self.subTest(key=key), self.assertRaises(native.Rejected):
                native.database_metadata(broken, "osv-scanner")

    def test_trivy_requires_external_readonly_checks_and_stable_identity(self):
        for mode in (
            "missing-checks",
            "writable-checks",
            "networked-checks",
            "mismatched-checks",
            "rotate-checks",
        ):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                self.assertEqual(self.invoke("trivy").returncode, 2)
                if mode == "rotate-checks":
                    self.assertIn("Checks Bundle central mudou", self.classification()["reason"])

    def test_operator_environment_reaches_native_executor(self):
        for key in (
            "TOOLBOX_STATE",
            "DOCKER_HOST",
            "DOCKER_CONTEXT",
            "DOCKER_CONFIG",
            "DOCKER_TLS_VERIFY",
            "DOCKER_CERT_PATH",
        ):
            self.env[key] = "selected value " + key
        self.executor("environment")
        self.assertEqual(self.invoke("ruff").returncode, 0)

    def test_expired_valid_receipt_preserves_image_identity_after_superseded(self):
        self.executor("expired")
        gate = native.Gate("trivy", self.root, self.task)
        with patch.dict(os.environ, self.env):
            gate.prepare()
            with self.assertRaises(native.ExpiredDatabase):
                gate.run("trivy", ["version", "--format", "json"])
            gate.steps[-1]["superseded"] = True
            self.executor()
            binary = Path(self.env["TOOLBOX_BIN"])
            binary.write_text(binary.read_text().replace(
                "'image':'sha256:'+'a'*64", "'image':'sha256:'+'c'*64",
            ))
            with self.assertRaisesRegex(native.Rejected, "identidade central mudou"):
                gate.run("trivy", ["version", "--format", "json"])
        self.assertEqual(len(gate.steps), 2)
        self.assertEqual(len(gate.validated_steps), 1)
        self.assertTrue(gate.validated_steps[0]["superseded"])

    def test_missing_database_envelope_preserves_image_and_version_during_refresh(self):
        for tool in ("trivy", "grype"):
            for field, rotated in (("image", "sha256:" + "c" * 64), ("version", "fixture-2")):
                with self.subTest(tool=tool, field=field):
                    self.task = self.root / ("task-missing-" + tool + "-" + field)
                    self.task.mkdir()
                    self.env["EC_TASK_DIR"] = str(self.task)
                    self.env["EC_" + tool.upper() + "_REFRESH"] = "1"
                    (self.root / "refreshed-fixture").unlink(missing_ok=True)
                    self.executor()
                    binary = Path(self.env["TOOLBOX_BIN"])
                    fixture = binary.read_text()
                    assignment = "value[" + repr(field) + "]=" + repr(rotated)
                    marker = "    diag.write_text(json.dumps(value))\n    sys.exit(code)"
                    fixture = fixture.replace(marker, "    " + assignment + "\n" + marker, 1)
                    ending = fixture.rindex("diag.write_text(json.dumps(value))")
                    fixture = fixture[:ending] + (
                        "if ORIGINAL.joinpath('refreshed-fixture').exists(): " + assignment
                        + "\nelse: value.pop('database',None)\n"
                    ) + fixture[ending:]
                    binary.write_text(fixture)
                    gate = native.Gate(tool, self.root, self.task)
                    with patch.dict(os.environ, self.env):
                        gate.prepare()
                        with self.assertRaisesRegex(native.Rejected, "identidade central mudou"):
                            gate.prepare_database(tool, getattr(gate, tool + "_database"))
                    self.assertEqual(len(gate.steps), 2)
                    self.assertEqual(len(gate.validated_steps), 1)
                    self.assertTrue(gate.validated_steps[0]["superseded"])
                    self.assertIsNone(gate.validated_steps[0]["database"])

    def test_expired_trivy_upstream_database_rejected_before_scan(self):
        self.executor("expired")
        self.assertEqual(self.invoke("trivy").returncode, 2)
        self.assertEqual(len(self.classification()["native_executions"]), 1)

    def test_trivy_refreshes_both_databases_then_scans_offline(self):
        self.env["EC_TRIVY_REFRESH"] = "1"
        self.executor("refresh-ok")
        result = self.invoke("trivy")
        self.assertEqual(result.returncode, 0, result.stderr)
        steps = self.classification()["native_executions"]
        self.assertTrue(steps[0]["superseded"])
        self.assertEqual(sum(step["maintenance"] for step in steps), 2)
        self.assertEqual(len(steps), 8)

    def test_trivy_failed_refresh_never_falls_back_to_expired_database(self):
        self.env["EC_TRIVY_REFRESH"] = "1"
        self.executor("refresh-failed")
        self.assertEqual(self.invoke("trivy").returncode, 2)
        steps = self.classification()["native_executions"]
        self.assertEqual(len(steps), 2)
        self.assertEqual(steps[-1]["native_exit_code"], 12)

    def test_grype_refreshes_only_its_database_before_inventory_and_scan(self):
        self.env["EC_GRYPE_REFRESH"] = "1"
        self.executor("grype-refresh-ok")
        result = self.invoke("grype")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        steps = self.classification()["native_executions"]
        self.assertEqual([s["tool"] for s in steps], ["grype", "grype", "grype", "syft", "grype"])
        self.assertEqual([s["maintenance"] for s in steps], [False, True, False, False, False])
        self.assertTrue(steps[0]["superseded"])
        self.assertEqual(steps[2]["database"], steps[1]["published_database"])

    def test_syft_security_approval_requires_clean_scan_and_valid_database(self):
        for mode, expected in (("grype-finding", 1), ("grype-invalid", 2)):
            with self.subTest(mode=mode):
                self.task = self.root / mode
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                result = self.invoke("syft")
                self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
                self.assertNotEqual(self.classification()["state"], "passed")

    def test_grype_failed_refresh_never_scans(self):
        self.env["EC_GRYPE_REFRESH"] = "1"
        self.executor("grype-refresh-failed")
        self.assertEqual(self.invoke("grype").returncode, 2)
        self.assertEqual(len(self.classification()["native_executions"]), 2)

    def test_grype_future_or_invalid_database_is_not_refreshed(self):
        self.env["EC_GRYPE_REFRESH"] = "1"
        for mode in ("grype-future", "grype-invalid", "grype-expired-invalid"):
            self.task = self.root / mode
            self.task.mkdir()
            self.env["EC_TASK_DIR"] = str(self.task)
            self.executor(mode)
            self.assertEqual(self.invoke("grype").returncode, 2)
            self.assertEqual(len(self.classification()["native_executions"]), 1)

    def test_trivy_expiration_does_not_hide_corrupt_other_source(self):
        self.env["EC_TRIVY_REFRESH"] = "1"
        self.executor("expired-corrupt")
        self.assertEqual(self.invoke("trivy").returncode, 2)
        self.assertEqual(len(self.classification()["native_executions"]), 1)
        self.assertIn("hash upstream", self.classification()["reason"])

    def test_trivy_trailing_and_legacy_ignore_directives_rejected_before_execution(self):
        for index, directive in enumerate((
            "trivy:ignore:fixture",
            "tfsec:ignore:fixture",
            "avd:ignore:fixture",
        )):
            self.task = self.root / ("task-suppression-" + str(index))
            self.task.mkdir()
            self.env["EC_TASK_DIR"] = str(self.task)
            self.write("application/Dockerfile", "FROM scratch # " + directive + "\n")
            self.assertEqual(self.invoke("trivy").returncode, 2)
            self.assertEqual(self.classification()["native_executions"], [])

    def test_central_rotation_between_steps_invalidates_gate(self):
        self.executor("rotate")
        self.assertEqual(self.invoke("secrets-rules").returncode, 2)
        self.assertIn("identidade central mudou", self.classification()["reason"])

    def test_valid_version_and_database_rotation_still_invalidate_gate(self):
        for mode, check in (("rotate-version", "secrets-rules"), ("rotate-database", "grype")):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                self.assertEqual(self.invoke(check).returncode, 2)
                self.assertIn("identidade central mudou", self.classification()["reason"])

    def test_sbom_incomplete_and_malformed_grype_dismissals_rejected(self):
        artifacts = [
            {
                "name": "fixture",
                "version": "1",
                "type": "npm",
                "locations": [{"path": "/project/" + path}],
            }
            for path in native.LOCKS
        ]
        for selected in ([], artifacts[:-1]):
            with self.assertRaises(native.Rejected):
                native.basic_report("syft", {"artifacts": selected}, 0, [])
        with self.assertRaises(native.Rejected):
            native.basic_report(
                "grype",
                {
                    "artifacts": artifacts,
                    "matches": [],
                    "ignoredMatches": [{"id": "suppressed"}],
                    "descriptor": {
                        "db": {"valid": True, "built": dt.datetime.now(dt.UTC).isoformat()}
                    },
                },
                0,
                [],
            )

    def test_duplicate_json_and_malformed_reports_rejected(self):
        path = self.write("duplicate.json", '{"results":[],"results":[1]}')
        with self.assertRaises(native.Rejected):
            native.read_json(path)
        for data in (None, 1, {}, [], {"comments": "invalid"}):
            with self.assertRaises(native.Rejected):
                native.basic_report("shellcheck", data, 0, ["a.sh"])

    def test_grype_nested_status_requires_positive_integrity_and_no_error(self):
        artifacts = [
            {
                "name": "fixture",
                "version": "1",
                "type": "npm",
                "locations": [{"path": "/project/" + p} for p in native.LOCKS],
            }
        ]
        report = {
            "artifacts": artifacts,
            "matches": [],
            "ignoredMatches": [],
            "descriptor": {
                "db": {"status": {"built": dt.datetime.now(dt.UTC).isoformat(), "valid": True}}
            },
        }
        self.assertEqual(native.basic_report("grype", report, 0, [])["state"], "passed")
        for mutation in ({"valid": False}, {"error": "checksum invalid"}, {"valid": None}):
            broken = copy.deepcopy(report)
            broken["descriptor"]["db"]["status"].update(mutation)
            with self.subTest(mutation=mutation), self.assertRaises(native.Rejected):
                native.basic_report("grype", broken, 0, [])

    def test_source_mutation_rejects_even_clean_scanner(self):
        self.executor("mutate")
        result = self.invoke("ruff")
        self.assertEqual(result.returncode, 2)
        self.assertIn("integridade", self.classification()["reason"])

    def test_synthetic_credentials_absent_from_metadata_and_streams(self):
        # Marcador aleatório de teste, sem credencial externa ou valor de produção.
        synthetic_probe = "synthetic-" + os.urandom(12).hex()
        self.env["PGPASSWORD"] = synthetic_probe
        self.assertEqual(self.invoke("ruff").returncode, 0)
        for path in self.task.rglob("*"):
            if path.is_file() and "sources" not in path.relative_to(self.task).parts:
                self.assertNotIn(synthetic_probe.encode(), path.read_bytes())
        self.task = self.root / "task-database-metadata"
        self.task.mkdir()
        self.env["EC_TASK_DIR"] = str(self.task)
        # Recibo externo legado não participa mais do gate nem renova uma base.
        path = self.write("legacy-database-record.json", synthetic_probe)
        self.env["EC_OSV_SCANNER_DATABASE_RECORD"] = str(path)
        self.assertEqual(self.invoke("dependencies").returncode, 0)
        self.assertNotIn(synthetic_probe, (self.task / "osv-scanner-database.json").read_text())
        value = json.loads(next(self.task.glob("??-*/diagnostic.json")).read_text())
        value["database_metadata"]["unexpected_credential"] = synthetic_probe
        value["database_metadata"]["sources"][0]["unexpected_credential"] = synthetic_probe
        public = native.database_metadata(value, "osv-scanner")
        self.assertNotIn(synthetic_probe, json.dumps(public))

    def test_cancel_waits_for_executor_cleanup_and_never_approves(self):
        self.executor("cancel")
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            with self.subTest(signal=sig):
                self.task = self.root / ("task-cancel-" + str(sig))
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                process = subprocess.Popen(  # Gate e executor fixture explícitos.
                    ["/bin/bash", str(ROOT / "scripts/stacks/ec/scanner-gate.sh"), "ruff"],
                    env=self.env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                deadline = time.monotonic() + 10
                while (
                    not list(self.task.glob("??-*/results/ready")) and time.monotonic() < deadline
                ):
                    time.sleep(0.03)
                self.assertTrue(list(self.task.glob("??-*/results/ready")))
                process.send_signal(sig)
                out, err = process.communicate(timeout=10)
                self.assertEqual(process.returncode, 2, out + err)
                self.assertTrue(list(self.task.glob("??-*/results/cleanup-complete")))
                self.assertEqual(self.classification()["state"], "error")

    def test_playwright_uses_central_esm_without_host_node_modules(self):
        self.write("application/server/frontend/dist/index.html", "<html></html>")
        self.write("application/server/frontend/node_modules/native.node", "host ABI must stay out")
        result = self.invoke("playwright")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertFalse((self.task / "sources/application/server/frontend/node_modules").exists())
        text = (ROOT / "scripts/config/native/playwright/playwright.config.mjs").read_text()
        self.assertIn("/opt/pw/node_modules/@playwright/test/index.mjs", text)
        self.assertTrue((ROOT / "application/integration/tests/e2e/frontend_browser.py").is_file())

    def test_playwright_consumes_transient_build_inside_current_run(self):
        build = self.task.parent / "frontend-dist"
        build.mkdir()
        (build / "index.html").write_text("<html></html>")
        self.env["EC_FRONTEND_BUILD_DIR"] = str(build)
        self.executor("pass")
        result = self.invoke("playwright")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(
            (self.task / "sources/application/server/frontend/dist/index.html").is_file()
        )

    def test_playwright_rejects_symlink_build_before_copy_or_execution(self):
        other = self.root / "outside-build"
        other.mkdir()
        (other / "index.html").write_text("private fixture must stay outside the snapshot")
        build = self.root / "application/server/frontend/dist"
        build.symlink_to(other, target_is_directory=True)
        self.assertEqual(self.invoke("playwright").returncode, 2)
        self.assertFalse((self.task / "sources/application/server/frontend/dist").exists())
        self.assertEqual(self.classification()["native_executions"], [])

    def test_playwright_rejects_skipped_flaky_empty_or_duplicate_tests(self):
        good = {
            "errors": [],
            "stats": dict(expected=4, unexpected=0, skipped=0, flaky=0),
            "suites": [
                {
                    "specs": [
                        {
                            "title": title,
                            "tests": [
                                {
                                    "expectedStatus": "passed",
                                    "status": "expected",
                                    "results": [{"status": "passed"}],
                                }
                            ],
                        }
                        for title in ("a", "b", "c", "d")
                    ]
                }
            ],
        }
        native.basic_report("playwright", good, 0, [])
        for key in ("skipped", "flaky", "expected"):
            report = copy.deepcopy(good)
            report["stats"][key] = 1
            with self.assertRaises(native.Rejected):
                native.basic_report("playwright", report, 0, [])
        good["suites"][0]["specs"][1]["title"] = "a"
        with self.assertRaises(native.Rejected):
            native.basic_report("playwright", good, 0, [])

    def test_bandit_new_finding_preserves_native_count_and_blocks(self):
        self.executor("bandit-unreviewed")
        result = self.invoke("bandit")
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)
        classified = self.classification()
        self.assertEqual(classified["native_finding_count"], 1)
        self.assertEqual(classified["finding_count"], 1)
        self.assertEqual(classified["reviewed_count"], 0)
        receipt = json.loads((self.task / "bandit-review.json").read_text())
        self.assertEqual(len(receipt["pending"]), 1)
        self.assertEqual(classified["native_executions"][0]["native_exit_code"], 1)

    def rust_environment(self):
        for key in ("EC_CODEQL_RUSTUP_HOME", "EC_CODEQL_CARGO_HOME", "EC_CODEQL_CARGO_BIN"):
            directory = self.root / key
            directory.mkdir(exist_ok=True)
            self.env[key] = str(directory)

    def test_invalid_first_receipt_preserves_failure_without_poisoning_valid_targets(self):
        self.rust_environment()
        for mode in ("first-missing-receipt", "first-invalid-receipt", "first-wrong-tool",
                     "first-cleanup-failed"):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                result = self.invoke("codeql")
                self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
                classified = self.classification()
                self.assertEqual([item["state"] for item in classified["target_results"]],
                                 ["error", "passed", "passed", "passed"])
                self.assertNotIn("identidade central mudou", classified["reason"])
                self.assertEqual(len(classified["native_executions"]), 10)
                self.assertEqual(classified["native_executions"][0]["returncode"],
                                 17 if mode in ("first-missing-receipt", "first-invalid-receipt") else 0)
                self.assertFalse(list((self.root / ".cache/ec/codeql-runtime").iterdir()))
                self.assertEqual((self.task / "codeql/server-cargo.stderr.log").read_bytes(),
                                 b"cargo raw\x00\xff")

    def test_invalid_codeql_configuration_exits_two_before_any_native_execution(self):
        program = (
            "from unittest.mock import patch\n"
            + "with patch('tools.quality.automation_config.load_config', side_effect=ValueError('schema')):\n"
            + "    import tools.quality.native_gates\n"
        )
        result = subprocess.run(  # Processo separado: erro de schema na entrada canônica do gate.
            [sys.executable, "-c", program],
            cwd=ROOT, env=self.env, capture_output=True, timeout=10, check=False)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("configuração da automação inválida".encode(), result.stderr)
        self.assertFalse(list(self.task.glob("??-codeql")))

    def invoke_codeql_config(self):
        program = (
            "import sys; from tools.quality import native_gates as g; "
            + "g.AUTOMATION = g.load_config(sys.argv.pop()); sys.exit(g.main())"
        )
        return subprocess.run(  # Mesmo main e executor; configuração fixture estritamente validada.
            [sys.executable, "-c", program, "codeql", str(self.root / "scripts/config/automation.json")],
            cwd=ROOT, env=self.env, capture_output=True, timeout=30, check=False)

    def test_codeql_occurrence_reviews_cross_native_adapter_and_keep_raw_receipts(self):
        from tools.quality.sarif_report import build_occurrence_review

        self.rust_environment()
        self.executor("codeql-findings")
        result = self.invoke_codeql_config()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        classified = self.classification()
        self.assertEqual((classified["native_finding_count"], classified["reviewed_count"],
                          classified["finding_count"]), (2, 0, 2))
        sources = json.loads((self.task / "sources.json").read_text())
        reviews = []
        for outcome in classified["target_results"]:
            for pending in outcome["pending"]:
                project = next(p for p in native.codeql_projects(native.AUTOMATION)
                               if p["name"] == outcome["target"])
                location = next(p for p in self.task.glob("??-codeql/results/native.sarif")
                                if json.loads(p.read_text())["runs"][0]["results"]
                                and json.loads(p.read_text())["runs"][0]["results"][0]["locations"][0]
                                ["physicalLocation"]["artifactLocation"]["uri"]
                                == "/project/" + pending["semantic_result"]["locations"][0]["physicalLocation"]
                                ["artifactLocation"]["uri"])
                report = json.loads(location.read_text())
                self.assertEqual(location.read_bytes(), (location.parents[1] / "native.sarif.log").read_bytes())
                execution = next(e for e in classified["native_executions"]
                                 if e["step"] == location.parents[1].name)
                reviews.append(build_occurrence_review(
                    report["runs"][0], report["runs"][0]["results"][0], project, sources,
                    [path for path in sources if (path.startswith(project["source"] + "/")
                     or project["source"] == ".") and path.endswith({
                         "rust": (".rs",), "python": (".py",),
                         "javascript-typescript": (".ts", ".tsx", ".vue", ".js", ".jsx", ".mjs", ".cjs"),
                     }[project["language"]])], sources[project["suite"]]["sha256"], execution,
                    disposition="context-reviewed", reason="Individual synthetic fixture analysis."))
        config_path = self.root / "scripts/config/automation.json"
        config = json.loads(config_path.read_text())
        config["tools"]["codeql"]["occurrence_reviews"] = reviews
        config_path.write_text(json.dumps(config))
        for mode, expected_exit, expected_counts in (
            ("codeql-findings", 0, (2, 2, 0)),
            ("codeql-duplicate", 1, (3, 2, 1)),
            ("codeql-analysis-failed", 2, (1, 1, 0)),
            ("ok", 0, (0, 0, 0)),
        ):
            with self.subTest(mode=mode):
                self.task = self.root / ("task-" + mode)
                self.task.mkdir()
                self.env["EC_TASK_DIR"] = str(self.task)
                self.executor(mode)
                result = self.invoke_codeql_config()
                self.assertEqual(result.returncode, expected_exit, result.stdout + result.stderr)
                classified = self.classification()
                self.assertEqual((classified["native_finding_count"], classified["reviewed_count"],
                                  classified["finding_count"]), expected_counts)
                self.assertEqual(len(classified["target_results"]), 4)
                if mode == "ok":
                    self.assertEqual(classified["state"], "passed")
                    self.assertEqual(classified["unused_review_count"], 2)
                    self.assertEqual(sum(len(item["unused_reviews"])
                                         for item in classified["target_results"]), 2)
                self.assertEqual(json.loads((self.task / "codeql-targets.json").read_text()),
                                 classified["target_results"])
                self.assertEqual(classified["target_results"][0]["state"],
                                 "error" if expected_exit == 2 else "passed")
                for location in self.task.glob("??-codeql/results/native.sarif"):
                    self.assertEqual(location.read_bytes(), (location.parents[1] / "native.sarif.log").read_bytes())

    def test_codeql_storage_and_valid_identity_rotation_still_rejects(self):
        self.rust_environment()
        self.executor("rotate")
        result = self.invoke("codeql")
        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
        self.assertIn("identidade central mudou", self.classification()["reason"])
        self.assertFalse(list((self.root / ".cache/ec/codeql-runtime").iterdir()))

    def test_codeql_cancellation_exports_logs_and_removes_volume(self):
        self.rust_environment()
        self.executor("cancel")
        process = subprocess.Popen(
            ["/bin/bash", str(ROOT / "scripts/stacks/ec/scanner-gate.sh"), "codeql"],
            env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.addCleanup(lambda: process.poll() is None and process.kill())
        deadline = time.monotonic() + 10
        while not list(self.task.glob("??-*/results/ready")) and time.monotonic() < deadline:
            time.sleep(0.03)
        self.assertTrue(list(self.task.glob("??-*/results/ready")))
        process.send_signal(signal.SIGTERM)
        out, err = process.communicate(timeout=10)
        self.assertEqual(process.returncode, 2, out + err)
        self.assertTrue(list(self.task.glob("??-*/results/cleanup-complete")))
        self.assertFalse(list((self.root / ".cache/ec/codeql-runtime").iterdir()))
        self.assertEqual((self.task / "codeql/server-cargo.stderr.log").read_bytes(),
                         b"cargo raw\x00\xff")
        self.assertEqual(self.classification()["state"], "error")

    def test_codeql_build_failure_cannot_pass_with_healthy_sarif(self):
        for key in ("EC_CODEQL_RUSTUP_HOME", "EC_CODEQL_CARGO_HOME", "EC_CODEQL_CARGO_BIN"):
            directory = self.root / key
            directory.mkdir()
            self.env[key] = str(directory)
        self.executor("rust-build-failed")
        result = self.invoke("codeql")
        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
        outcomes = self.classification()["target_results"]
        self.assertEqual(
            [item["state"] for item in outcomes], ["error", "error", "passed", "passed"]
        )
        self.assertIn("falha interna", outcomes[0]["reason"])

    def test_codeql_requires_all_targets_and_explicit_rust_environment(self):
        for key in ("EC_CODEQL_RUSTUP_HOME", "EC_CODEQL_CARGO_HOME", "EC_CODEQL_CARGO_BIN"):
            directory = self.root / key
            directory.mkdir()
            self.env[key] = str(directory)
        result = self.invoke("codeql")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(
            self.classification()["targets"], ["server", "agent", "frontend", "tooling"]
        )
        self.assertEqual(len(list(self.task.glob("??-*/results/native.sarif"))), 4)
        self.assertFalse(list((self.root / ".cache/ec/codeql-runtime").iterdir()))
        self.assertFalse(any(path.is_dir() for path in (self.task / "codeql").iterdir()))
        self.assertEqual(len(list(self.task.glob("codeql-*-storage.log"))), 4)
        for capture in self.task.glob("??-*/results/capture.json"):
            args = json.loads(capture.read_text())
            mounts = [args[index + 1] for index, arg in enumerate(args) if arg == "--mount"]
            storage = next(value.removesuffix(":/ec-codeql:rw") for value in mounts
                           if value.endswith(":/ec-codeql:rw"))
            self.assertTrue(Path(storage).is_relative_to(self.root / ".cache/ec/codeql-runtime"))
            self.assertFalse(Path(storage).exists())
            self.assertNotIn("--download", args)
            self.assertNotIn("--project-write", args)
            self.assertNotIn("version:", " ".join(args))

    def test_missing_rust_runtime_still_attempts_frontend_without_partial_approval(self):
        for key in ("EC_CODEQL_RUSTUP_HOME", "EC_CODEQL_CARGO_HOME", "EC_CODEQL_CARGO_BIN"):
            self.env.pop(key, None)
        result = self.invoke("codeql")
        self.assertEqual(result.returncode, 3, result.stderr + result.stdout)
        results = self.classification()["target_results"]
        self.assertEqual(
            [item["state"] for item in results], ["blocked", "blocked", "passed", "passed"]
        )
        self.assertEqual(len(list(self.task.glob("??-*/results/native.sarif"))), 2)

    def test_codeql_unresolved_database_never_reaches_analysis(self):
        for key in ("EC_CODEQL_RUSTUP_HOME", "EC_CODEQL_CARGO_HOME", "EC_CODEQL_CARGO_BIN"):
            directory = self.root / key
            directory.mkdir()
            self.env[key] = str(directory)
        self.executor("partial")
        self.assertEqual(self.invoke("codeql").returncode, 2)
        self.assertFalse(list(self.task.glob("??-*/results/native.sarif")))

    def test_supervisor_does_not_record_synthetic_secret_in_task_argv(self):
        # Sentinela aleatória de teste; não representa uma credencial real.
        redaction_probe = "synthetic-" + os.urandom(12).hex()
        tasks = [
            {
                "project": "scripts",
                "name": "credential",
                "cwd": ".",
                "depends": [],
                "timeout": 5,
                "argv": ["/usr/bin/true", redaction_probe],
            }
        ]
        plan = self.write("plan.json", json.dumps({"tasks": tasks, "surfaces": ["scripts"]}))
        harness = """set -euo pipefail
CODE=$1 ROOT=$2
source "$CODE/scripts/stacks/ec/common.sh"
source "$CODE/scripts/stacks/ec/inputs.sh"
source "$CODE/scripts/stacks/ec/runtime.sh"
PLAN=$(cat "$3")
run_plan
"""
        result = subprocess.run(  # Harness literal; valores como argumentos.
            ["/bin/bash", "-c", harness, "fixture", str(ROOT), str(self.root), str(plan)],
            env=self.env,
            capture_output=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in (self.root / ".local/logs").rglob("*.log"):
            self.assertNotIn(redaction_probe, path.read_text())

    def test_cancel_observed_after_last_command_never_publishes_approval(self):
        plan = self.write(
            "plan.json",
            json.dumps({
                "tasks": [
                    {
                        "project": "scripts",
                        "name": "last",
                        "cwd": ".",
                        "depends": [],
                        "timeout": 5,
                        "argv": ["/usr/bin/true"],
                    }
                ],
                "surfaces": ["scripts"],
            }),
        )
        harness = """set -euo pipefail
CODE=$1 ROOT=$2
source "$CODE/scripts/stacks/ec/common.sh"
source "$CODE/scripts/stacks/ec/inputs.sh"
source "$CODE/scripts/stacks/ec/runtime.sh"
PLAN=$(cat "$3")
# Fronteira determinística: comando já terminou quando o cancelamento é observado.
execute_task() { TASK_RC=0; TASK_CAUSE=''; CANCELLED=1; }
run_plan
"""
        result = subprocess.run(  # Harness literal; valores como argumentos.
            ["/bin/bash", "-c", harness, "fixture", str(ROOT), str(self.root), str(plan)],
            env=self.env,
            capture_output=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        path = next((self.root / ".local/logs").glob("*/*-automate.results.log"))
        data = json.loads(path.read_text())
        self.assertTrue(data["cancelled"])
        self.assertFalse(data["complete"])
        self.assertEqual(data["exit_code"], 2)

    def test_large_native_inventory_survives_aggregation_without_argv_limits(self):
        plan = self.write(
            "large-plan.json",
            json.dumps({
                "tasks": [
                    {
                        "project": "security",
                        "name": "large",
                        "cwd": ".",
                        "depends": [],
                        "timeout": 5,
                        "argv": ["/usr/bin/true"],
                    }
                ],
                "surfaces": ["security"],
            }),
        )
        harness = """set -euo pipefail
CODE=$1 ROOT=$2
source "$CODE/scripts/stacks/ec/common.sh"
source "$CODE/scripts/stacks/ec/inputs.sh"
source "$CODE/scripts/stacks/ec/runtime.sh"
PLAN=$(cat "$3")
execute_task() {
python3 - "$TASK_DIR/classification.json" <<'PYCLASS'
import json
from pathlib import Path
import sys
executions = [dict(step=str(index), outcome='native', detail='x'*200) for index in range(2000)]
Path(sys.argv[1]).write_text(json.dumps(dict(state='passed', finding_count=0, native_executions=executions)))
PYCLASS
TASK_RC=0
TASK_CAUSE=''
}
run_plan
"""
        result = subprocess.run(
            ["/bin/bash", "-c", harness, "fixture", str(ROOT), str(self.root), str(plan)],
            env=self.env,
            capture_output=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        path = next((self.root / ".local/logs").glob("*/*-automate.results.log"))
        data = json.loads(path.read_text())
        self.assertEqual(len(data["results"][0]["native_executions"]), 2000)
        self.assertTrue(data["complete"])


class CodeQLStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ec-codeql-storage-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.task = self.root / "run-fixture/00-security-codeql"
        self.task.mkdir(parents=True)

    def workspace(self):
        return CodeQLWorkspace(self.root, self.task, "server")

    def test_bind_closes_source_and_retains_only_owned_duplicate(self):
        workspace = self.workspace()
        with patch("tools.quality.codeql_workspace.os.dup", wraps=os.dup) as duplicate:
            try:
                retained = workspace.bind(self.root)
                source = duplicate.call_args.args[0]
                with self.assertRaises(OSError) as closed:
                    os.fstat(source)
                self.assertEqual(closed.exception.errno, errno.EBADF)
                observed = os.fstat(retained)
                expected = self.root.stat()
                self.assertEqual((observed.st_dev, observed.st_ino),
                                 (expected.st_dev, expected.st_ino))
            finally:
                workspace.handles.close()
        with self.assertRaises(OSError) as closed:
            os.fstat(retained)
        self.assertEqual(closed.exception.errno, errno.EBADF)
        failed = self.workspace()
        with patch("tools.quality.codeql_workspace.os.dup", side_effect=OSError("dup")) as duplicate:
            with self.assertRaisesRegex(OSError, "dup"):
                failed.bind(self.root)
            with self.assertRaises(OSError) as closed:
                os.fstat(duplicate.call_args.args[0])
            self.assertEqual(closed.exception.errno, errno.EBADF)
        failed.handles.close()

    def test_all_descriptors_close_after_success_interruption_and_io_failures(self):
        original_open, original_dup, original_close = os.open, os.dup, os.close
        original_remove = shutil.rmtree

        def exercise(scenario):
            descriptors = set()
            task = self.task / scenario
            task.mkdir()
            workspace = CodeQLWorkspace(self.root, task, "server")
            original_write, original_export = workspace.write, workspace.export

            def track_open(*args, **kwargs):
                descriptor = original_open(*args, **kwargs)
                descriptors.add(descriptor)
                return descriptor

            def track_dup(descriptor):
                retained = original_dup(descriptor)
                descriptors.add(retained)
                return retained

            def track_close(descriptor):
                original_close(descriptor)
                descriptors.remove(descriptor)

            def write(*args):
                if scenario == "initialization":
                    raise OSError("initialization")
                return original_write(*args)

            def export():
                if scenario == "export":
                    raise OSError("export")
                return original_export()

            def remove(*args, **kwargs):
                if scenario == "cleanup":
                    raise OSError("cleanup")
                return original_remove(*args, **kwargs)

            remove.avoids_symlink_attacks = True

            def execute():
                with workspace:
                    (workspace.path / "server-cargo.stderr.log").write_bytes(b"raw")
                    if scenario == "cancelled":
                        raise native.Rejected("cancelado")

            with (
                patch("tools.quality.codeql_workspace.os.open", side_effect=track_open),
                patch("tools.quality.codeql_workspace.os.dup", side_effect=track_dup),
                patch("tools.quality.codeql_workspace.os.close", side_effect=track_close),
                patch.object(workspace, "write", side_effect=write),
                patch.object(workspace, "export", side_effect=export),
                patch("tools.quality.codeql_workspace.shutil.rmtree", new=remove),
            ):
                if scenario == "success":
                    execute()
                else:
                    expected = native.Rejected if scenario == "cancelled" else OSError
                    with self.assertRaises(expected):
                        execute()
                # os.fdopen também fecha no runtime C, fora do hook os.close;
                # conferir o descritor real evita confundir isso com vazamento.
                for descriptor in descriptors:
                    with self.assertRaises(OSError) as closed:
                        os.fstat(descriptor)
                    self.assertEqual(closed.exception.errno, errno.EBADF)
        for scenario in ("success", "cancelled", "initialization", "export", "cleanup"):
            with self.subTest(scenario=scenario):
                exercise(scenario)

    def test_success_and_error_export_before_removing_only_owned_volume(self):
        (self.root / ".cache").mkdir(mode=0o755)
        (self.root / ".cache/ec").mkdir(mode=0o755)
        (self.root / ".cache").chmod(0o755)
        (self.root / ".cache/ec").chmod(0o755)
        for fail in (False, True):
            with self.subTest(fail=fail):
                task = self.task / str(fail)
                task.mkdir()
                workspace = CodeQLWorkspace(self.root, task, "server")
                try:
                    with workspace:
                        self.assertEqual(workspace.path.stat().st_mode & 0o777, 0o700)
                        sibling = workspace.path.parent / "preexisting"
                        sibling.mkdir(exist_ok=True)
                        (sibling / "keep").write_bytes(b"preserved")
                        (workspace.path / "server-cargo.stderr.log").write_bytes(b"raw\x00\xff")
                        (workspace.path / "server-cargo.stderr.status.jsonl").write_bytes(b'{"returncode":17}\n')
                        (workspace.path / "database.zip").write_bytes(b"discard")
                        if fail:
                            raise native.Rejected("extraction failed")
                except native.Rejected:
                    self.assertTrue(fail)
                self.assertFalse(workspace.path.exists())
                self.assertEqual((sibling / "keep").read_bytes(), b"preserved")
                self.assertEqual((task / "codeql/server-cargo.stderr.log").read_bytes(), b"raw\x00\xff")
                self.assertEqual((task / "codeql/server-cargo.stderr.log").stat().st_mode & 0o777, 0o600)
                self.assertEqual(json.loads((task / "codeql-server-storage.log").read_text())["cleanup"], "removed")

    def test_symlink_ancestry_and_nonprivate_or_wrong_owner_are_rejected(self):
        cache = self.root / ".cache"
        cache.symlink_to(self.task, target_is_directory=True)
        with self.assertRaises(OSError):
            with self.workspace():
                self.fail("symlink accepted")
        cache.unlink()
        cache.mkdir(mode=0o755)
        ec = cache / "ec"
        ec.mkdir(mode=0o755)
        private = ec / "codeql-runtime"
        private.mkdir(mode=0o755)
        private.chmod(0o755)
        with self.assertRaisesRegex(ValueError, "privado"):
            with self.workspace():
                self.fail("nonprivate runtime directory accepted")
        private.chmod(0o700)
        original = os.fstat
        def other_owner(fd):
            info = original(fd)
            fields = list(info)
            fields[4] = os.getuid() + 1
            return os.stat_result(fields)
        with patch("tools.quality.codeql_workspace.os.fstat", side_effect=other_owner):
            with self.assertRaisesRegex(ValueError, "usuário"):
                with self.workspace():
                    self.fail("foreign owner accepted")

    def test_swapped_inode_marker_or_ancestor_never_deletes_replacement(self):
        for mutation in ("volume", "ancestor", "marker", "symlink"):
            with self.subTest(mutation=mutation):
                root = self.root / mutation
                root.mkdir()
                task = root / "task"
                task.mkdir()
                workspace = CodeQLWorkspace(root, task, "server")
                with self.assertRaises((ValueError, OSError)):
                    with workspace:
                        if mutation == "marker":
                            (workspace.path / ".owner.json").write_bytes(b"wrong run")
                            replacement = workspace.path
                        else:
                            replacement = workspace.path if mutation in ("volume", "symlink") else workspace.path.parent
                            moved = replacement.with_name(replacement.name + "-moved")
                            replacement.rename(moved)
                            if mutation == "symlink":
                                replacement.symlink_to(moved, target_is_directory=True)
                            else:
                                replacement.mkdir(mode=0o700)
                        (replacement / "keep").write_bytes(b"preserved")
                self.assertEqual((replacement / "keep").read_bytes(), b"preserved")
                self.assertEqual(json.loads((task / "codeql-server-storage.log").read_text())["cleanup"], "failed")

    def test_fifo_diagnostic_is_rejected_without_blocking_and_cleanup_is_attempted(self):
        with self.assertRaisesRegex(ValueError, "não regular"):
            with self.workspace() as workspace:
                os.mkfifo(workspace.path / "server-cargo.stderr.log")
        self.assertFalse(workspace.path.exists())
        receipt = json.loads((self.task / "codeql-server-storage.log").read_text())
        self.assertEqual(receipt["cleanup"], "removed")
        self.assertEqual(receipt["export"], "failed")

    def test_export_or_cleanup_failure_never_approves_or_overwrites_existing_log(self):
        with self.assertRaises(FileExistsError):
            with self.workspace() as workspace:
                (workspace.path / "server-cargo.stderr.log").write_bytes(b"new")
                (self.task / "codeql/server-cargo.stderr.log").write_bytes(b"old")
        self.assertEqual((self.task / "codeql/server-cargo.stderr.log").read_bytes(), b"old")
        self.assertFalse(workspace.path.exists())
        receipt = json.loads((self.task / "codeql-server-storage.log").read_text())
        self.assertEqual(receipt["cleanup"], "removed")
        self.assertEqual(receipt["export"], "failed")
        second = self.task / "second"
        second.mkdir()
        with patch("tools.quality.codeql_workspace.shutil.rmtree", side_effect=OSError("cleanup")) as remove:
            remove.avoids_symlink_attacks = True
            with self.assertRaisesRegex(OSError, "cleanup"):
                with CodeQLWorkspace(self.root, second, "server") as workspace:
                    (workspace.path / "server-cargo.stderr.log").write_bytes(b"raw")
        self.assertEqual((second / "codeql/server-cargo.stderr.log").read_bytes(), b"raw")
        self.assertTrue(workspace.path.exists())
        self.assertEqual(json.loads((second / "codeql-server-storage.log").read_text())["cleanup"], "failed")


if __name__ == "__main__":
    unittest.main()
