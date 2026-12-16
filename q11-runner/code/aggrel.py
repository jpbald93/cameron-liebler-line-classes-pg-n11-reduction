#!/usr/bin/env python3
"""Exact LP status (SoPlex) of a relaxation of the aggregated line-flag system: rows whose label starts with one of the
given prefixes are dropped (a relaxation of the line-flag system).  If infeasible, the certificate is lifted to the
line-flag system and checked there; written to OUTDIR/flags_r_L.json.gz.
usage: python3 aggrel.py OUTDIR DROP1,DROP2,... r,L [r,L ...]"""
import sys, os, re, json, gzip, math, time
import aggflags, soplex_cert, system
out = sys.argv[1]; drop = [d for d in sys.argv[2].split(',') if d]; os.makedirs(out, exist_ok=True)
for arg in sys.argv[3:]:
    r, L = map(int, arg.split(',')); fn = f'{out}/flags_{r}_{L}.json.gz'
    if os.path.exists(fn): continue
    t0 = time.time(); smx, A, gm = aggflags.build(11, r, L)
    keep = [i for i, rw in enumerate(A['rows']) if rw[0] and not any(re.match(d + r'(_|\d|$)', rw[3]) for d in drop)]
    used = sorted({j for i in keep for j in A['rows'][i][0]}); pos = {j: k for k, j in enumerate(used)}
    sub = {'vars': [A['vars'][j] for j in used],
           'rows': [({pos[j]: c for j, c in A['rows'][i][0].items()}, A['rows'][i][1], A['rows'][i][2], A['rows'][i][3]) for i in keep]}
    print(r, L, 'relaxation', len(sub['rows']), 'rows', len(sub['vars']), 'vars', flush=True)
    st, y = soplex_cert.farkas(sub, [v[1] for v in sub['vars']], [v[2] for v in sub['vars']], tl=20000)
    if st != 'cert':
        print(r, L, 'relaxation:', st if st != 'fail' else 'fail', f'{time.time()-t0:.0f}s', flush=True); continue
    yl = aggflags.lift(gm, {keep[t]: v for t, v in y.items()})
    ok, margin = system.check_farkas(smx, yl)
    if not ok: print(r, L, 'LIFT FAILED', flush=True); continue
    D = 1
    for v in yl.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in yl.items()}; g = 0
    for v in yi.values(): g = math.gcd(g, v)
    yi = {i: v//g for i, v in yi.items()}
    json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(smx['vars']), 'rows': len(smx['rows']),
               'relaxation': {'dropped': drop, 'rows': len(sub['rows']), 'vars': len(sub['vars'])},
               'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
              gzip.open(fn, 'wt'))
    print(r, L, 'CERTIFICATE on', len(yi), 'rows of the line-flag system,', max(abs(v).bit_length() for v in yi.values()), 'bits,',
          f'{time.time()-t0:.0f}s', flush=True)
