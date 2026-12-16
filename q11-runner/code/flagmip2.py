"""diagnostics: reduced line-flag model; LP relaxation status, MIP with/without presolve (HiGHS; guidance only)"""
import sys, time, pickle, numpy as np, highspy
import reduce_flags
r, L, mode, tl = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4]); t0 = time.time()
A, red, keep, dead, (lbase, block, brows, bvars) = reduce_flags.reduce(r, L)
live = [b for b in sorted(bvars) if b not in set(dead)]
zero = reduce_flags.block_support(A, live, lbase, brows, bvars)
kz = [k for k, j in enumerate(keep) if j not in zero]; pos = {k: t for t, k in enumerate(kz)}
rows = [({pos[k]: c for k, c in co.items() if k in pos}, lo, hi, lab) for co, lo, hi, lab in red['rows']]
rows = [rw for rw in rows if rw[0]]
pickle.dump({'keep': keep, 'kz': kz, 'rows': rows, 'vars': [red['vars'][k] for k in kz]}, open(f'../runs/dwfull/red_{r}_{L}.pkl', 'wb'))
INF = highspy.kHighsInf; n = len(kz); V = [red['vars'][k] for k in kz]
h = highspy.Highs(); h.setOptionValue('output_flag', True); h.setOptionValue('time_limit', tl); h.setOptionValue('threads', 1)
h.addVars(n, np.array([float(v[1]) for v in V]), np.array([float(v[2]) for v in V]))
if mode != 'lp': h.changeColsIntegrality(n, np.arange(n, dtype=np.int32), np.array([highspy.HighsVarType.kInteger]*n))
if mode == 'nopresolve': h.setOptionValue('presolve', 'off')
for co, lo, hi, _ in rows:
    s = 1.0 if mode != 'lp' else 1.0/max(abs(c) for c in co.values())
    idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(c)*s for c in co.values()])
    h.addRow(-INF if lo is None else float(lo)*s, INF if hi is None else float(hi)*s, len(idx), idx, val)
h.run(); print(mode, h.modelStatusToString(h.getModelStatus()), f'{time.time()-t0:.0f}s', flush=True)
