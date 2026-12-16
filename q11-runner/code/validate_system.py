#!/usr/bin/env python3
"""Positive control for system.build: in PG(4,p), p in {2,3,5}, take each of the eight trivial Cameron-Liebler
line classes, compute from the actual geometry all the counts used as unknowns (n_k, N_x, M_j, a_kx, b_kj, e_xj)
and check that they satisfy every row of system.build(...) exactly (and the box bounds).
This tests the coefficients of every identity of the paper on real classes, including the Boolean ones."""
import itertools, sys
from fractions import Fraction as F
import system


def pg4(p):
    pts = []
    for v in itertools.product(range(p), repeat=5):
        if any(v):
            f = next(x for x in v if x)
            inv = pow(f, p - 2, p)
            w = tuple(x*inv % p for x in v)
            if w == v: pts.append(v)
    idx = {v: i for i, v in enumerate(pts)}
    def norm(v):
        f = next(x for x in v if x); inv = pow(f, p - 2, p); return tuple(x*inv % p for x in v)
    lines = set()
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            a, b = pts[i], pts[j]
            S = frozenset([idx[a]] + [idx[norm(tuple((t*a[s] + b[s]) % p for s in range(5)))] for t in range(p)])
            lines.add(S)
    lines = list(lines)
    dot = lambda u, v: sum(x*y for x, y in zip(u, v)) % p
    solids = [frozenset(i for i, P in enumerate(pts) if dot(u, P) == 0) for u in pts]
    planes = set()
    for a in range(len(solids)):
        for b in range(a+1, len(solids)):
            planes.add(solids[a] & solids[b])
    return pts, lines, list(planes), solids


def check(p, pts, lines, planes, solids, cls_name, c, r):
    q = p; th3 = q**3+q**2+q+1
    L = [l for l in lines if sum(c[P] for P in l) == 1]
    for l in lines:
        assert sum(c[P] for P in l) in (0, 1), cls_name
    k = {P: ((q*(q+1))*c[P] + r)/(q+1) for P in range(len(pts))}
    assert all(v.denominator == 1 for v in k.values())
    k = {P: int(v) for P, v in k.items()}
    x = [sum(c[P] for P in T) for T in solids]
    assert all(v.denominator == 1 for v in x)
    x = [int(v) for v in x]
    mpl = [sum(1 for l in L if l <= pi) for pi in planes]
    assert all((m - r) % (q+1) == 0 for m in mpl), cls_name
    j = [(m - r)//(q+1) for m in mpl]
    S = sorted(set(x) | ({0, 1, q*q, q*q-1} if r == 0 else {1, 2, q*q, q*q+1}))
    kmin, kmax = min(k.values()) - 1, max(k.values()) + 1
    sm = system.build(q, r, S, kmin, kmax, len(L))
    val = {name: 0 for name, _, _ in sm['vars']}
    for P in range(len(pts)): val[f'n{k[P]}'] += 1
    for t, T in enumerate(solids):
        val[f'N{x[t]}'] += 1
        for P in T: val[f'a{k[P]}_{x[t]}'] += 1
    for i, pi in enumerate(planes):
        val[f'M{j[i]}'] += 1
        for P in pi: val[f'b{k[P]}_{j[i]}'] += 1
    for t, T in enumerate(solids):
        for i, pi in enumerate(planes):
            if pi <= T: val[f'e{x[t]}_{j[i]}'] += 1
    names = [nm for nm, _, _ in sm['vars']]
    assert set(val) == set(names), set(val) ^ set(names)   # every count is a variable of the system
    for nm, lo, hi in sm['vars']:
        assert lo <= val[nm] <= hi, (nm, val[nm])
    bad = []
    for coeffs, lo, hi, lab in sm['rows']:
        s = sum(cf*val[names[i]] for i, cf in coeffs.items())
        if (lo is not None and s < lo) or (hi is not None and s > hi): bad.append(lab)
    print(f'PG(4,{p}) {cls_name:28s} r={r} |L|={len(L):6d} rows={len(sm["rows"])} violated={bad}', flush=True)
    return not bad


def main():
    ok = True
    for p in [int(a) for a in sys.argv[1:]] or [2, 3]:
        pts, lines, planes, solids = pg4(p)
        q = p; n = len(pts)
        P0 = 0
        H = next(T for T in solids if P0 not in T)
        star = {P: F(int(P == P0)) for P in range(n)}
        hyp = {P: (F(1, q+1) if P in H else F(-1, q*(q+1))) for P in range(n)}
        allw = {P: F(1, q+1) for P in range(n)}
        zero = {P: F(0) for P in range(n)}
        classes = {'empty': (zero, 0), 'star': (star, 0), 'Line(H)': (hyp, 1),
                   'star+Line(H)': ({P: star[P] + hyp[P] for P in range(n)}, 1)}
        for name, (c, r) in list(classes.items()):
            classes['co-' + name] = ({P: allw[P] - c[P] for P in range(n)}, (1 - r) % (q+1))
        for name, (c, r) in classes.items():
            ok &= check(p, pts, lines, planes, solids, name, c, r)
    print('ALL OK' if ok else 'FAILURES')


if __name__ == '__main__':
    main()
