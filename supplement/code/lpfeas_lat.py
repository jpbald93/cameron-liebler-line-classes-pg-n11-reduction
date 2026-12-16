import sys, time, numpy as np, highspy
import export_lp, lattice, bb3
INF = highspy.kHighsInf
q, mode, r = 11, 'pg3sys', int(sys.argv[1])
for L in map(int, sys.argv[2:]):
    t0 = time.time()
    sm = export_lp.build(q, mode, r, L)
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    plo, phi = list(lo), list(hi); bb3.propagate(sm, plo, phi, max_passes=100000, frac=0)
    ref = lattice.reform(sm, weights=[max(1, phi[j]-plo[j]) for j in range(len(lo))])
    if 'Q' not in ref: print(L, 'lattice-infeasible', flush=True); continue
    ref = lattice.center(sm, ref, plo, phi)
    lm = lattice.lam_model(sm, ref); d = len(lm['vars'])
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    h.addVars(d, np.full(d, -INF), np.full(d, INF))
    for co, l, u, _ in lm['rows']:
        idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(v) for v in co.values()])
        h.addRow(-INF if l is None else float(l), INF if u is None else float(u), len(idx), idx, val)
    h.run(); st = h.modelStatusToString(h.getModelStatus())
    print(r, L, 'd', d, 'rows', len(lm['rows']), 'LP', st, f'{time.time()-t0:.0f}s', flush=True)
