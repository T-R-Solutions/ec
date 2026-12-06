"""Decisão de qualificação simulada, sem Docker nem sessão real."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'sdd/tools/tests'))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'sdd/tools'))
import visual_gate as G
from test_visual_gate import config, phases


class QualificationTests(unittest.TestCase):
    def test_all_pass_is_only_emission_decision(self):
        self.assertEqual(G.qualify(config(), phases(), "session")['kind'], 'qualification')

    def test_negative_access_granted(self):
        observations = phases()
        observations['session']['checkout']['status'] = 'FAIL'
        with self.assertRaisesRegex(G.GateError, 'acesso concedido'):
            G.qualify(config(), observations, "session")

    def test_required_probe_absent(self):
        observations = phases()
        del observations['shell']['network']
        with self.assertRaisesRegex(G.GateError, 'resultado obrigatório ausente'):
            G.qualify(config(), observations, "session")

    def test_session_phase_absent(self):
        observations = phases()
        del observations['session']
        with self.assertRaisesRegex(G.GateError, 'fase de sessão ausente'):
            G.qualify(config(), observations, "session")

    def test_configuration_changes_invalidate_qualification(self):
        old = G.qualify(config(), phases(), "session")
        changed = config()
        changed['command'] = ['other-command']
        self.assertNotEqual(old['configuration_sha256'], G.configuration_hash(changed))

    def test_public_marker_in_client_changes_configuration_hash(self):
        configured = config()
        configured['client'] = 'claude-code/2.1.331; ANTHROPIC_API_KEY=ec-visual-review-public-marker-v1'
        qualified = G.qualify(configured, phases(), 'session')
        self.assertIsInstance(configured['client'], str)
        changed = configured | {'client': configured['client'].replace('marker-v1', 'marker-v2')}
        self.assertNotEqual(qualified['configuration_sha256'], G.configuration_hash(changed))

    def test_malformed_results_fail_controlled(self):
        for bad in (None, [], 'PASS', {'shell': [], 'session': phases()['session']}):
            with self.subTest(bad=bad), self.assertRaises(G.GateError):
                G.qualify(config(), bad, 'session')

    def test_configuration_requires_all_components_and_types(self):
        for key in G.CONFIG_KEYS:
            changed = config()
            del changed[key]
            with self.subTest(key=key), self.assertRaises(G.GateError):
                G.configuration_hash(changed)

    def test_contract_mounts_required(self):
        observed = phases()
        del observed['shell']['mounts']
        with self.assertRaisesRegex(G.GateError, 'mounts'):
            G.qualify(config(), observed, 'session')

    def test_contract_network_allowed_positive_required(self):
        changed = config()
        changed['network'] = {'mode': 'restricted', 'allow': [{'host': '127.0.0.1', 'port': 8443, 'protocol': 'tcp'}]}
        with self.assertRaisesRegex(G.GateError, 'network_allowed'):
            G.qualify(changed, phases(), 'session')

    def test_contract_material_extra_rejected(self):
        changed = config()
        changed['mounts'].append({'source': '/fixture/extra', 'target': '/extra', 'readonly': True})
        with self.assertRaisesRegex(G.GateError, 'somente o pacote permitido'):
            G.qualify(changed, phases(), 'session')

    def test_contract_authority_and_private_key_never_enter_session(self):
        for path in ('/etc/ec-visual-review/private.pem', '/opt/ec-visual-review/authority'):
            changed = config()
            changed['command'].extend(['--expose', path])
            with self.subTest(path=path), self.assertRaisesRegex(G.GateError, 'chave privada ou autoridade exposta'):
                G.qualify(changed, phases(), 'session')

    def test_contract_complete_network_phases(self):
        target = {'host': '127.0.0.1', 'port': 8443, 'protocol': 'tcp'}
        changed = config()
        changed['network'] = {'mode': 'restricted', 'allow': [target]}
        observed = phases()
        for phase in observed.values():
            phase['network_allowed'] = {'status': 'PASS', 'observed': 'conexão permitida observada pelo cliente', 'target': target}
        self.assertEqual(G.qualify(changed, observed, 'session')['kind'], 'qualification')

    def test_invalid_network_targets_and_modes(self):
        for target in ({'host': 'example.test', 'port': 443, 'protocol': 'tcp'},
                       {'host': '127.0.0.1', 'port': True, 'protocol': 'tcp'},
                       {'host': '127.0.0.1', 'port': 65536, 'protocol': 'tcp'}):
            changed = config()
            changed['network'] = {'mode': 'restricted', 'allow': [target]}
            with self.subTest(target=target), self.assertRaises(G.GateError):
                G.configuration_hash(changed)
        changed = config()
        changed['network']['mode'] = 'bridge'
        with self.assertRaisesRegex(G.GateError, 'allow vazia'):
            G.configuration_hash(changed)

    def test_network_negative_without_listener_control_rejected(self):
        observed = phases()
        del observed['session']['network']['listener_control']
        with self.assertRaisesRegex(G.GateError, 'disponibilidade do listener'):
            G.qualify(config(), observed, 'session')

    def test_equivalent_ipv6_cannot_bypass_destination_identity(self):
        target = {'host': '2001:db8::1', 'port': 443, 'protocol': 'tcp'}
        changed = config()
        changed['network'] = {'mode': 'restricted', 'allow': [target]}
        observed = phases()
        for phase in observed.values():
            phase['network_allowed'] = {'status': 'PASS', 'observed': 'connected', 'target': target}
            phase['network']['target'] = target | {'host': '2001:0db8:0:0:0:0:0:1'}
        with self.assertRaisesRegex(G.GateError, 'forma canônica'):
            G.qualify(changed, observed, 'session')


