#!/usr/bin/env python3
"""Week 16: test the Week 15 project and create a machine-readable QA report."""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--project', type=Path, help='path to Week 15 lab.py')
p.add_argument('--report', type=Path, default=Path('week16_quality_report.json'))
a = p.parse_args()

project = a.project
if project is None:
    here = Path(__file__).resolve().parent
    matches = sorted(here.parent.glob('Week_15_*/lab.py')) or sorted(here.glob('lab.py'))
    if not matches:
        raise SystemExit('Missing Week 15 lab.py; use --project /path/to/lab.py')
    project = matches[0]

def run(*args):
    return subprocess.run([sys.executable, str(project), *args],
                          text=True, capture_output=True, timeout=20)

checks = []
# Four existing checks: run the demo and look for an evidence string in its output.
for tag, expected in [('built-in demo', 'PASS:'),
                      ('issuer decision', 'ISSUED STATUS: ISSUED'),
                      ('revocation', 'REVOKED STATUS: REVOKED'),
                      ('tamper detection', 'AFTER TAMPERING: (False,')]:
    r = run('demo')
    ok = r.returncode == 0 and expected in r.stdout
    checks.append({'check': tag, 'passed': ok, 'evidence': expected})
    print(('PASS' if ok else 'FAIL') + ': ' + tag)

# NEW fifth acceptance test: an unknown certificate must NOT be found.
with tempfile.TemporaryDirectory(prefix='blockchain_week16_') as work:
    temp_file = Path(work) / 'unknown_certificate_test.json'
    created = run('init', '--file', str(temp_file))
    checked = run('verify', 'NO-SUCH-ID', '--file', str(temp_file)) if created.returncode == 0 else None
    ok = (created.returncode == 0 and checked is not None
          and checked.returncode == 0 and 'NOT FOUND' in checked.stdout)
    checks.append({'check': 'unknown certificate', 'passed': ok, 'evidence': 'NOT FOUND'})
    print(('PASS' if ok else 'FAIL') + ': unknown certificate')

report = {'project': str(project), 'automated_checks': checks,
          'manual_review_required': ['real identity verification', 'privacy',
                                     'stakeholder requirements', 'design justification',
                                     'accessibility']}
a.report.write_text(json.dumps(report, indent=2), encoding='utf-8')
print('REPORT:', a.report)
print('AUTOMATED PASS RATE:', sum(c['passed'] for c in checks), '/', len(checks))
if not all(c['passed'] for c in checks):
    raise SystemExit(1)
print('PASS: educational project checks passed; manual rubric review still required.')
