#!/usr/bin/env python3
"""Certified bound tightening in lattice coordinates, with exact certificates obtained from floating-point duals.

The integer solutions of Sigma_q(r, S_r, L) are z = x0 + Q^T w (w integer), where (x0, Q) is the lattice reformulation
of CL8 (lattice.reform; exactly re-checked by lattice.check_reform).  Over the reals, {z : A z = b} = x0 + row space of
Q, so a real solution of the system with bounds lo <= z <= hi exists iff some real w satisfies
    lo_j - x0_j <= (Q^T w)_j <= hi_j - x0_j  (all j)   and the inequality rows (in w).
A tightening z_j <= U (resp. >= U) is accepted when the system with z_j >= U+1 (resp. <= U-1) has no real solution,
proved by multipliers y on the w-rows with  sum_i y_i a_i = 0  EXACTLY and  LB(y) > 0  (LB: sum of y_i times the lower
bound for y_i > 0 and the upper bound for y_i < 0).  The float dual ray of HiGHS only suggests the support; the exact y
is the projection of the rationalised ray onto the exact null space of the columns a_i on that support (FLINT).
Every integer solution satisfies all accepted tightenings.  If the system itself becomes infeasible, a final
certificate of the same kind refutes the pair.
usage: python3 lobbt.py q mode r L OUTBASE [maxpasses]
writes OUTBASE.lobbt.pkl.gz: {'q','mode','r','L','x0','Q','certs': [(j, side, value, {row: (num, den)}) ...],
'result': 'infeasible' | 'feasible-fixpoint', ...}"""
import sys, os, time, pickle, gzip, math
from fractions import Fraction as F
import numpy as np, highspy, flint
import export_lp, lattice, bb3

INF = highspy.kHighsInf

class WModel:
    def __init__(self, sm, ref):
        self.sm = sm; self.ref = ref
        n = len(sm['vars']); Q = ref['Q']; self.d = d = len(Q); x0 = ref['x0']; self.n = n; self.x0 = x0
        self.lo = [v[1] for v in sm['vars']]; self.hi = [v[2] for v in sm['vars']]
        self.rows = []          # (kind, index, cov dict a->int)
        self.rowof = {}
        for j in range(n):
            co = {a: Q[a][j] for a in range(d) if Q[a][j]}
            if not co:
                assert self.lo[j] <= x0[j] <= self.hi[j], 'fixed variable outside its box'
                continue
            self.rowof[j] = len(self.rows); self.rows.append(('x', j, co))
        self.ineq = []
        for t, (co, l, h) in enumerate(ref['I']):
            cx = sum(c*x0[j] for j, c in co.items()); cl = {}
            for j, c in co.items():
                for a in range(d):
                    if Q[a][j]: cl[a] = cl.get(a, 0) + c*Q[a][j]
            cl = {a: v for a, v in cl.items() if v}
            self.ineq.append((None if l is None else l - cx, None if h is None else h - cx))
            self.rows.append(('i', t, cl))
        self.h = h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.addVars(d, np.full(d, -INF), np.full(d, INF))
        for i, (kind, k, co) in enumerate(self.rows):
            l, u = self.bounds(i)
            idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(v) for v in co.values()])
            h.addRow(-INF if l is None else float(l), INF if u is None else float(u), len(idx), idx, val)
    def bounds(self, i, override=None):
        kind, k, co = self.rows[i]
        if kind == 'x':
            lo, hi = self.lo[k], self.hi[k]
            if override and override[0] == k: lo, hi = override[1], override[2]
            return lo - self.x0[k], hi - self.x0[k]
        return self.ineq[k]
    def set_row(self, i, override=None):
        l, u = self.bounds(i, override)
        self.h.changeRowBounds(i, -INF if l is None else float(l), INF if u is None else float(u))
    def optimise(self, j, sense):
        d = self.d; Q = self.ref['Q']
        c = np.array([float(Q[a][j]) for a in range(d)])*sense
        self.h.changeColsCost(d, np.arange(d, dtype=np.int32), c); self.h.run()
        st = self.h.modelStatusToString(self.h.getModelStatus())
        if st != 'Optimal': return st, None
        self.last_dual = np.array(self.h.getSolution().row_dual)
        return st, self.x0[j] + sense*self.h.getInfo().objective_function_value
    def exact_cert(self, override=None, tol=1e-9):
        """after an infeasible solve: exact multipliers from the dual ray, or None"""
        d = self.d
        self.h.changeColsCost(d, np.arange(d, dtype=np.int32), np.zeros(d)); self.h.run()
        st = self.h.modelStatusToString(self.h.getModelStatus())
        if st != 'Infeasible': return None, st
        _s, ok, ray = self.h.getDualRay()
        if not ok: return None, 'noray'
        ray = np.array(ray); mx = np.max(np.abs(ray)) or 1.0
        for t in (tol, 1e-11, 1e-7, 1e-5):
            S = [i for i in range(len(ray)) if abs(ray[i]) > t*mx]
            y = self._exactify(S, ray, override)
            if y is not None: return y, 'ok'
        return None, 'exactify-failed'
    def _exactify(self, S, ray, override):
        d = self.d
        if not S: return None
        M = flint.fmpz_mat(d, len(S), [self.rows[i][2].get(a, 0) for a in range(d) for i in S])
        N, k = M.nullspace()
        if k == 0: return None
        B = [[F(int(N[r_, c_])) for c_ in range(k)] for r_ in range(len(S))]
        yf = [F(float(ray[i])).limit_denominator(10**12) for i in S]
        # least-squares projection of yf onto span(B), exactly: c = (B^T B)^{-1} B^T yf
        fq = lambda v: flint.fmpq(v.numerator, v.denominator)
        G = flint.fmpq_mat(k, k, [fq(sum(B[r_][a]*B[r_][b] for r_ in range(len(S)))) for a in range(k) for b in range(k)])
        rhs = flint.fmpq_mat(k, 1, [fq(sum(B[r_][a]*yf[r_] for r_ in range(len(S)))) for a in range(k)])
        try: cvec = G.solve(rhs)
        except Exception: return None
        cc = [F(int(cvec[a, 0].p), int(cvec[a, 0].q)) for a in range(k)]
        y = {S[r_]: sum(B[r_][a]*cc[a] for a in range(k)) for r_ in range(len(S))}
        y = {i: v for i, v in y.items() if v}
        for sgn in (1, -1):
            yy = {i: sgn*v for i, v in y.items()}
            ok, lb = self.check(yy, override)
            if ok: return yy
        return None
    def dual_cert(self, j, side, target, tol=1e-9):
        """exact y with sum_i y_i a_i = c (c = Q[:,j] for side U, -Q[:,j] for side L), from the optimal basis of the
        last solve: y is supported on the d non-basic rows and solves the d x d system exactly.  Accepted if its bound
        B = sum_{y>0} y_i u_i + sum_{y<0} y_i l_i  gives  x0_j + B < target + 1 (U)  or  x0_j - B > target - 1 (L)."""
        d = self.d; Q = self.ref['Q']; sg = 1 if side == 'U' else -1
        c = [sg*Q[a][j] for a in range(d)]
        bs = self.h.getBasis()
        N = [i for i, stt in enumerate(bs.row_status) if stt in (highspy.HighsBasisStatus.kLower, highspy.HighsBasisStatus.kUpper)]
        if len(N) != d or any(cs != highspy.HighsBasisStatus.kBasic for cs in bs.col_status): return None
        M = flint.fmpq_mat(d, d, [self.rows[i][2].get(a, 0) for a in range(d) for i in N])
        try: yv = M.solve(flint.fmpq_mat(d, 1, c))
        except Exception: return None
        y = {N[k]: F(int(yv[k, 0].p), int(yv[k, 0].q)) for k in range(d) if yv[k, 0] != 0}
        ok, B = self.check_bound(y, c)
        if not ok: return None
        if side == 'U' and self.x0[j] + B < target + 1: return y
        if side == 'L' and self.x0[j] - B > target - 1: return y
        return None
    def _affine(self, S, yf, c):
        """exact y on S with sum y_i a_i = c, closest (least squares) to yf"""
        d = self.d
        if not S: return None
        M = flint.fmpz_mat(d, len(S), [self.rows[i][2].get(a, 0) for a in range(d) for i in S])
        # rows of M that are independent: use rref of M^T? simpler: least squares via normal equations on the row space
        Mq = flint.fmpq_mat(M)
        yv = flint.fmpq_mat(len(S), 1, [flint.fmpq(F(v).limit_denominator(10**12).numerator, F(v).limit_denominator(10**12).denominator) for v in yf])
        cv = flint.fmpq_mat(d, 1, [flint.fmpq(int(v)) for v in c])
        res = cv - Mq*yv                                   # want M dy = res, dy minimal: dy = M^T lam, (M M^T) lam = res
        MMt = Mq*Mq.transpose()
        try:
            lam = MMt.solve(res)
        except Exception:
            # rank-deficient: restrict to a maximal set of independent rows
            R, rk = flint.fmpq_mat(MMt).rref()
            piv = []
            for rr in range(rk):
                for cc in range(MMt.ncols()):
                    if R[rr, cc] != 0: piv.append(cc); break
            Ms = flint.fmpq_mat(len(piv), len(S), [Mq[a, i] for a in piv for i in range(len(S))])
            rs = flint.fmpq_mat(len(piv), 1, [res[a, 0] for a in piv])
            try: lam = (Ms*Ms.transpose()).solve(rs)
            except Exception: return None
            dy = Ms.transpose()*lam
            y = yv + dy
            if Mq*y != cv: return None
            return {S[k]: F(int(y[k, 0].p), int(y[k, 0].q)) for k in range(len(S)) if y[k, 0] != 0}
        y = yv + Mq.transpose()*lam
        return {S[k]: F(int(y[k, 0].p), int(y[k, 0].q)) for k in range(len(S)) if y[k, 0] != 0}
    def check_bound(self, y, c, override=None):
        """exact: sum y_i a_i = c; returns (True, B) with B = max over the row bounds of sum y_i (a_i.w)"""
        z = {}; B = F(0)
        for i, v in y.items():
            kind, k, co = self.rows[i]
            for a, cc in co.items(): z[a] = z.get(a, 0) + v*cc
            l, u = self.bounds(i, override)
            b = u if v > 0 else l
            if b is None: return False, None
            B += v*b
        if any(z.get(a, 0) != c[a] for a in range(self.d)): return False, None
        return True, B
    def check(self, y, override=None):
        """exact: sum y_i a_i = 0 and LB > 0"""
        z = {}
        LB = F(0)
        for i, v in y.items():
            kind, k, co = self.rows[i]
            for a, c in co.items(): z[a] = z.get(a, 0) + v*c
            l, u = self.bounds(i, override)
            b = l if v > 0 else u
            if b is None: return False, None
            LB += v*b
        if any(val != 0 for val in z.values()): return False, None
        return LB > 0, LB

def run(q, mode, r, L, out, maxpasses=50, verbose=True):
    t0 = time.time()
    sm = export_lp.build(q, mode, r, L)
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    plo, phi = list(lo), list(hi); bb3.propagate(sm, plo, phi, max_passes=100000, frac=0)
    ref = lattice.reform(sm, weights=[max(1, phi[j]-plo[j]) for j in range(len(lo))])
    if 'Q' not in ref: return {'result': 'lattice-infeasible (use lat_export.py)'}
    ref = lattice.center(sm, ref, plo, phi)
    ok = lattice.check_reform(sm, ref); assert ok[0], ok
    W = WModel(sm, ref); certs = []; log = {'d': W.d, 'n': W.n, 't_ref': round(time.time() - t0, 1)}
    def finish(result):
        log.update({'result': result, 'certs': len(certs), 't': round(time.time() - t0, 1),
                    'fixed': sum(1 for j in range(W.n) if W.lo[j] == W.hi[j])})
        pickle.dump({'q': q, 'mode': mode, 'r': r, 'L': L, 'x0': ref['x0'], 'Q': ref['Q'], 'I': ref['I'],
                     'certs': [(j, s, v, {i: (yy.numerator, yy.denominator) for i, yy in y.items()}) for j, s, v, y in certs],
                     'log': log}, gzip.open(out + '.lobbt.pkl.gz', 'wb'))
        return log
    for p in range(maxpasses):
        changed = 0; failed = 0
        for j in sorted(W.rowof):
            for side in ('U', 'L'):
                if W.lo[j] == W.hi[j]: break
                st, val = W.optimise(j, -1 if side == 'U' else 1)   # sense -1 returns the maximum of z_j, +1 the minimum
                if st == 'Infeasible':
                    y, why = W.exact_cert()
                    if y is not None: certs.append(('INF', 'INF', 0, y)); return finish('infeasible')
                    failed += 1; continue
                if st != 'Optimal': failed += 1; continue
                if side == 'U':
                    U = math.floor(val + 1e-7)
                    if U >= W.hi[j]: continue
                    if U < W.lo[j]: U = W.lo[j]          # would empty the box: certify the strongest valid bound
                    i = W.rowof[j]
                    y = W.dual_cert(j, 'U', U)
                    if y is None: failed += 1; continue
                    certs.append((j, 'U', U, y)); W.hi[j] = U; W.set_row(i); changed += 1
                else:
                    Lb = math.ceil(val - 1e-7)
                    if Lb <= W.lo[j]: continue
                    if Lb > W.hi[j]: Lb = W.hi[j]
                    i = W.rowof[j]
                    y = W.dual_cert(j, 'L', Lb)
                    if y is None: failed += 1; continue
                    certs.append((j, 'L', Lb, y)); W.lo[j] = Lb; W.set_row(i); changed += 1
        # is the system still feasible?
        y, why = W.exact_cert()
        if y is not None: certs.append(('INF', 'INF', 0, y)); return finish('infeasible')
        fixed = sum(1 for j in range(W.n) if W.lo[j] == W.hi[j])
        if verbose: print(f'  pass {p}: {changed} tightenings, {failed} failed, fixed {fixed}/{W.n}, {time.time()-t0:.0f}s', flush=True)
        if changed == 0: break
    return finish('feasible-fixpoint')

if __name__ == '__main__':
    q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    mp = int(sys.argv[6]) if len(sys.argv) > 6 else 50
    print(f'q={q} r={r} L={L}', run(q, mode, r, L, out, mp), flush=True)
