#!/usr/bin/env python3
"""As soplex_cert.farkas, but the LP and the SoPlex output are kept in files (for watching long solves)."""
import subprocess, os, re
from fractions import Fraction as F
import system, soplex_cert

DROP = ('sol3', 'sol4', 'pl3', 'loc3')   # third and fourth moment rows (coefficients up to 1e9); dropping rows relaxes the system

def farkas(sm, lo, hi, tag, tl=30000, extra=()):
    if os.environ.get('DROP_HIGH'):
        keep = [i for i, rw in enumerate(sm['rows']) if not rw[3].startswith(DROP)]
        st, y = farkas_plain(dict(sm, rows=[sm['rows'][i] for i in keep]), lo, hi, tag + '_drop', tl, extra)
        if st != 'cert': return st, y
        y = {keep[i]: v for i, v in y.items()}
        sub = dict(sm, vars=[(nm, lo[j], hi[j]) for j, (nm, _, _) in enumerate(sm['vars'])])
        assert system.check_farkas(sub, y)[0]
        return st, y
    return farkas_plain(sm, lo, hi, tag, tl, extra)

def farkas_plain(sm, lo, hi, tag, tl=30000, extra=()):
    os.makedirs('runs/lp', exist_ok=True)
    fn, log = f'runs/lp/{tag}.lp', f'runs/lp/{tag}.log'
    soplex_cert.write_lp(sm, lo, hi, fn)
    import time
    variants = [v.split() for v in os.environ.get('SPXLIST', '').split(';')] if os.environ.get('SPXLIST') else [list(extra)]
    for vi, ex in enumerate(variants):
        with open(log, 'w') as f:
            p = subprocess.Popen([soplex_cert.SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', f'-t{tl}', '-Y', '-v4', *ex, fn], stdout=f, stderr=subprocess.STDOUT)
            trouble = False
            while p.poll() is None:
                time.sleep(10)
                if vi < len(variants) - 1 and 'Numerical troubles' in open(log).read():
                    p.kill(); p.wait(); trouble = True; break
        print('soplex variant', ex, 'numerical trouble' if trouble else 'finished', flush=True)
        if not trouble: break
    out = open(log).read()
    if re.search(r'SoPlex status\s*:\s*problem is solved \[optimal\]', out): return 'feasible', None
    if 'infeasible' not in out: return 'fail', out[-2000:]
    y = {}
    for m in re.finditer(r'^c(\d+)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
        y[int(m.group(1))] = F(m.group(2))
    sub = dict(sm, vars=[(nm, lo[j], hi[j]) for j, (nm, _, _) in enumerate(sm['vars'])])
    for sign in (1, -1):
        yy = {i: sign*v for i, v in y.items()}
        if yy and system.check_farkas(sub, yy)[0]: return 'cert', yy
    return 'fail', out[-3000:]
