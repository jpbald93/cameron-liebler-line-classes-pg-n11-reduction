#!/usr/bin/env python3
"""Line-flag strengthening of Sigma_q(r, S, L): lines by index type tau (lines_ext), and for each line type the
numbers of incident planes and solids by type, with the pattern conditions of a solid section along the line.

For a line l of index type tau = (k_1..k_{q+1}) and a solid T > l with parameter x, the pattern of l in the
PG(3,q)-section of T is t_ij = alpha_i + beta_j with alpha_i = k_i - min(tau) and, for the q+1 planes pi_j of T
through l of types j_pi (m_pi = (q+1) j_pi + r lines of the class), beta_j = ((q+1) j_pi + r - chi - A)/(q+1),
A = sum alpha.  Lemma 7.2 (P2) holds automatically; (P3) fixes B2 = sum beta_j^2 given (tau, x):
B = (q+1) min(tau) - r + x - chi,  (q+1)(A2 + B2) + 2AB = x(q+x) (chi=0) or x^2+(q-2)x+q^3+q^2-q+1 (chi=1).
Unknowns: mu[tau,x] (pairs line of type tau, solid of type x through it), lam[tau,j] (pairs line, plane of type j),
nu[tau,x,j] (flags line < plane < solid).  Rows: see extend()."""
from fractions import Fraction as F
import lines_ext

def extend(sm):
    smx = lines_ext.extend(sm)
    q, r, L = sm['q'], sm['r'], sm['L']; Q1 = q + 1; th2 = q*q + q + 1; th3 = q**3 + q*q + q + 1
    C = F(L, th3)
    V = smx['vars']; rows = smx['rows']; idx = {nm: i for i, (nm, _, _) in enumerate(V)}
    types = smx['line_types']; base = idx[f'l{types[0][1]}_{"_".join(map(str, types[0][0]))}']
    S = sm['S']; js = sorted(int(nm[1:]) for nm, _, _ in sm['vars'] if nm.startswith('M'))
    kmin, kmax = sm['k']
    sig = {k: (th3 - 1)*F(Q1*k - r, q*Q1) + C for k in range(kmin, kmax + 1)}
    nlines = (q**5 - 1)*(q**4 - 1)//((q**2 - 1)*(q - 1))
    mu, lam, nu = {}, {}, {}
    info = {}
    def var(nm, hi): V.append((nm, 0, hi)); return len(V) - 1
    for i, (t, chi) in enumerate(types):
        km = min(t); al = [k - km for k in t]; A = sum(al); A2 = sum(a*a for a in al); amax = max(al)
        for j in js:
            ns = [k + j for k in t]
            if min(ns) < 0 or max(ns) > Q1 or (chi == 1 and min(ns) == 0) or (chi == 0 and max(ns) == Q1): continue
            lam[i, j] = var(f'lam{i}_{j}', nlines*th2)
        for x in S:
            us = [Q1*k - r + x for k in t]
            if min(us) < 0 or max(us) > th2 or (chi == 1 and min(us) == 0) or (chi == 0 and max(us) == th2): continue
            B = Q1*km - r + x - chi
            if B < 0: continue
            val = x*(q + x) if chi == 0 else x*x + (q - 2)*x + q**3 + q*q - q + 1
            rem = val - 2*A*B
            if rem % Q1: continue
            B2 = rem//Q1 - A2
            if B2 < 0: continue
            bj = {}
            for j in js:
                if (i, j) not in lam: continue
                b = (Q1*j + r - chi - A)//Q1
                if 0 <= b <= q - amax: bj[j] = b
            if not bj: continue
            mu[i, x] = var(f'mu{i}_{x}', nlines*th2)
            info[i, x] = (B, B2, bj)
            for j in bj: nu[i, x, j] = var(f'nu{i}_{x}_{j}', nlines*th2*Q1)
    def row(co, lo, hi, lab):
        co = {a: c for a, c in co.items() if c}
        if co: rows.append((co, lo, hi, lab))
        elif (lo is not None and lo > 0) or (hi is not None and hi < 0): rows.append(({}, lo, hi, lab))
    for i, (t, chi) in enumerate(types):
        li = base + i
        row({**{mu[i, x]: 1 for x in S if (i, x) in mu}, li: -th2}, 0, 0, f'F1_{i}')
        row({**{lam[i, j]: 1 for j in js if (i, j) in lam}, li: -th2}, 0, 0, f'F2_{i}')
        ssum = sum(sig[k] for k in t)
        rhs = th2*chi + ssum - Q1*chi
        assert rhs.denominator == 1
        row({**{lam[i, j]: Q1*j + r for j in js if (i, j) in lam}, li: -int(rhs)}, 0, 0, f'F2m_{i}')
        rhs2 = th2*chi + Q1*(ssum - Q1*chi) + (L - chi - (ssum - Q1*chi))
        assert rhs2.denominator == 1
        row({**{mu[i, x]: x*th2 for x in S if (i, x) in mu}, li: -int(rhs2)}, 0, 0, f'F1m_{i}')
        for j in js:
            if (i, j) in lam:
                row({**{nu[i, x, j]: 1 for x in S if (i, x, j) in nu}, lam[i, j]: -Q1}, 0, 0, f'F3_{i}_{j}')
        for x in S:
            if (i, x) not in mu: continue
            B, B2, bj = info[i, x]
            row({**{nu[i, x, j]: 1 for j in bj}, mu[i, x]: -Q1}, 0, 0, f'F4_{i}_{x}')
            row({**{nu[i, x, j]: bj[j] for j in bj}, mu[i, x]: -B}, 0, 0, f'F5a_{i}_{x}')
            row({**{nu[i, x, j]: bj[j]**2 for j in bj}, mu[i, x]: -B2}, 0, 0, f'F5b_{i}_{x}')
    for x in S:
        row({**{mu[i, x]: 1 for i in range(len(types)) if (i, x) in mu}, idx[f'N{x}']: -(q*q + 1)*th2}, 0, 0, f'G6_{x}')
        row({**{mu[i, x]: 1 for i, (t, chi) in enumerate(types) if chi == 1 and (i, x) in mu}, idx[f'N{x}']: -x*th2}, 0, 0, f'G6L_{x}')
        for k in range(kmin, kmax + 1):
            co = {mu[i, x]: t.count(k) for i, (t, chi) in enumerate(types) if (i, x) in mu}
            coL = {mu[i, x]: t.count(k) for i, (t, chi) in enumerate(types) if chi == 1 and (i, x) in mu}
            if f'a{k}_{x}' in idx:
                row({**co, idx[f'a{k}_{x}']: -th2}, 0, 0, f'G8_{k}_{x}')
                row({**coL, idx[f'a{k}_{x}']: -(Q1*k - r + x)}, 0, 0, f'G8L_{k}_{x}')
            else:
                row(co, 0, 0, f'G8z_{k}_{x}')
        for j in js:
            co = {nu[i, x, j]: 1 for i in range(len(types)) if (i, x, j) in nu}
            row({**co, idx[f'e{x}_{j}']: -th2}, 0, 0, f'G10_{x}_{j}')
            coL = {nu[i, x, j]: 1 for i, (t, chi) in enumerate(types) if chi == 1 and (i, x, j) in nu}
            row({**coL, idx[f'e{x}_{j}']: -(Q1*j + r)}, 0, 0, f'G10L_{x}_{j}')
    for j in js:
        row({**{lam[i, j]: 1 for i in range(len(types)) if (i, j) in lam}, idx[f'M{j}']: -th2}, 0, 0, f'G7_{j}')
        row({**{lam[i, j]: 1 for i, (t, chi) in enumerate(types) if chi == 1 and (i, j) in lam}, idx[f'M{j}']: -(Q1*j + r)}, 0, 0, f'G7L_{j}')
        for k in range(kmin, kmax + 1):
            co = {lam[i, j]: t.count(k) for i, (t, chi) in enumerate(types) if (i, j) in lam}
            coL = {lam[i, j]: t.count(k) for i, (t, chi) in enumerate(types) if chi == 1 and (i, j) in lam}
            if f'b{k}_{j}' in idx:
                row({**co, idx[f'b{k}_{j}']: -Q1}, 0, 0, f'G9_{k}_{j}')
                row({**coL, idx[f'b{k}_{j}']: -(k + j)}, 0, 0, f'G9L_{k}_{j}')
            else:
                row(co, 0, 0, f'G9z_{k}_{j}')
    # point-plane-solid incidences g[k,j,x] (P in pi in T) with the flags (P, l, pi, T), P in l < pi < T
    th1 = (q**5 - 1)//(q - 1)
    for x in S:
        for j in js:
            for k in range(kmin, kmax + 1):
                if f'a{k}_{x}' not in idx or f'b{k}_{j}' not in idx: continue
                g = var(f'g{k}_{j}_{x}', th1*((q**4 - 1)*(q**3 - 1)//((q*q - 1)*(q - 1)))*Q1)   # point, plane through it, solid through the plane
                co = {nu[i, x, j]: t.count(k) for i, (t, chi) in enumerate(types) if (i, x, j) in nu}
                co[g] = -Q1; row(co, 0, 0, f'H1_{k}_{j}_{x}')
                co = {nu[i, x, j]: t.count(k) for i, (t, chi) in enumerate(types) if chi == 1 and (i, x, j) in nu}
                co[g] = -(k + j); row(co, 0, 0, f'H1L_{k}_{j}_{x}')
                idx[f'g{k}_{j}_{x}'] = g
        for k in range(kmin, kmax + 1):
            if f'a{k}_{x}' in idx:
                row({**{idx[f'g{k}_{j}_{x}']: 1 for j in js if f'g{k}_{j}_{x}' in idx}, idx[f'a{k}_{x}']: -th2}, 0, 0, f'H2_{k}_{x}')
    for k in range(kmin, kmax + 1):
        for j in js:
            if f'b{k}_{j}' in idx:
                row({**{idx[f'g{k}_{j}_{x}']: 1 for x in S if f'g{k}_{j}_{x}' in idx}, idx[f'b{k}_{j}']: -Q1}, 0, 0, f'H3_{k}_{j}')
    smx['vars'] = V; smx['rows'] = rows; smx['flag_counts'] = (len(mu), len(lam), len(nu))
    return smx
