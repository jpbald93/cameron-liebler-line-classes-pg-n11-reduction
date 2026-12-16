#!/usr/bin/env python3
"""Rows using Marshall's theorem [Mar26]: PG(3,9) has no set of type (2,5) with respect to lines.

Let T be a solid and suppose every point of T has index a or b (a < b).  For a line l of T with t points of
index a, the line condition gives a*t + b*(q+1-t) in {r, r+q}.  If the admissible values of t (line_types_ok)
form a subset of {2,5} (resp. {5,8}), the index-a points (resp. index-b points) of T form a set meeting every
line of T in 2 or 5 points.  A set meeting every line of PG(3,q) in the same number m of points has m in {0,q+1},
so both values occur and the set is of type (2,5): impossible by [Mar26].  Hence every solid contains a point
whose index is not in {a,b}; summed over the solids of parameter x:  sum_{k not in {a,b}} a[k,x] >= N_x.
Only pairs (a,b) for which the admissible values lie in {2,5} or {5,8} are used."""
import itertools

def line_types_ok(q, r, a, b):
    return sorted(q + 1 - beta for beta in range(q + 2) if a*(q + 1 - beta) + b*beta in (r, r + q))

def marshall_pairs(q, r, ks):
    out = []
    for a, b in itertools.combinations(sorted(ks), 2):
        t = set(line_types_ok(q, r, a, b))
        if t and (t <= {2, 5} or t <= {5, 8}): out.append((a, b))
    return out

def extend(smx):
    q, r = smx['q'], smx['r']
    assert q == 9, 'Marshall rows are for q = 9 only'
    idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}; rows = list(smx['rows']); pairs_used = {}
    for x in smx['S']:
        ks = sorted(int(nm[1:].split('_')[0]) for nm in idx if nm.startswith('a') and nm.endswith(f'_{x}'))
        prs = marshall_pairs(q, r, ks); pairs_used[x] = prs
        for a, b in prs:
            co = {idx[f'a{k}_{x}']: 1 for k in ks if k not in (a, b)}; co[idx[f'N{x}']] = -1
            rows.append((co, 0, None, f'M3_{x}_{a}_{b}'))
    out = dict(smx); out['rows'] = rows; out['marshall_pairs'] = pairs_used
    return out

if __name__ == '__main__':
    for r in range(10):
        print(r, marshall_pairs(9, r, range(-4, 8)), [line_types_ok(9, r, a, b) for a, b in marshall_pairs(9, r, range(-4, 8))])
