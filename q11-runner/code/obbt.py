#!/usr/bin/env python3
"""Certified bound tightening + lattice reformulation + exact branch and bound (VIPR).

1. Float OBBT: min/max of every unknown over the LP relaxation, computed in the well-conditioned lattice
   coordinates (lattice.lam_model).  Guidance only.
2. Certification: a tightening x_j <= v (resp. >= v) is accepted only with a Farkas certificate y (SoPlex, exact
   rational solve) showing that the LP relaxation of the system with x_j restricted to [v+1, hi_j] (resp.
   [lo_j, v-1]) and all other bounds as in system.build is infeasible; system.check_farkas verifies it exactly.
   Every integer solution therefore satisfies all accepted tightenings simultaneously.
3. reduce(): substitute the unknowns fixed by the tightened box; rows without remaining unknowns are checked.
4. Lattice reformulation of the reduced system (lattice.reform / check_reform) and exact branch and bound with a
   VIPR certificate (bb5.BB), or a lattice-infeasibility certificate if the reduced equations have no integer
   solution.
usage: python3 obbt.py q mode r L OUTBASE"""
import sys, os, json, gzip, math, pickle, time, threading
from fractions import Fraction as F
import numpy as np, highspy
import export_lp, lattice, soplex_cert, system, bb3

INF = highspy.kHighsInf

def float_bounds(sm, ref):
    lm = lattice.lam_model(sm, ref); d = len(lm['vars']); n = len(sm['vars']); Q = ref['Q']; x0 = ref['x0']
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    h.addVars(d, np.full(d, -INF), np.full(d, INF))
    for co, l, u, _ in lm['rows']:
        idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(v) for v in co.values()])
        h.addRow(-INF if l is None else float(l), INF if u is None else float(u), len(idx), idx, val)
    nlo, nhi = [], []
    for j in range(n):
        lo, hi = sm['vars'][j][1], sm['vars'][j][2]
        c = np.array([float(Q[a][j]) for a in range(d)])
        if not c.any(): nlo.append(max(lo, x0[j])); nhi.append(min(hi, x0[j])); continue
        h.changeColsCost(d, np.arange(d, dtype=np.int32), c)
        out = []
        for sense in (highspy.ObjSense.kMinimize, highspy.ObjSense.kMaximize):
            h.changeObjectiveSense(sense); h.run()
            ok = h.modelStatusToString(h.getModelStatus()) == 'Optimal'
            out.append(h.getInfo().objective_function_value + x0[j] if ok else None)
        mn, mx = out
        nlo.append(lo if mn is None else max(lo, math.ceil(mn - 1e-6)))
        nhi.append(hi if mx is None else min(hi, math.floor(mx + 1e-6)))
    return nlo, nhi

def certify(sm, nlo, nhi, tries=3):
    lo0 = [v[1] for v in sm['vars']]; hi0 = [v[2] for v in sm['vars']]
    T = []; lo, hi = list(lo0), list(hi0)
    for j in range(len(lo0)):
        if nhi[j] < hi0[j]:
            for v in range(nhi[j], min(hi0[j], nhi[j] + tries)):
                b_lo = list(lo0); b_lo[j] = v + 1
                st, y = soplex_cert.farkas(sm, b_lo, hi0)
                if st == 'cert': T.append([j, 'U', v, y]); hi[j] = v; break
        if nlo[j] > lo0[j]:
            for v in range(nlo[j], max(lo0[j], nlo[j] - tries), -1):
                b_hi = list(hi0); b_hi[j] = v - 1
                st, y = soplex_cert.farkas(sm, lo0, b_hi)
                if st == 'cert': T.append([j, 'L', v, y]); lo[j] = v; break
    return T, lo, hi

def check_tightenings(sm, T):
    """exact: every certificate refutes the LP relaxation with the bound violated; returns the tightened box."""
    lo0 = [v[1] for v in sm['vars']]; hi0 = [v[2] for v in sm['vars']]
    lo, hi = list(lo0), list(hi0)
    for j, side, v, y in T:
        bl, bh = list(lo0), list(hi0)
        if side == 'U': bl[j] = v + 1; assert v < hi0[j]
        else: bh[j] = v - 1; assert v > lo0[j]
        sub = dict(sm, vars=[(nm, bl[i], bh[i]) for i, (nm, _, _) in enumerate(sm['vars'])])
        ok, margin = system.check_farkas(sub, y)
        if not ok: return None
        if side == 'U': hi[j] = min(hi[j], v)
        else: lo[j] = max(lo[j], v)
    return lo, hi

def reduce(sm, lo, hi):
    """substitute fixed unknowns.  Returns (reduced system, violated-row label or None)."""
    n = len(sm['vars']); free = [j for j in range(n) if lo[j] < hi[j]]
    if any(lo[j] > hi[j] for j in range(n)): return None, 'empty box'
    new = {j: i for i, j in enumerate(free)}
    rows = []
    for co, rlo, rhi, lab in sm['rows']:
        const = sum(c*lo[j] for j, c in co.items() if j not in new)
        nco = {new[j]: c for j, c in co.items() if j in new}
        nlo = None if rlo is None else rlo - const; nhi = None if rhi is None else rhi - const
        if not nco:
            if (nlo is not None and nlo > 0) or (nhi is not None and nhi < 0): return None, lab
            continue
        rows.append((nco, nlo, nhi, lab))
    return {'vars': [(sm['vars'][j][0], lo[j], hi[j]) for j in free], 'rows': rows, 'free': free}, None

def ser(T):
    return [[j, s, v, {str(i): f'{x.numerator}/{x.denominator}' for i, x in y.items()}] for j, s, v, y in T]

def deser(T):
    return [[j, s, v, {int(i): F(x) for i, x in y.items()}] for j, s, v, y in T]

def main():
    import bb5
    q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    t0 = time.time(); log = {'q': q, 'mode': mode, 'r': r, 'L': L}
    sm = export_lp.build(q, mode, r, L)
    if os.path.exists(out + '.ref.pkl'): ref = pickle.load(open(out + '.ref.pkl', 'rb'))
    else:
        lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
        plo, phi = list(lo), list(hi); bb3.propagate(sm, plo, phi, max_passes=100000, frac=0)
        ref = lattice.reform(sm, weights=[max(1, phi[j]-plo[j]) for j in range(len(lo))])
        if 'Q' not in ref: raise SystemExit('lattice-infeasible already: use lat_export.py')
        ref = lattice.center(sm, ref, plo, phi)
    log['d0'] = len(ref['Q']); log['t_ref'] = round(time.time() - t0, 1)
    nlo, nhi = float_bounds(sm, ref); log['t_float'] = round(time.time() - t0, 1)
    T, lo, hi = certify(sm, nlo, nhi); log['tightenings'] = len(T); log['t_cert'] = round(time.time() - t0, 1)
    log['fixed'] = sum(1 for j in range(len(lo)) if lo[j] == hi[j]); log['n'] = len(lo)
    json.dump({'q': q, 'mode': mode, 'r': r, 'L': L, 'tight': ser(T)}, gzip.open(out + '.obbt.json.gz', 'wt'))
    red, viol = reduce(sm, lo, hi)
    if viol is not None:
        log['result'] = f'tightened box violates row {viol}'; print(json.dumps(log)); return
    ref2 = lattice.reform(red, weights=[max(1, v[2] - v[1]) for v in red['vars']])
    log['t_reform2'] = round(time.time() - t0, 1)
    if 'lattice_infeasible' in ref2:
        u = ref2['lattice_infeasible']; assert lattice.check_lattice_infeasible(red, u)
        json.dump({str(i): [p, dd] for i, (p, dd) in u.items()}, open(out + '.obbt.latinf.json', 'w'))
        log['result'] = 'reduced equations have no integer solution'; print(json.dumps(log)); return
    assert 'rational_infeasible' not in ref2
    ref2 = lattice.center(red, ref2, [v[1] for v in red['vars']], [v[2] for v in red['vars']])
    ok = lattice.check_reform(red, ref2); assert ok[0]; log['d'] = ok[1]
    pickle.dump(ref2, open(out + '.obbt.ref.pkl', 'wb'))
    lm = lattice.lam_model(red, ref2)
    b = bb5.BB(lm, maxnodes=int(os.environ.get('MAXN', 10**6))); res = {}
    def run():
        try: res['root'] = b.node([None]*b.d, [None]*b.d, [None]*b.d, [None]*b.d)
        except bb5.Found as e: res['found'] = e.args[0]
        except Exception as e: res['err'] = repr(e)
    threading.stack_size(512*1024*1024); sys.setrecursionlimit(10**6)
    th = threading.Thread(target=run); th.start(); th.join()
    log.update(b.st); log['t_total'] = round(time.time() - t0, 1)
    if 'root' in res:
        assert res['root'] == len(b.cons) + len(b.ders) - 1
        b.write(out + '.obbt.vipr'); log['result'] = 'vipr'
    else: log['result'] = res
    print(json.dumps(log), flush=True)

if __name__ == '__main__':
    main()
