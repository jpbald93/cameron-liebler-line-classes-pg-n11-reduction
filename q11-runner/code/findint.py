#!/usr/bin/env python3
"""Search for an integer solution of Sigma_11 at a pair, in width-reduced lattice coordinates (search only).
z = x0 + Q^T w,  v = U w  (U unimodular, rows = width-reduced directions from width.py), so z = x0 + (Q^T U^-1) v.
usage: python3 findint.py r L lobbt.pkl.gz seconds [solver: highs|cpsat]
On success writes <base>.intsol.json with the full integer vector z (checked exactly against every row of the system)."""
import sys, pickle, gzip, math, time, json, numpy as np, highspy, flint
import export_lp, lattice, lobbt, width

INF = highspy.kHighsInf

def main():
    r, L, fn, tl = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    solver = sys.argv[5] if len(sys.argv) > 5 else 'highs'
    out = sys.argv[6] if len(sys.argv) > 6 else fn.replace('.lobbt.pkl.gz', '.intsol.json')
    t0 = time.time()
    sm, sm2, lo, hi = width.tightened(r, L, fn)
    ref, W = width.reduced_model(sm2, lo, hi)
    D = W.d; n = len(sm['vars'])
    P = width.sample(W, 200)
    dirs, est = width.reduce_dirs(P)
    U = flint.fmpz_mat(D, D, [v for row in dirs for v in row])
    Ui = U.inv()                                     # fmpq_mat, integral
    Q = flint.fmpz_mat(D, n, [v for row in ref['Q'] for v in row])
    M = Q.transpose() * flint.fmpz_mat(D, D, [int(Ui[i, j]) for i in range(D) for j in range(D)])   # n x D
    Mi = [[int(M[j, a]) for a in range(D)] for j in range(n)]
    x0 = ref['x0']
    # v-box from LP widths
    vlo, vhi = [], []
    for c in dirs:
        wd = width.width(W, c)
        if wd is None:
            vlo.append(-2**40); vhi.append(2**40); continue
        mn, mx = wd
        vlo.append(math.ceil(mn - 1e-6)); vhi.append(math.floor(mx + 1e-6))
    rows = []
    for j in range(n):
        co = {a: Mi[j][a] for a in range(D) if Mi[j][a]}
        if co: rows.append((co, lo[j] - x0[j], hi[j] - x0[j]))
    for t, (co0, l, h) in enumerate(ref['I']):
        cx = sum(c*x0[j] for j, c in co0.items()); co = {}
        for j, c in co0.items():
            for a in range(D):
                if Mi[j][a]: co[a] = co.get(a, 0) + c*Mi[j][a]
        co = {a: v for a, v in co.items() if v}
        rows.append((co, None if l is None else l - cx, None if h is None else h - cx))
    print('D', D, 'rows', len(rows), 'max |coef|', max(abs(v) for co, _, _ in rows for v in co.values()), f'{time.time()-t0:.0f}s', flush=True)
    vsol = None
    if solver == 'highs':
        h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', tl)
        h.setOptionValue('mip_feasibility_tolerance', 1e-9); h.setOptionValue('primal_feasibility_tolerance', 1e-9)
        h.addVars(D, np.array(vlo, dtype=float), np.array(vhi, dtype=float))
        h.changeColsIntegrality(D, np.arange(D, dtype=np.int32), np.array([highspy.HighsVarType.kInteger]*D))
        for co, l, u in rows:
            idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(v) for v in co.values()])
            h.addRow(-INF if l is None else float(l), INF if u is None else float(u), len(idx), idx, val)
        h.run(); st = h.modelStatusToString(h.getModelStatus())
        print('highs', st, f'{time.time()-t0:.0f}s', flush=True)
        if h.getInfo().primal_solution_status == 2:
            vsol = [int(round(v)) for v in h.getSolution().col_value]
    else:
        from ortools.sat.python import cp_model
        m = cp_model.CpModel(); v = [m.NewIntVar(vlo[a], vhi[a], f'v{a}') for a in range(D)]
        for co, l, u in rows:
            e = sum(int(c)*v[a] for a, c in co.items())
            if l is not None: m.Add(e >= int(math.ceil(l)))
            if u is not None: m.Add(e <= int(math.floor(u)))
        s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 2
        st = s.Solve(m); print('cpsat', s.StatusName(st), f'{time.time()-t0:.0f}s', flush=True)
        if st in (cp_model.OPTIMAL, cp_model.FEASIBLE): vsol = [s.Value(x) for x in v]
    if vsol is None: return
    z = [x0[j] + sum(Mi[j][a]*vsol[a] for a in range(D)) for j in range(n)]
    # exact check against the ORIGINAL system (with the original bounds)
    bad = [lab for co, l, u, lab in sm['rows'] if (l is not None and sum(c*z[j] for j, c in co.items()) < l)
           or (u is not None and sum(c*z[j] for j, c in co.items()) > u)]
    bad += [nm for j, (nm, l, u) in enumerate(sm['vars']) if not (l <= z[j] <= u)]
    print('exact check of the integer solution:', 'OK' if not bad else f'FAILED {bad[:5]}', flush=True)
    if not bad:
        names = [v_[0] for v_ in sm['vars']]
        json.dump({'q': 11, 'r': r, 'L': L, 'z': {names[j]: z[j] for j in range(n)}},
                  open(out, 'w'))
        print({names[j]: z[j] for j in range(n) if z[j] and names[j][0] in 'nNM'})

if __name__ == '__main__':
    main()
