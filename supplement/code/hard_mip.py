#!/usr/bin/env python3
"""Integer-infeasibility checks for the sizes not refuted by the LP relaxation: CP-SAT (exact integer
arithmetic) and, as independent cross-checks, SCIP and HiGHS (floating-point MIP), all on system.build."""
import sys, time, json, numpy as np, highspy
from fractions import Fraction as F
import pg4_classify as pc, system
from ortools.linear_solver import pywraplp

def scip(sm, tl):
    s = pywraplp.Solver.CreateSolver('SCIP'); s.SetTimeLimit(int(tl*1000))
    xs = [s.IntVar(lo, hi, nm) for nm, lo, hi in sm['vars']]
    for coeffs, lo, hi, lab in sm['rows']:
        mx = max([abs(c) for c in coeffs.values()] + [1]); sc = F(1, 2**mx.bit_length())
        L = -s.infinity() if lo is None else float(lo*sc); U = s.infinity() if hi is None else float(hi*sc)
        ct = s.Constraint(L, U)
        for j, c in coeffs.items(): ct.SetCoefficient(xs[j], float(c*sc))
    st = s.Solve()
    return {0: 'OPTIMAL', 1: 'FEASIBLE', 2: 'INFEASIBLE', 3: 'UNBOUNDED', 4: 'ABNORMAL', 6: 'NOT_SOLVED'}.get(st, str(st))

def highs_mip(sm, tl):
    import certify
    h, scale = certify.lp(sm)
    h.changeColsIntegrality(len(sm['vars']), np.arange(len(sm['vars']), dtype=np.int32),
                            np.array([highspy.HighsVarType.kInteger]*len(sm['vars'])))
    h.setOptionValue('time_limit', float(tl)); h.run()
    return h.modelStatusToString(h.getModelStatus())

q = int(sys.argv[1]); mode = sys.argv[2]; r = int(sys.argv[3]); Ls = [int(a) for a in sys.argv[4:]]
X = pc.feasible_list(q, mode)
S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
kmin, kmax = pc.krange(q, r, S); triv = pc.trivial_sizes(q, r)
for L in Ls:
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
    m, xs = system.to_cpsat(sm)
    dropped = len(sm['rows']) - len(m.Proto().constraints)
    out = {'q': q, 'mode': mode, 'r': r, 'L': L, 'forced': L in triv, 'rows': len(sm['rows']), 'cpsat_dropped_rows': dropped}
    for name, fn in [('cpsat', lambda: system.solve_cpsat(sm, tl=900, workers=1)[0]), ('scip', lambda: scip(sm, 900)), ('highs_mip', lambda: highs_mip(sm, 900))]:
        t = time.time(); out[name] = fn(); out[name + '_s'] = round(time.time() - t, 1)
    print(json.dumps(out), flush=True)
