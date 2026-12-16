#!/usr/bin/env python3
"""Per-solid bounds from PG(3,q): every solid section with parameter x is a class of PG(3,q) with residue
nu = (x - r) mod (q+1); its points of in-solid degree u = (q+1)k - r + x number p_u in [lo_u, hi_u] and its planes of
degree w = (q+1)j + r number h_w in [lo_w, hi_w] (certified bounds over Pi_q(x, nu), gm/certs/bounds_*.json).
Summing over the solids of parameter x:  lo_u N_x <= a[k,x] <= hi_u N_x  and  lo_w N_x <= e[x,j] <= hi_w N_x."""
import json, os
BOUNDS_DIR = os.environ.get('PI_BOUNDS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pg3sys', 'certs'))
def load(q, x, nu):
    fn = os.path.join(BOUNDS_DIR, f'bounds_q{q}_x{x}_n{nu}.json')
    if not os.path.exists(fn): return None
    d = json.load(open(fn)); out = {}
    for key, (lo, hi) in d['bounds'].items():
        t, v = key.strip("()").split(', '); out[(t.strip("'"), int(v))] = (lo, hi)
    return out
def extend(smx):
    q, r = smx['q'], smx['r']; Q1 = q + 1
    idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}; rows = list(smx['rows'])
    triv = {0, 1, 2, q*q - 1, q*q, q*q + 1}; added = 0
    for x in smx['S']:
        if x in triv: continue
        nu = (x - r) % Q1; B = load(q, x, nu)
        if B is None: continue
        N = idx[f'N{x}']
        for (t, v), (lo, hi) in B.items():
            if t == 'n':
                if (v + r - x) % Q1: continue
                k = (v + r - x)//Q1; nm = f'a{k}_{x}'
            else:
                if (v - r) % Q1: continue
                j = (v - r)//Q1; nm = f'e{x}_{j}'
            if nm not in idx:
                continue
            rows.append(({idx[nm]: 1, N: -hi}, None, 0, f'Bhi_{nm}')); added += 1
            if lo > 0: rows.append(({idx[nm]: 1, N: -lo}, 0, None, f'Blo_{nm}')); added += 1
        # degrees that Pi_q(x, nu) does not allow at all: the corresponding a[k,x] vanish
        allowed_u = {v for (t, v) in B if t == 'n'}
        for nm in list(idx):
            if nm.startswith('a') and nm.endswith(f'_{x}'):
                k = int(nm[1:].split('_')[0]); u = Q1*k - r + x
                if u not in allowed_u: rows.append(({idx[nm]: 1}, None, 0, f'Bzero_{nm}')); added += 1
    out = dict(smx); out['rows'] = rows; out['bounds_rows'] = added
    return out
