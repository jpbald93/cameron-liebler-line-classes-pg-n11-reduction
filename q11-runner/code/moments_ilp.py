#!/usr/bin/env python3
"""Aggregated moment feasibility for CL line classes in PG(4,q) with plane residue r.
Unknowns: n_k (points with weight index k, c_k = ((q+1)k - r)/(q(q+1))), N_x (solids with parameter x in S),
M_j (planes with m = (q+1)j + r).  Equations: counts, first three moments of solid parameters and of plane
values c(pi) = m/(q+1), first two point moments (Boolean line identity).  For each admissible |L| we test
integer feasibility with CP-SAT (scaled to integers)."""
import sys
from fractions import Fraction as F
from ortools.sat.python import cp_model
def run(q, r, S, kmin, kmax, Lstep_report=1000):
    th1 = (q**5-1)//(q-1)            # points = solids of PG(4,q)
    th3 = q**3+q**2+q+1             # lines through a point = solids through a point
    sl = q*q+q+1                     # solids through a line
    sp = q+1                         # solids through a plane
    nplanes = (q**5-1)*(q**4-1)*(q**3-1)//((q**3-1)*(q**2-1)*(q-1))
    pl_pt = (q**4-1)*(q**3-1)//((q**2-1)*(q-1))   # planes through a point
    pl_ln = q*q+q+1                               # planes through a line
    nlines = (q**5-1)*(q**4-1)//((q**2-1)*(q-1))
    ks = list(range(kmin, kmax+1))
    ck = {k: F((q+1)*k - r, q*(q+1)) for k in ks}
    feasible = []
    for Lsize in range(0, nlines+1):
        C = F(Lsize, th3)
        # integrality: C = sum c_k n_k with sum n_k = th1  ->  (q+1)K - r*th1 = q(q+1)C  -> K integer
        Kf = (q*(q+1)*C + r*th1) / (q+1)
        if Kf.denominator != 1: continue
        S2 = (th3*C - C*C) / (th3 - 1)
        # plane residue condition sum_{T>pi} x_T = q c(pi) + C integer for c(pi) = j + r/(q+1)
        if (F(q*r, q+1) + C).denominator != 1: continue
        m = cp_model.CpModel()
        n = {k: m.NewIntVar(0, th1, f'n{k}') for k in ks}
        N = {x: m.NewIntVar(0, th1, f'N{x}') for x in S}
        js = [j for j in range(0, q*q+q+2) if (q+1)*j + r <= q*q+q+1]
        M = {j: m.NewIntVar(0, nplanes, f'M{j}') for j in js}
        m.Add(sum(n.values()) == th1)
        m.Add(sum(N.values()) == th1)
        m.Add(sum(M.values()) == nplanes)
        def addq(expr_terms, rhs):   # sum coeff*var == rhs with rational coeffs -> scale
            den = 1
            for c, v in expr_terms: den = den*c.denominator // __import__('math').gcd(den, c.denominator)
            den = den*rhs.denominator // __import__('math').gcd(den, rhs.denominator)
            m.Add(sum(int(c*den)*v for c, v in expr_terms) == int(rhs*den))
        addq([(ck[k], n[k]) for k in ks], C)
        addq([(ck[k]**2, n[k]) for k in ks], S2)
        S3v = sum(ck[k]**3 * n[k] for k in ks)  # symbolic later
        # solid moments
        addq([(F(x), N[x]) for x in S], th3*C)
        addq([(F(x*x), N[x]) for x in S], q**3*S2 + sl*C*C)
        # third moment: th3*S3 + sl*Tl + sp*Tp, Tl = th3*C - th3*S3, Tp = C^3 - S3 - Tl
        # => sum N_x x^3 - [th3 - sl*th3 + sp*(th3-1)] * S3 = sl*th3*C + sp*(C^3 - th3*C)
        a3 = th3 - sl*th3 + sp*(th3 - 1)
        terms = [(F(x**3), N[x]) for x in S] + [(-a3*ck[k]**3, n[k]) for k in ks]
        addq(terms, sl*th3*C + sp*(C**3 - th3*C))
        # plane moments: values cp_j = j + r/(q+1)
        cp = {j: j + F(r, q+1) for j in js}
        addq([(cp[j], M[j]) for j in js], pl_pt*C)
        addq([(cp[j]**2, M[j]) for j in js], (pl_pt - pl_ln)*S2 + pl_ln*C*C)
        # third: pl_pt*S3 + pl_ln*Tl + 1*Tp
        b3 = pl_pt - pl_ln*th3 + (th3 - 1)
        terms = [(cp[j]**3, M[j]) for j in js] + [(-b3*ck[k]**3, n[k]) for k in ks]
        addq(terms, pl_ln*th3*C + (C**3 - th3*C))
        s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 20; s.parameters.num_workers = 1
        st = s.Solve(m)
        if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            feasible.append((Lsize, str(C)))
        elif st != cp_model.INFEASIBLE:
            feasible.append((Lsize, str(C), 'UNKNOWN'))
    return feasible
if __name__ == '__main__':
    q = int(sys.argv[1]); r = int(sys.argv[2]); S = list(map(int, sys.argv[3].split(','))); kmin, kmax = int(sys.argv[4]), int(sys.argv[5])
    res = run(q, r, S, kmin, kmax)
    print(f'q={q} r={r} S={S}: {len(res)} feasible |L| values'); print(res[:30])
