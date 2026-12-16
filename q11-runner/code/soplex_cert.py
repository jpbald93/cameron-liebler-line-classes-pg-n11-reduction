#!/usr/bin/env python3
"""Exact Farkas certificate for the LP relaxation of a box-restricted system via SoPlex exact rational solve.
farkas(sysm, lo, hi) -> ('cert', y) with system.check_farkas verified, ('feasible', None), or ('fail', msg)."""
import subprocess, tempfile, os, re
from fractions import Fraction as F
import system
SOPLEX = os.environ.get('SOPLEX', '/tmp/soplex/build/bin/soplex')

def write_lp(sm, lo, hi, fn):
    def term(c, j): return f'{"+" if c > 0 else "-"} {abs(c)} v{j}'
    with open(fn, 'w') as f:
        f.write('Minimize\n obj: 0 v0\nSubject To\n')
        for i, (coeffs, rlo, rhi, lab) in enumerate(sm['rows']):
            lhs = ' '.join(term(c, j) for j, c in sorted(coeffs.items()))
            if rlo is not None and rhi is not None and rlo == rhi: f.write(f' c{i}: {lhs} = {rlo}\n')
            elif rlo is not None and rhi is not None: f.write(f' c{i}: {rlo} <= {lhs} <= {rhi}\n')
            elif rlo is not None: f.write(f' c{i}: {lhs} >= {rlo}\n')
            elif rhi is not None: f.write(f' c{i}: {lhs} <= {rhi}\n')
        f.write('Bounds\n')
        for j in range(len(sm['vars'])): f.write(f' {lo[j]} <= v{j} <= {hi[j]}\n')
        f.write('End\n')

def farkas(sm, lo, hi, tl=300):
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, 'p.lp'); write_lp(sm, lo, hi, fn)
        pr = subprocess.run([SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', f'-t{tl}', '-Y', '-v3', fn],
                             capture_output=True, text=True)
        out = pr.stdout
        if 'infeasible' not in out or pr.returncode != 0:
            try:
                open(f'/tmp/soplex_fail_{os.getpid()}.log', 'w').write(
                    f'RC={pr.returncode}\n' + out + '\n---STDERR---\n' + pr.stderr)
            except OSError:
                pass
    if re.search(r'SoPlex status\s*:\s*problem is solved \[optimal\]', out): return 'feasible', None
    if 'infeasible' not in out: return f'fail_rc{pr.returncode}', out[-1000:]
    y = {}
    for m in re.finditer(r'^c(\d+)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
        y[int(m.group(1))] = F(m.group(2))
    sub = dict(sm, vars=[(nm, lo[j], hi[j]) for j, (nm, _, _) in enumerate(sm['vars'])])
    for sign in (1, -1):
        yy = {i: sign*v for i, v in y.items()}
        if yy and system.check_farkas(sub, yy)[0]: return 'cert', yy
    return 'fail_check', out[-1000:]
