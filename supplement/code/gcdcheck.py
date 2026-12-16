import sys, math, time
import reduce_flags
r, L = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
A, red, keep, dead, (lbase, block, brows, bvars) = reduce_flags.reduce(r, L)
bad = []
for co, lo, hi, lab in red['rows']:
    g = 0
    for c in co.values(): g = math.gcd(g, int(c))
    lo2 = None if lo is None else -((-lo)//g)*g
    if lo is not None and hi is not None and lo2 > hi: bad.append((lab, g, lo, hi))
print('rows with no multiple of gcd in [lo,hi]:', len(bad), bad[:10], f'{time.time()-t0:.0f}s')
