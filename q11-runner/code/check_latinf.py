#!/usr/bin/env python3
"""Exact check of a lattice-infeasibility certificate: usage python3 check_latinf.py cert.latinf.json"""
import sys, json
import export_lp, lattice
c = json.load(open(sys.argv[1]))
sm = export_lp.build(c['q'], c['mode'], c['r'], c['L'])
u = {int(i): tuple(v) for i, v in c['u'].items()}
ok = lattice.check_lattice_infeasible(sm, u)
print(f"{sys.argv[1]}: q={c['q']} {c['mode']} r={c['r']} |L|={c['L']}: {len(u)} multipliers on equations; "
      f"A^T u integral and b.u non-integral: {ok}")
assert ok
