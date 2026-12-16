#!/usr/bin/env python3
"""Re-check Proposition 5.1: the saved rational vector (runs/flags/ls_solution_r_L.json.gz) satisfies, exactly, every
row of the line-solid subsystem of the line-flag system (Sigma_11, line types, line-solid pairs; all rows of
lines_ext2.extend except those with plane-flag unknowns and except the H rows) and every bound; unknowns not listed are 0."""
import sys, re, json, gzip
from fractions import Fraction as F
import flagcert
fn = sys.argv[1]; d = json.load(gzip.open(fn, 'rt')); q, r, L = d['q'], d['r'], d['L']
smx = flagcert.flag_system(q, r, L)
drop = ('F2', 'F2m', 'F3', 'G7', 'G7L', 'G9', 'G9L', 'G9z', 'F4', 'F5a', 'F5b', 'G10', 'G10L')
S = [i for i, rw in enumerate(smx['rows']) if rw[0] and not any(re.match(t + r'(_|\d|$)', rw[3]) for t in drop)]
names = {nm: j for j, (nm, _, _) in enumerate(smx['vars'])}
assert set(d['x']) <= set(names)
x = {names[nm]: F(v) for nm, v in d['x'].items()}
used = {j for i in S for j in smx['rows'][i][0]}
okb = all(smx['vars'][j][1] <= x.get(j, 0) <= smx['vars'][j][2] for j in used)
okr = all((l is None or sum(c*x.get(j, 0) for j, c in co.items()) >= l) and (h is None or sum(c*x.get(j, 0) for j, c in co.items()) <= h)
          for co, l, h, _ in (smx['rows'][i] for i in S))
groups = sorted({re.match(r'[A-Za-z\-]+', smx['rows'][i][3]).group(0) for i in S})
print(f'q={q} r={r} |L|={L}: {len(S)} rows ({", ".join(groups)}), {len(used)} unknowns; bounds {okb}; rows {okr}')
print('VERDICT: line-solid subsystem has a non-negative rational solution' if okb and okr else 'VERDICT: FAILED')
