import sys, time, numpy as np, highspy
import pg4_classify as pc, system, lines_ext, lines_ext2, export_lp
q = 11; r, L = int(sys.argv[1]), int(sys.argv[2]); which = sys.argv[3]
t = time.time()
sm = export_lp.build(q, 'pg3sys', r, L)
if which == 'lines': smx = lines_ext.extend(sm)
else:
    smx = lines_ext2.extend(sm)
    if which == 'flagsnoH': smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
print(which, 'vars', len(smx['vars']), 'rows', len(smx['rows']), f'{time.time()-t:.0f}s', flush=True)
N = len(smx['vars']); h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', 600.0)
INF = highspy.kHighsInf
h.addVars(N, np.array([v[1] for v in smx['vars']], dtype=float), np.array([v[2] for v in smx['vars']], dtype=float))
for co, lo, hi, _ in smx['rows']:
    if not co: continue
    mx = max(abs(c) for c in co.values()); s = 1.0/mx
    ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
    h.addRow(-INF if lo is None else lo*s, INF if hi is None else hi*s, len(ii), ii, vv)
h.run(); print('LP', h.modelStatusToString(h.getModelStatus()), f'{time.time()-t:.0f}s', flush=True)
