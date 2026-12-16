"""CP-SAT on the lattice formulation with the certified OBBT box (search only; nothing here is a proof).
usage: python3 cpsat_lat.py r L lobbt.pkl.gz seconds"""
import sys, pickle, gzip, math, time, numpy as np
import export_lp, lobbt
from ortools.sat.python import cp_model
r, L, fn, tl = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
d = pickle.load(gzip.open(fn, 'rb'))
sm = export_lp.build(11, 'pg3sys', r, L)
W = lobbt.WModel(sm, {'x0': d['x0'], 'Q': d['Q'], 'I': d['I']})
for j, s, v, y in d['certs']:
    if s == 'U': W.hi[j] = v
    elif s == 'L': W.lo[j] = v
for i in range(len(W.rows)): W.set_row(i)
D = W.d
# float bounds on each w_a (box for CP-SAT; widened by 2)
lob, hib = [], []
for a in range(D):
    for sense in (1, -1):
        c = np.zeros(D); c[a] = sense; W.h.changeColsCost(D, np.arange(D, dtype=np.int32), c); W.h.run()
        v = sense*W.h.getInfo().objective_function_value
        (lob if sense == 1 else hib).append(v)
m = cp_model.CpModel()
w = [m.NewIntVar(math.floor(lob[a]) - 2, math.ceil(hib[a]) + 2, f'w{a}') for a in range(D)]
for i, (kind, k, co) in enumerate(W.rows):
    l, u = W.bounds(i)
    e = sum(int(c)*w[a] for a, c in co.items())
    if l is not None: m.Add(e >= int(math.ceil(l)))
    if u is not None: m.Add(e <= int(math.floor(u)))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 2
t0 = time.time(); st = s.Solve(m)
print(r, L, 'd', D, 'w-box widths max', max(hib[a]-lob[a] for a in range(D)), s.StatusName(st), f'{time.time()-t0:.0f}s', flush=True)
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    wv = [s.Value(x) for x in w]; z = [d['x0'][j] + sum(d['Q'][a][j]*wv[a] for a in range(D)) for j in range(len(sm['vars']))]
    names = [v[0] for v in sm['vars']]
    print({names[j]: z[j] for j in range(len(z)) if z[j] and names[j][0] in 'nNM'})
    pickle.dump({'z': z}, open(fn.replace('.lobbt.pkl.gz', '.intsol.pkl'), 'wb'))
