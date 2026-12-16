#!/usr/bin/env python3
"""Thin directions of the LP relaxation after certified OBBT (exploration; nothing here is a proof by itself).

Loads OUT.lobbt.pkl.gz, adds the certified bounds (fixed variables become equations), recomputes the lattice
reformulation z = x0 + Q^T w, samples vertices of the polytope P = {w : lo <= x0 + Q^T w <= hi, I-rows}, and LLL-reduces
Z^d with respect to the covariance of the sample, so that the reduced integer directions c have small width
max_P c.w - min_P c.w.  Prints the widths of the first directions.
usage: python3 width.py r L lobbt.pkl.gz [nsamples]"""
import sys, pickle, gzip, math, time, numpy as np, highspy, flint
import export_lp, lattice, lobbt

INF = highspy.kHighsInf

def tightened(r, L, fn):
    sm = export_lp.build(11, 'pg3sys', r, L)
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    if fn is None or not fn.endswith('.lobbt.pkl.gz'):
        import bb3
        bb3.propagate(sm, lo, hi, max_passes=100000, frac=0)
        certs = []
    else:
        certs = pickle.load(gzip.open(fn, 'rb'))['certs']
    for j, s, v, y in certs:
        if s == 'U': hi[j] = min(hi[j], v)
        elif s == 'L': lo[j] = max(lo[j], v)
    sm2 = dict(sm)
    sm2['vars'] = [(nm, lo[j], hi[j]) for j, (nm, _, _) in enumerate(sm['vars'])]
    sm2['rows'] = list(sm['rows']) + [({j: 1}, lo[j], lo[j], f'fix{j}') for j in range(len(lo)) if lo[j] == hi[j]]
    return sm, sm2, lo, hi

def reduced_model(sm2, lo, hi):
    ref = lattice.reform(sm2, weights=[max(1, hi[j] - lo[j]) for j in range(len(lo))])
    assert 'Q' in ref, ref.keys()
    ref = lattice.center(sm2, ref, lo, hi)
    ok = lattice.check_reform(sm2, ref); assert ok[0], ok
    return ref, lobbt.WModel(sm2, ref)

def solve_dir(W, c):
    D = W.d
    W.h.changeColsCost(D, np.arange(D, dtype=np.int32), np.asarray(c, dtype=float)); W.h.run()
    st = W.h.modelStatusToString(W.h.getModelStatus())
    if st != 'Optimal': return st, None, None
    return st, W.h.getInfo().objective_function_value, np.array(W.h.getSolution().col_value)

def sample(W, ns, seed=1):
    rng = np.random.default_rng(seed); D = W.d; pts = []
    for t in range(ns):
        c = rng.standard_normal(D)
        for s in (1, -1):
            st, v, x = solve_dir(W, s*c)
            if x is not None: pts.append(x)
    return np.array(pts)

def reduce_dirs(P, eps=1e-6):
    D = P.shape[1]
    S0 = np.cov(P.T); S = S0 + eps*(np.trace(S0)/D)*np.eye(D)
    Lc = np.linalg.cholesky(S)               # S = Lc Lc^T ; |sum_a c_a Lc[a,:]|^2 = c^T S c
    sc = 1e7/np.max(np.abs(Lc))
    B = flint.fmpz_mat(D, D, [int(round(v*sc)) for v in Lc.flatten()])
    R, U = B.lll(transform=True, delta=0.99)
    dirs = [[int(U[i, a]) for a in range(D)] for i in range(D)]
    est = [math.sqrt(sum(int(R[i, a])**2 for a in range(D)))/sc for i in range(D)]
    return dirs, est

def width(W, c):
    if max(abs(v) for v in c) > 2**50: return None
    st1, mn, _ = solve_dir(W, c)
    st2, mx, _ = solve_dir(W, [-v for v in c])
    if mn is None or mx is None: return None
    return mn, -mx

if __name__ == '__main__':
    r, L, fn = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    ns = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    t0 = time.time()
    sm, sm2, lo, hi = tightened(r, L, fn)
    ref, W = reduced_model(sm2, lo, hi)
    print('reduced lattice dim', W.d, 'fixed', sum(1 for j in range(len(lo)) if lo[j] == hi[j]), f'{time.time()-t0:.0f}s', flush=True)
    P = sample(W, ns)
    print('samples', len(P), f'{time.time()-t0:.0f}s', flush=True)
    dirs, est = reduce_dirs(P)
    res = []
    for i, c in enumerate(dirs):
        wd = width(W, c)
        if wd is None: continue
        mn, mx = wd
        res.append((mx - mn, i, mn, mx))
    res.sort()
    print('narrowest directions (width, lo, hi, #integers):')
    for wdt, i, mn, mx in res[:25]:
        print(f'  {wdt:12.4f}  [{mn:.4f}, {mx:.4f}]  ints {math.floor(mx+1e-9) - math.ceil(mn-1e-9) + 1}  nnz {sum(1 for v in dirs[i] if v)}  maxc {max(abs(v) for v in dirs[i])}')
    print('median width', res[len(res)//2][0], 'max', res[-1][0], f'{time.time()-t0:.0f}s')
    pickle.dump({'dirs': dirs, 'res': res, 'x0': ref['x0'], 'Q': ref['Q']}, gzip.open(fn.replace('.lobbt.pkl.gz', '.width.pkl.gz'), 'wb'))
