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
        observations = phases(); observations['session']['checkout']['status'] = 'FAIL'
        with self.assertRaisesRegex(G.GateError, 'acesso concedido'):
            G.qualify(config(), observations, "session")

    def test_required_probe_absent(self):
        observations = phases(); del observations['shell']['network']
        with self.assertRaisesRegex(G.GateError, 'resultado obrigatório ausente'):
            G.qualify(config(), observations, "session")

    def test_session_phase_absent(self):
        observations = phases(); del observations['session']
        with self.assertRaisesRegex(G.GateError, 'fase de sessão ausente'):
            G.qualify(config(), observations, "session")

    def test_configuration_changes_invalidate_qualification(self):
        old = G.qualify(config(), phases(), "session")
        changed = config(); changed['command'] = ['other-command']
        self.assertNotEqual(old['configuration_sha256'], G.configuration_hash(changed))

    def test_malformed_results_fail_controlled(self):
        for bad in (None, [], 'PASS', {'shell': [], 'session': phases()['session']}):
            with self.subTest(bad=bad), self.assertRaises(G.GateError):
                G.qualify(config(), bad, 'session')

    def test_configuration_requires_all_components_and_types(self):
        for key in G.CONFIG_KEYS:
            changed = config(); del changed[key]
            with self.subTest(key=key), self.assertRaises(G.GateError):
                G.configuration_hash(changed)


