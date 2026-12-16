import sys, json, gzip, pickle, threading
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'pg3sys'))
import gmsys, obbt, lattice, bb5
q, x, nu = 9, 26, 1
sm = gmsys.build(q, x, nu, quad_aggregates=False)
T = obbt.deser(json.load(gzip.open(os.path.join(HERE, '..', 'runs', 'q9', 'pi9', 'x26n1.obbt.json.gz'), 'rt'))['tight'])
lo, hi = obbt.check_tightenings(sm, T)
red, viol = obbt.reduce(sm, lo, hi); assert viol is None
ref2 = pickle.load(open(os.path.join(HERE, '..', 'runs', 'q9', 'pi9', 'x26n1.obbt.ref.pkl'), 'rb'))
assert lattice.check_reform(red, ref2)[0]
lm = lattice.lam_model(red, ref2); b = bb5.BB(lm, maxnodes=10**5); res = {}
def go():
    try: res['root'] = b.node([None]*b.d, [None]*b.d, [None]*b.d, [None]*b.d)
    except bb5.Found as e: res['found'] = e.args[0]
threading.stack_size(512*1024*1024); sys.setrecursionlimit(10**6)
th = threading.Thread(target=go); th.start(); th.join()
lam = [int(v) for v in res['found']]
Q, x0 = ref2['Q'], ref2['x0']
zred = [x0[j] + sum(Q[a][j]*lam[a] for a in range(len(lam))) for j in range(len(red['vars']))]
z = list(lo)
for i, j in enumerate(red['free']): z[j] = zred[i]
good = all(sm['vars'][j][1] <= z[j] <= sm['vars'][j][2] for j in range(len(z)))
good = good and all((rl is None or sum(c*z[j] for j, c in co.items()) >= rl) and (rh is None or sum(c*z[j] for j, c in co.items()) <= rh) for co, rl, rh, _ in sm['rows'])
sol = {str(sm['vars'][j][0]): int(z[j]) for j in range(len(z)) if z[j]}
print('exact check of every row of Pi_9(26,1):', good)
print({k: v for k, v in sol.items() if k[2] in 'nm'})
json.dump({'q': q, 'x': x, 'nu': nu, 'exact_check': good, 'solution': sol}, open(os.path.join(HERE, '..', 'runs', 'q9', 'pi9', 'x26n1_intsol.json'), 'w'), indent=0)
