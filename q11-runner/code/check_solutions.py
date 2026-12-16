#!/usr/bin/env python3
"""Exact check of the integer solutions in runs/lat/solutions_q8.json: every value is an integer within the bounds of
system.build(q, mode, r, L), every row holds exactly, and some non-trivial solid parameter occurs (N_x >= 1)."""
import json, sys, os
import export_lp
sols = json.load(open(sys.argv[1] if len(sys.argv) > 1 else ('runs/lat/solutions_q8.json' if os.path.exists('runs/lat/solutions_q8.json') else '../runs/lat/solutions_q8.json')))
triv = {0, 1, 2, 63, 64, 65}
for key, s in sorted(sols.items()):
    sm = export_lp.build(s['q'], s['mode'], s['r'], s['L'])
    names = [v[0] for v in sm['vars']]; x = [s['x'].get(nm, 0) for nm in names]
    assert set(s['x']) <= set(names)
    ok = all(isinstance(v, int) and lo <= v <= hi for v, (_, lo, hi) in zip(x, sm['vars']))
    ok = ok and all((l is None or sum(c*x[j] for j, c in co.items()) >= l) and (h is None or sum(c*x[j] for j, c in co.items()) <= h)
                    for co, l, h, _ in sm['rows'])
    used = sorted(int(nm[1:]) for nm in names if nm[0] == 'N' and s['x'].get(nm, 0) > 0)
    nontriv = [u for u in used if u not in triv]
    print(f"{s['mode']:>16} r={s['r']} |L|={s['L']}: exact integer solution {ok}; solid parameters used {used}")
    assert ok and nontriv
