#!/usr/bin/env python3
"""Exact check of integer solutions of Sigma_q(r, S_r, L) (files runs/intsol/r{r}_L{L}.json written by findint.py):
every value is an integer within the bounds of system.build (via export_lp.build, mode pg3sys), every row holds
exactly, and some non-trivial solid parameter occurs (N_x >= 1 for x not in {0,1,2,q^2-1,q^2,q^2+1})."""
import json, sys, glob
import export_lp
fs = sorted(glob.glob((sys.argv[1] if len(sys.argv) > 1 else '../runs/intsol') + '/r*_L*.json'))
n_ok = 0
for f in fs:
    s = json.load(open(f)); q, r, L = s['q'], s['r'], s['L']
    sm = export_lp.build(q, 'pg3sys', r, L)
    names = [v[0] for v in sm['vars']]; assert set(s['z']) == set(names)
    x = [s['z'][nm] for nm in names]
    ok = all(isinstance(v, int) and lo <= v <= hi for v, (_, lo, hi) in zip(x, sm['vars']))
    ok = ok and all((l is None or sum(c*x[j] for j, c in co.items()) >= l) and (h is None or sum(c*x[j] for j, c in co.items()) <= h)
                    for co, l, h, _ in sm['rows'])
    triv = {0, 1, 2, q*q - 1, q*q, q*q + 1}
    used = sorted(int(nm[1:]) for nm in names if nm[0] == 'N' and s['z'][nm] > 0)
    nontriv = [u for u in used if u not in triv]
    print(f'q={q} r={r} |L|={L}: {len(sm["rows"])} rows, {len(names)} unknowns; exact integer solution {ok}; solid parameters used {used}')
    assert ok and nontriv; n_ok += 1
print(f'VERDICT: {n_ok} integer solutions of Sigma_q valid')
