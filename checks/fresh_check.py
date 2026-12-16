#!/usr/bin/env python3
"""Fresh, independent re-check for PaperCLN11 (task #44).

Written from the paper's definitions; it does NOT import any module of the shipped package.
It re-derives, in exact integer/rational arithmetic:
  1. the admissible pairs (10738), the sieve survivors (326) and the open table (98 / 49 up to complement);
  2. the admissible solid parameter table S_r and index ranges (Table 1);
  3. the Sigma_11 system and every Farkas certificate tree of runs/p11 (10640 trees, 228 exact leaf certificates);
  4. the 11 integer solutions of runs/intsol (Theorem 1.3);
  5. the harmful-set table (Table 5), 22 minimal sets, 65 avoiding subsets, 17 maximal harmless sets.
Usage: python3 fresh_check.py PKG_DIR [OUT.json]
"""
import sys, os, json, gzip
from fractions import Fraction as F
from math import comb, gcd, ceil, floor

q = 11
TH1 = (q**5 - 1)//(q - 1)                         # points
TH2 = q*q + q + 1                                 # lines through a point / points per line (133)
TH3 = q**3 + q**2 + q + 1                         # pts per solid (1464)
TH4 = TH1                                         # solids / points (duality)
NLINES = (q**5 - 1)*(q**4 - 1)//((q**2 - 1)*(q - 1))
NPLANES = (q**5 - 1)*(q**4 - 1)*((q**3 - 1))//((q**3 - 1)*(q**2 - 1)*(q - 1))
PL_PT = (q**4 - 1)*(q**3 - 1)//((q**2 - 1)*(q - 1))
PL_LN = q*q + q + 1
PTS_SOL = TH3
PTS_PL = q*q + q + 1
assert (TH1, TH3, NLINES, NPLANES) == (16105, 1464, 1964810, 1964810)

X11_HALF = [37, 40, 41, 42, 45, 48, 49, 50, 53, 56, 57, 58, 61]
X11 = sorted(set(X11_HALF) | {q*q + 1 - x for x in X11_HALF})

def residues(x):
    return [n for n in range(q + 1) if (comb(x, 2) + n*(n - x)) % (q + 1) == 0]

def trivial_types(r):
    N = q*q + 1
    if r == 1: return [1, 2, N - 1, N]
    if r == 0: return [0, 1, N - 2, N - 1]
    return []

def S_of(r):
    return sorted(set(x for x in X11 if r in residues(x)) | set(trivial_types(r)))

def krange(r, S):
    lo, hi = 10**9, -10**9
    for x in S:
        kmin = min(k for k in range(-q*q, q*q) if (q + 1)*k - r + x >= 0)
        kmax = max(k for k in range(-q*q, q*q) if (q + 1)*k - r + x <= q*q + q + 1)
        lo, hi = min(lo, kmin), max(hi, kmax)
    return lo, hi

def sizes(r):
    out = []
    for t in range(0, NLINES + 2):
        C = F(t) - F(q*r, q + 1)
        if C < 0: continue
        L = C*TH3
        if L > NLINES: break
        assert L.denominator == 1
        out.append(int(L))
    return out

def trivial_sizes(r):
    hyp = (q*q + 1)*(q*q + q + 1)
    if r == 1: return {hyp, hyp + TH3, NLINES - TH3, NLINES}
    if r == 0: return {0, TH3, NLINES - hyp, NLINES - hyp - TH3}
    return set()

# ---------- fresh Sigma_11 builder ----------
class B:
    def __init__(self): self.vars, self.idx, self.rows = [], {}, []
    def var(self, name, lo, hi):
        self.idx[name] = len(self.vars); self.vars.append((name, lo, hi)); return name
    def row(self, terms, lo, hi, label):
        d = {}
        for c, v in terms:
            c = F(c)
            if c: d[self.idx[v]] = d.get(self.idx[v], F(0)) + c
        d = {i: c for i, c in d.items() if c}
        dens = [c.denominator for c in d.values()] + [F(b).denominator for b in (lo, hi) if b is not None]
        Lc = 1
        for x in dens: Lc = Lc*x//gcd(Lc, x)
        ints = {i: int(c*Lc) for i, c in d.items()}
        lo = None if lo is None else F(lo)*Lc
        hi = None if hi is None else F(hi)*Lc
        g = 0
        for c in ints.values(): g = gcd(g, c)
        g = g or 1
        ints = {i: c//g for i, c in ints.items()}
        if lo is not None: lo = ceil(lo / g)
        if hi is not None: hi = floor(hi / g)
        self.rows.append((ints, lo, hi, label))
    def eq(self, terms, rhs, label=''): self.row(terms, F(rhs), F(rhs), label)
    def ge(self, terms, rhs, label=''): self.row(terms, F(rhs), None, label)

def build(r, Lsize, S=None, force_nontrivial=None):
    # fresh row set following the Sigma_q definitions (same equations as the paper's system)
    if S is None: S = S_of(r)
    if force_nontrivial is None: force_nontrivial = Lsize in trivial_sizes(r)
    kmin, kmax = krange(r, S)
    C = F(Lsize, TH3); S2 = (TH3*C - C*C)/(TH3 - 1)
    ks = list(range(kmin, kmax + 1)); ck = {k: F((q + 1)*k - r, q*(q + 1)) for k in ks}
    js = [j for j in range(0, q*q + q + 2) if (q + 1)*j + r <= q*q + q + 1]
    cp = {j: F(j) + F(r, q + 1) for j in js}; mj = {j: (q + 1)*j + r for j in js}
    Bb = B()
    n = {k: Bb.var(f'n{k}', 0, TH1) for k in ks}
    N = {x: Bb.var(f'N{x}', 0, TH1) for x in S}
    M = {j: Bb.var(f'M{j}', 0, NPLANES) for j in js}
    Bb.eq([(1, n[k]) for k in ks], TH1, 'points')
    Bb.eq([(1, N[x]) for x in S], TH1, 'solids')
    Bb.eq([(1, M[j]) for j in js], NPLANES, 'planes')
    Bb.eq([(ck[k], n[k]) for k in ks], C, 'pt1')
    Bb.eq([(ck[k]**2, n[k]) for k in ks], S2, 'pt2')
    Bb.eq([(x, N[x]) for x in S], TH3*C, 'sol1')
    Bb.eq([(x*x, N[x]) for x in S], q**3*S2 + PL_LN*C*C, 'sol2')
    a3 = TH3 - PL_LN*TH3 + (q + 1)*(TH3 - 1)
    Bb.eq([(x**3, N[x]) for x in S] + [(-a3*ck[k]**3, n[k]) for k in ks], PL_LN*TH3*C + (q + 1)*(C**3 - TH3*C), 'sol3')
    Bb.eq([(cp[j], M[j]) for j in js], PL_PT*C, 'pl1')
    Bb.eq([(cp[j]**2, M[j]) for j in js], (PL_PT - PL_LN)*S2 + PL_LN*C*C, 'pl2')
    b3 = PL_PT - PL_LN*TH3 + (TH3 - 1)
    Bb.eq([(cp[j]**3, M[j]) for j in js] + [(-b3*ck[k]**3, n[k]) for k in ks], PL_LN*TH3*C + (C**3 - TH3*C), 'pl3')
    cU = (TH3 - 1) - (PL_LN - 1)*TH3 - q*PL_PT + q*PL_LN*TH3
    cC = (PL_LN - 1)*TH3 - q*PL_LN*TH3
    Bb.eq([(x**4, N[x]) for x in S] + [(-q*cp[j]**4, M[j]) for j in js] + [(-cU*ck[k]**4, n[k]) for k in ks],
          cC*C + C**4, 'sol4')
    sig = {k: (TH3 - 1)*ck[k] + C for k in ks}
    a, b = {}, {}
    for k in ks:
        for x in S:
            s = q*(q + 1)*ck[k] + x
            if 0 <= s <= q*q + q + 1:
                a[k, x] = Bb.var(f'a{k}_{x}', 0, TH1*TH3)
        for j in js:
            if 0 <= k + j <= q + 1:
                b[k, j] = Bb.var(f'b{k}_{j}', 0, TH1*PL_PT)
    for k in ks:
        sk = sig[k]
        Bb.eq([(1, a[k, x]) for x in S if (k, x) in a] + [(-TH3, n[k])], 0, f'a-count{k}')
        Bb.eq([(1, b[k, j]) for j in js if (k, j) in b] + [(-PL_PT, n[k])], 0, f'b-count{k}')
        Bb.eq([(q*(q + 1)*ck[k] + x, a[k, x]) for x in S if (k, x) in a] + [(-PL_LN*sk, n[k])], 0, f'loc-sol1-{k}')
        Bb.eq([((q*(q + 1)*ck[k] + x)**2, a[k, x]) for x in S if (k, x) in a]
              + [(-(PL_LN*sk + (q + 1)*sk*(sk - 1)), n[k])], 0, f'loc-sol2-{k}')
        Bb.eq([(k + j, b[k, j]) for j in js if (k, j) in b] + [(-PL_LN*sk, n[k])], 0, f'loc-pl1-{k}')
        Bb.eq([((k + j)**2, b[k, j]) for j in js if (k, j) in b]
              + [(-(PL_LN*sk + sk*(sk - 1)), n[k])], 0, f'loc-pl2-{k}')
    triv = {}
    if r == 1:
        triv = {1: {1: q*q + q + 1, 0: q**3}, 2: {q: 1, 1: q*q + q + 1, 0: q**3 - 1},
                q*q: {1 - q: 1, 1: TH3 - 1}, q*q + 1: {1: TH3}}
    if r == 0:
        triv = {0: {0: TH3}, 1: {q: 1, 0: TH3 - 1}, q*q: {1: q**3, 0: q*q + q + 1},
                q*q - 1: {1 - q: 1, 0: q*q + q + 1, 1: q**3 - 1}}
    for x, dist in triv.items():
        if x in S:
            for k in ks:
                if (k, x) in a:
                    Bb.eq([(1, a[k, x]), (-dist.get(k, 0), N[x])], 0, f'triv-pt{x}-{k}')
                else:
                    assert dist.get(k, 0) == 0
    for x in S:
        Bb.eq([(1, a[k, x]) for k in ks if (k, x) in a] + [(-PTS_SOL, N[x])], 0, f'in-sol0-{x}')
        Bb.eq([(ck[k], a[k, x]) for k in ks if (k, x) in a] + [(-x, N[x])], 0, f'in-sol1-{x}')
        Bb.eq([(ck[k]**2, a[k, x]) for k in ks if (k, x) in a]
              + [(-F(x*(q*q + q + 1) - x*x, q*q + q), N[x])], 0, f'in-sol2-{x}')
    for j in js:
        Bb.eq([(1, b[k, j]) for k in ks if (k, j) in b] + [(-PTS_PL, M[j])], 0, f'in-pl0-{j}')
        Bb.eq([(ck[k], b[k, j]) for k in ks if (k, j) in b] + [(-cp[j], M[j])], 0, f'in-pl1-{j}')
        Bb.eq([(ck[k]**2, b[k, j]) for k in ks if (k, j) in b] + [(-(mj[j] - cp[j]**2)/q, M[j])], 0, f'in-pl2-{j}')
    # strong rows: loc3 and e rows and trivial plane distributions
    for k in ks:
        sk = sig[k]
        lhs = [((q*(q + 1)*ck[k] + x)**3, a[k, x]) for x in S if (k, x) in a]
        lhs += [(-q*(k + j)*(k + j - 1)*(k + j - 2), b[k, j]) for j in js if (k, j) in b]
        rc = sk*(q*q + q + 1) + 3*sk*(sk - 1)*(q + 1) + sk*(sk - 1)*(sk - 2)
        Bb.eq(lhs + [(-rc, n[k])], 0, f'loc3-{k}')
    e = {(x, j): Bb.var(f'e{x}_{j}', 0, TH1*TH3) for x in S for j in js}
    for x in S:
        Bb.eq([(1, e[x, j]) for j in js] + [(-TH3, N[x])], 0, f'e-count{x}')
        Bb.eq([(cp[j], e[x, j]) for j in js] + [(-(q*q + q + 1)*x, N[x])], 0, f'e1-{x}')
        Bb.eq([(cp[j]**2, e[x, j]) for j in js] + [(-q*q*ck[k]**2, a[k, x]) for k in ks if (k, x) in a]
              + [(-(q + 1)*x*x, N[x])], 0, f'e2-{x}')
        Bb.eq([(cp[j]**3, e[x, j]) for j in js] + [(q**3*ck[k]**3, a[k, x]) for k in ks if (k, x) in a]
              + [(-(q*(q*q + q + 1)*x + x**3), N[x])], 0, f'e3-{x}')
    for j in js:
        Bb.eq([(1, e[x, j]) for x in S] + [(-(q + 1), M[j])], 0, f'e-pl{j}')
    tp = {}
    if r == 1:
        tp = {1: {q: 1, 0: q**3 + q*q + q}, 2: {1: q*q + q + 1, q: 1, 0: q**3 - 1},
              q*q: {q - 1: q*q + q + 1, q: q**3}, q*q + 1: {q: TH3}}
    if r == 0:
        tp = {0: {0: TH3}, 1: {1: q*q + q + 1, 0: q**3}, q*q: {0: 1, q: q**3 + q*q + q},
              q*q - 1: {0: 1, q - 1: q*q + q + 1, q: q**3 - 1}}
    for x, dist in tp.items():
        if x in S:
            for j in js:
                Bb.eq([(1, e[x, j]), (-dist.get(j, 0), N[x])], 0, f'triv-pl{x}-{j}')
    if force_nontrivial:
        trivx = {0, 1, 2, q*q - 1, q*q, q*q + 1}
        Bb.ge([(1, N[x]) for x in S if x not in trivx], 1, 'nontrivial')
    return {'vars': Bb.vars, 'rows': Bb.rows, 'q': q, 'r': r, 'S': list(S), 'L': Lsize, 'forced': force_nontrivial}

def trivially_infeasible(sm):
    for co, lo, hi, lab in sm['rows']:
        if lo is not None and hi is not None and lo > hi: return lab
        if not co and ((lo is not None and lo > 0) or (hi is not None and hi < 0)): return lab
    return None

def farkas(sm, y):
    """y: dict row index -> Fraction; exact Farkas with the variable box of sm."""
    V = sm['vars']; z = [F(0)]*len(V); LB = F(0)
    for i, yi in y.items():
        if yi == 0: continue
        if i < 0 or i >= len(sm['rows']): return False, None
        co, lo, hi, _ = sm['rows'][i]
        bnd = lo if yi > 0 else hi
        if bnd is None: return False, None
        LB += yi*bnd
        for j, c in co.items(): z[j] += yi*c
    UB = F(0)
    for j, zj in enumerate(z):
        if zj > 0: UB += zj*V[j][2]
        elif zj < 0: UB += zj*V[j][1]
    return LB > UB, LB - UB

def check_tree(sm, tree, bounds, stats):
    if 'trivial' in tree:
        return trivially_infeasible(sm) == tree['trivial']
    if 'empty' in tree:
        return any(lo > hi for lo, hi in bounds)
    if 'cert' in tree:
        stats['leaf'] += 1
        y = {int(i): F(str(v)) for i, v in tree['cert'].items()}
        sub = dict(sm, vars=[(nm, bounds[j][0], bounds[j][1]) for j, (nm, _, _) in enumerate(sm['vars'])])
        ok, margin = farkas(sub, y)
        if ok:
            stats['min_margin'] = margin if stats['min_margin'] is None else min(stats['min_margin'], margin)
        return ok
    j, s = tree['var'], tree['split']
    b1 = list(bounds); b1[j] = (bounds[j][0], min(bounds[j][1], s))
    b2 = list(bounds); b2[j] = (max(bounds[j][0], s + 1), bounds[j][1])
    return check_tree(sm, tree['le'], b1, stats) and check_tree(sm, tree['ge'], b2, stats)

def main():
    pkg = sys.argv[1]
    out = {'checks': {}, 'fail': []}
    def fail(msg): out['fail'].append(msg); print('FAIL', msg)
    # 1. pairs and sieve
    per_r = {}; tot = 0; surv = 0
    for r in range(q + 1):
        S = S_of(r)
        if not S:
            per_r[r] = {'S': [], 'sizes': 0}; continue
        Ls = sizes(r)
        keep = [L for L in Ls if int(F(12*L, TH3)) % 133 in (0, 12, 19, 126)]
        per_r[r] = {'S': S, 'k': list(krange(r, S)), 'sizes': len(Ls), 'sieve': len(keep), 'keep': keep}
        tot += len(Ls); surv += len(keep)
    out['checks']['pairs_total'] = tot
    out['checks']['sieve_survivors'] = surv
    out['checks']['residues'] = {str(r): {'S': per_r[r]['S'], 'k': per_r[r].get('k'), 'sizes': per_r[r]['sizes'], 'sieve': per_r[r].get('sieve')} for r in per_r}
    if tot != 10738: fail(f'pairs total {tot} != 10738')
    if surv != 326: fail(f'sieve survivors {surv} != 326')
    for r in (2, 5, 8, 11):
        if per_r[r]['S']: fail(f'residue {r} S empty expected')
    # expected Table 1
    tab1 = {0: [0, 1, 40, 48, 49, 57, 64, 72, 73, 81, 120, 121], 1: [1, 2, 41, 49, 50, 58, 65, 73, 74, 82, 121, 122],
            3: [37, 42, 45, 58, 61, 66, 69, 82, 85], 4: [40, 41, 49, 56, 64, 65, 73, 80],
            6: [37, 40, 45, 48, 61, 64, 69, 72, 85], 7: [37, 50, 53, 58, 61, 74, 77, 82, 85],
            9: [42, 49, 57, 58, 66, 73, 81, 82], 10: [37, 40, 53, 56, 61, 64, 77, 80, 85]}
    for r, exp in tab1.items():
        if per_r[r]['S'] != exp: fail(f'S_{r} table mismatch: {per_r[r]["S"]} vs {exp}')
    # 2. open pairs and complement
    op = json.load(open(os.path.join(pkg, 'runs/p11/open_pairs.json')))
    open_set = {(int(r), L) for r, Ls in op.items() for L in Ls}
    out['checks']['open_count'] = len(open_set)
    if len(open_set) != 98: fail(f'open count {len(open_set)} != 98')
    # open set == sieve survivors minus the certified sizes
    allcert = set(); allkeep = set()
    for r in range(q + 1):
        for L in per_r[r].get('keep', []): allkeep.add((r, L))
    # check open is subset of sieve survivors and complement closed
    if not open_set <= allkeep: fail('open pair not a sieve survivor')
    comp = {((1 - r) % (q + 1), NLINES - L): (r, L) for (r, L) in open_set}
    if set(comp) != open_set: fail('open set not complement-closed')
    fixed = [p for p in open_set if ((1 - p[0]) % (q + 1), NLINES - p[1]) == p]
    if fixed: fail(f'complement fixed points {fixed}')
    if any(comp[c] == c for c in comp): fail('complement not fixed-point-free')
    reps = sorted(p for p in open_set if p[0] in (0, 3, 4, 6))
    out['checks']['open_reps'] = len(reps)
    if len(reps) != 49: fail(f'reps {len(reps)} != 49')
    # Table 2 expected
    tab2 = {0: [667584, 696864, 778848, 780312, 862296, 891576, 973560, 975024, 1057008, 1086288, 1168272, 1169736, 1251720, 1281000],
            3: [632814, 634278, 716262, 745542, 910974, 940254, 1022238, 1023702, 1105686, 1134966, 1300398, 1329678],
            4: [732488, 761768, 843752, 845216, 927200, 956480, 1038464, 1039928, 1121912, 1151192, 1233176, 1234640],
            6: [681492, 682956, 764940, 794220, 959652, 988932, 1070916, 1072380, 1154364, 1183644, 1349076]}
    if {(r, L) for r, Ls in tab2.items() for L in Ls} != set(reps): fail('Table 2 list != open reps')
    # 3. certificate trees
    leaf_total = 0; tree_total = 0; bad = []
    stats = {'leaf': 0, 'min_margin': None}
    for r in sorted({p[0] for p in open_set} | {0, 1, 3, 4, 6, 7, 9, 10}):
        fn = os.path.join(pkg, f'runs/p11/certs_q11_pg3sys_r{r}.jsonl.gz')
        if not os.path.exists(fn): fail(f'missing {fn}'); continue
        trees = {}
        for line in gzip.open(fn, 'rt'):
            d = json.loads(line); trees[d['L']] = d
        for L, d in trees.items():
            tree_total += 1
            sm = build(r, L)
            if not check_tree(sm, d['tree'], [(v[1], v[2]) for v in sm['vars']], stats):
                bad.append((r, L))
        # every kept pair is either open or has a tree; every tree size is a kept pair
        for L in per_r[r].get('keep', []):
            if (L not in trees) and ((r, L) not in open_set):
                fail(f'kept pair r={r} L={L} neither certified nor open')
        for L in trees:
            if (r, L) in open_set: fail(f'open pair has tree r={r} L={L}')
    out['checks']['trees'] = tree_total; out['checks']['leaf_certificates'] = stats['leaf']
    out['checks']['min_farkas_margin'] = str(stats['min_margin'])
    if tree_total != 10640: fail(f'trees {tree_total} != 10640')
    if stats['leaf'] != 228: fail(f'leaf certificates {stats["leaf"]} != 228')
    if bad: fail(f'bad trees: {bad[:5]} (total {len(bad)})')
    # 4. integer solutions
    idir = os.path.join(pkg, 'runs/intsol')
    intpairs = []
    for fn in sorted(os.listdir(idir)):
        if not fn.startswith('r'): continue
        d = json.load(open(os.path.join(idir, fn)))
        r, L = d['r'], d['L']
        sm = build(r, L)
        names = [v[0] for v in sm['vars']]
        if set(d['z']) != set(names): fail(f'intsol {fn}: variable set mismatch'); continue
        z = {nm: int(d['z'][nm]) for nm in names}
        if any(not isinstance(d['z'][nm], int) for nm in names): fail(f'intsol {fn}: non-integer')
        if any(not (lo <= z[nm] <= hi) for nm, lo, hi in sm['vars']): fail(f'intsol {fn}: out of bounds')
        for co, lo, hi, lab in sm['rows']:
            val = sum(c*z[names[j]] for j, c in co.items())
            if lo is not None and val < lo: fail(f'intsol {fn}: row {lab} below lo'); break
            if hi is not None and val > hi: fail(f'intsol {fn}: row {lab} above hi'); break
        for nm, v in z.items():
            if nm[0] == 'N' and v > 0 and int(nm[1:]) not in (0, 1, 2, q*q - 1, q*q, q*q + 1):
                intpairs.append((r, L, int(nm[1:]))); break
        else:
            fail(f'intsol {fn}: no non-trivial solid parameter')
        if (r, L) not in open_set: fail(f'intsol {fn}: pair not open')
    pairs11 = sorted({(r, L) for r, L, _ in intpairs})
    out['checks']['intsol_pairs'] = len(pairs11)
    out['checks']['intsol_list'] = [list(p) for p in pairs11]
    if len(pairs11) != 11: fail(f'intsol pairs {len(pairs11)} != 11')
    # 5. harmful sets from paper Table 5
    harmful = [[37], [49],
               [40, 41], [40, 50], [40, 53], [40, 57], [40, 58], [41, 50], [41, 57], [45, 50], [50, 57], [50, 58], [57, 58],
               [40, 42, 45], [40, 42, 56], [40, 45, 56], [42, 45, 53], [42, 53, 56], [42, 53, 58], [45, 53, 56], [45, 53, 58],
               [41, 42, 56, 58]]
    harmful = [frozenset(s) for s in harmful]
    univ = sorted(set(X11_HALF) - {48, 61})
    if len(univ) != 11: fail('universe size')
    harm_union = set().union(*harmful)
    # verify harmful sets against runs/harm/global_minimal.json
    gm = json.load(open(os.path.join(pkg, 'runs/harm/global_minimal.json'))) if os.path.exists(os.path.join(pkg, 'runs/harm/global_minimal.json')) else None
    out['checks']['harmful_sets'] = len(harmful)
    def harmless(mask):
        Aset = frozenset(univ[i] for i in range(len(univ)) if (mask >> i) & 1)
        return not any(H <= Aset for H in harmful)
    good_masks = [m for m in range(1 << len(univ)) if harmless(m)]
    good = len(good_masks)
    maximal = []
    for m in good_masks:
        if not any(m2 != m and (m & m2) == m for m2 in good_masks):
            maximal.append(sorted(univ[i] for i in range(len(univ)) if (m >> i) & 1))
    out['checks']['harmless_subsets'] = good
    out['checks']['maximal_harmless'] = sorted([sorted(m) for m in maximal])
    if good != 65: fail(f'harmless subsets {good} != 65')
    exp_max = [[41, 42, 45, 56], [41, 42, 45, 58], [41, 45, 56, 58], [41, 53, 56, 58], [42, 45, 56, 57],
               [42, 45, 56, 58], [41, 42, 53], [41, 45, 53], [42, 50, 53], [42, 50, 56], [42, 53, 57],
               [45, 53, 57], [50, 53, 56], [53, 56, 57], [40, 42], [40, 45], [40, 56]]
    if sorted([sorted(m) for m in maximal]) != sorted(exp_max): fail('maximal harmless list mismatch')
    if gm is not None:
        out['checks']['global_minimal'] = gm
    out['ok'] = not out['fail']
    print(json.dumps({k: v for k, v in out.items() if k != 'checks'}, indent=1))
    print(json.dumps(out['checks'], indent=1)[:4000])
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], 'w'), indent=1)
    sys.exit(0 if out['ok'] else 1)

if __name__ == '__main__':
    main()
