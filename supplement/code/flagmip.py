"""Search for an integer solution of the reduced line-flag system (HiGHS MIP; search only, the solution is checked
exactly against the FULL line-flag system).  usage: python3 flagmip.py r L seconds"""
import sys, time, json, gzip, numpy as np, highspy
import reduce_flags, system
r, L, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); t0 = time.time()
A, red, keep, dead, (lbase, block, brows, bvars) = reduce_flags.reduce(r, L)
live = [b for b in sorted(bvars) if b not in set(dead)]
zero = reduce_flags.block_support(A, live, lbase, brows, bvars)
kz = [k for k, j in enumerate(keep) if j not in zero]; pos = {k: t for t, k in enumerate(kz)}
rows = [({pos[k]: c for k, c in co.items() if k in pos}, lo, hi, lab) for co, lo, hi, lab in red['rows']]
rows = [rw for rw in rows if rw[0]]
print(f'reduced {len(red["vars"])} -> {len(kz)} unknowns after block support; {len(rows)} rows; {time.time()-t0:.0f}s', flush=True)
INF = highspy.kHighsInf; n = len(kz)
h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', tl); h.setOptionValue('threads', 1)
h.setOptionValue('mip_feasibility_tolerance', 1e-9); h.setOptionValue('primal_feasibility_tolerance', 1e-9)
V = [red['vars'][k] for k in kz]
h.addVars(n, np.array([float(v[1]) for v in V]), np.array([float(v[2]) for v in V]))
h.changeColsIntegrality(n, np.arange(n, dtype=np.int32), np.array([highspy.HighsVarType.kInteger]*n))
for co, lo, hi, _ in rows:
    idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(c) for c in co.values()])
    h.addRow(-INF if lo is None else float(lo), INF if hi is None else float(hi), len(idx), idx, val)
h.run(); st = h.modelStatusToString(h.getModelStatus()); print('MIP', st, f'{time.time()-t0:.0f}s', flush=True)
if h.getInfo().primal_solution_status == 2:
    xs = [int(round(v)) for v in h.getSolution().col_value]
    z = [0]*len(A['vars'])
    for t, k in enumerate(kz): z[keep[k]] = xs[t]
    bad = [lab for co, lo, hi, lab in A['rows'] if (lo is not None and sum(c*z[j] for j, c in co.items()) < lo) or (hi is not None and sum(c*z[j] for j, c in co.items()) > hi)]
    bad += [A['vars'][j][0] for j in range(len(z)) if not (A['vars'][j][1] <= z[j] <= A['vars'][j][2])]
    print('exact check against the full line-flag system:', 'OK' if not bad else f'FAILED {len(bad)} {bad[:5]}', flush=True)
    if not bad:
        json.dump({'q': 11, 'r': r, 'L': L, 'z': {A['vars'][j][0]: z[j] for j in range(len(z)) if z[j]}}, gzip.open(f'../runs/dwfull/intsol_{r}_{L}.json.gz', 'wt'))
