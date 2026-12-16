import subprocess, tempfile, os, re
from fractions import Fraction as F
import soplex_cert
def primal(sm, lo, hi, tl=1800, obj=None):
    """exact primal solution (dict var-index -> Fraction) or None; obj: optional dict var-index -> coefficient to minimise"""
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, 'p.lp'); soplex_cert.write_lp(sm, lo, hi, fn)
        if obj:
            s = open(fn).read()
            terms = ' '.join(f'{"+" if c > 0 else "-"} {abs(c)} v{j}' for j, c in obj.items())
            s = s.replace(' obj: 0 v0', ' obj: ' + terms, 1); open(fn, 'w').write(s)
        out = subprocess.run([soplex_cert.SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', f'-t{tl}', '-X', '-v3', fn],
                             capture_output=True, text=True).stdout
    if 'optimal' not in out: return None
    x = {}
    for m in re.finditer(r'^v(\d+)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
        x[int(m.group(1))] = F(m.group(2))
    return x
