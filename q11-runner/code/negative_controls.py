#!/usr/bin/env python3
"""Negative controls for the exact checks: python3 negative_controls.py VIPRCHK CERT(.opt) r L
(a) perturb one multiplier of the last 'lin' derivation -> viprchk must fail;
(b) add 1 to the right-hand side of the first non-bound constraint of the certificate's problem -> compare_cert must fail."""
import sys, subprocess, tempfile, os
chk, cert, r, L = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
lines = open(cert).read().split('\n')
der = max(i for i, l in enumerate(lines) if '{ lin' in l)
t = lines[der].split(); k = t.index('lin'); t[k + 3] = t[k + 3] + '1'
a = lines.copy(); a[der] = ' '.join(t)
con = next(i for i, l in enumerate(lines) if l.startswith('CON'))
j = next(i for i in range(con + 1, len(lines)) if int(lines[i].split()[3]) > 1)
t = lines[j].split(); t[2] = str(int(t[2]) + 1)
b = lines.copy(); b[j] = ' '.join(t)
with tempfile.TemporaryDirectory() as d:
    fa, fb = os.path.join(d, 'a.vipr'), os.path.join(d, 'b.vipr')
    open(fa, 'w').write('\n'.join(a)); open(fb, 'w').write('\n'.join(b))
    out = subprocess.run([chk, fa], capture_output=True, text=True).stdout
    ra = 'Successfully verified' not in out
    rb = subprocess.run([sys.executable, 'compare_cert.py', '8', 'gm', r, L, fb], capture_output=True, text=True).returncode != 0
print(f'(a) perturbed multiplier rejected by viprchk: {ra}; (b) perturbed constraint rejected by compare_cert: {rb}')
