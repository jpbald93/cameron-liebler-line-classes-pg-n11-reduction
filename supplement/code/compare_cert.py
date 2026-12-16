#!/usr/bin/env python3
"""Check that the problem stated in a VIPR certificate is implied by system.build(...): same variables (v0..),
every integer-marked variable is integer in our model (all are), RTP is 'infeas', and every constraint of the
CON section is implied by a single row or bound of our system (exact rational comparison).  Then a valid
certificate (viprchk) proves that our system has no integer solution.
usage: python3 compare_cert.py q mode r L cert.vipr"""
import sys
from fractions import Fraction as F
import export_lp

def tokens(fn):
    with open(fn) as f:
        for line in f:
            if line.startswith('%'): continue
            for t in line.split(): yield t

def main():
    q, mode, r, L, fn = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    sm = export_lp.build(q, mode, r, L)
    n = len(sm['vars'])
    T = tokens(fn)
    assert next(T) == 'VER'; ver = next(T)
    assert next(T) == 'VAR'; nv = int(next(T)); names = [next(T) for _ in range(nv)]
    names = [nm[2:] if nm.startswith('t_') else nm for nm in names]
    assert names == [f'v{j}' for j in range(n)], 'variable names/order differ'
    assert next(T) == 'INT'; ni = int(next(T)); ints = [int(next(T)) for _ in range(ni)]
    assert all(0 <= j < n for j in ints)
    assert next(T) == 'OBJ'; sense = next(T); k = int(next(T)); [next(T) for _ in range(2*k)]
    assert next(T) == 'CON'; m = int(next(T)); b = int(next(T))
    # normalised forms of our rows: coefficient dict -> list of (lo, hi)
    def norm(coeffs):
        items = sorted(coeffs.items()); g = items[0][1]
        return tuple((j, F(c, 1)/g) for j, c in items), F(g)
    ours = {}
    for coeffs, lo, hi, lab in sm['rows']:
        key, g = norm(coeffs)
        lo_n = None if lo is None else F(lo)/g; hi_n = None if hi is None else F(hi)/g
        if g < 0: lo_n, hi_n = hi_n, lo_n
        ours.setdefault(key, []).append((lo_n, hi_n))
    checked = 0
    for _ in range(m):
        name = next(T); s = next(T); beta = F(next(T)); p = next(T)
        assert p != 'OBJ'
        p = int(p); coeffs = {}
        for _ in range(p):
            j = int(next(T)); c = F(next(T)); coeffs[j] = coeffs.get(j, 0) + c
        coeffs = {j: c for j, c in coeffs.items() if c != 0}
        if len(coeffs) == 1:                     # bound constraint
            (j, a), = coeffs.items(); lo, hi = sm['vars'][j][1], sm['vars'][j][2]
            v = beta / a
            # a x  s  beta  ->  x >= v  (if (s,G,a>0) or (s,L,a<0))  or x <= v
            if s == 'E': ok = (lo == hi == v)
            elif (s == 'G') == (a > 0): ok = v <= lo
            else: ok = v >= hi
            # it may also be a one-variable row of our system
            if not ok:
                key, g = norm({j: 1}); ok = key in ours and any((lo2 is not None and (s in 'GE') and beta/a <= lo2) for lo2, _ in ours[key])
            assert ok, ('bound not implied', name, s, beta, coeffs)
        else:
            items = sorted(coeffs.items()); g = items[0][1]
            key = tuple((j, c/g) for j, c in items); bn = beta / g
            sn = s if g > 0 else {'G': 'L', 'L': 'G', 'E': 'E'}[s]
            assert key in ours, ('constraint not among our rows', name)
            ok = False
            for lo, hi in ours[key]:
                if lo is not None and hi is not None and lo == hi:
                    ok = ok or (sn == 'E' and bn == lo) or (sn == 'G' and bn <= lo) or (sn == 'L' and bn >= hi)
                elif sn == 'G': ok = ok or (lo is not None and bn <= lo)
                elif sn == 'L': ok = ok or (hi is not None and bn >= hi)
            assert ok, ('constraint not implied', name, s, beta)
        checked += 1
    assert next(T) == 'RTP'; rtp = next(T)
    assert rtp == 'infeas', rtp
    print(f'{fn}: VER {ver}; {nv} variables, {ni} integer; {m} constraints ({b} bounds) all implied by system.build '
          f'(q={q}, r={r}, |L|={L}); RTP infeas')

if __name__ == '__main__':
    main()
