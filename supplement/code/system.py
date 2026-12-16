#!/usr/bin/env python3
"""Solver-independent exact constraint system for a Cameron-Liebler line class of PG(4,q) with plane residue r
and |L| = Lsize (see local_ilp.py for the meaning of the unknowns; this module builds the same system, with
exact integer coefficients, so that it can be (a) solved as an LP with HiGHS, (b) solved as an integer program
with CP-SAT, and (c) refuted by a Farkas certificate checked in exact rational arithmetic).

A system is a dict with
  'vars':  list of (name, lo, hi)            integer bounds
  'rows':  list of (coeffs, lo, hi, label)   coeffs: dict var-index -> int; lo/hi int or None (= -inf/+inf)
"""
import math
from fractions import Fraction as F


class Builder:
    def __init__(self):
        self.vars, self.idx, self.rows = [], {}, []

    def var(self, name, lo, hi):
        self.idx[name] = len(self.vars); self.vars.append((name, lo, hi)); return name

    def _row(self, terms, lo, hi, label):
        d = {}
        for c, v in terms:
            c = F(c)
            if c: d[self.idx[v]] = d.get(self.idx[v], F(0)) + c
        d = {i: c for i, c in d.items() if c}
        dens = [c.denominator for c in d.values()] + [F(b).denominator for b in (lo, hi) if b is not None]
        L = 1
        for x in dens: L = L*x//math.gcd(L, x)
        ints = {i: int(c*L) for i, c in d.items()}
        lo = None if lo is None else F(lo)*L
        hi = None if hi is None else F(hi)*L
        g = 0
        for c in ints.values(): g = math.gcd(g, c)
        g = g or 1
        ints = {i: c//g for i, c in ints.items()}
        if lo is not None: lo = math.ceil(lo/g)          # sum is an integer combination of integers
        if hi is not None: hi = math.floor(hi/g)
        self.rows.append((ints, lo, hi, label))

    def eq(self, terms, rhs, label=''):
        rhs = F(rhs)
        # integer equation with non-integral right-hand side after scaling is immediately infeasible:
        # we keep it as lo = ceil, hi = floor (lo > hi), which every checker treats as infeasible.
        self._row(terms, rhs, rhs, label)

    def ge(self, terms, rhs, label=''):
        self._row(terms, rhs, None, label)


def build(q, r, S, kmin, kmax, Lsize, force_nontrivial=False, strong=True):
    th1 = (q**5-1)//(q-1); th3 = q**3+q**2+q+1; sl = q*q+q+1; sp = q+1
    nplanes = (q**5-1)*(q**4-1)*(q**3-1)//((q**3-1)*(q**2-1)*(q-1))
    pl_pt = (q**4-1)*(q**3-1)//((q**2-1)*(q-1)); pl_ln = q*q+q+1
    pts_sol = th3; pts_pl = q*q+q+1
    C = F(Lsize, th3); S2 = (th3*C - C*C)/(th3 - 1)
    ks = list(range(kmin, kmax+1)); ck = {k: F((q+1)*k - r, q*(q+1)) for k in ks}
    js = [j for j in range(0, q*q+q+2) if (q+1)*j + r <= q*q+q+1]
    cp = {j: j + F(r, q+1) for j in js}; mj = {j: (q+1)*j + r for j in js}
    B = Builder()
    n = {k: B.var(f'n{k}', 0, th1) for k in ks}
    N = {x: B.var(f'N{x}', 0, th1) for x in S}
    M = {j: B.var(f'M{j}', 0, nplanes) for j in js}
    B.eq([(1, n[k]) for k in ks], th1, 'points')
    B.eq([(1, N[x]) for x in S], th1, 'solids')
    B.eq([(1, M[j]) for j in js], nplanes, 'planes')
    B.eq([(ck[k], n[k]) for k in ks], C, 'pt1')
    B.eq([(ck[k]**2, n[k]) for k in ks], S2, 'pt2')
    B.eq([(x, N[x]) for x in S], th3*C, 'sol1')
    B.eq([(x*x, N[x]) for x in S], q**3*S2 + sl*C*C, 'sol2')
    a3 = th3 - sl*th3 + sp*(th3 - 1)
    B.eq([(x**3, N[x]) for x in S] + [(-a3*ck[k]**3, n[k]) for k in ks], sl*th3*C + sp*(C**3 - th3*C), 'sol3')
    B.eq([(cp[j], M[j]) for j in js], pl_pt*C, 'pl1')
    B.eq([(cp[j]**2, M[j]) for j in js], (pl_pt - pl_ln)*S2 + pl_ln*C*C, 'pl2')
    b3 = pl_pt - pl_ln*th3 + (th3 - 1)
    B.eq([(cp[j]**3, M[j]) for j in js] + [(-b3*ck[k]**3, n[k]) for k in ks], pl_ln*th3*C + (C**3 - th3*C), 'pl3')
    cU = (th3 - 1) - (sl - 1)*th3 - (sp - 1)*pl_pt + (sp - 1)*pl_ln*th3
    cC = (sl - 1)*th3 - (sp - 1)*pl_ln*th3
    B.eq([(x**4, N[x]) for x in S] + [(-(sp - 1)*cp[j]**4, M[j]) for j in js] + [(-cU*ck[k]**4, n[k]) for k in ks],
         cC*C + C**4, 'sol4')
    sig = {k: (th3 - 1)*ck[k] + C for k in ks}
    a, b = {}, {}
    for k in ks:
        for x in S:
            s = q*(q+1)*ck[k] + x
            if 0 <= s <= q*q+q+1:
                a[k, x] = B.var(f'a{k}_{x}', 0, th1*th3)
        for j in js:
            if 0 <= k + j <= q+1:
                b[k, j] = B.var(f'b{k}_{j}', 0, th1*pl_pt)
    for k in ks:
        sk = sig[k]
        B.eq([(1, a[k, x]) for x in S if (k, x) in a] + [(-th3, n[k])], 0, f'a-count{k}')
        B.eq([(1, b[k, j]) for j in js if (k, j) in b] + [(-pl_pt, n[k])], 0, f'b-count{k}')
        B.eq([(q*(q+1)*ck[k] + x, a[k, x]) for x in S if (k, x) in a] + [(-sl*sk, n[k])], 0, f'loc-sol1-{k}')
        B.eq([((q*(q+1)*ck[k] + x)**2, a[k, x]) for x in S if (k, x) in a] + [(-(sl*sk + sp*sk*(sk - 1)), n[k])], 0,
             f'loc-sol2-{k}')
        B.eq([(k + j, b[k, j]) for j in js if (k, j) in b] + [(-pl_ln*sk, n[k])], 0, f'loc-pl1-{k}')
        B.eq([((k + j)**2, b[k, j]) for j in js if (k, j) in b] + [(-(pl_ln*sk + sk*(sk - 1)), n[k])], 0, f'loc-pl2-{k}')
    triv = {}
    if r == 1:
        triv = {1: {1: q*q+q+1, 0: q**3}, 2: {q: 1, 1: q*q+q+1, 0: q**3-1}, q*q: {1-q: 1, 1: th3-1}, q*q+1: {1: th3}}
    if r == 0:
        triv = {0: {0: th3}, 1: {q: 1, 0: th3-1}, q*q: {1: q**3, 0: q*q+q+1}, q*q-1: {1-q: 1, 0: q*q+q+1, 1: q**3-1}}
    for x, dist in triv.items():
        if x in S:
            for k in ks:
                if (k, x) in a:
                    B.eq([(1, a[k, x]), (-dist.get(k, 0), N[x])], 0, f'triv-pt{x}-{k}')
                else:
                    assert dist.get(k, 0) == 0, (k, x)
    for x in S:
        B.eq([(1, a[k, x]) for k in ks if (k, x) in a] + [(-pts_sol, N[x])], 0, f'in-sol0-{x}')
        B.eq([(ck[k], a[k, x]) for k in ks if (k, x) in a] + [(-x, N[x])], 0, f'in-sol1-{x}')
        B.eq([(ck[k]**2, a[k, x]) for k in ks if (k, x) in a] + [(-F(x*(q*q+q+1) - x*x, q*q+q), N[x])], 0, f'in-sol2-{x}')
    for j in js:
        B.eq([(1, b[k, j]) for k in ks if (k, j) in b] + [(-pts_pl, M[j])], 0, f'in-pl0-{j}')
        B.eq([(ck[k], b[k, j]) for k in ks if (k, j) in b] + [(-cp[j], M[j])], 0, f'in-pl1-{j}')
        B.eq([(ck[k]**2, b[k, j]) for k in ks if (k, j) in b] + [(-(mj[j] - cp[j]**2)/q, M[j])], 0, f'in-pl2-{j}')
    if strong:
        for k in ks:
            sk = sig[k]
            lhs = [((q*(q+1)*ck[k] + x)**3, a[k, x]) for x in S if (k, x) in a]
            lhs += [(-q*(k + j)*(k + j - 1)*(k + j - 2), b[k, j]) for j in js if (k, j) in b]
            rc = sk*(q*q+q+1) + 3*sk*(sk - 1)*(q+1) + sk*(sk - 1)*(sk - 2)
            B.eq(lhs + [(-rc, n[k])], 0, f'loc3-{k}')
        e = {(x, j): B.var(f'e{x}_{j}', 0, th1*th3) for x in S for j in js}
        for x in S:
            B.eq([(1, e[x, j]) for j in js] + [(-th3, N[x])], 0, f'e-count{x}')
            B.eq([(cp[j], e[x, j]) for j in js] + [(-(q*q+q+1)*x, N[x])], 0, f'e1-{x}')
            B.eq([(cp[j]**2, e[x, j]) for j in js] + [(-q*q*ck[k]**2, a[k, x]) for k in ks if (k, x) in a]
                 + [(-(q+1)*x*x, N[x])], 0, f'e2-{x}')
            B.eq([(cp[j]**3, e[x, j]) for j in js] + [(q**3*ck[k]**3, a[k, x]) for k in ks if (k, x) in a]
                 + [(-(q*(q*q+q+1)*x + x**3), N[x])], 0, f'e3-{x}')
        for j in js:
            B.eq([(1, e[x, j]) for x in S] + [(-(q+1), M[j])], 0, f'e-pl{j}')
        tp = {}
        if r == 1:
            tp = {1: {q: 1, 0: q**3+q*q+q}, 2: {1: q*q+q+1, q: 1, 0: q**3-1}, q*q: {q-1: q*q+q+1, q: q**3}, q*q+1: {q: th3}}
        if r == 0:
            tp = {0: {0: th3}, 1: {1: q*q+q+1, 0: q**3}, q*q: {0: 1, q: q**3+q*q+q}, q*q-1: {0: 1, q-1: q*q+q+1, q: q**3-1}}
        for x, dist in tp.items():
            if x in S:
                for j in js:
                    B.eq([(1, e[x, j]), (-dist.get(j, 0), N[x])], 0, f'triv-pl{x}-{j}')
    if force_nontrivial:
        trivx = {0, 1, 2, q*q-1, q*q, q*q+1}
        B.ge([(1, N[x]) for x in S if x not in trivx], 1, 'nontrivial')
    return {'vars': B.vars, 'rows': B.rows, 'q': q, 'r': r, 'S': list(S), 'k': (kmin, kmax), 'L': Lsize,
            'forced': force_nontrivial}


def trivially_infeasible(sysm):
    for coeffs, lo, hi, label in sysm['rows']:
        if lo is not None and hi is not None and lo > hi:
            return label
        if not coeffs:
            if (lo is not None and lo > 0) or (hi is not None and hi < 0):
                return label
    return None


def check_farkas(sysm, y):
    """y: dict row-index -> Fraction.  Returns (ok, margin).  Exact rational arithmetic.
    For every x in the box with lo_i <= A_i x <= hi_i we have sum_i y_i A_i x >= LB, while z.x <= UB over the box,
    where z = A^T y.  LB > UB proves that the system has no real (a fortiori no integer) solution."""
    V = sysm['vars']; z = [F(0)]*len(V); LB = F(0)
    for i, yi in y.items():
        if yi == 0: continue
        coeffs, lo, hi, _ = sysm['rows'][i]
        bnd = lo if yi > 0 else hi
        if bnd is None: return False, None
        LB += yi*bnd
        for j, c in coeffs.items(): z[j] += yi*c
    UB = F(0)
    for j, zj in enumerate(z):
        if zj > 0: UB += zj*V[j][2]
        elif zj < 0: UB += zj*V[j][1]
    return LB > UB, LB - UB


def to_cpsat(sysm):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    xs = [m.NewIntVar(lo, hi, name) for name, lo, hi in sysm['vars']]
    for coeffs, lo, hi, label in sysm['rows']:
        act = sum(abs(c)*max(abs(sysm['vars'][j][1]), abs(sysm['vars'][j][2])) for j, c in coeffs.items())
        if act >= 2**62 or (lo is not None and abs(lo) >= 2**62) or (hi is not None and abs(hi) >= 2**62):
            continue                      # dropping a constraint only weakens the system (sound for INFEASIBLE)
        e = sum(c*xs[j] for j, c in coeffs.items())
        if lo is not None and hi is not None and lo == hi: m.Add(e == lo)
        else:
            if lo is not None: m.Add(e >= lo)
            if hi is not None: m.Add(e <= hi)
    return m, xs


def solve_cpsat(sysm, tl=600, workers=2):
    from ortools.sat.python import cp_model
    lab = trivially_infeasible(sysm)
    if lab is not None: return 'INFEASIBLE', None
    m, xs = to_cpsat(sysm)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = workers
    st = s.Solve(m)
    sol = None
    if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        sol = {sysm['vars'][i][0]: s.Value(x) for i, x in enumerate(xs) if s.Value(x) and sysm['vars'][i][0][0] in 'nNM'}
    return s.StatusName(st), sol
