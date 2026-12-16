#!/usr/bin/env python3
"""Branch and bound with bound propagation and exact Farkas leaves.

A refutation tree node is a dict:
  {'prop': [[i, k, side, v], ...],  then exactly one of
   'empty': True | 'cert': {row: int multiplier} | 'var': j, 'split': s, 'le': node, 'ge': node}
'prop' lists bound changes applied in order: from row i (integer coefficients, lo <= a.x <= hi) and the current
bounds of the other variables, variable k gets the new lower ('L') or upper ('U') bound v; v must be implied
(activity argument and integer rounding).  check_node re-derives each step in exact integer arithmetic.
"""
import math, os, sys
import pipeline, exactlp, system

PRI = os.environ.get('BB3PRI', 'nN|M|a|e|b').split('|')


def fdiv(a, b):
    return a // b if b > 0 else (-a) // (-b)

def cdiv(a, b):
    return -((-a) // b) if b > 0 else -(a // (-b))


def implied(row, lo_b, hi_b, k):
    """Bounds on x_k implied by one row and the bounds of the other variables. Returns (newlo, newhi) or None."""
    coeffs, lo, hi, _ = row
    ak = coeffs[k]
    mn = 0; mx = 0          # activity of the other variables
    for j, a in coeffs.items():
        if j == k: continue
        if a > 0: mn += a*lo_b[j]; mx += a*hi_b[j]
        else: mn += a*hi_b[j]; mx += a*lo_b[j]
    # lo <= ak x + rest <= hi, rest in [mn, mx]  =>  lo - mx <= ak x <= hi - mn
    L = None if lo is None else lo - mx
    U = None if hi is None else hi - mn
    if ak > 0:
        nl = None if L is None else cdiv(L, ak); nh = None if U is None else fdiv(U, ak)
    else:
        nl = None if U is None else cdiv(U, ak); nh = None if L is None else fdiv(L, ak)
    return nl, nh


def propagate(sysm, lo_b, hi_b, max_passes=8, frac=1000):
    """Activity-based bound propagation (O(row length) per row visit).  Mutates lo_b/hi_b; returns (steps, empty).
    Only tightenings by at least max(1, width/1000) are recorded, so the number of steps stays small; skipping
    tightenings never affects validity."""
    rows = sysm['rows']; steps = []
    var_rows = sysm.get('_var_rows')
    if var_rows is None:
        var_rows = {}
        for i, (coeffs, _, _, _) in enumerate(rows):
            for j in coeffs: var_rows.setdefault(j, []).append(i)
        sysm['_var_rows'] = var_rows
    active = set(range(len(rows)))
    for _ in range(max_passes):
        if not active: break
        nxt = set()
        for i in sorted(active):
            coeffs, lo, hi, _ = rows[i]
            mn = 0; mx = 0
            for j, a in coeffs.items():
                if a > 0: mn += a*lo_b[j]; mx += a*hi_b[j]
                else: mn += a*hi_b[j]; mx += a*lo_b[j]
            for k, ak in coeffs.items():
                if ak > 0: own_mn, own_mx = ak*lo_b[k], ak*hi_b[k]
                else: own_mn, own_mx = ak*hi_b[k], ak*lo_b[k]
                rmn = mn - own_mn; rmx = mx - own_mx
                L = None if lo is None else lo - rmx
                U = None if hi is None else hi - rmn
                if ak > 0:
                    nl = None if L is None else cdiv(L, ak); nh = None if U is None else fdiv(U, ak)
                else:
                    nl = None if U is None else cdiv(U, ak); nh = None if L is None else fdiv(L, ak)
                width = hi_b[k] - lo_b[k]; thr = max(1, width // frac) if frac else 1
                changed = False
                if nl is not None and nl - lo_b[k] >= thr:
                    lo_b[k] = nl; steps.append([i, k, 'L', nl]); changed = True
                if nh is not None and hi_b[k] - nh >= thr:
                    hi_b[k] = nh; steps.append([i, k, 'U', nh]); changed = True
                if lo_b[k] > hi_b[k]:
                    return steps, True
                if changed:
                    # update this row's activity for the remaining variables
                    if ak > 0: n_mn, n_mx = ak*lo_b[k], ak*hi_b[k]
                    else: n_mn, n_mx = ak*hi_b[k], ak*lo_b[k]
                    mn += n_mn - own_mn; mx += n_mx - own_mx
                    for i2 in var_rows[k]:
                        if i2 != i: nxt.add(i2)
        active = nxt
    return steps, False


def refute(sysm, bounds, maxnodes=200000, stats=None):
    if stats is None: stats = {'nodes': 0, 'leaf_prop': 0, 'leaf_lp': 0, 'leaf_exact': 0}
    names = [v[0] for v in sysm['vars']]
    cls = [next((k for k, p in enumerate(PRI) if nm[0] in p), len(PRI)) for nm in names]

    def rec(lo_b, hi_b):
        stats['nodes'] += 1
        if stats['nodes'] > maxnodes: raise RuntimeError('node limit')
        lo_b = list(lo_b); hi_b = list(hi_b)
        steps, empty = propagate(sysm, lo_b, hi_b)
        node = {'prop': steps}
        if empty:
            stats['leaf_prop'] += 1; node['empty'] = True; return node
        sub = dict(sysm); sub['vars'] = [(nm, lo_b[j], hi_b[j]) for j, nm in enumerate(names)]
        h, scale, st = pipeline.lp_solve(sub, 0)
        if st == 'Infeasible':
            y = pipeline.leaf_cert(sub, h, scale)
            if y is not None:
                stats['leaf_lp'] += 1; node['cert'] = pipeline.int_cert(y); return node
        res, val = exactlp.certify_leaf(sub)
        if res == 'cert':
            stats['leaf_exact'] += 1; node['cert'] = pipeline.int_cert(val); return node
        if res == 'feasible': x = val
        elif st == 'Optimal': x = list(h.getSolution().col_value)
        else: raise RuntimeError('LP trouble ' + st)
        best = None
        for j, v in enumerate(x):
            f = v - math.floor(v)
            if 1e-7 < f < 1 - 1e-7 and lo_b[j] < hi_b[j]:
                key = (cls[j], -min(f, 1 - f))
                if best is None or key < best[0]: best = (key, j, v)
        if best is None:
            # integral LP point: check it exactly against the system
            xi = [round(v) for v in x]
            ok = all((lo is None or sum(c*xi[j] for j, c in co.items()) >= lo) and
                     (hi is None or sum(c*xi[j] for j, c in co.items()) <= hi) for co, lo, hi, _ in sysm['rows']) \
                 and all(lo_b[j] <= xi[j] <= hi_b[j] for j in range(len(xi)))
            raise RuntimeError('integral LP point' + (' (exact solution!)' if ok else ''))
        _, j, v = best; s = math.floor(v)
        h1 = list(hi_b); h1[j] = min(h1[j], s)
        l2 = list(lo_b); l2[j] = max(l2[j], s + 1)
        node.update({'var': j, 'split': s, 'le': rec(lo_b, h1), 'ge': rec(l2, hi_b)})
        return node

    lo0 = [b[0] for b in bounds]; hi0 = [b[1] for b in bounds]
    return rec(lo0, hi0), stats


def check_node(sysm, node, lo_b=None, hi_b=None):
    """Exact re-check of a tree produced by refute (independent of HiGHS)."""
    if lo_b is None:
        lo_b = [v[1] for v in sysm['vars']]; hi_b = [v[2] for v in sysm['vars']]
    lo_b = list(lo_b); hi_b = list(hi_b)
    rows = sysm['rows']
    for i, k, side, v in node.get('prop', []):
        nl, nh = implied(rows[i], lo_b, hi_b, k)
        if side == 'L':
            if nl is None or nl < v: return False
            lo_b[k] = max(lo_b[k], v)
        else:
            if nh is None or nh > v: return False
            hi_b[k] = min(hi_b[k], v)
    if 'empty' in node:
        return any(lo_b[j] > hi_b[j] for j in range(len(lo_b)))
    if 'cert' in node:
        sub = dict(sysm); sub['vars'] = [(nm, lo_b[j], hi_b[j]) for j, (nm, _, _) in enumerate(sysm['vars'])]
        from fractions import Fraction as F
        return system.check_farkas(sub, {int(i): F(v) for i, v in node['cert'].items()})[0]
    j, s = node['var'], node['split']
    h1 = list(hi_b); h1[j] = min(h1[j], s)
    l2 = list(lo_b); l2[j] = max(l2[j], s + 1)
    return check_node(sysm, node['le'], lo_b, h1) and check_node(sysm, node['ge'], l2, hi_b)
