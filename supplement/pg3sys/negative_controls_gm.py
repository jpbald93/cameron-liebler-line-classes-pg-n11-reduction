#!/usr/bin/env python3
"""Negative controls for the PG(3,q) certificates: corrupted certificates must be rejected, and the certificates
must not refute the systems of parameters for which classes exist."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'code')); import _paths
from fractions import Fraction as F
import gmsys, system
c = json.load(open(os.path.join(HERE, 'certs', 'gm_q8_x20.json')))
d = c['certs']['1']; y = {int(i): F(v) for i, v in d['y'].items()}
sm = gmsys.build(8, 20, 1, quad_aggregates=False)
print('original certificate valid:', system.check_farkas(sm, y)[0])
k = max(y, key=lambda i: abs(y[i])); y2 = dict(y); y2[k] = -y2[k]
print('largest multiplier negated -> rejected:', not system.check_farkas(sm, y2)[0])
y2 = dict(y); y2[k] = y2[k] / 2
print('largest multiplier halved -> rejected:', not system.check_farkas(sm, y2)[0])
y3 = dict(y); del y3[k]
print('largest multiplier removed -> rejected:', not system.check_farkas(sm, y3)[0])
# a certificate for x = 20 applied to a system of a parameter where classes exist (x = 27, any residue) must fail
for n in gmsys.residues(8, 27):
    sm27 = gmsys.build(8, 27, n, quad_aggregates=False)
    yy = {i: v for i, v in y.items() if i < len(sm27['rows'])}
    print(f'x=20 certificate on the x=27 (n={n}) system -> rejected:', not system.check_farkas(sm27, yy)[0])
