#!/usr/bin/env python3
"""obbt.main for an arbitrary system dict (here the PG(3,q) system Pi_q(x, nu) of gm/gmsys.py).
usage: python3 obbt_generic.py q x nu OUTBASE"""
import sys, os, json, gzip, pickle, time, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pg3sys'))
import lattice, bb3, obbt, gmsys

def direct_float_bounds(sm, lo, hi, rounds=3):
    """float OBBT with HiGHS in the original coordinates (guidance only; every tightening is certified later)."""
    import numpy as np, highspy, math
    lo, hi = list(lo), list(hi); N = len(lo)
    for rd in range(rounds):
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.addVars(N, np.array(lo, dtype=float), np.array(hi, dtype=float))
        for co, rlo, rhi, _ in sm['rows']:
            if not co: continue
            mx = max(abs(c) for c in co.values()); s = 1.0/mx
            ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
            h.addRow(-highspy.kHighsInf if rlo is None else rlo*s, highspy.kHighsInf if rhi is None else rhi*s, len(ii), ii, vv)
        nlo, nhi = list(lo), list(hi)
        for j in range(N):
            for sense in (1, -1):
                c = np.zeros(N); c[j] = sense
                h.changeColsCost(N, np.arange(N, dtype=np.int32), c); h.run()
                if h.modelStatusToString(h.getModelStatus()) != 'Optimal': continue
                v = h.getInfo().objective_function_value*sense
                if sense == 1: nlo[j] = max(nlo[j], math.ceil(v - 1e-6))
                else: nhi[j] = min(nhi[j], math.floor(v + 1e-6))
        if (nlo, nhi) == (lo, hi): break
        lo, hi = nlo, nhi
    return lo, hi

def run(sm, out, log):
    import bb5
    t0 = time.time()
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    nlo, nhi = direct_float_bounds(sm, lo, hi); log['t_float'] = round(time.time() - t0, 1)
    log['float_fixed'] = sum(1 for j in range(len(lo)) if nlo[j] == nhi[j]); print(json.dumps(log), flush=True)
    T, lo, hi = obbt.certify(sm, nlo, nhi); log['tightenings'] = len(T); log['t_cert'] = round(time.time() - t0, 1)
    log['fixed'] = sum(1 for j in range(len(lo)) if lo[j] == hi[j]); log['n'] = len(lo); print(json.dumps(log), flush=True)
    json.dump({'tight': obbt.ser(T)}, gzip.open(out + '.obbt.json.gz', 'wt'))
    red, viol = obbt.reduce(sm, lo, hi)
    if viol is not None:
        log['result'] = f'tightened box violates row {viol}'; return log
    ref2 = lattice.reform(red, weights=[max(1, v[2] - v[1]) for v in red['vars']])
    if 'lattice_infeasible' in ref2:
        u = ref2['lattice_infeasible']; assert lattice.check_lattice_infeasible(red, u)
        json.dump({str(i): [p, dd] for i, (p, dd) in u.items()}, open(out + '.obbt.latinf.json', 'w'))
        log['result'] = 'reduced equations have no integer solution'; return log
    ref2 = lattice.center(red, ref2, [v[1] for v in red['vars']], [v[2] for v in red['vars']])
    ok = lattice.check_reform(red, ref2); assert ok[0]; log['d'] = ok[1]; print(json.dumps(log), flush=True)
    pickle.dump(ref2, open(out + '.obbt.ref.pkl', 'wb'))
    lm = lattice.lam_model(red, ref2)
    b = bb5.BB(lm, maxnodes=int(os.environ.get('MAXN', 10**5))); res = {}
    def go():
        try: res['root'] = b.node([None]*b.d, [None]*b.d, [None]*b.d, [None]*b.d)
        except bb5.Found as e: res['found'] = e.args[0]
        except Exception as e: res['err'] = repr(e)
    threading.stack_size(512*1024*1024); sys.setrecursionlimit(10**6)
    th = threading.Thread(target=go); th.start(); th.join()
    log.update(b.st); log['t_total'] = round(time.time() - t0, 1)
    if 'root' in res:
        b.write(out + '.obbt.vipr'); log['result'] = 'vipr'
    else: log['result'] = {k: (str(v)[:300]) for k, v in res.items()}
    return log

if __name__ == '__main__':
    q, x, nu, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sm = gmsys.build(q, x, nu, quad_aggregates=False)
    log = run(sm, out, {'q': q, 'x': x, 'nu': nu, 'vars': len(sm['vars']), 'rows': len(sm['rows'])})
    print(json.dumps(log), flush=True)
