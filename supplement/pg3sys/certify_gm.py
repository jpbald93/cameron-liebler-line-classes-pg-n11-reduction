#!/usr/bin/env python3
"""Exact Farkas certificates that the system Pi_q(x, n) of gmsys.build(q, x, n) has no real (hence no integer)
solution, for every residue n allowed by the modular equality.
For each n we look for a certificate supported on the smallest of the row sets  P1-P3,  P1-P4,  P1-P5  that has one
(SoPlex in exact rational mode on the subsystem); the multipliers are mapped back to the rows of the full system
gmsys.build(q, x, n) and verified there with system.check_farkas before the file is written.
usage: python3 certify_gm.py q x [x ...]   ->  certs/gm_q{q}_x{x}.json"""
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'code')); import _paths
import gmsys, soplex_cert, system

LEVELS = (('P1', 'P2', 'P3'), ('P1', 'P2', 'P3', 'P4'), ('P1', 'P2', 'P3', 'P4', 'P5'))

def certify(q, x, n):
    sm = gmsys.build(q, x, n, quad_aggregates=False)
    lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
    for lev in LEVELS:
        keep = [i for i, r in enumerate(sm['rows']) if gmsys.row_group(r[3]) in lev]
        sub = dict(sm, rows=[sm['rows'][i] for i in keep])
        st, y = soplex_cert.farkas(sub, lo, hi)
        if st == 'cert':
            y = {keep[i]: v for i, v in y.items() if v}
            ok, margin = system.check_farkas(sm, y); assert ok
            return sm, y
    return sm, None

if __name__ == '__main__':
    q = int(sys.argv[1]); os.makedirs(os.path.join(HERE, 'certs'), exist_ok=True)
    for x in map(int, sys.argv[2:]):
        out = {'q': q, 'x': x, 'residues': gmsys.residues(q, x), 'certs': {}}
        for n in out['residues']:
            t = time.time(); sm, y = certify(q, x, n)
            if y is None:
                print(f'q={q} x={x} n={n}: LP relaxation feasible, no certificate', flush=True)
                out['certs'][str(n)] = None; continue
            L = 1
            for v in y.values(): L = L*v.denominator//math.gcd(L, v.denominator)
            ints = {i: int(v*L) for i, v in y.items()}
            g = 0
            for v in ints.values(): g = math.gcd(g, v)
            ints = {i: v//g for i, v in ints.items()}
            bits = max(abs(v).bit_length() for v in ints.values())
            groups = sorted({gmsys.row_group(sm['rows'][i][3]) for i in ints})
            out['certs'][str(n)] = {'patterns': len(sm['patterns']), 'vars': len(sm['vars']), 'rows': len(sm['rows']),
                                    'support': len(ints), 'bits': bits, 'groups': groups,
                                    'y': {str(i): str(v) for i, v in sorted(ints.items())},
                                    'labels': {str(i): sm['rows'][i][3] for i in sorted(ints)}}
            print(f'q={q} x={x} n={n}: Farkas certificate on {len(ints)} of {len(sm["rows"])} rows ({",".join(groups)}), '
                  f'max {bits} bits, {len(sm["patterns"])} patterns ({time.time()-t:.1f}s)', flush=True)
        json.dump(out, open(os.path.join(HERE, 'certs', f'gm_q{q}_x{x}.json'), 'w'), indent=0)
