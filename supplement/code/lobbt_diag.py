import lobbt, export_lp, lattice, bb3, math, collections, pickle, gzip, sys
from fractions import Fraction as F
q, mode, r, L = 11, 'pg3sys', int(sys.argv[1]), int(sys.argv[2])
d = pickle.load(gzip.open(sys.argv[3], 'rb'))
sm = export_lp.build(q, mode, r, L)
ref = {'x0': d['x0'], 'Q': d['Q'], 'I': d['I']}
W = lobbt.WModel(sm, ref)
for j, s, v, y in d['certs']:
    if s == 'U': W.hi[j] = v
    elif s == 'L': W.lo[j] = v
for i in range(len(W.rows)): W.set_row(i)
reasons = collections.Counter(); ex = []
for j in sorted(W.rowof):
    for side in ('U', 'L'):
        if W.lo[j] == W.hi[j]: break
        st, val = W.optimise(j, -1 if side == 'U' else 1)
        if st != 'Optimal': reasons['opt:' + st] += 1; continue
        if side == 'U':
            U = math.floor(val + 1e-7)
            if U >= W.hi[j]: reasons['none'] += 1; continue
            ov = (j, U + 1, W.hi[j])
        else:
            Lb = math.ceil(val - 1e-7)
            if Lb <= W.lo[j]: reasons['none'] += 1; continue
            ov = (j, W.lo[j], Lb - 1)
        i = W.rowof[j]; W.set_row(i, ov); y, why = W.exact_cert(ov); W.set_row(i)
        reasons[why] += 1
        if why != 'ok' and len(ex) < 6: ex.append((sm['vars'][j][0], W.lo[j], W.hi[j], round(val, 6), ov[1:], why))
print(reasons); [print(e) for e in ex]
