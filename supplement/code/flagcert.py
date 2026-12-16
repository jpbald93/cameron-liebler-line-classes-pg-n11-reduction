#!/usr/bin/env python3
"""Exact Farkas certificates for the line-flag system of PG(4,q) (system.build + lines_ext2.extend without the
H rows, i.e. cert_flags.flag_system with q as a parameter and no per-solid bounds).

Method: HiGHS (float) proves the LP infeasible and returns a dual ray; the rows in the support of the ray form a
subsystem, which SoPlex solves in exact rational arithmetic (soplex_cert.farkas).  The exact multipliers are
mapped back to the row indices of the full system and checked with system.check_farkas on the FULL system
(original variable bounds).  Only that exact check matters; the float steps only choose the rows.
usage: python3 flagcert.py q OUTDIR r,L [r,L ...]      writes OUTDIR/flags_r_L.json.gz (format of cert_flags.py)"""
import sys, os, json, gzip, math, time
import numpy as np, highspy
import export_lp, lines_ext2, soplex_cert, system

INF = highspy.kHighsInf

def flag_system(q, r, L):
    sm = export_lp.build(q, 'pg3sys', r, L)
    smx = lines_ext2.extend(sm); smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
    return smx

def highs_model(smx, rows_idx, solver='simplex', tl=3600.0):
    """LP over the given rows; returns (Highs, scale list)"""
    N = len(smx['vars']); h = highspy.Highs(); h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1); h.setOptionValue('time_limit', tl); h.setOptionValue('solver', solver)
    if solver == 'ipm': h.setOptionValue('run_crossover', 'on')
    h.addVars(N, np.array([v[1] for v in smx['vars']], dtype=float), np.array([v[2] for v in smx['vars']], dtype=float))
    sc = []
    for i in rows_idx:
        co, lo, hi, _ = smx['rows'][i]
        mx = max(abs(c) for c in co.values()); s = 1.0/mx; sc.append(s)
        ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
        h.addRow(-INF if lo is None else lo*s, INF if hi is None else hi*s, len(ii), ii, vv)
    return h, sc

def ray_support(smx, rows_idx, solver, tl, tol=1e-10):
    h, sc = highs_model(smx, rows_idx, solver, tl)
    h.run(); st = h.modelStatusToString(h.getModelStatus())
    if st != 'Infeasible': return st, None
    if solver == 'ipm':
        h.setOptionValue('solver', 'simplex'); h.run()
    _s, ok, ray = h.getDualRay()
    if not ok: return 'noray', None
    ray = np.abs(np.array(ray)); mx = ray.max()
    return st, [rows_idx[t] for t in range(len(rows_idx)) if ray[t] > tol*mx]

def certify(q, r, L, solver='simplex', tl=3600.0, soplex_tl=20000):
    t0 = time.time(); smx = flag_system(q, r, L)
    n, m = len(smx['vars']), len(smx['rows'])
    allrows = [i for i in range(m) if smx['rows'][i][0]]
    if solver == 'direct':
        lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
        stx, y = soplex_cert.farkas(smx, lo, hi, tl=soplex_tl)
        info = {'vars': n, 'rows': m, 'soplex': stx, 't': round(time.time() - t0, 1)}
        if stx != 'cert': return None, info
        ok, margin = system.check_farkas(smx, y); info['check_full'] = ok
        return (y if ok else None), info
    if solver == 'lines-solids':
        # rows of the base system, the line types and the line-solid pairs only (drops every row with plane-flag
        # variables lam, nu); a certificate on this subsystem is a certificate for the full system
        import re
        drop = ('F2', 'F2m', 'F3', 'G7', 'G7L', 'G9', 'G9L', 'G9z', 'F4', 'F5a', 'F5b', 'G10', 'G10L')
        S = [i for i in allrows if not any(re.match(d + r'(_|\d|$)', smx['rows'][i][3]) for d in drop)]
        st = 'subsystem'
    else:
        st, S = ray_support(smx, allrows, solver, tl)
    info = {'vars': n, 'rows': m, 'lp': st, 't_lp': round(time.time() - t0, 1)}
    if S is None: return None, info
    info['support'] = len(S)
    # exact solve on the support (all variables kept, so that check_farkas below is on the full box)
    sub = dict(smx, rows=[smx['rows'][i] for i in S])
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    used = sorted({j for i in S for j in smx['rows'][i][0]})
    pos = {j: k for k, j in enumerate(used)}
    sub2 = {'vars': [smx['vars'][j] for j in used],
            'rows': [({pos[j]: c for j, c in smx['rows'][i][0].items()}, smx['rows'][i][1], smx['rows'][i][2], smx['rows'][i][3]) for i in S]}
    stx, y = soplex_cert.farkas(sub2, [lo[j] for j in used], [hi[j] for j in used], tl=soplex_tl)
    info['soplex'] = stx; info['t'] = round(time.time() - t0, 1)
    if stx != 'cert': return None, info
    yfull = {S[t]: v for t, v in y.items() if v}
    ok, margin = system.check_farkas(smx, yfull)
    info['check_full'] = ok
    return (yfull if ok else None), info

if __name__ == '__main__':
    q = int(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    solver = os.environ.get('LPSOLVER', 'simplex')
    for arg in sys.argv[3:]:
        r, L = map(int, arg.split(','))
        fn = f'{out}/flags_{r}_{L}.json.gz'
        if os.path.exists(fn): continue
        y, info = certify(q, r, L, solver)
        if y is None: print(q, r, L, 'NO CERTIFICATE', info, flush=True); continue
        D = 1
        for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in y.items() if v}
        g = 0
        for v in yi.values(): g = math.gcd(g, v)
        yi = {i: v//g for i, v in yi.items()}
        bits = max(abs(v).bit_length() for v in yi.values())
        smx = flag_system(q, r, L)
        json.dump({'q': q, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(smx['vars']), 'rows': len(smx['rows']),
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(fn, 'wt'))
        print(q, r, L, 'certificate', len(yi), 'rows', bits, 'bits', info, flush=True)
