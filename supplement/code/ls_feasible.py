#!/usr/bin/env python3
"""Proposition 5.3: exact rational solution of the line-solid subsystem of the line-flag system at (r, L).
SoPlex (exact rational mode) writes a primal solution; we check every row of the subsystem and every bound exactly
and save the solution (non-zero entries) to ../runs/flags/ls_solution_r_L.json.gz."""
import sys, re, os, json, gzip, subprocess, tempfile, time
from fractions import Fraction as F
import flagcert, soplex_cert
q = 11; r, L = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
smx = flagcert.flag_system(q, r, L)
drop = ('F2', 'F2m', 'F3', 'G7', 'G7L', 'G9', 'G9L', 'G9z', 'F4', 'F5a', 'F5b', 'G10', 'G10L')
S = [i for i, rw in enumerate(smx['rows']) if rw[0] and not any(re.match(d + r'(_|\d|$)', rw[3]) for d in drop)]
used = sorted({j for i in S for j in smx['rows'][i][0]}); pos = {j: k for k, j in enumerate(used)}
sub = {'vars': [smx['vars'][j] for j in used],
       'rows': [({pos[j]: c for j, c in smx['rows'][i][0].items()}, smx['rows'][i][1], smx['rows'][i][2], smx['rows'][i][3]) for i in S]}
lo = [v[1] for v in sub['vars']]; hi = [v[2] for v in sub['vars']]
with tempfile.TemporaryDirectory() as d:
    fn = os.path.join(d, 'p.lp'); soplex_cert.write_lp(sub, lo, hi, fn); sol = os.path.join(d, 'x.sol')
    out = subprocess.run([soplex_cert.SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', '-t5000', f'-X={sol}', fn],
                         capture_output=True, text=True).stdout
    x = [F(0)]*len(used)
    if os.path.exists(sol):
        for line in open(sol):
            m = re.match(r'^v(\d+)\s+(-?\d+(?:/\d+)?)\s*$', line.strip())
            if m: x[int(m.group(1))] = F(m.group(2))
st = re.search(r'SoPlex status\s*:\s*(.*)', out); st = st.group(1) if st else '?'
okb = all(lo[k] <= x[k] <= hi[k] for k in range(len(used)))
okr = all((l is None or sum(c*x[j] for j, c in co.items()) >= l) and (h is None or sum(c*x[j] for j, c in co.items()) <= h)
          for co, l, h, _ in sub['rows'])
print(f'q={q} r={r} L={L}: subsystem {len(S)} rows, {len(used)} unknowns; SoPlex: {st}; exact check: bounds {okb}, rows {okr}; '
      f'non-zero entries {sum(1 for v in x if v)}; {time.time()-t0:.0f}s', flush=True)
json.dump({'q': q, 'r': r, 'L': L, 'rows': [smx['rows'][i][3] for i in S][:0], 'x': {smx['vars'][used[k]][0]: str(x[k]) for k in range(len(used)) if x[k]}},
          gzip.open(f'../runs/flags/ls_solution_{r}_{L}.json.gz', 'wt'))
