#!/usr/bin/env python3
"""Line-level strengthening of the system Sigma_q(r, S, L) of system.build (Cameron-Liebler classes of PG(4,q)).

For a line l, sum_{P in l} k_P = r + q chi(l)   (since chi(l) = sum c_P and q(q+1) c_P = (q+1) k_P - r).
A point of index k lies on sigma_k = (theta_3 - 1) c_k + C lines of the class, an integer in [0, theta_3].
New unknowns: l_tau = number of lines whose multiset of point indices is tau (size q+1, sum r or r+q).
New rows:  n_k = 0 if sigma_k is not an integer in [0, theta_3];
           sum_{tau, chi=1} l_tau = |L|,  sum_{tau, chi=0} l_tau = #lines - |L|;
           sum_tau mult_k(tau) l_tau = theta_3 n_k,  sum_{tau, chi=1} mult_k(tau) l_tau = sigma_k n_k  (each k).
Only types whose indices are admissible for their chi are used (chi=1 needs sigma_k >= 1, chi=0 needs sigma_k <= theta_3 - 1)."""
from fractions import Fraction as F

def multisets(vals, size, target):
    vals = sorted(vals); out = []
    def rec(i, n, s, cur):
        if n == 0:
            if s == 0: out.append(tuple(cur))
            return
        if i == len(vals): return
        v = vals[i]
        # bounds: remaining n values all >= v
        if s < n*v or s > n*vals[-1]: return
        for c in range(n, -1, -1):
            rec(i + 1, n - c, s - c*v, cur + [v]*c)
    rec(0, size, target, []); return out

def extend(sm, planes=False):
    q, r, L = sm['q'], sm['r'], sm['L']
    th3 = q**3 + q**2 + q + 1; nlines = (q**5 - 1)*(q**4 - 1)//((q**2 - 1)*(q - 1))
    C = F(L, th3)
    V = list(sm['vars']); rows = list(sm['rows']); idx = {nm: i for i, (nm, _, _) in enumerate(V)}
    kmin, kmax = sm['k']; ks = range(kmin, kmax + 1)
    sig = {k: (th3 - 1)*F((q + 1)*k - r, q*(q + 1)) + C for k in ks}
    ok = {k: sig[k].denominator == 1 and 0 <= sig[k] <= th3 for k in ks}
    for k in ks:
        if not ok[k]:
            j = idx[f'n{k}']; V[j] = (V[j][0], 0, 0)
    K1 = [k for k in ks if ok[k] and sig[k] >= 1]; K0 = [k for k in ks if ok[k] and sig[k] <= th3 - 1]
    T1 = multisets(K1, q + 1, r + q); T0 = multisets(K0, q + 1, r)
    types = [(t, 1) for t in T1] + [(t, 0) for t in T0]
    base = len(V)
    for i, (t, chi) in enumerate(types): V.append((f'l{chi}_{"_".join(map(str, t))}', 0, nlines))
    def row(co, lo, hi, lab):
        co = {j: c for j, c in co.items() if c}
        if co: rows.append((co, lo, hi, lab))
    row({base + i: 1 for i, (t, chi) in enumerate(types) if chi == 1}, L, L, 'lines in L')
    row({base + i: 1 for i, (t, chi) in enumerate(types) if chi == 0}, nlines - L, nlines - L, 'lines not in L')
    for k in ks:
        if not ok[k]: continue
        co = {base + i: t.count(k) for i, (t, chi) in enumerate(types)}; co[idx[f'n{k}']] = -th3
        row(co, 0, 0, f'pt-lines{k}')
        co = {base + i: t.count(k) for i, (t, chi) in enumerate(types) if chi == 1}; co[idx[f'n{k}']] = -int(sig[k])
        row(co, 0, 0, f'pt-Llines{k}')
    if planes:
        # (line type, plane type) incidences: lam[tau, j] = number of pairs (line of type tau, plane of type j through it)
        js = sorted(int(nm[1:]) for nm, _, _ in sm['vars'] if nm.startswith('M'))
        Q1 = q + 1; sl = q*q + q + 1
        lam = {}
        for i, (t, chi) in enumerate(types):
            for j in js:
                ns = [k + j for k in t]
                if min(ns) < 0 or max(ns) > Q1: continue
                if chi == 1 and min(ns) == 0: continue
                if chi == 0 and max(ns) == Q1: continue
                lam[i, j] = len(V); V.append((f'lam{i}_{j}', 0, nlines*sl))
        for i, (t, chi) in enumerate(types):
            co = {lam[i, j]: 1 for j in js if (i, j) in lam}; co[base + i] = -sl; row(co, 0, 0, f'line-planes{i}')
        for j in js:
            co = {lam[i, j]: 1 for i in range(len(types)) if (i, j) in lam}; co[idx[f'M{j}']] = -sl; row(co, 0, 0, f'plane-lines{j}')
            co = {lam[i, j]: 1 for i, (t, chi) in enumerate(types) if chi == 1 and (i, j) in lam}; co[idx[f'M{j}']] = -(Q1*j + r)
            row(co, 0, 0, f'plane-Llines{j}')
            for k in ks:
                if not ok[k] or f'b{k}_{j}' not in idx: continue
                co = {lam[i, j]: t.count(k) for i, (t, chi) in enumerate(types) if (i, j) in lam}; co[idx[f'b{k}_{j}']] = -Q1
                row(co, 0, 0, f'pt-plane-lines{k}_{j}')
                co = {lam[i, j]: t.count(k) for i, (t, chi) in enumerate(types) if chi == 1 and (i, j) in lam}; co[idx[f'b{k}_{j}']] = -(k + j)
                row(co, 0, 0, f'pt-plane-Llines{k}_{j}')
    out = dict(sm); out['vars'] = V; out['rows'] = rows; out['line_types'] = types
    return out
