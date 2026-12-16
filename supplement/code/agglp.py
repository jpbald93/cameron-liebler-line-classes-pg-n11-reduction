"""LP status of the aggregated line-flag system (HiGHS; guidance only).  usage: python3 agglp.py r L solver tl"""
import sys, time, numpy as np, highspy
import aggflags
r, L, solver, tl = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
t0 = time.time(); smx, A, gm = aggflags.build(11, r, L)
print('aggregated', len(A['vars']), 'vars', len(A['rows']), 'rows', f'{time.time()-t0:.0f}s', flush=True)
N = len(A['vars']); INF = highspy.kHighsInf
h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
h.setOptionValue('time_limit', tl); h.setOptionValue('solver', solver)
if solver == 'ipm': h.setOptionValue('run_crossover', 'off')
h.addVars(N, np.array([v[1] for v in A['vars']], dtype=float), np.array([v[2] for v in A['vars']], dtype=float))
for co, lo, hi, _ in A['rows']:
    if not co: continue
    s = 1.0/max(abs(c) for c in co.values())
    ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
    h.addRow(-INF if lo is None else lo*s, INF if hi is None else hi*s, len(ii), ii, vv)
h.run(); print(solver, h.modelStatusToString(h.getModelStatus()), f'{time.time()-t0:.0f}s', flush=True)
