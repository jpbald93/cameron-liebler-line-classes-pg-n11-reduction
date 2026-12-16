#!/usr/bin/env python3
"""Negative controls for the line-flag certificates of Theorem 11.1: corrupted certificates must be rejected."""
import sys, os, json, gzip
from fractions import Fraction as F
import cert_flags, system
HERE = os.path.dirname(os.path.abspath(__file__))
d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'runs', 'q9', 'q9cond_30+36')
c = json.load(gzip.open(os.path.join(d, 'flags_0_299300.json.gz'), 'rt'))
smx = cert_flags.flag_system(c['mode'], c['r'], c['L'])
y = {int(i): F(v) for i, v in c['y'].items()}
print('original certificate valid:', system.check_farkas(smx, y)[0], flush=True)
k = max(y, key=lambda i: abs(y[i]))
y2 = dict(y); y2[k] = -y2[k]; print('largest multiplier negated -> rejected:', not system.check_farkas(smx, y2)[0], flush=True)
y3 = dict(y); del y3[k]; print('largest multiplier removed -> rejected:', not system.check_farkas(smx, y3)[0], flush=True)
y4 = {i: v*F(1, 2) if i == k else v for i, v in y.items()}; print('largest multiplier halved -> rejected:', not system.check_farkas(smx, y4)[0], flush=True)
sm2 = cert_flags.flag_system(c['mode'], c['r'], 298480)
ok_dims = len(sm2['rows']) > max(y)
print('certificate for |L|=299300 applied to |L|=298480 -> rejected:', (not ok_dims) or (not system.check_farkas(sm2, {i: v for i, v in y.items() if i < len(sm2['rows'])})[0]), flush=True)
