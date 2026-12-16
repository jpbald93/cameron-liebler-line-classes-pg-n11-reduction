#!/usr/bin/env python3
"""Exact check of an OBBT + lattice certificate for system.build(q, mode, r, L):
python3 check_obbt.py q mode r L OUTBASE
  - every bound tightening in OUTBASE.obbt.json.gz carries a Farkas certificate, re-checked exactly (obbt.check_tightenings);
  - the reduced system (obbt.reduce) either has a violated constant row, or OUTBASE.obbt.latinf.json shows that its
    equations have no integer solution, or OUTBASE.obbt.ref.pkl passes lattice.check_reform and the certificate
    OUTBASE.obbt.vipr states only constraints implied by the reformulated reduced system (viprchk is run separately)."""
import sys, json, gzip, os, pickle
import export_lp, lattice, obbt, compare_lat

def check(q, mode, r, L, out, sm=None):
    """returns (kind, message); kind in {'row', 'Z', 'V'}; raises AssertionError on any failure."""
    sm = sm or export_lp.build(q, mode, r, L)
    c = json.load(gzip.open(out + '.obbt.json.gz', 'rt'))
    assert (c['q'], c['mode'], c['r'], c['L']) == (q, mode, r, L)
    T = obbt.deser(c['tight'])
    box = obbt.check_tightenings(sm, T); assert box is not None, 'a tightening certificate failed'
    lo, hi = box
    red, viol = obbt.reduce(sm, lo, hi)
    nfix = sum(1 for j in range(len(lo)) if lo[j] == hi[j])
    head = (f'{out}: q={q} {mode} r={r} |L|={L}: {len(T)} bound tightenings re-checked (Farkas, exact), '
            f'{nfix} of {len(lo)} unknowns fixed; ')
    if viol is not None:
        return 'row', head + f'tightened box violates row {viol}: INFEASIBLE'
    if os.path.exists(out + '.obbt.latinf.json'):
        u = {int(i): tuple(v) for i, v in json.load(open(out + '.obbt.latinf.json')).items()}
        assert lattice.check_lattice_infeasible(red, u)
        return 'Z', head + f'reduced equations have no integer solution ({len(u)} multipliers): INFEASIBLE'
    ref = lattice.load_ref(out + '.obbt.ref.pkl')
    ok, d = lattice.check_reform(red, ref); assert ok, d
    for j in range(len(red['vars'])):
        if not any(row[j] for row in ref['Q']): assert red['vars'][j][1] <= ref['x0'][j] <= red['vars'][j][2]
    lm = lattice.lam_model(red, ref)
    ver, nv, ni, m = compare_lat.compare_vipr(lm, d, out + '.obbt.vipr')
    return 'V', head + (f'reduced lattice d={d} (kernel basis, saturated); VIPR VER {ver}, {m} constraints all implied '
                        f'by the reformulated reduced system; RTP infeas')

if __name__ == '__main__':
    q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    print(check(q, mode, r, L, out)[1])
