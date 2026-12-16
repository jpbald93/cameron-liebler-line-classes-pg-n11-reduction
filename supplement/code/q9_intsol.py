#!/usr/bin/env python3
"""Integer solutions of Sigma_9 (system.build, mode pg3sys) at open sizes, found by CP-SAT and checked row by row
in exact integer arithmetic.  Writes runs/q9_intsol.json."""
import json, sys, os
from ortools.sat.python import cp_model
import system, pg4_classify as pc
q = 9; X = pc.feasible_list(q, 'pg3sys'); out = {}
for arg in sys.argv[1:]:
    r, L = map(int, arg.split(','))
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    m = cp_model.CpModel(); xs = [m.NewIntVar(int(lo), int(hi), nm) for nm, lo, hi in sm['vars']]
    for co, lo, hi, _ in sm['rows']:
        e = sum(int(c)*xs[j] for j, c in co.items())
        if lo is not None: m.Add(e >= int(lo))
        if hi is not None: m.Add(e <= int(hi))
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 600; s.parameters.num_workers = 1
    st = s.Solve(m)
    if st not in (cp_model.FEASIBLE, cp_model.OPTIMAL): print(r, L, s.StatusName(st), flush=True); continue
    v = [s.Value(x) for x in xs]
    ok = all((lo is None or sum(c*v[j] for j, c in co.items()) >= lo) and (hi is None or sum(c*v[j] for j, c in co.items()) <= hi) for co, lo, hi, _ in sm['rows'])
    ok = ok and all(lo <= v[j] <= hi for j, (_, lo, hi) in enumerate(sm['vars']))
    sol = {sm['vars'][j][0]: v[j] for j in range(len(v)) if v[j]}
    out[f'{r},{L}'] = {'exact_check': ok, 'solution': sol}
    print(r, L, 'exact row check:', ok, {k: x for k, x in sol.items() if k[0] in 'nNM'}, flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'q9', 'q9_intsol.json'), 'w'), indent=1)
