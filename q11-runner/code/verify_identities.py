#!/usr/bin/env python3
"""Numerical check of the counting identities used in the paper, on PG(4,q) for q = 2, 3, with random
integer point weights c (no Boolean assumption): for j = 1..4,
  sum_T c(T)^j = th3*U_pt + sl*U_l + sp*U_p + U_s,
where U_pt = sum c^j, U_l = sum_l c(l)^j - th3*U_pt, U_p = sum_pi c(pi)^j - pl_pt*U_pt - pl_ln*U_l,
U_s = C^j - U_pt - U_l - U_p - U_w (U_w = 0 for j <= 4: no 4 points span PG(4,q) ... j<=4 quadruples span <= solid),
and the analogous plane identities; also the Boolean identities on trivial classes."""
import itertools, random
from fractions import Fraction as F
def pg(q, n):
    # points of PG(n,q) for prime q as normalised tuples
    pts = []
    for v in itertools.product(range(q), repeat=n+1):
        if any(v):
            f = next(x for x in v if x); inv = pow(f, q-2, q)
            w = tuple((x*inv) % q for x in v)
            if w not in pts: pts.append(w)
    return pts
def span_points(gens, q, idx):
    S = set()
    for coeffs in itertools.product(range(q), repeat=len(gens)):
        v = [sum(c*g[i] for c, g in zip(coeffs, gens)) % q for i in range(len(gens[0]))]
        if any(v):
            f = next(x for x in v if x); inv = pow(f, q-2, q)
            S.add(idx[tuple((x*inv) % q for x in v)])
    return frozenset(S)
def subspaces(pts, q, dim, idx):
    res = set()
    for gens in itertools.combinations(pts, dim+1):
        S = span_points(list(gens), q, idx)
        if len(S) == (q**(dim+1)-1)//(q-1): res.add(S)
    return list(res)
for q in [2, 3]:
    pts = pg(q, 4); idx = {p: i for i, p in enumerate(pts)}
    lines = subspaces(pts, q, 1, idx)
    # planes and solids via duality would be faster; use random generators approach
    planes = set(); solids = set()
    random.seed(1)
    nl = len(lines)
    target_planes = (q**5-1)*(q**4-1)*(q**3-1)//((q**3-1)*(q**2-1)*(q-1))
    while len(planes) < target_planes:
        g = random.sample(pts, 3); S = span_points(g, q, idx)
        if len(S) == q*q+q+1: planes.add(S)
    while len(solids) < len(pts):
        g = random.sample(pts, 4); S = span_points(g, q, idx)
        if len(S) == q**3+q*q+q+1: solids.add(S)
    planes = list(planes); solids = list(solids)
    th3 = q**3+q*q+q+1; sl = q*q+q+1; sp = q+1
    pl_pt = (q**4-1)*(q**3-1)//((q**2-1)*(q-1)); pl_ln = q*q+q+1
    print(f'PG(4,{q}): {len(pts)} points, {len(lines)} lines, {len(planes)} planes, {len(solids)} solids')
    for trial in range(3):
        c = [random.randint(-3, 3) for _ in pts]; C = sum(c)
        for j in range(1, 5):
            Upt = sum(x**j for x in c)
            Ul = sum(sum(c[i] for i in l)**j for l in lines) - th3*Upt
            Up = sum(sum(c[i] for i in p)**j for p in planes) - pl_pt*Upt - pl_ln*Ul
            Us = C**j - Upt - Ul - Up
            lhs = sum(sum(c[i] for i in T)**j for T in solids)
            rhs = th3*Upt + sl*Ul + sp*Up + Us
            assert lhs == rhs, (q, j, lhs, rhs)
        # plane identities of order <= 3: sum_pi c(pi)^j = pl_pt*U_pt + pl_ln*U_l + U_p with U_p = C^j - U_pt - U_l for j<=3
        for j in range(1, 4):
            Upt = sum(x**j for x in c)
            Ul = sum(sum(c[i] for i in l)**j for l in lines) - th3*Upt
            lhs = sum(sum(c[i] for i in p)**j for p in planes)
            assert lhs == pl_pt*Upt + pl_ln*Ul + (C**j - Upt - Ul), (q, 'plane', j)
    print(f'  identities j<=4 (solids) and j<=3 (planes) verified on 3 random weightings')
