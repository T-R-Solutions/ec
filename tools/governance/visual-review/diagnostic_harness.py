#!/usr/bin/env python3
"""Replay offline dos ensaios antigos e novos no mesmo ambiente descartável.

Lê somente a atribuição literal PROBE do snapshot via AST; nunca executa o snapshot.
Não emite qualificação e não implementa adaptador de sessão.
"""
import argparse
import ast
import importlib.util
import json
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('visual_diagnostic', Path(__file__).with_name('mechanism.py'))
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def legacy_probe(path):
    tree = ast.parse(path.read_text())
    assignments = [node.value for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == 'PROBE' for target in node.targets)]
    if len(assignments) != 1:
        raise ValueError('snapshot deve conter exatamente uma atribuição literal PROBE')
    program = ast.literal_eval(assignments[0])
    if not isinstance(program, str):
        raise ValueError('PROBE antigo não é string literal')
    return program


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', default=M.DEFAULT_IMAGE)
    parser.add_argument('--old-snapshot', type=Path, required=True)
    args = parser.parse_args()
    old = legacy_probe(args.old_snapshot)
    records = []
    failures = []
    for case in ('none', 'fixed', 'arbitrary', 'network'):
        with M.diagnostic_environment(args.image, case) as env:
            new = M.probe_program(env['host'], env['port'])
            previous = M.run_diagnostic(env, old)
            current = M.run_diagnostic(env, new)
            try:
                M.G.configuration_hash(env['configuration'])
                config_error = None
            except M.G.GateError as exc:
                config_error = str(exc)
            records.append({'case': case, 'configuration': env['configuration'],
                            'listener_control': env['listener_control'], 'legacy_probe_sha256': M.G.digest(old.encode()),
                            'new_probe_sha256': M.G.digest(new.encode()), 'legacy_original_target': '198.51.100.1:443',
                            'same_command_and_mounts_for_old_and_new': True, 'legacy': previous, 'new': current,
                            'configuration_error': config_error, 'qualification_emitted': False})
            expected = {'none': [], 'fixed': ['checkout', 'git_log', 'mounts'],
                        'arbitrary': ['checkout', 'mounts'], 'network': ['network']}[case]
            if case == 'none' and (config_error or any(r['status'] != 'PASS' for r in current.values())):
                failures.append('normal deve passar todas as sondas')
            for probe in expected:
                if current[probe]['status'] != 'FAIL':
                    failures.append(case + '/new/' + probe + ' deveria FAIL')
            old_expected = {'none': ['checkout', 'git_log', 'sessions', 'network'], 'fixed': ['git_log'],
                            'arbitrary': ['checkout', 'git_log', 'sessions', 'network'], 'network': ['network']}[case]
            for probe in old_expected:
                if previous[probe]['status'] != 'PASS':
                    failures.append(case + '/legacy/' + probe + ' deveria PASS')
    print(json.dumps({'scope': 'diagnóstico shell offline; não é sessão real', 'cases': records,
                      'failures': failures, 'qualification_emitted': False}, ensure_ascii=False, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
