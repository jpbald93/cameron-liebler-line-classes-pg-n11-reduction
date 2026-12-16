#!/usr/bin/env python3
"""LP relaxation of system.build(...) with HiGHS; on infeasibility extract a Farkas ray and verify it exactly."""
import numpy as np, highspy, json
from fractions import Fraction as F
import system

INF = highspy.kHighsInf


def lp(sysm):
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    V = sysm['vars']
    h.addVars(len(V), np.array([float(v[1]) for v in V]), np.array([float(v[2]) for v in V]))
    scale = []
    for coeffs, lo, hi, _ in sysm['rows']:
        mx = max([abs(c) for c in coeffs.values()] + [1])
        e = mx.bit_length()            # scale by an exact power of two
        s = F(1, 2**e)
        scale.append(s)
        idx = np.array(list(coeffs.keys()), dtype=np.int32)
        val = np.array([float(F(c)*s) for c in coeffs.values()])
        L = -INF if lo is None else float(F(lo)*s)
        U = INF if hi is None else float(F(hi)*s)
        h.addRow(L, U, len(idx), idx, val)
    return h, scale


def certify(sysm):
    lab = system.trivially_infeasible(sysm)
    if lab is not None:
        return 'INFEASIBLE', {'trivial': lab}
    h, scale = lp(sysm)
    h.run()
    st = h.modelStatusToString(h.getModelStatus())
    if st != 'Infeasible':
        return st, None
    _s, ok, ray = h.getDualRay()
    if not ok:
        return 'Infeasible(no ray)', None
    ray = list(ray)
    for sign in (1, -1):
        y = {i: sign*F(v)*scale[i] for i, v in enumerate(ray) if v != 0.0}
        good, margin = system.check_farkas(sysm, y)
        if good:
            return 'INFEASIBLE', {'y': y, 'margin': margin}
    # second attempt: drop tiny multipliers
    mx = max(abs(v) for v in ray)
    for tol in (1e-12, 1e-10, 1e-8):
        for sign in (1, -1):
            y = {i: sign*F(v)*scale[i] for i, v in enumerate(ray) if abs(v) > tol*mx}
            good, margin = system.check_farkas(sysm, y)
            if good:
                return 'INFEASIBLE', {'y': y, 'margin': margin}
    return 'Infeasible(cert failed)', None


def cert_to_json(sysm, cert):
    """Integer certificate: common denominator; rows identified by index and label."""
    if 'trivial' in cert:
        return {'trivial_row': cert['trivial']}
    y = cert['y']; D = 1
    for v in y.values(): D = D*v.denominator//__import__('math').gcd(D, v.denominator)
    return {'multipliers': {str(i): str(int(v*D)) for i, v in y.items()}, 'labels': {str(i): sysm['rows'][i][3] for i in y}}
