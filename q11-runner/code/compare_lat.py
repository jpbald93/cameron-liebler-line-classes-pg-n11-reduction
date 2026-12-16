#!/usr/bin/env python3
"""Check that a VIPR certificate refutes the lattice reformulation of system.build(q, mode, r, L).
  1. ref = (x0, Q) from runs/lat/*.ref.pkl passes lattice.check_reform: x0 is an integer solution of the equations
     A x = b of the system, the rows of Q span the integer kernel lattice of A (AQ^T = 0, rank(A) + d = n, all
     Smith invariants of Q equal 1).  Hence every integer solution of the system is x0 + Q^T lam, lam in Z^d.
  2. The problem stated in the certificate (variables l0..l{d-1}, all integer, RTP infeas) has only constraints
     implied by single rows of lattice.lam_model(sm, ref), i.e. by lo_j <= x0_j + (Q^T lam)_j <= hi_j or by an
     inequality row of the system rewritten in lam.
A certificate accepted by viprchk then proves that system.build(q, mode, r, L) has no integer solution.
usage: python3 compare_lat.py q mode r L ref.pkl cert.vipr"""
import sys, pickle
from fractions import Fraction as F
import export_lp, lattice

def tokens(fn):
    with open(fn) as f:
        for line in f:
            if line.startswith('%'): continue
            for t in line.split(): yield t

def compare_vipr(lm, d, fn):
    """every constraint of the certificate's CON section is implied by a single row of lm; RTP infeas; returns
    (VER, number of constraints)."""
    T = tokens(fn)
    assert next(T) == 'VER'; ver = next(T)
    assert next(T) == 'VAR'; nv = int(next(T)); names = [next(T) for _ in range(nv)]
    names = [nm[2:] if nm.startswith('t_') else nm for nm in names]
    assert names == [f'l{a}' for a in range(d)], 'variable names/order differ'
    assert next(T) == 'INT'; ni = int(next(T)); ints = [int(next(T)) for _ in range(ni)]
    assert all(0 <= j < d for j in ints)
    assert next(T) == 'OBJ'; sense = next(T); k = int(next(T)); [next(T) for _ in range(2*k)]
    assert next(T) == 'CON'; m = int(next(T)); b = int(next(T))
    def norm(coeffs):
        items = sorted(coeffs.items()); g = items[0][1]
        return tuple((j, F(c)/g) for j, c in items), F(g)
    ours = {}
    for coeffs, lo, hi, lab in lm['rows']:
        key, g = norm(coeffs)
        lo_n = None if lo is None else F(lo)/g; hi_n = None if hi is None else F(hi)/g
        if g < 0: lo_n, hi_n = hi_n, lo_n
        ours.setdefault(key, []).append((lo_n, hi_n))
    for _ in range(m):
        name = next(T); s = next(T); beta = F(next(T)); p = next(T)
        assert p != 'OBJ'
        p = int(p); coeffs = {}
        for _ in range(p):
            j = int(next(T)); c = F(next(T)); coeffs[j] = coeffs.get(j, 0) + c
        coeffs = {j: c for j, c in coeffs.items() if c != 0}
        assert coeffs, ('empty constraint', name)
        items = sorted(coeffs.items()); g = items[0][1]
        key = tuple((j, c/g) for j, c in items); bn = beta / g
        sn = s if g > 0 else {'G': 'L', 'L': 'G', 'E': 'E'}[s]
        assert key in ours, ('constraint not among the reformulated rows', name)
        ok = False
        for lo, hi in ours[key]:
            if sn == 'G': ok = ok or (lo is not None and bn <= lo)
            elif sn == 'L': ok = ok or (hi is not None and bn >= hi)
            else: ok = ok or (lo is not None and hi is not None and lo == hi == bn)
        assert ok, ('constraint not implied', name, s, beta)
    assert next(T) == 'RTP'; rtp = next(T)
    assert rtp == 'infeas', rtp
    return ver, nv, ni, m

def main():
    q, mode, r, L, rf, fn = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
    sm = export_lp.build(q, mode, r, L)
    ref = lattice.load_ref(rf)
    ok, d = lattice.check_reform(sm, ref); assert ok, d
    n = len(sm['vars'])
    for j in range(n):
        if not any(row[j] for row in ref['Q']): assert sm['vars'][j][1] <= ref['x0'][j] <= sm['vars'][j][2]
    lm = lattice.lam_model(sm, ref)
    ver, nv, ni, m = compare_vipr(lm, d, fn)
    print(f'{fn}: VER {ver}; lattice d={d} (x0, Q checked: kernel basis, saturated); {nv} variables, {ni} integer; '
          f'{m} constraints all implied by the reformulation of system.build(q={q}, mode={mode}, r={r}, |L|={L}); RTP infeas')

if __name__ == '__main__':
    main()
