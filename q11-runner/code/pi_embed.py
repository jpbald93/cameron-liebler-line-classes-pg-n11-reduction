#!/usr/bin/env python3
"""Embed the PG(3,q) system Pi_q(x, nu) of every non-trivial solid type into the line-flag system.

Every solid T with parameter x carries the class L cap Line(T) of PG(3,q), with residue nu = (x - r) mod (q+1); its
counts satisfy Pi_q(x, nu) (Lemma 7.5).  Summing over the N_x solids of parameter x, the aggregated counts satisfy the
homogenised system (right-hand sides times N_x).  Links:
  points of in-solid degree u = (q+1)k - r + x   <->  a[k,x];   planes of degree w = (q+1)j + r  <->  e[x,j];
  lines with pattern tau = (alpha, beta, chi) in solids of type x  <->  line type t = alpha + k_min with
  k_min = (B + r - x + chi)/(q+1), B = sum beta:   sum_{tau -> t} z = mu[t,x],
  sum_{tau -> t} kappa_tau(w) z = nu[t,x,j]  (kappa_tau(w) = number of planes of degree w through the line)."""
import sys
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pg3sys'))
import gmsys

def extend(smx, xs=None):
    q, r = smx['q'], smx['r']; Q1 = q + 1
    V = list(smx['vars']); rows = list(smx['rows']); idx = {nm: i for i, (nm, _, _) in enumerate(V)}
    types = smx['line_types']; tindex = {(t, chi): i for i, (t, chi) in enumerate(types)}
    triv = {0, 1, 2, q*q - 1, q*q, q*q + 1}; th4 = (q**5 - 1)//(q - 1)
    info = {}
    for x in smx['S']:
        if x in triv or (xs is not None and x not in xs): continue
        nu = (x - r) % Q1
        s3 = gmsys.build(q, x, nu, quad_aggregates=False)
        Nx = idx[f'N{x}']; base = len(V)
        for nm, lo, hi in s3['vars']:
            V.append((f'P{x}:{nm}', 0, hi*th4))
        for co, lo, hi, lab in s3['rows']:
            row = {base + j: c for j, c in co.items()}
            if lo: row[Nx] = row.get(Nx, 0) - lo
            if row: rows.append((row, 0, 0, f'Pi{x}:{lab}'))
        # links
        for j3, (nm, _, _) in enumerate(s3['vars']):
            if nm[0] == 'n':
                u = nm[1]; k, rem = divmod(u + r - x, Q1)
                tgt = f'a{k}_{x}'
                rows.append(({base + j3: 1, idx[tgt]: -1} if (rem == 0 and tgt in idx) else {base + j3: 1}, 0, 0, f'Plink{x}:{nm}'))
            elif nm[0] == 'm':
                w = nm[1]; j, rem = divmod(w - r, Q1)
                tgt = f'e{x}_{j}'
                rows.append(({base + j3: 1, idx[tgt]: -1} if (rem == 0 and tgt in idx) else {base + j3: 1}, 0, 0, f'Plink{x}:{nm}'))
        # pattern <-> line type coupling
        zcol = {nm[1]: base + j3 for j3, (nm, _, _) in enumerate(s3['vars']) if nm[0] == 'z'}
        groups = {}
        for zi, (al, be, chi) in enumerate(s3['patterns']):
            B = sum(be); A = sum(al); km, rem = divmod(B + r - x + chi, Q1)
            t = tuple(sorted(a + km for a in al))
            i = tindex.get((t, chi)) if rem == 0 else None
            if i is None or f'mu{i}_{x}' not in idx:
                rows.append(({zcol[zi]: 1}, 0, 0, f'Pz0_{x}_{zi}')); continue
            groups.setdefault(i, []).append((zi, al, be, chi, A))
        for i, (t, chi) in enumerate(types):
            mu = idx.get(f'mu{i}_{x}')
            if mu is None: continue
            lst = groups.get(i, [])
            rows.append(({**{zcol[z[0]]: 1 for z in lst}, mu: -1}, 0, 0, f'Pmu_{x}_{i}'))
            js = sorted({int(nm.split('_')[-1]) for nm in idx if nm.startswith(f'nu{i}_{x}_')})
            allj = set(js)
            for zi, al, be, ch, A in lst:
                for b in be:
                    w = ch + A + Q1*b; j, rem = divmod(w - r, Q1)
                    allj.add(j if rem == 0 else None)
            for j in allj:
                co = {}
                for zi, al, be, ch, A in lst:
                    c = sum(1 for b in be if ch + A + Q1*b == Q1*j + r) if j is not None else 0
                    if c: co[zcol[zi]] = co.get(zcol[zi], 0) + c
                tgt = f'nu{i}_{x}_{j}'
                if tgt in idx: co[idx[tgt]] = -1
                if co: rows.append((co, 0, 0, f'Pnu_{x}_{i}_{j}'))
        info[x] = (nu, len(s3['vars']), len(s3['patterns']))
    out = dict(smx); out['vars'] = V; out['rows'] = rows; out['pi_embed'] = info
    return out
