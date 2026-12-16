#!/usr/bin/env python3
"""Exact Farkas certificate for the aggregated line-flag system (SoPlex exact), lifted to the line-flag system
(cert_flags format, checked by system.check_farkas on the full line-flag system).
usage: python3 aggcert.py OUTDIR r,L [r,L ...]   -> OUTDIR/flags_r_L.json.gz"""
import sys, os, json, gzip, math, time
import aggflags, soplex_cert, system
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for arg in sys.argv[2:]:
    r, L = map(int, arg.split(',')); fn = f'{out}/flags_{r}_{L}.json.gz'
    if os.path.exists(fn): continue
    t0 = time.time(); smx, A, gm = aggflags.build(11, r, L)
    lo = [v[1] for v in A['vars']]; hi = [v[2] for v in A['vars']]
    st, y = soplex_cert.farkas(A, lo, hi, tl=20000)
    if st != 'cert':
        print(r, L, 'aggregated system:', st if st != 'fail' else 'fail ' + (y or '')[-300:], f'{time.time()-t0:.0f}s', flush=True); continue
    yl = aggflags.lift(gm, y)
    ok, margin = system.check_farkas(smx, yl)
    if not ok: print(r, L, 'LIFT FAILED', flush=True); continue
    D = 1
    for v in yl.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in yl.items()}; g = 0
    for v in yi.values(): g = math.gcd(g, v)
    yi = {i: v//g for i, v in yi.items()}
    json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(smx['vars']), 'rows': len(smx['rows']),
               'aggregated': [len(A['vars']), len(A['rows'])],
               'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
              gzip.open(fn, 'wt'))
    print(r, L, 'CERTIFICATE on', len(yi), 'rows of the line-flag system,', max(abs(v).bit_length() for v in yi.values()), 'bits,',
          f'{time.time()-t0:.0f}s', flush=True)
