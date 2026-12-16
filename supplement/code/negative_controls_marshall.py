#!/usr/bin/env python3
"""Negative controls for check_marshall.py: tampered certificates and invalid pairs must be rejected."""
import json, gzip, os, tempfile, shutil
import check_marshall
q = 9; mode7 = 'pg3test:40+41+26+30+32+37'; mode6 = 'pg3test:40+41+26+30+32+36'
import os.path as _p
R = _p.join(_p.dirname(_p.abspath(__file__)), '..', 'runs', 'q9')
d7, d6 = _p.join(R, 'q9m_26+30+32+37'), _p.join(R, 'q9m_26+30+32+36')
tmp = tempfile.mkdtemp()
def variant(src, fn, change):
    c = json.load(gzip.open(src, 'rt')); change(c)
    p = os.path.join(tmp, fn); json.dump(c, gzip.open(p, 'wt')); return p
res = []
res.append(('original mod3 (5,335790) accepted', check_marshall.check(q, mode7, d7, 5, 335790) == 'X'))
def bump(c):
    i = next(i for i, l in c['labels'].items() if l.startswith('M3R')); c['y'][i] = str(2*int(c['y'][i]))
p = variant(f'{d7}/mod3_5_335790.json.gz', 'x.json.gz', bump)
res.append(('mod3 cert with one multiplier doubled rejected', check_marshall.check(q, mode7, d7, 5, 335790, files={'X': p, 'T': '/nonexistent', 'M': '/nonexistent'}) is None))
p = variant(f'{d7}/mod3_5_335790.json.gz', 'm.json.gz', lambda c: None)
res.append(('mod3 cert read as plain Marshall cert (rows M3R absent) rejected', check_marshall.check(q, mode7, d7, 5, 335790, files={'M': p, 'T': '/nonexistent', 'X': '/nonexistent'}) is None))
res.append(('mod3 cert checked against the system for A = {26,30,32,36,37} (other S_5, no row D_a-4_45) rejected', check_marshall.check(q, 'pg3test:40+41+26+30+32+36+37', d7, 5, 335790, files={'X': f'{d7}/mod3_5_335790.json.gz', 'T': '/nonexistent', 'M': '/nonexistent'}) is None))
p = variant(f'{d6}/two_5_336610.json.gz', 't.json.gz', lambda c: c.update(limit=11))
res.append(('two-index cert with limit 11 (10*820 >= 7381) rejected', check_marshall.check(q, mode6, d6, 5, 336610, files={'T': p}) is None))
p = variant(f'{d6}/two_5_336610.json.gz', 't2.json.gz', lambda c: c.update(a=-1, b=3))
res.append(('two-index cert with a pair not of type (2,5) rejected', check_marshall.check(q, mode6, d6, 5, 336610, files={'T': p}) is None))
shutil.rmtree(tmp)
for name, ok in res: print('OK  ' if ok else 'FAIL', name, flush=True)
print('VERDICT:', 'all controls behave as expected' if all(ok for _, ok in res) else 'SOME CONTROL FAILED')
