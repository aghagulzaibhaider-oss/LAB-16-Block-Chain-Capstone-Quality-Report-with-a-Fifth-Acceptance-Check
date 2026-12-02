#!/usr/bin/env python3
"""Week 15 (rebuilt): tiny hash-chained certificate ledger CLI.
Commands: demo | init | issue | revoke | verify   (educational / simulated only)"""
import argparse, hashlib, json, tempfile, copy
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_FILE = Path('certificates_ledger.json')

def compute_hash(b):
    body = {k: b[k] for k in ('index', 'timestamp', 'prev_hash', 'action', 'data')}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

def make_block(index, prev_hash, action, data):
    b = {'index': index, 'timestamp': datetime.now(timezone.utc).isoformat(),
         'prev_hash': prev_hash, 'action': action, 'data': data}
    b['hash'] = compute_hash(b)
    return b

def init_chain(path):
    save([make_block(0, '0' * 64, 'GENESIS', {})], path)

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def save(chain, path):
    Path(path).write_text(json.dumps(chain, indent=2), encoding='utf-8')

def append(chain, action, data):
    chain.append(make_block(len(chain), chain[-1]['hash'], action, data))

def validate(chain):
    """Return (True, msg) or (False, reason). Checks hash and link of every block."""
    for i, b in enumerate(chain):
        if b['hash'] != compute_hash(b):
            return (False, f'block {i} content does not match its hash')
        if i > 0 and b['prev_hash'] != chain[i - 1]['hash']:
            return (False, f'block {i} is not linked to block {i-1}')
    return (True, 'chain valid')

def status(chain, cid):
    """Replay the ledger: NOT FOUND -> ISSUED -> REVOKED."""
    st = 'NOT FOUND'
    for b in chain:
        if b['data'].get('id') == cid:
            if b['action'] == 'ISSUE': st = 'ISSUED'
            elif b['action'] == 'REVOKE' and st == 'ISSUED': st = 'REVOKED'
    return st

def issue(chain, cid, student, course, issuer):
    if status(chain, cid) != 'NOT FOUND':
        raise SystemExit(f'Certificate {cid} already exists')
    append(chain, 'ISSUE', {'id': cid, 'student': student, 'course': course, 'issuer': issuer})

def revoke(chain, cid, issuer):
    if status(chain, cid) != 'ISSUED':
        raise SystemExit(f'Certificate {cid} is not currently issued')
    append(chain, 'REVOKE', {'id': cid, 'issuer': issuer})

def demo():
    with tempfile.TemporaryDirectory(prefix='blockchain_week15_') as w:
        f = Path(w) / 'demo.json'
        init_chain(f)
        chain = load(f)
        issue(chain, 'CERT-001', 'Alice (synthetic)', 'Intro to Blockchain', 'Registrar')
        print('ISSUED STATUS:', status(chain, 'CERT-001'))
        revoke(chain, 'CERT-001', 'Registrar')
        print('REVOKED STATUS:', status(chain, 'CERT-001'))
        print('CHAIN CHECK:', validate(chain))
        tampered = copy.deepcopy(chain)
        tampered[1]['data']['student'] = 'Mallory'      # edit history
        print('AFTER TAMPERING:', validate(tampered))
        ok = validate(chain)[0] and not validate(tampered)[0]
        print('PASS: demo completed' if ok else 'FAIL: demo')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('demo')
    for name in ('init', 'issue', 'revoke', 'verify'):
        s = sub.add_parser(name)
        if name != 'init': s.add_argument('cert_id')
        if name == 'issue':
            s.add_argument('--student', default='Student')
            s.add_argument('--course', default='Course')
        if name in ('issue', 'revoke'): s.add_argument('--issuer', default='Registrar')
        s.add_argument('--file', type=Path, default=DEFAULT_FILE)
    a = p.parse_args()
    if a.cmd == 'demo': return demo()
    if a.cmd == 'init': init_chain(a.file); return print('Initialised', a.file)
    chain = load(a.file)
    if a.cmd == 'issue': issue(chain, a.cert_id, a.student, a.course, a.issuer); save(chain, a.file); print('ISSUED', a.cert_id)
    elif a.cmd == 'revoke': revoke(chain, a.cert_id, a.issuer); save(chain, a.file); print('REVOKED', a.cert_id)
    elif a.cmd == 'verify':
        st = status(chain, a.cert_id)
        print('NOT FOUND' if st == 'NOT FOUND' else f'STATUS: {st}', '| chain:', validate(chain))

if __name__ == '__main__':
    main()
