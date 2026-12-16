#!/usr/bin/env python3
"""Independent exact re-check of the PG(3,q) certificates: python3 check_gm.py certs/gm_q8_x*.json
For each file: the residues are recomputed from the modular equality; for every residue n the system
gmsys.build(q, x, n) is rebuilt and the stored integer multipliers are checked with system.check_farkas
(exact rational arithmetic).  Prints one line per (x, n) and a verdict."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'code')); import _paths
from fractions import Fraction as F
import gmsys, system
allok = True
refuted = []; open_ = []
for fn in sys.argv[1:]:
    c = json.load(open(fn)); q, x = c['q'], c['x']
    R = gmsys.residues(q, x); assert R == c['residues'], (R, c['residues'])
    for n in R:
        d = c['certs'].get(str(n))
        sm = gmsys.build(q, x, n, quad_aggregates=False)
        if d is None:
            open_.append((q, x, n)); print(f'q={q} x={x} n={n}: no certificate (not refuted)'); continue
        y = {int(i): F(v) for i, v in d['y'].items()}
        labels_ok = all(sm['rows'][int(i)][3] == lab for i, lab in d['labels'].items())
        ok, margin = system.check_farkas(sm, y)
        ok = ok and labels_ok
        allok &= ok
        if ok: refuted.append((q, x, n))
        groups = sorted({gmsys.row_group(sm['rows'][i][3]) for i in y})
        print(f'q={q} x={x} n={n}: {len(sm["patterns"])} patterns, {len(sm["rows"])} rows; Farkas certificate on '
              f'{len(y)} rows ({",".join(groups)}): {"VALID" if ok else "INVALID"}')
print('refuted (q, x, n):', refuted)
if open_: print('not refuted (q, x, n):', open_)
print('VERDICT:', 'all certificates valid' if allok else 'SOME CERTIFICATE INVALID')
