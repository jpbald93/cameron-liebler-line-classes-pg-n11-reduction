#!/usr/bin/env python3
"""Collect the integer solutions found by obbt.py (lattice coordinates) for the sensitivity runs, map them back to
the unknowns of system.build and write runs/lat/solutions_q8.json.  check_solutions.py re-checks them."""
import json, gzip, glob, pickle, re
import export_lp, obbt
out = {}
for f in sorted(glob.glob('runs/lat/q8_*.obbt.log')):
    lines = [l for l in open(f) if l.startswith('{"q"')]
    if not lines: continue
    d = json.loads(lines[-1]); res = d.get('result')
    if not (isinstance(res, dict) and 'found' in res): continue
    q, mode, r, L = d['q'], d['mode'], d['r'], d['L']; b = f[:-len('.obbt.log')]
    sm = export_lp.build(q, mode, r, L)
    T = obbt.deser(json.load(gzip.open(b + '.obbt.json.gz', 'rt'))['tight'])
    lo, hi = obbt.check_tightenings(sm, T)
    red, viol = obbt.reduce(sm, lo, hi)
    ref = lattice.load_ref(b + '.obbt.ref.pkl'); lam = res['found']
    xr = [ref['x0'][j] + sum(lam[a]*ref['Q'][a][j] for a in range(len(lam))) for j in range(len(red['vars']))]
    x = list(lo)
    for k, j in enumerate(red['free']): x[j] = xr[k]
    out[f'{mode}|{r}|{L}'] = {'q': q, 'mode': mode, 'r': r, 'L': L, 'x': {sm['vars'][j][0]: x[j] for j in range(len(x)) if x[j]}}
json.dump(out, open('runs/lat/solutions_q8.json', 'w'), indent=0)
print(len(out), 'solutions')
