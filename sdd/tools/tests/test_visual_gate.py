"""Contraprovas do gate; autoridades descartáveis são simulação, não sessão real."""
from __future__ import annotations

import base64
import contextlib
import hashlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
T = importlib.import_module("sddtask")
TV = importlib.import_module("test_validate")
V = importlib.import_module("validate")
G = importlib.import_module("visual_gate")

REPO = Path(__file__).resolve().parents[3]
IMAGE = "sha256:" + "1" * 64


def config():
    return {"image": IMAGE, "mounts": [{"source": "staged-package", "target": "/material", "readonly": True}],
            "network": {"mode": "none", "allow": []}, "client": "fixture-session-client",
            "tools": ["Read", "Probe"], "command": ["fixture-client", "--isolated"]}


def phases():
    result = {phase: {probe: {"status": "PASS", "observed": "fixture positive read" if probe == "material" else "fixture denied"}
                      for probe in G.PROBES} for phase in ("shell", "session")}
    for phase in result.values():
        phase['network']['target'] = {'host': '192.0.2.1', 'port': 443, 'protocol': 'tcp'}
        phase['network']['listener_control'] = {'exit': 0, 'observed': 'fixture listener available',
                                               'target': phase['network']['target']}
    return result


class VisualGateTests(TV.ValidatorTests):
    """Reutiliza a fixture estrutural; ambos CLIs são chamados, com assinatura real.

    Apenas trust/proteção de instalação são injetados no harness. Não existe
    opção equivalente para quem executa os CLIs normais. Não qualifica runtime.
    """
    # Evitar duplicar a suíte herdada na descoberta: os métodos são copiados abaixo.
    def setUp(self):
        super().setUp()
        self.path = self.root / 'sdd/tasks/FIX-20261124.md'
        self.trust_dir = self.root / 'fixture-authority'
        self.trust_dir.mkdir()
        self.key = self.trust_dir / 'private.pem'
        self.pub = self.trust_dir / 'public.pem'
        subprocess.run(['/usr/bin/openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:2048',
                        '-out', str(self.key)], check=True, capture_output=True, env=G.CLEAN_ENV)
        subprocess.run(['/usr/bin/openssl', 'pkey', '-in', str(self.key), '-pubout', '-out', str(self.pub)],
                       check=True, capture_output=True, env=G.CLEAN_ENV)
        self.trust = self.trust_dir / 'trust.json'
        self.trust.write_text(json.dumps({'authorities': {'fixture': {'public_key': 'public.pem',
                                                               'mechanism_sha256': 'a' * 64}}}))
        original_protected = G.protected_file
        def fixture_protected(path):
            # No sandbox do host, arquivos root aparecem uid65534. A fixture
            # injeta só os anchors e o binário absoluto; produção mantém uid0.
            if path in {self.trust, self.pub, G.OPENSSL}:
                return path
            return original_protected(path)
        self.addCleanup(patch.stopall)
        patch.object(G, 'TRUST_STORE', self.trust).start()
        patch.object(G, 'protected_file', side_effect=fixture_protected).start()
        self.reset_fixture()

    def sign(self, payload):
        payload = payload | {'mechanism_sha256': 'a' * 64}
        result = subprocess.run(['/usr/bin/openssl', 'dgst', '-sha256', '-sign', str(self.key)],
                                input=G.canonical(payload), check=True, capture_output=True, env=G.CLEAN_ENV)
        return {'authority': 'fixture', 'payload': payload, 'signature': base64.b64encode(result.stdout).decode()}

    def write_json(self, name, value):
        (self.root / name).write_bytes(G.canonical(value))

    def reset_fixture(self):
        self.ac = '- AC-01: fixture renderizada satisfaz regra X | método: sessão de fixture | esperado: regra X observada'
        self.report = {'task': 'FIX-20261124', 'revision': 'r1', 'criteria': {'AC-01': T.sha256_line(self.ac)},
                       'judgements': {'AC-01': 'APPROVED'}}
        self.write_json('report.json', self.report)
        self.write_json('configuration.json', config())
        self.qualification = G.qualify(config(), phases(), 'fixture-session')
        self.write_json('qualification.json', self.sign(self.qualification))
        self.receipt = {'kind': 'receipt', 'task': 'FIX-20261124', 'revision': 'r1', 'acs': ['AC-01'],
                        'criteria': {'AC-01': T.sha256_line(self.ac)}, 'session_id': 'fixture-session',
                        'configuration_sha256': G.configuration_hash(config()),
                        'qualification_sha256': G.digest((self.root / 'qualification.json').read_bytes()),
                        'materials': {'src/f.py': self.src_sha},
                        'report_sha256': G.digest((self.root / 'report.json').read_bytes())}
        self.write_json('receipt.json', self.sign(self.receipt))
        self.binding = '\n| AC visual | Configuração | Qualificação | Recibo | Parecer |\n|---|---|---|---|---|\n| AC-01 | `configuration.json` | `qualification.json` | `receipt.json` | `report.json` |\n'
        self.layout = '- Impacto de layout: sim — fixture renderizada\n- ACs visuais: AC-01'
        self.save_record()

    def save_record(self):
        text = TV.task(self.src_sha, oracle_sha=self.t_sha, ac1=self.ac,
                    obs=f'| AC-01 | `{T.sha256_line(self.ac)}` | sessão fixture | I-01, I-02, I-03, I-04, I-05, I-06 | observação simulada | APPROVED |')
        text = text.replace('- Impacto de layout: não — fixture de lógica sem superfície renderizada', self.layout)
        extra = ''.join(f'| I-{i:02} | `{name}` | {role} | `{G.digest((self.root/name).read_bytes())}` |\n'
                        for i, name, role in [(3, 'configuration.json', 'configuração'), (4, 'qualification.json', 'configuração'),
                                             (5, 'receipt.json', 'oráculo'), (6, 'report.json', 'oráculo')])
        text = text.replace('\n\n| AC | Critério', '\n' + extra + '\n| AC | Critério')
        text = text.replace('\n## 9. Fechamento', self.binding + '\n## 9. Fechamento')
        self.path.write_text(text)

    def run_both(self):
        results = []
        for main, args in [(V.main, ['--root', str(self.root), '--task', 'FIX-20261124']),
                           (T.main, ['evidence', '--root', str(self.root), '--task', 'FIX-20261124', '--check'])]:
            output = io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = main(args)
            results.append((code, output.getvalue()))
        return results

    def assertBoth(self, code, message=''):
        for observed, output in self.run_both():
            self.assertEqual(observed, code, output)
            if message:
                self.assertIn(message, output)

    def test_case_02_signed_simulation_accepted_by_both_clis(self):
        self.assertBoth(0)

    def test_cases_01_03_to_08_10_to_12_rejected_by_both_clis(self):
        cases = {
            1: ('sem input de qualificação', lambda: setattr(self, 'binding', '')),
            3: ('qualificação não vigente', lambda: self.write_json('configuration.json', config() | {'client': 'changed'})),
            4: ('Recibo: input ausente', lambda: setattr(self, 'binding', self.binding.replace('`receipt.json`', '—'))),
            5: ('insumos renderizados diferentes', lambda: self.receipt.update(materials={'other.png': 'b' * 64})),
            6: ('recibo de outra configuração', lambda: self.receipt.update(configuration_sha256='b' * 64)),
            7: ('sim sem AC visual', lambda: setattr(self, 'layout', '- Impacto de layout: sim — fixture renderizada')),
            8: ('impacto de layout ausente', lambda: setattr(self, 'layout', '')),
            10: ('parecer não atribui APPROVED', lambda: self.report.update(judgements={'AC-01': 'REJECTED'})),
            11: ('parecer de outra task', lambda: self.report.update(task='OTHER-20261124')),
            12: ('assinatura do mecanismo inválida', lambda: None),
        }
        for number, (expected, mutation) in cases.items():
            with self.subTest(case=number):
                self.reset_fixture()
                mutation()
                self.write_json('report.json', self.report)
                self.receipt['report_sha256'] = G.digest((self.root / 'report.json').read_bytes())
                self.write_json('receipt.json', self.sign(self.receipt))
                if number == 12:
                    forged = json.loads((self.root / 'receipt.json').read_bytes())
                    forged['signature'] = base64.b64encode(b'forged').decode()
                    self.write_json('receipt.json', forged)
                self.save_record()
                self.assertBoth(1, expected)

    def test_other_ac_revision_task_and_criterion_text_rejected(self):
        for field, value, expected in [('task', 'OTHER-20261124', 'outra task'), ('revision', 'r2', 'outra task'),
                                       ('acs', ['AC-02'], 'critérios devem mapear'), ('criteria', {'AC-01': 'b' * 64}, 'outro texto')]:
            with self.subTest(field=field):
                self.reset_fixture()
                self.receipt[field] = value
                self.write_json('receipt.json', self.sign(self.receipt))
                self.save_record()
                self.assertBoth(1, expected)

    def test_path_spoof_cannot_replace_openssl(self):
        fake = self.root / 'openssl'
        fake.write_text('#!/bin/sh\nexit 0\n')
        fake.chmod(0o755)
        forged = self.sign(self.receipt)
        forged['signature'] = base64.b64encode(b'forged').decode()
        self.write_json('receipt.json', forged)
        self.save_record()
        with patch.dict(os.environ, {'PATH': str(self.root), 'OPENSSL_CONF': str(fake)}):
            self.assertBoth(1, 'assinatura do mecanismo inválida')

    def test_signed_malformed_acs_and_report_fail_controlled(self):
        for invalid in ('AC-010', None, [1], ['AC-01', 'AC-01']):
            with self.subTest(acs=invalid):
                self.reset_fixture()
                self.receipt['acs'] = invalid
                self.write_json('receipt.json', self.sign(self.receipt))
                self.save_record()
                self.assertBoth(1, 'alvo:')
        for invalid in ([], None, {'judgements': []}):
            with self.subTest(report=invalid):
                self.reset_fixture()
                self.write_json('report.json', invalid)
                self.receipt['report_sha256'] = G.digest((self.root/'report.json').read_bytes())
                self.write_json('receipt.json', self.sign(self.receipt))
                self.save_record()
                self.assertBoth(1, 'parecer:')

    def test_configuration_input_requires_configuration_role(self):
        self.path.write_text(self.path.read_text().replace('| `configuration.json` | configuração |',
                                                          '| `configuration.json` | oráculo |'))
        self.assertBoth(1, 'input deve ter papel configuração')

    def test_triage_with_no_qualification_records_block_before_prompt(self):
        self.binding = ''
        self.save_record()
        text = self.path.read_text().replace('| observação simulada | APPROVED |',
                                             '| aceite visual bloqueado; sem sessão real | UNVERIFIED |')
        text = text.replace('## 1. Prompt', '- Aceite visual: aceite visual bloqueado — retomar com autoridade protegida, cliente isolado e duas fases reais\n\n## 1. Prompt')
        self.path.write_text(text)
        self.assertLess(text.index('aceite visual bloqueado'), text.index('## 1. Prompt'))
        self.assertBoth(0)

    def test_cases_legacy_allowlist_closed_not_dates(self):
        parsed = T.parse(self.path)
        parsed.meta.pop('Impacto de layout')
        for old in G.LEGACY_TASKS:
            parsed.id = old
            self.assertEqual(G.layout_errors(parsed), [])
        parsed.id = 'OTHER-20200101'
        self.assertTrue(G.layout_errors(parsed))

    def test_simulated_trust_never_configurable_by_environment(self):
        with patch.object(G, 'TRUST_STORE', Path('/etc/ec-visual-review/trust.json')):
            with patch.dict(os.environ, {'EC_VISUAL_REVIEW_TRUST': str(self.trust)}):
                with self.assertRaisesRegex(G.GateError, 'autoridade protegida ausente'):
                    G.verify_envelope(self.sign(self.receipt))

    def test_old_validators_accept_absent_rules_contraproof(self):
        # Cópias com bytes idênticos aos de sdd/tasks/REVISOR-VISUAL-20261127/antes-*.py, que o pacote
        # da auditoria independente exclui; o sufixo .txt evita importação e lint como módulo.
        old_dir = Path(__file__).resolve().parent / 'fixtures/validadores-antigos'
        expected_hashes = {
            'sddtask.py': '09b626af60d3ecf77153016eb03093c3ea2595f690b613bd7f0d9551292563e2',
            'validate.py': '3908e9d5371cf52a90f8e43846647498e6af9ed9ed41d6d47162da61a243e503',
        }
        fixture_bytes = {
            name: (old_dir / ('antes-' + name + '.txt')).read_bytes()
            for name in expected_hashes
        }
        for name, expected_hash in expected_hashes.items():
            self.assertEqual(hashlib.sha256(fixture_bytes[name]).hexdigest(), expected_hash,
                             f'antes-{name}.txt: SHA-256 da fixture histórica diverge')
        with tempfile.TemporaryDirectory(prefix='visual-old-validators-') as temp:
            copied = Path(temp)
            for name, content in fixture_bytes.items():
                (copied / name).write_bytes(content)
            for number in (1, 4, 5, 6, 7, 8):
                self.reset_fixture()
                if number == 1:
                    self.binding = ''
                if number == 4:
                    self.binding = self.binding.replace('`receipt.json`', '—')
                if number == 5:
                    self.receipt['materials'] = {'other.png':
                    'b' * 64}
                if number == 6:
                    self.receipt['configuration_sha256'] = 'b' * 64
                if number == 7:
                    self.layout = '- Impacto de layout: sim — fixture renderizada'
                if number == 8:
                    self.layout = ''
                self.write_json('receipt.json', self.sign(self.receipt))
                self.save_record()
                for name, arguments in [('validate.py', ['--root', str(self.root), '--task', 'FIX-20261124']),
                                        ('sddtask.py', ['evidence', '--root', str(self.root), '--task', 'FIX-20261124', '--check'])]:
                    result = subprocess.run([sys.executable, str(copied / name), *arguments], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, f'case={number} {name}: {result.stdout}{result.stderr}')


# Herança reutiliza setUp/helpers; não registrar outra cópia de todos os testes antigos.
for _name in list(TV.ValidatorTests.__dict__):
    if _name.startswith('test_') and _name not in VisualGateTests.__dict__:
        setattr(VisualGateTests, _name, None)


if __name__ == '__main__':
    unittest.main()
