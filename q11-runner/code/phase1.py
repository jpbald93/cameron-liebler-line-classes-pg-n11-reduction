"""Phase-1 (elastic) LP of the line-flag system with HiGHS IPM: min sum of row violations (rows scaled to max|coef| 1).
Prints the optimum and the distribution of the dual values |y_i|; saves y (guidance for choosing a row subset)."""
import sys, time, numpy as np, highspy, pickle, gzip
import flagcert
q, r, L = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); xover = sys.argv[4] if len(sys.argv) > 4 else 'off'
t0 = time.time(); smx = flagcert.flag_system(q, r, L)
rows = [i for i in range(len(smx['rows'])) if smx['rows'][i][0]]
N = len(smx['vars']); m = len(rows); INF = highspy.kHighsInf
h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
h.setOptionValue('solver', 'ipm'); h.setOptionValue('run_crossover', xover)
lo = np.array([v[1] for v in smx['vars']], dtype=float); hi = np.array([v[2] for v in smx['vars']], dtype=float)
h.addVars(N, lo, hi)
h.addVars(2*m, np.zeros(2*m), np.full(2*m, INF))
cost = np.concatenate([np.zeros(N), np.ones(2*m)]); h.changeColsCost(N + 2*m, np.arange(N + 2*m, dtype=np.int32), cost)
for t, i in enumerate(rows):
    co, rl, rh, _ = smx['rows'][i]; s = 1.0/max(abs(c) for c in co.values())
    ii = np.array(list(co.keys()) + [N + 2*t, N + 2*t + 1], dtype=np.int32); vv = np.array([c*s for c in co.values()] + [1.0, -1.0])
    h.addRow(-INF if rl is None else rl*s, INF if rh is None else rh*s, len(ii), ii, vv)
h.run(); st = h.modelStatusToString(h.getModelStatus())
y = np.array(h.getSolution().row_dual); obj = h.getInfo().objective_function_value
print('status', st, 'phase-1 optimum', obj, f'{time.time()-t0:.0f}s', flush=True)
a = np.abs(y); mx = a.max()
for e in (1e-2, 1e-4, 1e-6, 1e-8, 1e-10):
    print(f'  |y| > {e:g} max: {int((a > e*mx).sum())} rows', flush=True)
pickle.dump({'rows': rows, 'y': y, 'obj': obj}, gzip.open(f'../runs/flags/phase1_{r}_{L}_{xover}.pkl.gz', 'wb'))
