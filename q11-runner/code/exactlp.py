#!/usr/bin/env python3
"""Exact Farkas certificates from an optimal basis of the phase-1 LP.

Phase 1:  min sum_i (p_i + m_i)  s.t.  lo_i <= A_i x + p_i - m_i <= hi_i,  l <= x <= u,  p, m >= 0
(rows scaled by powers of two, as in certify.lp).  HiGHS returns an optimal basis; we recompute the dual vector
y exactly from that basis (B^T y = c_B over the rationals, python-flint) and hand it to system.check_farkas,
which is the only thing trusted.  If the phase-1 optimum is zero the LP is feasible and the function reports
that instead (with the exact basic solution, so the caller can branch on a fractional variable)."""
from fractions import Fraction as F
import numpy as np, highspy, flint
import system

INF = highspy.kHighsInf


def phase1(sysm):
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    V = sysm['vars']; n = len(V); rows = sysm['rows']; mrows = len(rows)
    scale = []
    lo_c = [float(v[1]) for v in V] + [0.0]*(2*mrows)
    hi_c = [float(v[2]) for v in V] + [INF]*(2*mrows)
    cost = [0.0]*n + [1.0]*(2*mrows)
    h.addVars(n + 2*mrows, np.array(lo_c), np.array(hi_c))
    h.changeColsCost(n + 2*mrows, np.arange(n + 2*mrows, dtype=np.int32), np.array(cost))
    for i, (coeffs, lo, hi, _) in enumerate(rows):
        mx = max([abs(c) for c in coeffs.values()] + [1]); s = F(1, 2**mx.bit_length()); scale.append(s)
        idx = list(coeffs.keys()) + [n + 2*i, n + 2*i + 1]
        val = [float(F(c)*s) for c in coeffs.values()] + [1.0, -1.0]
        h.addRow(-INF if lo is None else float(F(lo)*s), INF if hi is None else float(F(hi)*s), len(idx),
                 np.array(idx, dtype=np.int32), np.array(val))
    h.run()
    return h, scale


def exact_dual(sysm, h, scale):
    """Solve B^T y = c_B exactly for the basis reported by HiGHS; return y on the integer rows of sysm."""
    V = sysm['vars']; n = len(V); rows = sysm['rows']; m = len(rows)
    b = h.getBasis()
    cs = list(b.col_status); rs = list(b.row_status)
    basic_cols = [j for j, st in enumerate(cs) if st == highspy.HighsBasisStatus.kBasic]
    basic_rows = [i for i, st in enumerate(rs) if st == highspy.HighsBasisStatus.kBasic]
    if len(basic_cols) + len(basic_rows) != m:
        return None
    # columns of the basis matrix in the equality form  A_s x + p - m - r = 0  (r_i = row activity)
    Bt = [[F(0)]*m for _ in range(m)]   # Bt[k][i] = entry of basic column k in row i  (we build B^T directly)
    cB = []
    k = 0
    colrows = {}
    for i, (coeffs, _, _, _) in enumerate(rows):
        for j, c in coeffs.items():
            colrows.setdefault(j, []).append((i, F(c)*scale[i]))
    for j in basic_cols:
        if j < n:
            for i, v in colrows.get(j, []): Bt[k][i] = v
            cB.append(F(0))
        else:
            i = (j - n)//2; Bt[k][i] = F(1) if (j - n) % 2 == 0 else F(-1); cB.append(F(1))
        k += 1
    for i in basic_rows:
        Bt[k][i] = F(-1); cB.append(F(0)); k += 1
    M = flint.fmpq_mat(m, m, [flint.fmpq(v.numerator, v.denominator) for row in Bt for v in row])
    rhs = flint.fmpq_mat(m, 1, [flint.fmpq(v.numerator, v.denominator) for v in cB])
    try:
        ys = M.solve(rhs)
    except ZeroDivisionError:
        return None
    y = {}
    for i in range(m):
        v = ys[i, 0]
        if v != 0:
            y[i] = F(int(v.p), int(v.q))*scale[i]
    return y


def certify_leaf(sysm):
    """Returns ('cert', y) with an exactly checked Farkas certificate, ('feasible', x) if phase 1 has optimum 0,
    or ('fail', None)."""
    h, scale = phase1(sysm)
    st = h.modelStatusToString(h.getModelStatus())
    if st != 'Optimal':
        return 'fail', None
    obj = h.getInfo().objective_function_value
    y = exact_dual(sysm, h, scale)
    if y is not None:
        for sign in (1, -1):
            yy = {i: sign*v for i, v in y.items()}
            if system.check_farkas(sysm, yy)[0]:
                return 'cert', yy
    if obj < 1e-9:
        x = list(h.getSolution().col_value)[:len(sysm['vars'])]
        return 'feasible', x
    return 'fail', None
