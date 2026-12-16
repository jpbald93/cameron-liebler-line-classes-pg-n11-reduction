#!/usr/bin/env python3
"""Quick floating-point SCIP (pyscipopt, default settings) feasibility check of system.build for given pairs.
usage: python3 fscip_check.py q mode tl r:L [r:L ...]"""
import sys, time, json
from fractions import Fraction as F
import pyscipopt as ps
import export_lp, system
q, mode, tl = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
for arg in sys.argv[4:]:
    r, L = map(int, arg.split(':'))
    sm = export_lp.build(q, mode, r, L)
    m = ps.Model(); m.hideOutput(); m.setParam('limits/time', tl)
    xs = [m.addVar(name=nm, vtype='I', lb=lo, ub=hi) for nm, lo, hi in sm['vars']]
    for coeffs, lo, hi, lab in sm['rows']:
        mx = max([abs(c) for c in coeffs.values()] + [1]); s = F(1, 2**mx.bit_length())
        e = ps.quicksum(float(c*s)*xs[j] for j, c in coeffs.items())
        if lo is not None and hi is not None and lo == hi: m.addCons(e == float(lo*s))
        else:
            if lo is not None: m.addCons(e >= float(lo*s))
            if hi is not None: m.addCons(e <= float(hi*s))
    t = time.time(); m.optimize(); st = m.getStatus()
    sol = None
    if st in ('optimal', 'feasible', 'bestsollimit'):
        s_ = m.getBestSol(); sol = {nm: round(s_[x]) for (nm, _, _), x in zip(sm['vars'], xs) if nm[0] in 'nNM' and round(s_[x])}
    print(json.dumps({'r': r, 'L': L, 'status': st, 'nodes': m.getNNodes(), 'sec': round(time.time()-t, 1), 'sol': sol}), flush=True)
