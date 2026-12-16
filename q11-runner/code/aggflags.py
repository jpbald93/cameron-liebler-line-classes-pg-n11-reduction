#!/usr/bin/env python3
"""Aggregated line-flag system: the flags nu[t,x,j] are summed over groups of line types with the same local
structure.  For a line type t let km = min t, alpha = t - km, and g(t) = (km, max alpha, sum alpha, sum alpha^2, chi).
All quantities in the rows F3, F4, F5a, F5b of a line type (the admissible x and j, the beta_j, B and B2) depend only on
g(t).  Summing these rows over the line types of a group gives rows in the new unknowns nu_g[x,j] = sum_{t in g}
nu[t,x,j]; the rows G10, G10L only involve sums over all t.  So the aggregated system is implied by the line-flag system,
and a Farkas certificate for it lifts to one for the line-flag system: each original row of a group gets the
multiplier of its group row (lift()).
build(q, r, L) -> (smx, agg, groupmap)"""
import collections
import flagcert

AGG_PREFIX = ('F3_', 'F4_', 'F5a_', 'F5b_', 'G10_', 'G10L_')

def build(q, r, L, smx=None):
    if smx is None: smx = flagcert.flag_system(q, r, L)
    types = smx['line_types']
    key = {}
    for i, (t, chi) in enumerate(types):
        km = min(t); al = [k - km for k in t]
        key[i] = (km, max(al), sum(al), sum(a*a for a in al), chi)
    gid = {}; groups = collections.defaultdict(list)
    for i in range(len(types)):
        if key[i] not in gid: gid[key[i]] = len(gid)
        groups[gid[key[i]]].append(i)
    V = smx['vars']; isnu = [nm.startswith('nu') for nm, _, _ in V]
    # new variable list: all non-nu variables (same order), then nu_g[x,j]
    newidx = {}; nv = []
    for j, (nm, lo, hi) in enumerate(V):
        if not isnu[j]: newidx[j] = len(nv); nv.append((nm, lo, hi))
    gvar = {}
    nu_of = {}                                   # original nu index -> (g, x, j)
    for j, (nm, lo, hi) in enumerate(V):
        if isnu[j]:
            i, x, jj = map(int, nm[2:].split('_')); g = gid[key[i]]
            nu_of[j] = (g, x, jj)
            if (g, x, jj) not in gvar:
                gvar[(g, x, jj)] = len(nv); nv.append((f'nug{g}_{x}_{jj}', 0, hi*len(groups[g])))
    rows = []; groupmap = {}                     # new row index -> list of original row indices
    agg = collections.OrderedDict()              # (kind, g, a) -> (coeffs, lo, hi, members)
    for ri, (co, lo, hi, lab) in enumerate(smx['rows']):
        if not lab.startswith(AGG_PREFIX):
            if any(isnu[j] for j in co): raise ValueError(lab)
            groupmap[len(rows)] = [ri]
            rows.append(({newidx[j]: c for j, c in co.items()}, lo, hi, lab)); continue
        kind = lab.split('_')[0]
        if kind in ('G10', 'G10L'):
            nco = {}
            for j, c in co.items():
                v = gvar[nu_of[j]] if isnu[j] else newidx[j]
                # nu[t,x,j] -> nu_g[x,j]: the members of a group all have the same coefficient, which nu_g takes once
                assert nco.get(v, c) == c; nco[v] = c
            groupmap[len(rows)] = [ri]
            rows.append((dict(nco), lo, hi, lab)); continue
        parts = lab.split('_'); i = int(parts[1]); g = gid[key[i]]
        k_ = (kind, g, parts[2])
        if k_ not in agg: agg[k_] = [{}, {}, None, []]
        a = agg[k_]
        mine = frozenset(nu_of[j] for j in co if isnu[j])
        if a[2] is None: a[2] = mine
        assert a[2] == mine, ('group rows differ', lab)
        for j, c in co.items():
            if isnu[j]:
                v = gvar[nu_of[j]]                          # summed row: nu_g appears once, with the common coefficient
                assert a[1].get(v, c) == c; a[1][v] = c
            else:
                v = newidx[j]; a[0][v] = a[0].get(v, 0) + c  # mu, lam of different line types are different unknowns
        assert lo == hi == 0
        a[3].append(ri)
    for (kind, g, s), (co, conu, hi, members) in agg.items():
        co = {**{j: c for j, c in co.items() if c}, **conu}
        groupmap[len(rows)] = members
        rows.append((co, 0, 0, f'{kind}g_{g}_{s}'))
    out = {'vars': nv, 'rows': rows, 'q': smx['q'], 'r': smx['r'], 'L': smx['L'], 'S': smx['S']}
    return smx, out, groupmap

def lift(groupmap, y):
    """multipliers of the aggregated rows -> multipliers of the rows of the line-flag system"""
    yy = {}
    for ri, v in y.items():
        for o in groupmap[ri]: yy[o] = yy.get(o, 0) + v
    return {i: v for i, v in yy.items() if v}

if __name__ == '__main__':
    import sys, time
    t0 = time.time(); smx, agg, gm = build(11, int(sys.argv[1]), int(sys.argv[2]))
    print('flag system', len(smx['vars']), len(smx['rows']), '-> aggregated', len(agg['vars']), len(agg['rows']), f'{time.time()-t0:.0f}s')
