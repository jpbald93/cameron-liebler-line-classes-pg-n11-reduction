#!/usr/bin/env python3
"""Negative controls for the certificates of the lattice step: each corruption must be rejected.
usage: python3 negative_controls_lat.py /path/to/viprchk"""
import sys, json, gzip, pickle, subprocess, tempfile, os, copy
RUNS = 'runs' if os.path.isdir('runs/lat') else '../runs'
from fractions import Fraction as F
import export_lp, obbt, lattice, compare_lat
chk = sys.argv[1]
q, mode, r, L = 8, 'gm+13', 0, 128115
b = f'{RUNS}/lat/q{q}_{mode}_r{r}_L{L}'
sm = export_lp.build(q, mode, r, L)
T = obbt.deser(json.load(gzip.open(b + '.obbt.json.gz', 'rt'))['tight'])
# 1. a changed multiplier in a bound-tightening certificate
T2 = copy.deepcopy(T); T2[0][3] = {i: -v for i, v in T2[0][3].items()}
print('tightening certificate with negated multipliers rejected:', obbt.check_tightenings(sm, T2) is None)
T2 = copy.deepcopy(T); k = max(T2[0][3], key=lambda i: abs(T2[0][3][i])); del T2[0][3][k]
print('tightening certificate with its largest multiplier removed rejected:', obbt.check_tightenings(sm, T2) is None)
# 2. a tightening claimed one unit further
T3 = copy.deepcopy(T); T3[0][2] = T3[0][2] - 1 if T3[0][1] == 'U' else T3[0][2] + 1
print('tightening one unit too far rejected:', obbt.check_tightenings(sm, T3) is None)
lo, hi = obbt.check_tightenings(sm, T); red, _ = obbt.reduce(sm, lo, hi)
ref = lattice.load_ref(b + '.obbt.ref.pkl')
# 3. lattice basis: a non-saturated basis (one row doubled) and a wrong particular solution
ref2 = copy.deepcopy(ref); ref2['Q'][0] = [2*v for v in ref2['Q'][0]]
print('non-saturated lattice basis rejected:', not lattice.check_reform(red, ref2)[0])
ref3 = copy.deepcopy(ref); j = next(j for j in range(len(ref3['x0'])) if any(row[j] for row in ref3['Q'])); ref3['x0'][j] += 1
print('wrong particular solution rejected:', not lattice.check_reform(red, ref3)[0])
# 4. a VIPR certificate whose stated problem has one bound loosened, and one with a changed multiplier
lines = open(b + '.obbt.vipr').read().split('\n')
i = next(k for k, l in enumerate(lines) if l.startswith('c') and ' G ' in l)
parts = lines[i].split(); parts[2] = str(F(parts[2]) + 1); bad = lines[:i] + [' '.join(parts)] + lines[i+1:]
with tempfile.NamedTemporaryFile('w', suffix='.vipr', delete=False) as f: f.write('\n'.join(bad)); fn = f.name
lm = lattice.lam_model(red, ref)
try:
    compare_lat.compare_vipr(lm, len(ref['Q']), fn); ok = False
except AssertionError: ok = True
print('certificate stating a bound one unit tighter rejected by compare_lat:', ok)
i = next(k for k, l in enumerate(lines) if '{ lin' in l)
parts = lines[i].split(); j = parts.index('lin') + 3; parts[j] = str(F(parts[j]) * 2)
bad = lines[:i] + [' '.join(parts)] + lines[i+1:]
with open(fn, 'w') as f: f.write('\n'.join(bad))
out = subprocess.run([chk, fn], capture_output=True, text=True).stdout
print('certificate with a changed multiplier rejected by viprchk:', 'Successfully verified' not in out)
os.unlink(fn)
# 5. lattice-infeasibility certificate with a changed entry
c = json.load(open(f'{RUNS}/lat/q7_modular_r2_L66900.latinf.json')); sm7 = export_lp.build(7, 'modular', 2, 66900)
u = {int(i): tuple(v) for i, v in c['u'].items()}; k = next(iter(u)); u[k] = (u[k][0] + 1, u[k][1])
print('lattice-infeasibility certificate with one entry changed rejected:', not lattice.check_lattice_infeasible(sm7, u))
