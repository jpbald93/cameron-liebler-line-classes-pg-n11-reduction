#!/usr/bin/env python3
"""Exact Farkas certificates for the line-flag system (system.build + lines_ext2.extend without the H rows) of
PG(4,9) for a given mode, residue and size.  usage: python3 cert_flags.py MODE OUTDIR r,L [r,L ...]"""
import sys, os, json, gzip, math, time
import os as _os
import pg4_classify as pc, system, lines_ext2, soplex_cert, bounds_ext
q = 9
def flag_system(mode, r, L, with_bounds=None):
    if with_bounds is None: with_bounds = _os.environ.get('WITH_BOUNDS') == '1'
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    smx = lines_ext2.extend(sm); smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
    if with_bounds: smx = bounds_ext.extend(smx)
    return smx
if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for arg in sys.argv[3:]:
        r, L = map(int, arg.split(','))
        t = time.time(); smx = flag_system(mode, r, L)
        lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
        st, y = soplex_cert.farkas(smx, lo, hi, tl=5000)
        if st != 'cert': print(mode, r, L, 'NO CERTIFICATE:', st, flush=True); continue
        D = 1
        for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in y.items() if v}
        g = 0
        for v in yi.values(): g = math.gcd(g, v)
        yi = {i: v//g for i, v in yi.items()}
        bits = max(abs(v).bit_length() for v in yi.values())
        json.dump({'mode': mode, 'r': r, 'L': L, 'with_bounds': _os.environ.get('WITH_BOUNDS') == '1', 'vars': len(smx['vars']), 'rows': len(smx['rows']),
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(f'{out}/flags_{r}_{L}.json.gz', 'wt'))
        print(mode, r, L, 'certificate', len(yi), 'rows', bits, 'bits', round(time.time() - t, 1), flush=True)
