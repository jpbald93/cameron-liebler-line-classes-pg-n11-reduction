#!/usr/bin/env python3
"""Lattice (Aardal-Hurkens-Lenstra) reformulation of the equality system of system.build.

All rows of the system are equations A x = b (except possibly the 'nontrivial' inequality).  Every integer x with
A x = b is x = x0 + Q^T lam with lam integer, where x0 is an integer solution and the rows of Q are a basis of the
integer kernel lattice {x in Z^n : A x = 0}.  We compute the kernel basis from a unimodular HNF transform and then
LLL-reduce it in a norm weighted by the variable ranges.  The reformulated problem in lam has only the box
constraints lo <= x0 + Q^T lam <= hi (plus any inequality rows) and is checked independently (check_reform)."""
import math, time
import flint

def eq_split(sm):
    E = [(co, lo) for co, lo, hi, _ in sm['rows'] if lo is not None and hi is not None and lo == hi]
    I = [(co, lo, hi) for co, lo, hi, _ in sm['rows'] if not (lo is not None and hi is not None and lo == hi)]
    return E, I

def unit_eliminate(E, n):
    """Eliminate unknowns with a coefficient +-1 (unimodular substitutions), Markowitz-like order.
    Returns (subs, rows, rhs, rowidx): subs = [(p, expr, const)] meaning x_p = const + sum expr_j x_j (in terms of
    unknowns not yet eliminated at that step), and the remaining equations (rows, rhs) with their original indices."""
    rows = [dict(co) for co, _ in E]; rhs = [b for _, b in E]
    comb = [{i: 1} for i in range(len(rows))]       # row k = sum_i comb[k][i] * (original equation i)
    colcount = {}
    for co in rows:
        for j in co: colcount[j] = colcount.get(j, 0) + 1
    active = set(range(len(rows))); subs = []
    while True:
        best = None
        for i in active:
            li = len(rows[i])
            for p, c in rows[i].items():
                if c == 1 or c == -1:
                    cost = (li - 1)*(colcount.get(p, 1) - 1)
                    if best is None or cost < best[0]: best = (cost, i, p, c)
        if best is None: break
        _, i, p, c = best
        expr = {j: -c*a for j, a in rows[i].items() if j != p}; const = c*rhs[i]
        subs.append((p, expr, const)); active.discard(i)
        for j in rows[i]: colcount[j] -= 1
        for k in list(active):
            a = rows[k].pop(p, 0)
            if not a: continue
            colcount[p] -= 1
            for t, v in comb[i].items():
                nv = comb[k].get(t, 0) - a*c*v
                if nv: comb[k][t] = nv
                else: comb[k].pop(t, None)
            for j, v in expr.items():
                old = rows[k].get(j, 0); new = old + a*v
                if old == 0 and new != 0: colcount[j] = colcount.get(j, 0) + 1
                if new == 0:
                    if old != 0: colcount[j] -= 1
                    rows[k].pop(j, None)
                else: rows[k][j] = new
            rhs[k] -= a*const
    act = sorted(active)
    return subs, [rows[i] for i in act], [rhs[i] for i in act], [comb[i] for i in act]

def reform(sm, weights=None, delta=0.99, elim=True):
    n = len(sm['vars']); E, I = eq_split(sm); m = len(E)
    if elim:
        E_idx = [i for i, (co, lo, hi, _) in enumerate(sm['rows']) if lo is not None and hi is not None and lo == hi]
        subs, rows, rhs, combs = unit_eliminate(E, n)
        for co, b in zip(rows, rhs):
            if not co and b != 0: return {'rational_infeasible': True}
        elim_set = {p for p, _, _ in subs}
        rest = [j for j in range(n) if j not in elim_set]; pos = {j: k for k, j in enumerate(rest)}
        keep = [t for t, co in enumerate(rows) if co]
        sub_sm = {'vars': [sm['vars'][j] for j in rest],
                  'rows': [({pos[j]: c for j, c in rows[t].items()}, rhs[t], rhs[t], '') for t in keep]}
        if not sub_sm['rows']:
            Q0r = [[1 if k == a else 0 for k in range(len(rest))] for a in range(len(rest))]; x0r = [0]*len(rest)
        else:
            sref = _reform_hnf(sub_sm, None, delta, _raw=True)
            if 'Q' not in sref:
                if 'lattice_infeasible' in sref:
                    from fractions import Fraction as Fr
                    uo = {}
                    for t, (p_, q_) in sref['lattice_infeasible'].items():
                        for e, v in combs[keep[t]].items():
                            uo[E_idx[e]] = uo.get(E_idx[e], Fr(0)) + Fr(p_, q_)*v
                    return {'lattice_infeasible': {i: (v.numerator, v.denominator) for i, v in uo.items() if v}}
                return sref
            Q0r, x0r = sref['Q'], sref['x0']
        def expand(vr, homog):
            x = [0]*n
            for k, j in enumerate(rest): x[j] = vr[k]
            for p, expr, const in reversed(subs):
                x[p] = (0 if homog else const) + sum(v*x[j] for j, v in expr.items())
            return x
        x0 = expand(x0r, False); Q0 = flint.fmpz_mat(len(Q0r), n, [v for row in Q0r for v in expand(row, True)])
        if weights is None: weights = [max(1, v[2]-v[1]) for v in sm['vars']]
        W = max(weights); sc = [max(1, W // w) for w in weights]
        Qs = flint.fmpz_mat(Q0.nrows(), n, [int(Q0[i, j])*sc[j] for i in range(Q0.nrows()) for j in range(n)])
        R, U = Qs.lll(transform=True, delta=delta)
        Q = U * Q0
        return {'x0': x0, 'Q': [[int(Q[i, j]) for j in range(n)] for i in range(Q.nrows())], 'I': I}
    return _reform_hnf(sm, weights, delta)

def _reform_hnf(sm, weights=None, delta=0.99, _raw=False):
    n = len(sm['vars']); E, I = eq_split(sm); m = len(E)
    E_idx = [i for i, (co, lo, hi, _) in enumerate(sm['rows']) if lo is not None and hi is not None and lo == hi]
    At = flint.fmpz_mat(n, m, [E[i][0].get(j, 0) for j in range(n) for i in range(m)])   # A^T
    H, T = At.hnf(transform=True)          # T * A^T = H, T unimodular n x n
    zero = [i for i in range(n) if all(H[i, c] == 0 for c in range(m))]
    nz = [i for i in range(n) if i not in zero]
    # particular solution: A x = b  <=>  x = T^T y with H^T y = b  (H rows nz in echelon form)
    b = [E[i][1] for i in range(m)]
    y = {}
    res = list(b)
    for i in nz:
        piv = next(c for c in range(m) if H[i, c] != 0)
        hv = int(H[i, piv])
        if res[piv] % hv != 0:                       # no integer solution: certificate u with A^T u integral, b.u not
            P = [next(c for c in range(m) if H[i2, c] != 0) for i2 in nz]
            Hp = flint.fmpq_mat(len(nz), len(nz), [int(H[i2, c]) for i2 in nz for c in P])
            e = flint.fmpq_mat(len(nz), 1, [1 if i2 == i else 0 for i2 in nz])
            up = Hp.solve(e)
            u = {E_idx[P[t]]: (int(up[t, 0].p), int(up[t, 0].q)) for t in range(len(nz)) if up[t, 0] != 0}
            return {'lattice_infeasible': u}
        yi = res[piv] // hv; y[i] = yi
        for c in range(m): res[c] -= yi*int(H[i, c])
    if any(res): return {'rational_infeasible': True}
    x0 = [sum(y[i]*int(T[i, j]) for i in y) for j in range(n)]
    Q0 = flint.fmpz_mat(len(zero), n, [int(T[i, j]) for i in zero for j in range(n)])
    if _raw: return {'x0': x0, 'Q': [[int(Q0[i, j]) for j in range(n)] for i in range(Q0.nrows())]}
    # weighted LLL: scale column j by W // w_j
    if weights is None: weights = [max(1, v[2]-v[1]) for v in sm['vars']]
    W = max(weights)
    sc = [max(1, W // w) for w in weights]
    Qs = flint.fmpz_mat(Q0.nrows(), n, [int(Q0[i, j])*sc[j] for i in range(Q0.nrows()) for j in range(n)])
    R, U = Qs.lll(transform=True, delta=delta)
    Q = U * Q0
    return {'x0': x0, 'Q': [[int(Q[i, j]) for j in range(n)] for i in range(Q.nrows())], 'I': I}

def check_reform(sm, ref):
    """Exact check that {x in Z^n : A x = b} = {x0 + Q^T lam : lam in Z^d}."""
    n = len(sm['vars']); E, I = eq_split(sm); x0, Q = ref['x0'], ref['Q']; d = len(Q)
    for co, b in E:
        if sum(c*x0[j] for j, c in co.items()) != b: return False, 'x0'
        for qi in Q:
            if sum(c*qi[j] for j, c in co.items()) != 0: return False, 'AQ'
    A = flint.fmpz_mat(len(E), n, [co.get(j, 0) for co, _ in E for j in range(n)])
    if A.rank() + d != n: return False, 'dim'
    Qm = flint.fmpz_mat(d, n, [v for row in Q for v in row])
    S = Qm.snf()                          # saturated lattice  <=>  all invariant factors are 1
    if any(S[i, i] != 1 for i in range(d)): return False, 'snf'
    return True, d

if __name__ == '__main__':
    import sys, export_lp
    r, L = int(sys.argv[1]), int(sys.argv[2])
    sm = export_lp.build(7, 'modular', r, L)
    t = time.time(); ref = reform(sm); print('reform', round(time.time()-t, 1), 'd', len(ref['Q']))
    t = time.time(); print(check_reform(sm, ref), round(time.time()-t, 1))
    print('max |Q|', max(abs(v) for row in ref['Q'] for v in row), 'max |x0|', max(abs(v) for v in ref['x0']))

def center(sm, ref, lo=None, hi=None):
    """Shift x0 by an integer kernel vector so that x0 is close (weighted least squares) to the box midpoint."""
    n = len(sm['vars']); Q = ref['Q']; d = len(Q); x0 = ref['x0']
    lo = lo or [v[1] for v in sm['vars']]; hi = hi or [v[2] for v in sm['vars']]
    wt = [flint.fmpq(1, max(1, hi[j]-lo[j])**2) for j in range(n)]
    G = flint.fmpq_mat(d, d, [sum(Q[a][j]*Q[b][j]*wt[j] for j in range(n) if Q[a][j] and Q[b][j]) for a in range(d) for b in range(d)])
    rhs = flint.fmpq_mat(d, 1, [sum(Q[a][j]*wt[j]*(flint.fmpq(lo[j]+hi[j], 2) - x0[j]) for j in range(n) if Q[a][j]) for a in range(d)])
    lam = G.solve(rhs)
    li = [int(round(float(lam[a, 0]))) if abs(lam[a,0]) < 2**52 else int(lam[a,0].floor()) for a in range(d)]
    ref['x0'] = [x0[j] + sum(li[a]*Q[a][j] for a in range(d)) for j in range(n)]
    return ref

def lam_model(sm, ref, lo=None, hi=None):
    """The reformulated problem as a 'system' dict in the variables lam (integer, bounds from a crude box)."""
    n = len(sm['vars']); Q = ref['Q']; d = len(Q); x0 = ref['x0']
    lo = lo or [v[1] for v in sm['vars']]; hi = hi or [v[2] for v in sm['vars']]
    rows = []
    for j in range(n):
        co = {a: Q[a][j] for a in range(d) if Q[a][j]}
        if not co:
            assert lo[j] <= x0[j] <= hi[j]; continue
        rows.append((co, lo[j] - x0[j], hi[j] - x0[j], f'x{j}'))
    for co, l, h in ref['I']:
        # inequality rows of the original system: sum c_j x_j in [l,h] -> sum_a (sum_j c_j Q_aj) lam_a in [l - c.x0, h - c.x0]
        cx = sum(c*x0[j] for j, c in co.items())
        cl = {}
        for j, c in co.items():
            for a in range(d):
                if Q[a][j]: cl[a] = cl.get(a, 0) + c*Q[a][j]
        cl = {a: v for a, v in cl.items() if v}
        rows.append((cl, None if l is None else l - cx, None if h is None else h - cx, 'ineq'))
    return {'vars': [(f'l{a}', None, None) for a in range(d)], 'rows': rows}

def check_lattice_infeasible(sm, u):
    """u: dict row-index -> (num, den) on equality rows.  True iff sum_i u_i A_i has integer coefficients and
    sum_i u_i b_i is not an integer (then A x = b has no integer solution)."""
    from fractions import Fraction as F
    z = {}; beta = F(0)
    for i, (p, qq) in u.items():
        co, lo, hi, _ = sm['rows'][i]
        assert lo is not None and lo == hi
        ui = F(p, qq); beta += ui*lo
        for j, c in co.items(): z[j] = z.get(j, F(0)) + ui*c
    return all(v.denominator == 1 for v in z.values()) and beta.denominator != 1

def load_ref(path):
    """load (x0, Q, I) from PATH.json if it exists, else from the pickle PATH.pkl (path given without extension or with .pkl)."""
    import json, os, pickle
    base = path[:-4] if path.endswith('.pkl') else path
    if os.path.exists(base + '.json'):
        d = json.load(open(base + '.json'))
        d['I'] = [({int(k): v for k, v in co.items()}, lo, hi) for co, lo, hi in d.get('I', [])]
        return d
    return pickle.load(open(base + '.pkl', 'rb'))

def save_ref_json(ref, path):
    import json
    d = {'x0': ref['x0'], 'Q': ref['Q'], 'I': [({str(k): v for k, v in co.items()}, lo, hi) for co, lo, hi in ref.get('I', [])]}
    json.dump(d, open(path, 'w'))
