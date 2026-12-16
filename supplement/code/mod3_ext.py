#!/usr/bin/env python3
"""Rows from the index sums modulo 3 (q = 9) combined with Marshall's theorem [Mar26].

Since q = 9 = 0 (mod 3), the line condition sum_{P in l} k_P = r + 9 chi gives sum_{P in l} k_P = r (mod 3) for every line.
Let R = {k : k = r (mod 3)} and B = {P : k_P not in R}.  Then w_P = k_P - r (mod 3) satisfies sum_{P in l} w_P = 0 (mod 3)
for every line l (there are q+1 = 10 = 1 (mod 3) points on a line), and B is the support of w.  So no line meets B in
exactly one point.  In a solid T meeting B, the 91 lines of T through a point P of B each contain a further point of B,
so |B cap T| >= 92.
For a Marshall pair (a, b) with a, b in R (marshall_ext): a solid T missing B has all indices in R, so by [Mar26] it has
a point with index in R minus {a, b}.  Hence for each solid:  |B cap T|/92 + #(points of T with index in R minus {a,b}) >= 1,
and summing over the solids with parameter x:
      sum_{k not in R} a[k,x] + 92 * sum_{k in R, k not in {a,b}} a[k,x] >= 92 N_x .
Pairs not contained in R keep the rows of marshall_ext."""
import marshall_ext

def extend(smx):
    q, r = smx['q'], smx['r']
    assert q == 9
    th2 = q*q + q + 1
    idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}; rows = list(smx['rows']); used = {}
    for x in smx['S']:
        ks = sorted(int(nm[1:].split('_')[0]) for nm in idx if nm.startswith('a') and nm.endswith(f'_{x}'))
        prs = marshall_ext.marshall_pairs(q, r, ks); used[x] = prs
        for a, b in prs:
            if (a - r) % 3 == 0 and (b - r) % 3 == 0:
                co = {idx[f'a{k}_{x}']: (1 if (k - r) % 3 else th2 + 1) for k in ks if k not in (a, b)}; co[idx[f'N{x}']] = -(th2 + 1)
                rows.append((co, 0, None, f'M3R_{x}_{a}_{b}'))
            else:
                co = {idx[f'a{k}_{x}']: 1 for k in ks if k not in (a, b)}; co[idx[f'N{x}']] = -1
                rows.append((co, 0, None, f'M3_{x}_{a}_{b}'))
    out = dict(smx); out['rows'] = rows; out['marshall_pairs'] = used
    return out
