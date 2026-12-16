#!/usr/bin/env python3
"""Branch and bound with exact leaves (ray certificate, else exact phase-1 basis dual); branching on the most
fractional unknown, aggregated counts first.  Returns a tree in the format checked by pipeline.check_tree."""
import math, os
import pipeline, exactlp

PRI = os.environ.get('BB2PRI', 'nN|M|a|e|b').split('|')

def refute2(sysm, bounds, maxnodes=5000, stats=None):
    if stats is None: stats = {'nodes': 0}
    names = [v[0] for v in sysm['vars']]
    cls = [next((k for k, p in enumerate(PRI) if nm[0] in p), len(PRI)) for nm in names]

    def rec(bounds):
        stats['nodes'] += 1
        if stats['nodes'] > maxnodes: raise RuntimeError('node limit')
        if any(lo > hi for lo, hi in bounds): return {'empty': True}
        sub = dict(sysm); sub['vars'] = [(nm, bounds[j][0], bounds[j][1]) for j, nm in enumerate(names)]
        h, scale, st = pipeline.lp_solve(sub, 0)
        if st == 'Infeasible':
            y = pipeline.leaf_cert(sub, h, scale)
            if y is not None: return {'cert': pipeline.int_cert(y)}
        res, val = exactlp.certify_leaf(sub)
        if res == 'cert': return {'cert': pipeline.int_cert(val)}
        if res == 'feasible': x = val
        elif st == 'Optimal': x = list(h.getSolution().col_value)
        else: raise RuntimeError('LP trouble')
        best = None
        for j, v in enumerate(x):
            f = v - math.floor(v)
            if 1e-7 < f < 1 - 1e-7 and bounds[j][0] < bounds[j][1]:
                key = (cls[j], -min(f, 1 - f))
                if best is None or key < best[0]: best = (key, j, v)
        if best is None: raise RuntimeError('integral LP point')
        _, j, v = best; s = math.floor(v)
        b1 = list(bounds); b1[j] = (bounds[j][0], min(bounds[j][1], s))
        b2 = list(bounds); b2[j] = (max(bounds[j][0], s + 1), bounds[j][1])
        return {'var': j, 'split': s, 'le': rec(b1), 'ge': rec(b2)}
    return rec(bounds), stats
