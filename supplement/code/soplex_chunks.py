#!/usr/bin/env python3
"""Solve the line-flag LP of a pair with SoPlex in chunks of at most T seconds, keeping the basis between chunks
(--writebas/--readbas), so that a restart of the machine loses at most one chunk.
Stage 'float': floating-point solve until SoPlex reports a status.  Stage 'exact': rational solve from the last basis
(-Y prints the exact dual Farkas multipliers); the certificate is then checked with system.check_farkas on the full system.
usage: python3 soplex_chunks.py r L WORKDIR [T]"""
import sys, os, re, subprocess, json, gzip, math, time
from fractions import Fraction as F
import flagcert, soplex_cert, system
SOPLEX = soplex_cert.SOPLEX
q = 11; r, L = int(sys.argv[1]), int(sys.argv[2]); wd = sys.argv[3]; T = int(sys.argv[4]) if len(sys.argv) > 4 else 1200
os.makedirs(wd, exist_ok=True); b = f'{wd}/r{r}_L{L}'
smx = flagcert.flag_system(q, r, L)
if not os.path.exists(b + '.lp'):
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    soplex_cert.write_lp(smx, lo, hi, b + '.lp.tmp'); os.replace(b + '.lp.tmp', b + '.lp')
def run(mode):
    args = [SOPLEX, '--readmode=1', f'--solvemode={2 if mode == "exact" else 0}', '-s0', f'-t{T}', '-v3', f'--writebas={b}.bas.tmp']
    if mode == 'exact': args += ['-f0', '-o0', '-Y']
    if os.path.exists(b + '.bas'): args.append(f'--readbas={b}.bas')
    t0 = time.time()
    out = subprocess.run(args + [b + '.lp'], capture_output=True, text=True).stdout
    if os.path.exists(b + '.bas.tmp') and os.path.getsize(b + '.bas.tmp') > 0: os.replace(b + '.bas.tmp', b + '.bas')
    m = re.search(r'SoPlex status\s*:\s*(.*)', out); st = m.group(1).strip() if m else '?'
    open(f'{b}.{mode}.log', 'a').write(f'--- chunk {time.time()-t0:.0f}s status {st}\n' + out[-3000:])
    return st, out
for it in range(50):
    if os.path.exists(b + '.cert.json.gz') or os.path.exists(b + '.feasible'): break
    stage = 'exact' if os.path.exists(b + '.float_done') else 'float'
    st, out = run(stage)
    print(r, L, stage, st, flush=True)
    if 'time limit' in st: continue
    if stage == 'float':
        open(b + '.float_done', 'w').write(st); continue
    if 'optimal' in st:
        open(b + '.feasible', 'w').write(st); break
    if 'infeasible' in st:
        y = {int(mm.group(1)): F(mm.group(2)) for mm in re.finditer(r'^c(\d+)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M)}
        for sg in (1, -1):
            yy = {i: sg*v for i, v in y.items() if v}
            ok, margin = system.check_farkas(smx, yy)
            if ok: break
        if not ok: print('exact Farkas check FAILED', flush=True); break
        D = 1
        for v in yy.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in yy.items()}; g = 0
        for v in yi.values(): g = math.gcd(g, v)
        yi = {i: v//g for i, v in yi.items()}
        json.dump({'q': q, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(smx['vars']), 'rows': len(smx['rows']),
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(b + '.cert.json.gz', 'wt'))
        print(r, L, 'CERTIFICATE', len(yi), 'rows', max(abs(v).bit_length() for v in yi.values()), 'bits', flush=True)
        break
    print('unexpected status', st, flush=True); break
