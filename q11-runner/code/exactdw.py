#!/usr/bin/env python3
"""Exact Farkas certificate for the line-flag system after floating-point Dantzig-Wolfe (dwfull.py, EXACT=0).

1. Exact restricted master (SoPlex, rational): linking rows of the line-flag system, base unknowns with their bounds,
   the generated block columns (block points rounded to rationals; they only serve to find multipliers), and
   artificial slacks of cost 1.  Its optimal dual y_link (exact) has phase-1 value > 0.
2. Exact pricing: for every line type t, the block LP  min s  s.t. (A_b^T u)_j + s [j = l_t] >= c_j  (c = linking part of
   A^T y_link), u free, s >= -1, solved by SoPlex in rational arithmetic.  If s <= 0 for all t, the multipliers
   (y_link, -u) form a Farkas certificate: every block unknown gets z_j <= 0.  Otherwise the blocks with s > 0 get an exact
   column (primal of their pricing LP) and step 1 is repeated.
3. The certificate is checked with system.check_farkas on the full line-flag system and saved in cert_flags format.
usage: python3 exactdw.py OUTDIR r,L [r,L ...]"""
import sys, os, re, json, gzip, math, time, pickle, subprocess, tempfile, collections
from fractions import Fraction as F
import dwfull, soplex_cert, system

SOP = soplex_cert.SOPLEX

def fr(v):
    v = F(v); return f'{v.numerator}/{v.denominator}' if v.denominator != 1 else str(v.numerator)

def soplex(lines, extra, tl=3000):
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, 'p.lp'); open(fn, 'w').write('\n'.join(lines) + '\n')
        return subprocess.run([SOP, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', f'-t{tl}'] + extra + [fn],
                              capture_output=True, text=True).stdout

def exact_master(A, block, lrows, cols):
    """cols: list of dict var->Fraction (block points).  Returns (status, value, {row: dual})"""
    base = sorted({j for ri in lrows for j in A['rows'][ri][0] if j not in block})
    # columns only steer the master towards good multipliers, so each column (its linking coefficients) is scaled
    # and rounded to integers; this keeps the rational LP small.  Validity rests on the exact checks below.
    colco = []
    for x in cols:
        acc = collections.defaultdict(float)
        for j, v in x.items():
            for ri in lin[j]: acc[ri] += A['rows'][ri][0][j]*float(v)
        mx = max((abs(v) for v in acc.values()), default=0)
        if mx == 0: continue
        colco.append({ri: int(round(v*1e6/mx)) for ri, v in acc.items() if round(v*1e6/mx)})
    byrow = collections.defaultdict(list)
    for c, acc in enumerate(colco):
        for ri, v in acc.items():
            if v: byrow[ri].append((c, v))
    lines = ['Minimize', ' obj: ' + ' + '.join(f'p{k} + q{k}' for k in range(len(lrows))), 'Subject To']
    for k, ri in enumerate(lrows):
        co, lo, hi, _ = A['rows'][ri]
        terms = [f'{"+" if c > 0 else "-"} {abs(c)} v{j}' for j, c in co.items() if j not in block]
        terms += [f'{"+" if v > 0 else "-"} {abs(v)} w{c}' for c, v in byrow[ri]]
        terms += [f'+ 1 p{k}', f'- 1 q{k}']
        lhs = ' '.join(terms)
        if lo is not None and hi is not None and lo == hi: lines.append(f' m{k}: {lhs} = {lo}')
        else:
            if lo is not None: lines.append(f' m{k}g: {lhs} >= {lo}')
            if hi is not None: lines.append(f' m{k}l: {lhs} <= {hi}')
    lines.append('Bounds')
    lines += [f' {A["vars"][j][1]} <= v{j} <= {A["vars"][j][2]}' for j in base]
    lines.append('End')
    bas = os.environ.get('MASTER_BASIS')
    extra = ['-Y'] + ([f'--writebas={bas}.tmp'] if bas else []) + ([f'--readbas={bas}'] if bas and os.path.exists(bas) else [])
    out = soplex(lines, extra)
    if bas and os.path.exists(bas + '.tmp'): os.replace(bas + '.tmp', bas)
    st = re.search(r'SoPlex status\s*:\s*(.*)', out); st = st.group(1) if st else '?'
    if 'optimal' not in st: return st, None, None
    val = F(re.search(r'Objective value\s*:\s*(\S+)', out).group(1)) if re.search(r'Objective value\s*:\s*(\S+)', out) else None
    duals = collections.defaultdict(F)
    for mm in re.finditer(r'^m(\d+)[gl]?\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
        duals[lrows[int(mm.group(1))]] += F(mm.group(2))
    return st, val, dict(duals)

def block_lp(A, rows, vars_, lv, zlink, want_primal=False):
    lines = ['Minimize', ' obj: s', 'Subject To']
    names = {}
    for j in vars_:
        terms = []
        for ri in rows:
            c = A['rows'][ri][0].get(j)
            if c: terms.append(f'{"+" if c > 0 else "-"} {abs(c)} u{ri}')
        if j == lv: terms.append('+ 1 s')
        c = zlink.get(j, F(0))
        if not terms:
            if c > 0: return None
            continue
        lines.append(f' c{j}: ' + ' '.join(terms) + f' >= {fr(c)}')
    lines.append('Bounds'); lines += [f' u{ri} free' for ri in rows] + [' -1 <= s <= 1000000000', 'End']
    out = soplex(lines, ['-X'] + (['-Y'] if want_primal else []), tl=120)
    if not re.search(r'problem is solved \[optimal\]', out): return None
    u = {}; s = F(0)
    for mm in re.finditer(r'^(u\d+|s)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
        if mm.group(1) == 's': s = F(mm.group(2))
        else: u[int(mm.group(1)[1:])] = F(mm.group(2))
    x = None
    if want_primal:      # the duals of the constraints c_j are a maximising block point (l_t = 1)
        x = {}
        for mm in re.finditer(r'^c(\d+)\s+(-?\d+(?:/\d+)?)\s*$', out, re.M):
            v = F(mm.group(2))
            if v: x[int(mm.group(1))] = abs(v)
    return u, s, x

def certify(r, L, out, maxrounds=40):
    t0 = time.time()
    st_ = pickle.load(gzip.open(f'{out}/dwstate_{r}_{L}.pkl.gz', 'rb'))
    A, lbase, block, brows, lrows, bvars = dwfull.setup(r, L)
    global lin
    lin = collections.defaultdict(list)
    for ri in lrows:
        for j in A['rows'][ri][0]:
            if j in block: lin[j].append(ri)
    cols = st_['cols']
    os.environ.pop('MASTER_BASIS', None)
    print(f'r={r} L={L}: float phase-1 {st_["phase1"]:.4g}, {len(cols)} columns, setup {time.time()-t0:.0f}s', flush=True)
    import numpy as np
    live = [b for b in sorted(bvars) if dwfull.block_feasible(A, b, brows, bvars, lbase)]
    packs = [dwfull.Pack(A, live[i:i+40], brows, bvars, lbase) for i in range(0, len(live), 40)]
    print(f'  live line types {len(live)}, {time.time()-t0:.0f}s', flush=True)
    def float_pricing(zlink, tol):
        new = 0; best = 0.0
        for p in packs:
            c = np.array([float(zlink.get(j, 0)) for j in p.vars])
            if not c.any(): continue
            x = p.price(c)
            if x is None: continue
            for b in p.blocks:
                a, e = p.slices[b]; v = float(c[a:e] @ x[a:e])
                if v > tol:
                    cols.append({p.vars[a + q_]: float(x[a + q_]) for q_ in range(e - a) if x[a + q_] > 1e-12}); new += 1
                    best = max(best, v)
        return new, best
    for rnd in range(maxrounds):
        st, val, ylink = exact_master(A, block, lrows, cols)
        print(f'  round {rnd}: exact master {st}, phase-1 value {float(val) if val is not None else None}, {time.time()-t0:.0f}s', flush=True)
        if ylink is None or val is None or val <= 0: return {'result': 'exact master: ' + str(st) + ' value ' + str(val)}
        for sgn in (1, -1):
            y = {i: sgn*v for i, v in ylink.items() if v}
            zlink = collections.defaultdict(F)
            for i, v in y.items():
                for j, c in A['rows'][i][0].items():
                    if j in block: zlink[j] += v*c
            if sgn == 1:
                new, best = float_pricing(zlink, 1e-9*max(1.0, float(val)))
                print(f'    float pricing on the exact duals: {new} columns, max price {best:.3g}, {time.time()-t0:.0f}s', flush=True)
                if new: break                    # re-solve the exact master first
            elif sgn == -1:
                continue
            # quick test of the sign: the linking part must give LB - UB > 0 on the base unknowns
            yb = {}; bad = []; fails = 0
            for b in sorted(bvars):
                if not any(zlink.get(j, 0) > 0 for j in bvars[b]): continue      # u = 0, s = -1 works
                res = block_lp(A, brows[b], bvars[b], lbase + b, zlink, want_primal=False)
                if res is None: fails += 1; continue
                u, s, _ = res
                if s > 0: bad.append(b)
                for ri, v in u.items(): yb[ri] = yb.get(ri, 0) - v
            yy = {**y, **{i: v for i, v in yb.items() if v}}
            ok, margin = system.check_farkas(A, yy)
            print(f'    sign {sgn}: blocks with s > 0: {len(bad)}, failed {fails}; exact check {ok}, margin '
                  f'{float(margin) if margin is not None else None}, {time.time()-t0:.0f}s', flush=True)
            if ok:
                D = 1
                for v in yy.values(): D = D*v.denominator//math.gcd(D, v.denominator)
                yi = {i: int(v*D) for i, v in yy.items()}; gg = 0
                for v in yi.values(): gg = math.gcd(gg, v)
                yi = {i: v//gg for i, v in yi.items()}
                json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(A['vars']), 'rows': len(A['rows']),
                           'method': 'line-flag system; Dantzig-Wolfe by line type; exact master and exact block duals (SoPlex)',
                           'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): A['rows'][i][3] for i in sorted(yi)}},
                          gzip.open(f'{out}/flags_{r}_{L}.json.gz', 'wt'))
                return {'result': 'certificate', 'rows': len(yi), 'bits': max(abs(v).bit_length() for v in yi.values()), 't': round(time.time()-t0)}
            if sgn == 1 and bad:
                # exact columns for the blocks with positive reduced cost
                for b in bad:
                    res = block_lp(A, brows[b], bvars[b], lbase + b, zlink, want_primal=True)
                    if res and res[2]: cols.append(res[2])
    return {'result': 'no certificate after rounds'}

if __name__ == '__main__':
    out = sys.argv[1]
    for arg in sys.argv[2:]:
        r, L = map(int, arg.split(','))
        if os.path.exists(f'{out}/flags_{r}_{L}.json.gz'): continue
        res = certify(r, L, out)
        print(r, L, res, flush=True)
        open(f'{out}/exact_summary.txt', 'a').write(f'{r} {L} {json.dumps(res)}\n')
