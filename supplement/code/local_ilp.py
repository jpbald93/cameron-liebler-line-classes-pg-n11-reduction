#!/usr/bin/env python3
"""Extended integer feasibility test for a Cameron-Liebler line class of PG(4,q) with plane residue r and
|L| given.  Unknowns:
  n_k   points with weight c_k = ((q+1)k - r)/(q(q+1)),
  N_x   solids with parameter x in S,
  M_j   planes with m = (q+1)j + r lines,
  a_kx  incident (point of type k, solid of type x) pairs,
  b_kj  incident (point of type k, plane of type j) pairs.
Constraints: global moments (points 1-2, solids 1-4, planes 1-4), double counting, local first and second
moments around points (over solids and planes through the point) and inside solids/planes, and range
conditions 0 <= (lines of L through P in T) = (q^2+q)c_k + x <= q^2+q+1, 0 <= k + j <= q+1."""
import sys, math
from fractions import Fraction as F
from ortools.sat.python import cp_model

MAXACT = [0]
UB = {}
def model(q, r, S, kmin, kmax, Lsize, tl=60, extra=True, force_nontrivial=False, strong=True, return_model=False):
    th1 = (q**5-1)//(q-1); th3 = q**3+q**2+q+1; sl = q*q+q+1; sp = q+1
    nplanes = (q**5-1)*(q**4-1)*(q**3-1)//((q**3-1)*(q**2-1)*(q-1))
    pl_pt = (q**4-1)*(q**3-1)//((q**2-1)*(q-1)); pl_ln = q*q+q+1
    pts_sol = th3; pts_pl = q*q+q+1
    C = F(Lsize, th3); S2 = (th3*C - C*C)/(th3 - 1)
    ks = list(range(kmin, kmax+1)); ck = {k: F((q+1)*k - r, q*(q+1)) for k in ks}
    js = [j for j in range(0, q*q+q+2) if (q+1)*j + r <= q*q+q+1]
    cp = {j: j + F(r, q+1) for j in js}; mj = {j: (q+1)*j + r for j in js}
    m = cp_model.CpModel()
    _nv = m.NewIntVar
    def _new(lo, hi, name):
        UB[name] = max(abs(lo), abs(hi)); return _nv(lo, hi, name)
    m.NewIntVar = _new
    n = {k: m.NewIntVar(0, th1, f'n{k}') for k in ks}
    N = {x: m.NewIntVar(0, th1, f'N{x}') for x in S}
    M = {j: m.NewIntVar(0, nplanes, f'M{j}') for j in js}
    def addq(terms, rhs):
        den = rhs.denominator
        for c, v in terms: den = den*c.denominator//math.gcd(den, c.denominator)
        coefs = [int(c*den) for c, v in terms]
        g = 0
        for cc in coefs + [int(rhs*den)]: g = math.gcd(g, cc)
        g = g or 1
        act = sum(abs(cc//g)*UB.get(v.Name(), 10**7) for cc, (c, v) in zip(coefs, terms))
        MAXACT[0] = max(MAXACT[0], act, abs(int(rhs*den)//g))
        m.Add(sum((cc//g)*v for cc, (c, v) in zip(coefs, terms)) == int(rhs*den)//g)
    m.Add(sum(n.values()) == th1); m.Add(sum(N.values()) == th1); m.Add(sum(M.values()) == nplanes)
    addq([(ck[k], n[k]) for k in ks], C)
    addq([(ck[k]**2, n[k]) for k in ks], S2)
    addq([(F(x), N[x]) for x in S], th3*C)
    addq([(F(x*x), N[x]) for x in S], q**3*S2 + sl*C*C)
    a3 = th3 - sl*th3 + sp*(th3 - 1)
    addq([(F(x**3), N[x]) for x in S] + [(-a3*ck[k]**3, n[k]) for k in ks], sl*th3*C + sp*(C**3 - th3*C))
    addq([(cp[j], M[j]) for j in js], pl_pt*C)
    addq([(cp[j]**2, M[j]) for j in js], (pl_pt - pl_ln)*S2 + pl_ln*C*C)
    b3 = pl_pt - pl_ln*th3 + (th3 - 1)
    addq([(cp[j]**3, M[j]) for j in js] + [(-b3*ck[k]**3, n[k]) for k in ks], pl_ln*th3*C + (C**3 - th3*C))
    # fourth moments: U_pt = sum c^4, U_l = th3 C - th3 U_pt, U_p = sum_j M_j cp^4 - pl_pt U_pt - pl_ln U_l,
    # U_s = C^4 - U_pt - U_l - U_p ;  sum_T x^4 = th3 U_pt + sl U_l + sp U_p + U_s
    # => sum x^4 N_x - (sp - 1) * sum M_j cp^4 - [th3 - sl*th3 + 1 - (sp-1)*(-pl_pt + pl_ln*th3) ... ] computed below
    # write sum_T x^4 = A*U_pt + B*C + (sp-1)*Pl4 + C^4 with Pl4 = sum M cp^4
    # U_l = th3*C - th3*U_pt ; U_p = Pl4 - pl_pt*U_pt - pl_ln*U_l ; U_s = C^4 - U_pt - U_l - U_p
    # total = th3*U_pt + (sl-1)*U_l + (sp-1)*U_p + C^4 - U_pt
    #       = (th3-1)*U_pt + (sl-1)*(th3*C - th3*U_pt) + (sp-1)*(Pl4 - pl_pt*U_pt - pl_ln*(th3*C - th3*U_pt)) + C^4
    cU = (th3 - 1) - (sl - 1)*th3 - (sp - 1)*pl_pt + (sp - 1)*pl_ln*th3
    cC = (sl - 1)*th3 - (sp - 1)*pl_ln*th3
    terms = [(F(x**4), N[x]) for x in S] + [(-F(sp - 1)*cp[j]**4, M[j]) for j in js] + [(-cU*ck[k]**4, n[k]) for k in ks]
    addq(terms, cC*C + C**4)
    if extra:
        sig = {k: (th3 - 1)*ck[k] + C for k in ks}          # number of L-lines through a point of type k
        a = {}; b = {}
        for k in ks:
            for x in S:
                s = q*(q+1)*ck[k] + x
                if 0 <= s <= q*q+q+1:
                    a[k, x] = m.NewIntVar(0, th1*th3, f'a{k}_{x}')
            for j in js:
                if 0 <= k + j <= q+1:
                    b[k, j] = m.NewIntVar(0, th1*pl_pt, f'b{k}_{j}')
        for k in ks:
            m.Add(sum(a[k, x] for x in S if (k, x) in a) == th3*n[k])
            m.Add(sum(b[k, j] for j in js if (k, j) in b) == pl_pt*n[k])
            # local moments over solids through a point of type k
            sk = sig[k]
            addq([(q*(q+1)*ck[k] + x, a[k, x]) for x in S if (k, x) in a] + [(-sl*sk, n[k])], F(0))
            addq([((q*(q+1)*ck[k] + x)**2, a[k, x]) for x in S if (k, x) in a] + [(-(sl*sk + sp*sk*(sk - 1)), n[k])], F(0))
            # local moments over planes through a point of type k: lines of L through P in pi = k + j
            addq([(F(k + j), b[k, j]) for j in js if (k, j) in b] + [(-pl_ln*sk, n[k])], F(0))
            addq([(F((k + j)**2), b[k, j]) for j in js if (k, j) in b] + [(-(pl_ln*sk + sk*(sk - 1)), n[k])], F(0))
        # exact point-weight distributions inside trivial solids (Section 2 of the paper):
        # plane (x=1): k=1 on q^2+q+1 points, 0 elsewhere; star+plane (x=2): k=q at one point, 1 on a plane;
        # co-star (x=q^2): k=1-q at one point, 1 elsewhere; all (x=q^2+1): k=1.  (r = 1; for r = 0 use complements.)
        triv = {}
        if r == 1:
            triv = {1: {1: q*q+q+1, 0: q**3}, 2: {q: 1, 1: q*q+q+1, 0: q**3-1}, q*q: {1-q: 1, 1: th3-1}, q*q+1: {1: th3}}
        if r == 0:
            triv = {0: {0: th3}, 1: {q: 1, 0: th3-1}, q*q: {1: q**3, 0: q*q+q+1}, q*q-1: {1-q: 1, 0: q*q+q+1, 1: q**3-1}}
        for x, dist in triv.items():
            if x in S:
                for k in ks:
                    if (k, x) in a:
                        m.Add(a[k, x] == dist.get(k, 0)*N[x])
                    else:
                        assert dist.get(k, 0) == 0, (k, x)
        for x in S:
            m.Add(sum(a[k, x] for k in ks if (k, x) in a) == pts_sol*N[x])
            addq([(ck[k], a[k, x]) for k in ks if (k, x) in a] + [(-F(x), N[x])], F(0))
            addq([(ck[k]**2, a[k, x]) for k in ks if (k, x) in a] + [(-F(x*(q*q+q+1) - x*x, q*q+q), N[x])], F(0))
        for j in js:
            m.Add(sum(b[k, j] for k in ks if (k, j) in b) == pts_pl*M[j])
            addq([(ck[k], b[k, j]) for k in ks if (k, j) in b] + [(-cp[j], M[j])], F(0))
            addq([(ck[k]**2, b[k, j]) for k in ks if (k, j) in b] + [(-(mj[j] - cp[j]**2)/q, M[j])], F(0))
    if extra and strong:
        # (ii) third local moment linking solids and planes through a point of type k
        for k in ks:
            sk = sig[k]
            lhs = [((q*(q+1)*ck[k] + x)**3, a[k, x]) for x in S if (k, x) in a]
            lhs += [(-F(q*(k + j)*(k + j - 1)*(k + j - 2)), b[k, j]) for j in js if (k, j) in b]
            rhs_coef = sk*(q*q+q+1) + 3*sk*(sk - 1)*(q+1) + sk*(sk - 1)*(sk - 2)
            addq(lhs + [(-rhs_coef, n[k])], F(0))
        # (i) solid-plane incidences e[x,j]
        e = {(x, j): m.NewIntVar(0, th1*th3, f'e{x}_{j}') for x in S for j in js}
        for x in S:
            m.Add(sum(e[x, j] for j in js) == th3*N[x])
            addq([(cp[j], e[x, j]) for j in js] + [(-F((q*q+q+1)*x), N[x])], F(0))
            addq([(cp[j]**2, e[x, j]) for j in js] + [(-F(q*q)*ck[k]**2, a[k, x]) for k in ks if (k, x) in a] + [(-F((q+1)*x*x), N[x])], F(0))
            addq([(cp[j]**3, e[x, j]) for j in js] + [(F(q**3)*ck[k]**3, a[k, x]) for k in ks if (k, x) in a] + [(-F(q*(q*q+q+1)*x + x**3), N[x])], F(0))
        for j in js:
            m.Add(sum(e[x, j] for x in S) == (q+1)*M[j])
        # exact plane distributions inside trivial solids
        tp = {}
        if r == 1:
            tp = {1: {q: 1, 0: q**3+q*q+q}, 2: {1: q*q+q+1, q: 1, 0: q**3-1}, q*q: {q-1: q*q+q+1, q: q**3}, q*q+1: {q: th3}}
        if r == 0:
            tp = {0: {0: th3}, 1: {1: q*q+q+1, 0: q**3}, q*q: {0: 1, q: q**3+q*q+q}, q*q-1: {0: 1, q-1: q*q+q+1, q: q**3-1}}
        for x, dist in tp.items():
            if x in S:
                for j in js:
                    m.Add(e[x, j] == dist.get(j, 0)*N[x])
    if force_nontrivial:
        trivx = {0, 1, 2, q*q-1, q*q, q*q+1}
        m.Add(sum(N[x] for x in S if x not in trivx) >= 1)
    if return_model:
        return m
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 2
    st = s.Solve(m)
    sol = None
    if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        sol = ({k: s.Value(n[k]) for k in ks if s.Value(n[k])}, {x: s.Value(N[x]) for x in S if s.Value(N[x])},
               {j: s.Value(M[j]) for j in js if s.Value(M[j])})
    if MAXACT[0] >= 2**62:
        raise OverflowError(f'activity bound {MAXACT[0]:.3e} too large')
    return s.StatusName(st), sol

if __name__ == '__main__':
    q = int(sys.argv[1]); r = int(sys.argv[2]); S = list(map(int, sys.argv[3].split(',')))
    kmin, kmax = int(sys.argv[4]), int(sys.argv[5]); Ls = list(map(int, sys.argv[6].split(',')))
    tl = float(sys.argv[7]) if len(sys.argv) > 7 else 60
    for L in Ls:
        st, sol = model(q, r, S, kmin, kmax, L, tl)
        print(f'q={q} r={r} |L|={L}: {st}', sol if sol else '', flush=True)
