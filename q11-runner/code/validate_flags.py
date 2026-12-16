#!/usr/bin/env python3
"""Positive control for the line-flag system (lines_ext.extend + lines_ext2.extend, including the H rows):
for the eight trivial classes of PG(4,p), p in {2,3}, compute every unknown from the geometry (lines by index
type, line-solid, line-plane and line-plane-solid incidences by type, point-plane-solid incidences) and check
every row exactly.  A line, solid or plane type that occurs but has no variable is reported (it would mean that
the pruning of types in lines_ext / lines_ext2 is wrong)."""
import sys
from fractions import Fraction as F
import system, lines_ext2
from validate_system import pg4

def check(p, pts, lines, planes, solids, name, c, r):
    q = p
    L = [l for l in lines if sum(c[P] for P in l) == 1]
    k = {P: int(((q*(q+1))*c[P] + r)/(q+1)) for P in range(len(pts))}
    x = [int(sum(c[P] for P in T)) for T in solids]
    mpl = [sum(1 for l in L if l <= pi) for pi in planes]
    j = [(m - r)//(q+1) for m in mpl]
    S = sorted(set(x) | ({0, 1, q*q, q*q-1} if r == 0 else {1, 2, q*q, q*q+1}))
    kmin, kmax = min(k.values()) - 1, max(k.values()) + 1
    sm = system.build(q, r, S, kmin, kmax, len(L))
    smx = lines_ext2.extend(sm)
    names = [nm for nm, _, _ in smx['vars']]; pos = {nm: i for i, nm in enumerate(names)}
    tindex = {(t, chi): i for i, (t, chi) in enumerate(smx['line_types'])}
    val = {nm: 0 for nm in names}; missing = set()
    def inc(nm, by=1):
        if nm in val: val[nm] += by
        else: missing.add(nm)
    # base unknowns as in validate_system
    for P in range(len(pts)): inc(f'n{k[P]}')
    for t, T in enumerate(solids):
        inc(f'N{x[t]}')
        for P in T: inc(f'a{k[P]}_{x[t]}')
    for i, pi in enumerate(planes):
        inc(f'M{j[i]}')
        for P in pi: inc(f'b{k[P]}_{j[i]}')
    for t, T in enumerate(solids):
        for i, pi in enumerate(planes):
            if pi <= T:
                inc(f'e{x[t]}_{j[i]}')
                for P in pi: inc(f'g{k[P]}_{j[i]}_{x[t]}')
    Lset = set(L)
    planes_of = {}; solids_of = {}
    for i, pi in enumerate(planes):
        for l in lines:
            if l <= pi: planes_of.setdefault(l, []).append(i)
    for t, T in enumerate(solids):
        for l in lines:
            if l <= T: solids_of.setdefault(l, []).append(t)
    for l in lines:
        chi = 1 if l in Lset else 0
        tt = tuple(sorted(k[P] for P in l))
        if (tt, chi) not in tindex: missing.add(('line type', tt, chi)); continue
        i = tindex[(tt, chi)]
        inc(f'l{chi}_{"_".join(map(str, tt))}')
        for pi in planes_of[l]:
            inc(f'lam{i}_{j[pi]}')
        for t in solids_of[l]:
            inc(f'mu{i}_{x[t]}')
            for pi in planes_of[l]:
                if planes[pi] <= solids[t]: inc(f'nu{i}_{x[t]}_{j[pi]}')
    bad = []
    for co, lo, hi, lab in smx['rows']:
        s = sum(cf*val[names[i]] for i, cf in co.items())
        if (lo is not None and s < lo) or (hi is not None and s > hi): bad.append(lab)
    oob = [nm for nm, lo, hi in smx['vars'] if not lo <= val[nm] <= hi]
    print(f'PG(4,{p}) {name:24s} r={r} |L|={len(L):5d} vars={len(names)} rows={len(smx["rows"])} '
          f'missing={sorted(map(str, missing))[:5]} out-of-bounds={oob[:5]} violated={bad[:8]}', flush=True)
    return not bad and not missing and not oob

def main():
    ok = True
    for p in [int(a) for a in sys.argv[1:]] or [2, 3]:
        pts, lines, planes, solids = pg4(p)
        q = p; n = len(pts); P0 = 0
        H = next(T for T in solids if P0 not in T)
        star = {P: F(int(P == P0)) for P in range(n)}
        hyp = {P: (F(1, q+1) if P in H else F(-1, q*(q+1))) for P in range(n)}
        allw = {P: F(1, q+1) for P in range(n)}; zero = {P: F(0) for P in range(n)}
        classes = {'empty': (zero, 0), 'star': (star, 0), 'Line(H)': (hyp, 1), 'star+Line(H)': ({P: star[P] + hyp[P] for P in range(n)}, 1)}
        for name, (c, r) in list(classes.items()):
            classes['co-' + name] = ({P: allw[P] - c[P] for P in range(n)}, (1 - r) % (q+1))
        for name, (c, r) in classes.items():
            ok &= check(p, pts, lines, planes, solids, name, c, r)
    print('ALL OK' if ok else 'FAILURES')

if __name__ == '__main__':
    main()
