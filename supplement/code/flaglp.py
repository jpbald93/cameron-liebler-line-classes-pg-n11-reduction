"""Float LP feasibility of the line-flag system (lines_ext2 without H rows) for q=11 (guidance only)."""
import sys, time, numpy as np, highspy, pickle
import export_lp, lines_ext2
q = 11; r, L = int(sys.argv[1]), int(sys.argv[2]); solver = sys.argv[3]; tl = float(sys.argv[4])
t = time.time()
sm = export_lp.build(q, 'pg3sys', r, L)
smx = lines_ext2.extend(sm); smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
print('vars', len(smx['vars']), 'rows', len(smx['rows']), 'flags', smx['flag_counts'], f'{time.time()-t:.0f}s', flush=True)
N = len(smx['vars']); h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', tl)
h.setOptionValue('threads', 1); h.setOptionValue('solver', solver)
if solver == 'ipm': h.setOptionValue('run_crossover', 'off')
INF = highspy.kHighsInf
h.addVars(N, np.array([v[1] for v in smx['vars']], dtype=float), np.array([v[2] for v in smx['vars']], dtype=float))
for co, lo, hi, _ in smx['rows']:
    if not co: continue
    mx = max(abs(c) for c in co.values()); s = 1.0/mx
    ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
    h.addRow(-INF if lo is None else lo*s, INF if hi is None else hi*s, len(ii), ii, vv)
h.run(); print('LP', h.modelStatusToString(h.getModelStatus()), f'{time.time()-t:.0f}s', flush=True)
