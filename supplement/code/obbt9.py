#!/usr/bin/env python3
"""Exact bound tightening of the n_k for the q = 9 pair system (SoPlex exact optima)."""
import sys, time, math
from fractions import Fraction as F
import pairs, soplex_primal, soplex_cert

def opt(sm, j, sense):
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    x = soplex_primal.primal(sm, lo, hi, obj={j: sense})
    return None if x is None else x.get(j, F(0))

def tighten(sm0, box, rounds=3, use_pairs=True, log=print):
    for rd in range(rounds):
        sm = pairs.with_pairs(sm0, box) if use_pairs else sm0
        lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
        st, y = soplex_cert.farkas(sm, lo, hi)
        if st == 'cert': return 'infeasible', box, (sm, y)
        ni = pairs.nindex(sm0); changed = False; new = dict(box)
        for k in sorted(ni):
            j = ni[k]
            mn = opt(sm, j, 1); mx = -opt(sm, j, -1) if False else None
            mxv = opt(sm, j, -1)
            if mn is None or mxv is None: return 'infeasible?', box, None
            a, b = math.ceil(mn), math.floor(mxv)
            if a > b: return 'infeasible-bounds', box, None
            if (a, b) != box[k]: changed = True
            new[k] = (max(a, box[k][0]), min(b, box[k][1]))
        log(f'  round {rd}: ' + ' '.join(f'n{k}:[{new[k][0]},{new[k][1]}]' for k in sorted(new)))
        box = new
        if not changed: break
    return 'open', box, None

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        r, L = map(int, arg.split(','))
        t = time.time(); sm0 = pairs.base(r, L)
        ni = pairs.nindex(sm0)
        box = {k: (0, sm0['vars'][j][2]) for k, j in ni.items()}
        print(r, L, 'allowed indices', sorted(ni), flush=True)
        st, box, _ = tighten(sm0, box, rounds=1, use_pairs=False, log=lambda s: print(' no pairs' + s, flush=True))
        st, box, cert = tighten(sm0, box, rounds=6, use_pairs=True, log=lambda s: print(' pairs' + s, flush=True))
        print(r, L, 'RESULT', st, round(time.time() - t, 1), flush=True)
