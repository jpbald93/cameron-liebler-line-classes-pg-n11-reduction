#!/usr/bin/env python3
"""Dantzig-Wolfe column generation for the line-flag system of CL8, Sec. 11 (lines_ext2 without the H rows), with
one block per line type t: unknowns l_t, mu[t,x], lam[t,j], nu[t,x,j] and the homogeneous rows F1, F1m, F2, F2m, F3,
F4, F5a, F5b of t.  All other rows (Sigma_11 and the aggregate rows G6-G10, lines) are linking rows.
Master (phase 1, floating point): base unknowns + one column per generated block point (l_t = 1) + artificials.
Pricing: blocks are packed (several line types per LP, each with its own normalisation l_t = 1; the LP separates).
If the phase-1 optimum stays positive with no column pricing out, an exact Farkas certificate is assembled:
linking multipliers from the master duals (rationalised), block multipliers from exact block dual LPs (SoPlex), and
the whole certificate is checked with system.check_farkas on the line-flag system.
If the phase-1 optimum reaches 0, the LP relaxation is feasible (floating point; guidance).
usage: python3 dwfull.py OUTDIR r,L [maxit]"""
import sys, os, re, json, gzip, math, time, collections, subprocess, tempfile
from fractions import Fraction as F
import numpy as np, highspy
import flagcert, system, soplex_cert

INF = highspy.kHighsInf

def setup(r, L):
    smx = flagcert.flag_system(11, r, L)
    types = smx['line_types']; V = smx['vars']
    lbase = next(j for j, (nm, _, _) in enumerate(V) if nm.startswith('l') and nm[1] in '01' and '_' in nm)
    block = {}
    for j, (nm, _, _) in enumerate(V):
        if lbase <= j < lbase + len(types): block[j] = j - lbase
        else:
            mm = re.match(r'(mu|lam|nu)(\d+)_', nm)
            if mm: block[j] = int(mm.group(2))
    brows = collections.defaultdict(list); lrows = []
    for ri, (co, lo, hi, lab) in enumerate(smx['rows']):
        if not co: continue
        bs = {block.get(j, -1) for j in co}
        if len(bs) == 1 and -1 not in bs:
            assert lo == 0 and hi == 0, lab
            brows[bs.pop()].append(ri)
        else: lrows.append(ri)
    bvars = collections.defaultdict(list)
    for j, b in block.items(): bvars[b].append(j)
    return smx, lbase, block, brows, lrows, bvars

class Pack:
    """several blocks in one LP, each normalised by its own l_t = 1 (the LP separates)"""
    def __init__(self, A, blocks, brows, bvars, lbase):
        self.blocks = blocks; self.vars = [j for b in blocks for j in bvars[b]]; pos = {j: k for k, j in enumerate(self.vars)}
        self.slices = {}; k0 = 0
        for b in blocks: self.slices[b] = (k0, k0 + len(bvars[b])); k0 += len(bvars[b])
        h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
        n = len(self.vars); h.addVars(n, np.zeros(n), np.full(n, INF))
        for b in blocks:
            for ri in brows[b]:
                co = A['rows'][ri][0]; s = 1.0/max(abs(c) for c in co.values())
                idx = np.array([pos[j] for j in co], dtype=np.int32); val = np.array([c*s for c in co.values()])
                h.addRow(0.0, 0.0, len(idx), idx, val)
            h.addRow(1.0, 1.0, 1, np.array([pos[lbase + b]], dtype=np.int32), np.array([1.0]))
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        self.h = h; self.n = n
    def price(self, c):
        h = self.h; h.changeColsCost(self.n, np.arange(self.n, dtype=np.int32), c); h.run()
        if h.modelStatusToString(h.getModelStatus()) != 'Optimal': return None
        return np.array(h.getSolution().col_value)

def block_feasible(A, b, brows, bvars, lbase):
    p = Pack(A, [b], brows, bvars, lbase); return p.price(np.zeros(p.n)) is not None

def run(r, L, out, maxit=200, tol=1e-7, packsize=40):
    t0 = time.time()
    A, lbase, block, brows, lrows, bvars = setup(r, L)
    B = sorted(bvars)
    # line types whose block has no point with l_t = 1 are excluded from pricing (their l_t is 0 in every solution)
    feas = [b for b in B if block_feasible(A, b, brows, bvars, lbase)]
    dead = sorted(set(B) - set(feas))
    nl = len(lrows)
    sc = [1.0/max(abs(c) for c in A['rows'][ri][0].values()) for ri in lrows]
    lcoef = collections.defaultdict(list); master_vars = set()
    for k, ri in enumerate(lrows):
        for j, c in A['rows'][ri][0].items():
            if j in block: lcoef[j].append((k, c*sc[k]))
            else: master_vars.add(j)
    master_vars = sorted(master_vars); mpos = {j: k for k, j in enumerate(master_vars)}
    packs = [Pack(A, feas[i:i+packsize], brows, bvars, lbase) for i in range(0, len(feas), packsize)]
    print(f'r={r} L={L}: line types {len(B)} ({len(dead)} without a block point), linking rows {nl}, base unknowns '
          f'{len(master_vars)}, packs {len(packs)}, setup {time.time()-t0:.0f}s', flush=True)
    m = highspy.Highs(); m.setOptionValue('output_flag', False); m.setOptionValue('threads', 1)
    m.addVars(len(master_vars), np.array([float(A['vars'][j][1]) for j in master_vars]), np.array([float(A['vars'][j][2]) for j in master_vars]))
    for k, ri in enumerate(lrows):
        co, lo, hi, _ = A['rows'][ri]
        idx = np.array([mpos[j] for j in co if j not in block], dtype=np.int32)
        val = np.array([co[j]*sc[k] for j in co if j not in block])
        m.addRow(-INF if lo is None else lo*sc[k], INF if hi is None else hi*sc[k], len(idx), idx, val)
    for k in range(nl):
        m.addCol(1.0, 0.0, INF, 1, np.array([k], dtype=np.int32), np.array([1.0]))
        m.addCol(1.0, 0.0, INF, 1, np.array([k], dtype=np.int32), np.array([-1.0]))
    ncols = [0]; colstore = []
    def add_column(vs, x):
        acc = collections.defaultdict(float)
        for p, v in enumerate(x):
            if v > 1e-12:
                for k, c in lcoef[vs[p]]: acc[k] += c*v
        if not acc: return
        idx = np.array(list(acc.keys()), dtype=np.int32); val = np.array(list(acc.values()))
        m.addCol(0.0, 0.0, INF, len(idx), idx, val); ncols[0] += 1
        colstore.append({vs[p]: float(v) for p, v in enumerate(x) if v > 1e-12})
    def price_all(pi, add=True):
        added = 0; best = 0.0
        for p in packs:
            c = np.zeros(p.n)
            for q_, j in enumerate(p.vars):
                for k, cc in lcoef[j]: c[q_] += pi[k]*cc
            x = p.price(c)
            if x is None: continue
            for b in p.blocks:
                a, e = p.slices[b]; val = float(c[a:e] @ x[a:e])
                if val > tol:
                    best = max(best, val)
                    if add: add_column(p.vars[a:e], x[a:e]); added += 1
        return added, best
    rng = np.random.default_rng(0)
    for p in packs:
        x = p.price(rng.random(p.n))
        if x is not None:
            for b in p.blocks:
                a, e = p.slices[b]; add_column(p.vars[a:e], x[a:e])
    hist = []; obj = None
    for it in range(maxit):
        m.run(); st = m.modelStatusToString(m.getModelStatus())
        obj = m.getInfo().objective_function_value; pi = np.array(m.getSolution().row_dual)
        if obj < 1e-6:
            hist.append((it, obj, 0, 0.0))
            print(f'  it {it}: phase-1 {obj:.3g} -> LP relaxation feasible (floating point), {time.time()-t0:.0f}s', flush=True)
            return {'result': 'feasible (float)', 'phase1': obj, 'it': it, 't': round(time.time()-t0)}
        added, best = price_all(pi)
        hist.append((it, obj, added, best))
        print(f'  it {it}: master {st} phase-1 {obj:.6g}, columns added {added}, max price {best:.3g}, cols {ncols[0]}, {time.time()-t0:.0f}s', flush=True)
        if added == 0: break
    pi = np.array(m.getSolution().row_dual)
    import pickle
    os.makedirs(out, exist_ok=True)
    pickle.dump({'r': r, 'L': L, 'lrows': lrows, 'pi': pi, 'sc': sc, 'cols': colstore, 'phase1': obj},
                gzip.open(f'{out}/dwstate_{r}_{L}.pkl.gz', 'wb'))
    if os.environ.get('EXACT', '1') == '0':
        return {'result': 'infeasible (float)', 'phase1': obj, 't': round(time.time()-t0)}
    res = exact_cert(A, lbase, block, brows, lrows, bvars, pi, sc, out, r, L, t0)
    res['phase1'] = obj; return res

def block_dual(A, rows, vars_, lv, zlink):
    """exact: min t s.t. (A_b^T u)_j + t [j = l_t] >= c_j for the block unknowns (u free), t >= -1.  SoPlex."""
    def fr(v): return f'{v.numerator}/{v.denominator}' if v.denominator != 1 else str(v.numerator)
    lines = ['Minimize', ' obj: t', 'Subject To']
    for j in vars_:
        terms = []
        for ri in rows:
            c = A['rows'][ri][0].get(j)
            if c: terms.append(f'{"+" if c > 0 else "-"} {abs(c)} u{ri}')
        if j == lv: terms.append('+ 1 t')
        c = zlink.get(j, F(0))
        if not terms:
            if c > 0: return None
            continue
        lines.append(f' c{j}: ' + ' '.join(terms) + f' >= {fr(F(c))}')
    lines.append('Bounds'); lines += [f' u{ri} free' for ri in rows] + [' -1 <= t <= 1000000', 'End']
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, 'b.lp'); open(fn, 'w').write('\n'.join(lines) + '\n')
        outp = subprocess.run([soplex_cert.SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', '-X', fn],
                              capture_output=True, text=True).stdout
    if not re.search(r'problem is solved \[optimal\]', outp): return None
    u = {}; t = F(0)
    for mm in re.finditer(r'^(u\d+|t)\s+(-?\d+(?:/\d+)?)\s*$', outp, re.M):
        if mm.group(1) == 't': t = F(mm.group(2))
        else: u[int(mm.group(1)[1:])] = F(mm.group(2))
    return u, t

def exact_cert(A, lbase, block, brows, lrows, bvars, pi, sc, out, r, L, t0):
    ylink = {lrows[k]: F(float(pi[k]*sc[k])).limit_denominator(10**12) for k in range(len(lrows)) if abs(pi[k]) > 1e-13}
    for sgn in (1, -1):
        y = {i: sgn*v for i, v in ylink.items()}
        zlink = collections.defaultdict(F)
        for i, v in y.items():
            for j, c in A['rows'][i][0].items():
                if j in block: zlink[j] += v*c
        yb = {}; worst = F(-1); fails = 0
        for b in sorted(bvars):
            res = block_dual(A, brows[b], bvars[b], lbase + b, zlink)
            if res is None: fails += 1; continue
            u, t = res; worst = max(worst, t)
            for ri, v in u.items(): yb[ri] = yb.get(ri, 0) - v
        print(f'  sign {sgn}: block duals failed {fails}, worst t {float(worst):.3g}, {time.time()-t0:.0f}s', flush=True)
        if fails: continue
        yy = {**y, **{i: v for i, v in yb.items() if v}}
        ok, margin = system.check_farkas(A, yy)
        print(f'  sign {sgn}: exact check {ok}, margin {float(margin) if margin is not None else None}', flush=True)
        if not ok: continue
        D = 1
        for v in yy.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in yy.items()}; gg = 0
        for v in yi.values(): gg = math.gcd(gg, v)
        yi = {i: v//gg for i, v in yi.items()}
        os.makedirs(out, exist_ok=True)
        json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(A['vars']), 'rows': len(A['rows']),
                   'method': 'line-flag system, Dantzig-Wolfe by line type, exact block duals',
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): A['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(f'{out}/flags_{r}_{L}.json.gz', 'wt'))
        return {'result': 'certificate', 'rows': len(yi), 'bits': max(abs(v).bit_length() for v in yi.values()), 't': round(time.time()-t0)}
    return {'result': 'no exact certificate', 't': round(time.time()-t0)}

if __name__ == '__main__':
    out = sys.argv[1]; maxit = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    for arg in sys.argv[2].split(';'):
        r, L = map(int, arg.split(','))
        if os.path.exists(f'{out}/flags_{r}_{L}.json.gz'): continue
        if os.path.exists(f'{out}/summary.txt') and any(l.startswith(f'{r} {L} ') and 'feasible (float)' in l and 'infeasible' not in l
                                                     for l in open(f'{out}/summary.txt')): continue
        if os.path.exists(f'{out}/dwstate_{r}_{L}.pkl.gz'): continue
        res = run(r, L, out, maxit)
        print(r, L, res, flush=True)
        os.makedirs(out, exist_ok=True); open(f'{out}/summary.txt', 'a').write(f'{r} {L} {json.dumps(res)}\n')
