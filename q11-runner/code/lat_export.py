#!/usr/bin/env python3
"""Lattice reformulation of system.build(q, mode, r, L): writes OUT.lp (problem in lam) and OUT.ref.pkl (x0, Q), or,
if the equations have no integer solution at all, OUT.latinf.json (u with A^T u integral and b.u not integral).
usage: python3 lat_export.py q mode r L OUT"""
import sys, json, pickle
import export_lp, lattice, bb3, lam_lp
q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
sm = export_lp.build(q, mode, r, L)
lo = [v[1] for v in sm['vars']]; hi = [v[2] for v in sm['vars']]
plo, phi = list(lo), list(hi); bb3.propagate(sm, plo, phi, max_passes=100000, frac=0)   # only used for LLL weights
ref = lattice.reform(sm, weights=[max(1, phi[j]-plo[j]) for j in range(len(lo))])
if 'lattice_infeasible' in ref:
    u = ref['lattice_infeasible']
    assert lattice.check_lattice_infeasible(sm, u)
    json.dump({'q': q, 'mode': mode, 'r': r, 'L': L, 'u': {str(i): [p, d] for i, (p, d) in sorted(u.items())},
               'labels': {str(i): sm['rows'][i][3] for i in u}}, open(out + '.latinf.json', 'w'), indent=0)
    print('lattice-infeasible: equations have no integer solution; certificate with', len(u), 'rows'); sys.exit(2)
assert 'rational_infeasible' not in ref
ref = lattice.center(sm, ref, plo, phi)
ok = lattice.check_reform(sm, ref); print('check_reform', ok); assert ok[0]
lm = lattice.lam_model(sm, ref)
lam_lp.write(lm, out + '.lp', f'q={q} mode={mode} r={r} L={L} lattice reformulation d={len(ref["Q"])}')
pickle.dump(ref, open(out + '.ref.pkl', 'wb'))
