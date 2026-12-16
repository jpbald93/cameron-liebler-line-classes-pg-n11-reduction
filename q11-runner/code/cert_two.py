#!/usr/bin/env python3
"""Two-index reduction certificates (Section 11, Theorem 11.3).
For residue r and a pair of indices {a, b}, a Farkas certificate that the line-flag system with the bounds (6) and the
extra row  sum_{k not in {a,b}} n_k >= 10  has no non-negative real solution.  Then at most 9 points have an index
outside {a, b}; since a point lies on theta_3 = 820 of the theta_4 = 7381 solids and 9*820 < 7381, some solid T
contains only points of index a or b, and the index sums on the lines of T force the points of one index to form a
set of type (2,5) of T = PG(3,9) (checked in check_two below).
usage: python3 cert_two.py MODE OUTDIR r,L,a,b [...]"""
import sys, os, json, gzip, math, time
import cert_flags, soplex_cert, system
LIMIT = 10
def two_system(mode, r, L, a, b):
    smx = cert_flags.flag_system(mode, r, L, with_bounds=True)
    idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}
    co = {idx[nm]: 1 for nm, lo, hi in smx['vars'] if nm.startswith('n') and nm[1:].lstrip('-').isdigit() and int(nm[1:]) not in (a, b) and hi > 0}
    smx['rows'] = smx['rows'] + [(co, LIMIT, None, f'two_{a}_{b}')]
    return smx
def line_types_ok(q, r, a, b):
    """all ways a line can have only indices a, b: numbers beta of index-b points with a(q+1-beta) + b beta in {r, r+q};
    returns the set of possible numbers of index-a points per line"""
    return sorted(q + 1 - beta for beta in range(q + 2) if a*(q + 1 - beta) + b*beta in (r, r + q))
if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for arg in sys.argv[3:]:
        r, L, a, b = map(int, arg.split(','))
        print(mode, r, L, 'index-a points per line if only indices a, b occur:', line_types_ok(9, r, a, b), flush=True)
        t = time.time(); smx = two_system(mode, r, L, a, b)
        lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
        st, y = soplex_cert.farkas(smx, lo, hi, tl=5000)
        if st != 'cert': print(mode, r, L, a, b, 'NO CERTIFICATE:', st, round(time.time() - t), flush=True); continue
        D = 1
        for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in y.items() if v}
        g = 0
        for v in yi.values(): g = math.gcd(g, v)
        yi = {i: v//g for i, v in yi.items()}
        json.dump({'mode': mode, 'r': r, 'L': L, 'a': a, 'b': b, 'limit': LIMIT, 'with_bounds': True,
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(f'{out}/two_{r}_{L}.json.gz', 'wt'))
        print(mode, r, L, a, b, 'certificate', len(yi), 'rows', max(abs(v).bit_length() for v in yi.values()), 'bits', round(time.time() - t, 1), flush=True)
