#!/usr/bin/env python3
"""Exact Farkas certificate for the line-flag system via the reduced system.
1. Remove the line types whose block has no point with l_t = 1, and (guided by float LPs) the block unknowns that are 0
   in every block point.  2. SoPlex (exact rational) on the reduced system.  3. Keep the multipliers of the linking rows
   (all rows except the block rows F1, F1m, F2, F2m, F3, F4, F5a, F5b of a line type); for every line type recompute the
   block multipliers exactly (exactdw.block_lp), so that every block unknown of the FULL system gets z_j <= 0 when
   possible.  4. Check the certificate with system.check_farkas on the full line-flag system; save in cert_flags format.
usage: python3 redcert.py OUTDIR r,L [r,L ...]"""
import sys, os, json, gzip, math, time, collections
from fractions import Fraction as F
import reduce_flags, soplex_cert, system, exactdw

def certify(r, L, out):
    t0 = time.time()
    A, red, keep, dead, (lbase, block, brows, bvars) = reduce_flags.reduce(r, L)
    live = [b for b in sorted(bvars) if b not in set(dead)]
    zero = reduce_flags.block_support(A, live, lbase, brows, bvars)
    kz = [k for k, j in enumerate(keep) if j not in zero]; pos = {keep[k]: t for t, k in enumerate(kz)}
    rows, rowmap = [], []
    for ri, (co, lo, hi, lab) in enumerate(A['rows']):
        nco = {pos[j]: c for j, c in co.items() if j in pos}
        if not nco: continue
        rows.append((nco, lo, hi, lab)); rowmap.append(ri)
    sub = {'vars': [A['vars'][j] for j in sorted(pos, key=pos.get)], 'rows': rows}
    print(f'r={r} L={L}: reduced system {len(sub["vars"])} x {len(rows)} ({len(dead)} line types removed), {time.time()-t0:.0f}s', flush=True)
    st, y = soplex_cert.farkas(sub, [v[1] for v in sub['vars']], [v[2] for v in sub['vars']], tl=120000)
    print(f'  SoPlex exact on the reduced system: {st}, {time.time()-t0:.0f}s', flush=True)
    if st != 'cert': return {'result': 'reduced system: ' + st + ' :: ' + str(y)[-800:], 't': round(time.time()-t0)}
    blockrow = set(ri for b in bvars for ri in brows[b])
    ylink = {rowmap[t]: v for t, v in y.items() if v and rowmap[t] not in blockrow}
    zlink = collections.defaultdict(F)
    for i, v in ylink.items():
        for j, c in A['rows'][i][0].items():
            if j in block: zlink[j] += v*c
    yb = {}; worst = F(-1); nblk = 0
    for b in sorted(bvars):
        if not any(zlink.get(j, 0) > 0 for j in bvars[b]): continue
        res = exactdw.block_lp(A, brows[b], bvars[b], lbase + b, zlink)
        nblk += 1
        if res is None: return {'result': f'block {b}: block LP failed'}
        u, s, _ = res; worst = max(worst, s)
        for ri, v in u.items(): yb[ri] = yb.get(ri, 0) - v
    yy = {**ylink, **{i: v for i, v in yb.items() if v}}
    ok, margin = system.check_farkas(A, yy)
    print(f'  {nblk} block LPs, worst s {float(worst):.3g}; exact check on the full line-flag system {ok}, {time.time()-t0:.0f}s', flush=True)
    if not ok: return {'result': 'full check failed', 'worst_s': float(worst)}
    D = 1
    for v in yy.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in yy.items()}; g = 0
    for v in yi.values(): g = math.gcd(g, v)
    yi = {i: v//g for i, v in yi.items()}
    json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(A['vars']), 'rows': len(A['rows']),
               'method': 'line-flag system: SoPlex exact on the reduced system, block multipliers recomputed exactly',
               'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): A['rows'][i][3] for i in sorted(yi)}},
              gzip.open(f'{out}/flags_{r}_{L}.json.gz', 'wt'))
    return {'result': 'certificate', 'rows': len(yi), 'bits': max(abs(v).bit_length() for v in yi.values()), 't': round(time.time()-t0)}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for arg in sys.argv[2:]:
        r, L = map(int, arg.split(','))
        if os.path.exists(f'{out}/flags_{r}_{L}.json.gz'): continue
        res = certify(r, L, out); print(r, L, res, flush=True)
        open(f'{out}/summary.txt', 'a').write(f'{r} {L} {json.dumps(res)}\n')
