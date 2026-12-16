#!/usr/bin/env python3
"""Reduced line-flag system: line types whose block (rows F1, F1m, F2, F2m, F3, F4, F5a, F5b with l_t = 1) has no
non-negative real solution are removed.  The block rows are homogeneous, so in every solution l_t = 0 for such a type,
and then mu[t,.] = lam[t,.] = nu[t,.,.] = 0 by F1, F2, F4.  The removal is exact: for each removed type an exact Farkas
certificate of its block with l_t = 1 is computed by SoPlex (certify_dead).
reduce(r, L) -> (smx, red, keepvars, dead)   red: system on the kept unknowns (rows restricted, empty rows dropped)."""
import re, sys, time, collections
import dwfull, soplex_cert, system

def reduce(r, L, A=None):
    if A is None: A, lbase, block, brows, lrows, bvars = dwfull.setup(r, L)
    else: raise NotImplementedError
    dead = [b for b in sorted(bvars) if not dwfull.block_feasible(A, b, brows, bvars, lbase)]
    deadvars = {j for b in dead for j in bvars[b]}
    # unknowns that occur in no row (the H-row unknowns g) are dropped as well
    used = {j for co, _, _, _ in A['rows'] for j in co}
    keep = [j for j in range(len(A['vars'])) if j not in deadvars and j in used]; pos = {j: k for k, j in enumerate(keep)}
    rows = []
    for ri, (co, lo, hi, lab) in enumerate(A['rows']):
        nco = {pos[j]: c for j, c in co.items() if j in pos}
        if not nco:
            if (lo is not None and lo > 0) or (hi is not None and hi < 0): raise ValueError('row infeasible after removal ' + lab)
            continue
        rows.append((nco, lo, hi, lab))
    red = {'vars': [A['vars'][j] for j in keep], 'rows': rows, 'q': 11, 'r': r, 'L': L}
    return A, red, keep, dead, (lbase, block, brows, bvars)

def certify_dead(A, dead, lbase, brows, bvars):
    """exact Farkas certificates for the blocks of the removed types (l_t fixed to 1)"""
    out = {}
    for b in dead:
        vs = bvars[b]; pos = {j: k for k, j in enumerate(vs)}
        sub = {'vars': [(A['vars'][j][0], 1 if j == lbase + b else 0, 1 if j == lbase + b else A['vars'][j][2]) for j in vs],
               'rows': [({pos[j]: c for j, c in A['rows'][ri][0].items()}, 0, 0, A['rows'][ri][3]) for ri in brows[b]]}
        st, y = soplex_cert.farkas(sub, [v[1] for v in sub['vars']], [v[2] for v in sub['vars']], tl=60)
        if st != 'cert': return None, b
        out[b] = {brows[b][t]: v for t, v in y.items()}
    return out, None

if __name__ == '__main__':
    r, L = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
    A, red, keep, dead, _ = reduce(r, L)
    print(f'line-flag system {len(A["vars"])} x {len(A["rows"])}; removed {len(dead)} line types; reduced {len(red["vars"])} x {len(red["rows"])}; {time.time()-t0:.0f}s')

def block_support(A, live, lbase, brows, bvars):
    """for each live block: unknowns that are 0 in every block point (max of the unknown with l_t = 1 is 0; float LP,
    guidance — used only to shrink search models, never in a proof)"""
    import numpy as np
    zero = set()
    for b in live:
        p = dwfull.Pack(A, [b], brows, bvars, lbase)
        for q_, j in enumerate(p.vars):
            c = np.zeros(p.n); c[q_] = 1.0
            x = p.price(c)
            if x is not None and x[q_] < 1e-9: zero.add(j)
    return zero
