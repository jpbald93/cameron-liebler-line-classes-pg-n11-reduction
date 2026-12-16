#!/usr/bin/env python3
"""Dantzig-Wolfe column generation for the aggregated line-flag system (aggflags.py), with an exact Farkas certificate.

Blocks: one per group g of line types (aggflags): the unknowns l_t, mu[t,x], lam[t,j] (t in g) and nu_g[x,j], with the
homogeneous block rows F1, F1m, F2, F2m (per t) and F3g, F4g, F5ag, F5bg (per group).  All other rows link the blocks
and the base unknowns of Sigma_11.  Master (phase 1): base unknowns, one column per generated block point (normalised
by sum_{t in g} l_t = 1), artificial slacks with cost 1.  Pricing: max pi^T A_link x over the block polytope.
If the master optimum stays positive and no block prices out, the master duals pi give the linking multipliers of a
Farkas certificate; the block multipliers come from an EXACT solve of each block's pricing LP dual (SoPlex), and the
whole certificate is checked exactly (system.check_farkas) on the aggregated system and, lifted, on the line-flag system.
usage: python3 dwflags.py OUTDIR r,L [maxit]"""
import sys, os, re, json, gzip, math, time, collections
from fractions import Fraction as F
import numpy as np, highspy
import aggflags, system, soplex_cert

INF = highspy.kHighsInf

def setup(r, L):
    smx, A, gm = aggflags.build(11, r, L)
    types = smx['line_types']
    key = {}
    for i, (t, chi) in enumerate(types):
        km = min(t); al = [k - km for k in t]; key[i] = (km, max(al), sum(al), sum(a*a for a in al), chi)
    gid = {}
    for i in range(len(types)):
        gid.setdefault(key[i], len(gid))
    lbase = next(j for j, (nm, _, _) in enumerate(A['vars']) if nm.startswith('l') and nm[1] in '01' and '_' in nm)
    block = {}
    for j, (nm, _, _) in enumerate(A['vars']):
        if j >= lbase and j < lbase + len(types) and nm.startswith('l'): block[j] = gid[key[j - lbase]]
        elif nm.startswith('mu') or nm.startswith('lam'):
            i = int(re.match(r'(mu|lam)(\d+)_', nm).group(2)); block[j] = gid[key[i]]
        elif nm.startswith('nug'): block[j] = int(nm[3:].split('_')[0])
    brows = collections.defaultdict(list); lrows = []
    for ri, (co, lo, hi, lab) in enumerate(A['rows']):
        if not co: continue
        bs = {block.get(j, -1) for j in co}
        if len(bs) == 1 and -1 not in bs:
            assert lo == 0 and hi == 0, lab
            brows[bs.pop()].append(ri)
        else: lrows.append(ri)
    bvars = collections.defaultdict(list)
    for j, g in block.items(): bvars[g].append(j)
    lvars = {g: [j for j in bvars[g] if j >= lbase and j < lbase + len(types)] for g in bvars}
    return smx, A, gm, block, brows, lrows, bvars, lvars

class Pricer:
    def __init__(self, A, g, rows, vars_, lv):
        self.vars = vars_; pos = {j: k for k, j in enumerate(vars_)}; self.pos = pos
        h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
        n = len(vars_); h.addVars(n, np.zeros(n), np.full(n, INF))
        for ri in rows:
            co = A['rows'][ri][0]; s = 1.0/max(abs(c) for c in co.values())
            idx = np.array([pos[j] for j in co], dtype=np.int32); val = np.array([c*s for c in co.values()])
            h.addRow(0.0, 0.0, len(idx), idx, val)
        idx = np.array([pos[j] for j in lv], dtype=np.int32)
        h.addRow(1.0, 1.0, len(idx), idx, np.ones(len(idx)))
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        self.h = h; self.n = n
    def price(self, c):
        h = self.h; h.changeColsCost(self.n, np.arange(self.n, dtype=np.int32), c); h.run()
        st = h.modelStatusToString(h.getModelStatus())
        if st != 'Optimal': return st, None, None
        return st, h.getInfo().objective_function_value, np.array(h.getSolution().col_value)

def run(r, L, out, maxit=400, tol=1e-7):
    t0 = time.time()
    smx, A, gm, block, brows, lrows, bvars, lvars = setup(r, L)
    G = sorted(bvars)
    nl = len(lrows); lpos = {ri: k for k, ri in enumerate(lrows)}
    sc = [1.0/max(abs(c) for c in A['rows'][ri][0].values()) for ri in lrows]
    # linking coefficients of block variables: var -> list of (linking row position, scaled coef)
    lcoef = collections.defaultdict(list); master_vars = []
    for k, ri in enumerate(lrows):
        for j, c in A['rows'][ri][0].items():
            if j in block: lcoef[j].append((k, c*sc[k]))
            else: master_vars.append(j)
    master_vars = sorted(set(master_vars))
    print(f'r={r} L={L}: blocks {len(G)}, linking rows {nl}, base unknowns {len(master_vars)}, setup {time.time()-t0:.0f}s', flush=True)
    pricers = {g: Pricer(A, g, brows[g], bvars[g], lvars[g]) for g in G}
    print(f'  pricers built {time.time()-t0:.0f}s', flush=True)
    # master
    m = highspy.Highs(); m.setOptionValue('output_flag', False); m.setOptionValue('threads', 1)
    nb = len(master_vars)
    m.addVars(nb, np.array([float(A['vars'][j][1]) for j in master_vars]), np.array([float(A['vars'][j][2]) for j in master_vars]))
    for k, ri in enumerate(lrows):
        co, lo, hi, _ = A['rows'][ri]
        idx = [master_vars.index(j) for j in co if j not in block] if False else None
    mpos = {j: k for k, j in enumerate(master_vars)}
    for k, ri in enumerate(lrows):
        co, lo, hi, _ = A['rows'][ri]
        idx = np.array([mpos[j] for j in co if j not in block], dtype=np.int32)
        val = np.array([co[j]*sc[k] for j in co if j not in block])
        m.addRow(-INF if lo is None else lo*sc[k], INF if hi is None else hi*sc[k], len(idx), idx, val)
    # artificials
    for k in range(nl):
        m.addCol(1.0, 0.0, INF, 1, np.array([k], dtype=np.int32), np.array([1.0]))
        m.addCol(1.0, 0.0, INF, 1, np.array([k], dtype=np.int32), np.array([-1.0]))
    cols = []                                    # (g, dict var->value)
    def add_column(g, x):
        vs = pricers[g].vars; acc = collections.defaultdict(float)
        for p, v in enumerate(x):
            if v > 1e-12:
                for k, c in lcoef[vs[p]]: acc[k] += c*v
        if not acc: return
        idx = np.array(list(acc.keys()), dtype=np.int32); val = np.array(list(acc.values()))
        m.addCol(0.0, 0.0, INF, len(idx), idx, val); cols.append((g, {vs[p]: v for p, v in enumerate(x) if v > 1e-12}))
    # initial columns: one block point per group (zero objective)
    rng = np.random.default_rng(0)
    for g in G:
        st, val, x = pricers[g].price(rng.random(pricers[g].n))
        if x is not None: add_column(g, x)
    hist = []
    for it in range(maxit):
        m.run(); st = m.modelStatusToString(m.getModelStatus())
        obj = m.getInfo().objective_function_value; pi = np.array(m.getSolution().row_dual)
        added = 0; best = 0.0
        for g in G:
            p = pricers[g]
            c = np.zeros(p.n)
            for q_, j in enumerate(p.vars):
                for k, cc in lcoef[j]: c[q_] += pi[k]*cc
            stp, val, x = p.price(c)
            if val is not None and val > tol:
                add_column(g, x); added += 1; best = max(best, val)
        hist.append((it, obj, added, best))
        print(f'  it {it}: master {st} phase-1 {obj:.6g}, columns added {added}, max price {best:.3g}, total cols {len(cols)}, {time.time()-t0:.0f}s', flush=True)
        if obj < 1e-6:
            return {'result': 'feasible (float)', 'hist': hist}
        if added == 0: break
    # exact certificate
    pi = np.array(m.getSolution().row_dual)
    return exact_cert(smx, A, gm, block, brows, lrows, bvars, lvars, pi, sc, out, r, L, t0, hist)

def exact_cert(smx, A, gm, block, brows, lrows, bvars, lvars, pi, sc, out, r, L, t0, hist):
    # linking multipliers (original rows): y_i = pi_k * sc_k, rationalised.  Sign: the master is a minimisation of the
    # artificials; a Farkas certificate y satisfies (check_farkas) LB(y) > UB(y).  We try both signs.
    ylink = {lrows[k]: F(float(pi[k]*sc[k])).limit_denominator(10**12) for k in range(len(lrows)) if abs(pi[k]) > 1e-13}
    for sgn in (1, -1):
        y = {i: sgn*v for i, v in ylink.items()}
        # exact block multipliers: for each block, minimise t s.t. (A_b^T u)_j + t [j an l-var] >= c_j (c = linking part of
        # A^T y), u free; then use -u on the block rows: z_j = c_j - (A_b^T u)_j <= t [l-var] or <= 0.
        zlink = collections.defaultdict(F)
        for i, v in y.items():
            for j, c in A['rows'][i][0].items():
                if j in block: zlink[j] += v*c
        yb = {}; worst = F(0); fails = 0
        for g in sorted(bvars):
            res = block_dual(A, brows[g], bvars[g], lvars[g], zlink)
            if res is None: fails += 1; continue
            u, t = res; worst = max(worst, t)
            for ri, v in u.items(): yb[ri] = yb.get(ri, 0) - v
        if fails: print(f'  sign {sgn}: {fails} block duals failed', flush=True); continue
        yy = {**y, **{i: v for i, v in yb.items() if v}}
        ok, margin = system.check_farkas(A, yy)
        print(f'  sign {sgn}: worst block value {float(worst):.3g}; aggregated check {ok} margin {float(margin) if margin is not None else None}', flush=True)
        if not ok: continue
        yl = aggflags.lift(gm, yy); ok2, m2 = system.check_farkas(smx, yl)
        print(f'  lifted to the line-flag system: {ok2}', flush=True)
        if not ok2: continue
        D = 1
        for v in yl.values(): D = D*v.denominator//math.gcd(D, v.denominator)
        yi = {i: int(v*D) for i, v in yl.items()}; gg = 0
        for v in yi.values(): gg = math.gcd(gg, v)
        yi = {i: v//gg for i, v in yi.items()}
        os.makedirs(out, exist_ok=True)
        json.dump({'q': 11, 'mode': 'pg3sys', 'r': r, 'L': L, 'with_bounds': False, 'vars': len(smx['vars']), 'rows': len(smx['rows']),
                   'method': 'aggregated line-flag system, Dantzig-Wolfe, exact block duals',
                   'y': {str(i): str(v) for i, v in sorted(yi.items())}, 'labels': {str(i): smx['rows'][i][3] for i in sorted(yi)}},
                  gzip.open(f'{out}/flags_{r}_{L}.json.gz', 'wt'))
        return {'result': 'certificate', 'rows': len(yi), 'bits': max(abs(v).bit_length() for v in yi.values()), 't': round(time.time()-t0), 'hist': hist}
    return {'result': 'no exact certificate', 'hist': hist}

def block_dual(A, rows, vars_, lv, zlink):
    """exact: min t s.t. sum_rows u_r A_r[j] + t*[j in lv] >= c_j for all block vars j (u free).  SoPlex, rational.
    Returns ({row: u_r}, t) or None."""
    import subprocess, tempfile
    lvs = set(lv)
    def fr(v): return f'{v.numerator}/{v.denominator}' if isinstance(v, F) and v.denominator != 1 else str(int(v))
    lines = ['Minimize', ' obj: t', 'Subject To']
    for j in vars_:
        terms = [f'+ {fr(F(A["rows"][ri][0][j]))} u{ri}' if A['rows'][ri][0][j] > 0 else f'- {fr(F(-A["rows"][ri][0][j]))} u{ri}'
                 for ri in rows if j in A['rows'][ri][0]]
        if j in lvs: terms.append('+ 1 t')
        c = zlink.get(j, F(0))
        if not terms:
            if c > 0: return None
            continue
        lines.append(f' c{j}: ' + ' '.join(terms) + f' >= {fr(c)}')
    lines.append('Bounds'); lines += [f' u{ri} free' for ri in rows] + [' t free', 'End']
    with tempfile.TemporaryDirectory() as d:
        fn = os.path.join(d, 'b.lp'); open(fn, 'w').write('\n'.join(lines) + '\n')
        outp = subprocess.run([soplex_cert.SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-X', fn],
                              capture_output=True, text=True).stdout
    if not re.search(r'problem is solved \[optimal\]', outp): return None
    u = {}; t = F(0)
    for mm in re.finditer(r'^(u\d+|t)\s+(-?\d+(?:/\d+)?)\s*$', outp, re.M):
        if mm.group(1) == 't': t = F(mm.group(2))
        else: u[int(mm.group(1)[1:])] = F(mm.group(2))
    return u, t

if __name__ == '__main__':
    out = sys.argv[1]; r, L = map(int, sys.argv[2].split(',')); maxit = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    res = run(r, L, out, maxit)
    print(r, L, {k: v for k, v in res.items() if k != 'hist'}, flush=True)
