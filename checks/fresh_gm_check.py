#!/usr/bin/env python3
"""Fresh re-check of the 32 PG(3,11) line-pattern Farkas certificates (Theorem D(d) / Theorem 3.1).

Independent implementation of the line-pattern system Pi_11(x,nu) from the definitions in
Gavrilyuk--Matkin (2018) Sec. 3 / CL8 (no import of the shipped gmsys).
Checks every certificate in pg3sys/certs/gm_q11_x*.json against a freshly built system in exact
rational arithmetic, and compares the pattern/var/row counts stored in the certificate.
"""
import sys, os, json, itertools
from collections import defaultdict
from fractions import Fraction as F

q = 11; Q1 = q + 1; TH2 = q*q + q + 1; TH3 = (q**4 - 1)//(q - 1); NLINES = (q*q + 1)*TH2

def residues(x):
    return [m for m in range(Q1) if (x*(x - 1)//2 + m*(m - x)) % Q1 == 0]

# beta multisets keyed by (sum, sum of squares), computed once for q = 11
_BETA = defaultdict(list)
for b in itertools.combinations_with_replacement(range(Q1), Q1):
    _BETA[(sum(b), sum(v*v for v in b))].append(b)

def patterns(x, n):
    out = []
    for chi in (0, 1):
        tsum = x + (q - 1)*chi
        tsq = x*(q + x) if chi == 0 else x*x + (q - 2)*x + q**3 + q*q - q + 1
        for a in itertools.combinations_with_replacement(range(Q1), Q1):
            if a[0] != 0: continue
            A = sum(a); A2 = sum(v*v for v in a); B = tsum - A
            if B < 0: continue
            rem = tsq - 2*A*B
            if rem % Q1: continue
            B2 = rem//Q1 - A2
            if (B + chi) % Q1 != n: continue
            for b in _BETA.get((B, B2), ()):
                if a[-1] + b[-1] <= q:
                    out.append((a, b, chi))
    return out

def weights(p):
    a, b, chi = p; A = sum(a); B = sum(b)
    return [Q1*ai + B + chi for ai in a], [A + Q1*bj + chi for bj in b]

def build(x, n):
    pats = patterns(x, n)
    U = [u for u in range(TH2 + 1) if u % Q1 == n]
    W = [w for w in range(TH2 + 1) if w % Q1 == (x - n) % Q1]
    names = []; idx = {}
    def var(nm, lo, hi):
        idx[nm] = len(names); names.append((nm, lo, hi))
    for u in U: var(('n', u), 0, TH3)
    for w in W: var(('m', w), 0, TH3)
    S = {}
    for u in U:
        for w in W:
            if (u + w - x) % Q1 == 0 and 0 <= (u + w - x)//Q1 <= Q1:
                S[u, w] = (u + w - x)//Q1; var(('N', u, w), 0, TH3*TH2)
    info = []
    for k, p in enumerate(pats):
        rw, cw = weights(p); var(('z', k), 0, NLINES)
        r = defaultdict(int); c = defaultdict(int)
        for v in rw: r[v] += 1
        for v in cw: c[v] += 1
        info.append((p[2], dict(r), dict(c), [sum(v**e for v in rw) for e in range(5)],
                     [sum(v**e for v in cw) for e in range(5)]))
    rows = []
    def eq(co, rhs, lab):
        co = {idx[k]: v for k, v in co.items() if v}
        rows.append((co, rhs, rhs, lab))
    Lsz = x*TH2
    for tag, X in (('n', U), ('m', W)):
        eq({(tag, u): 1 for u in X}, TH3, f'{tag}0')
        eq({(tag, u): u for u in X}, Q1*Lsz, f'{tag}1')
        eq({(tag, u): u*(u - 1) for u in X}, Lsz*(Q1*x + q*q - 1), f'{tag}2')
    eq({('z', k): 1 for k in range(len(pats)) if info[k][0] == 1}, Lsz, 'L')
    eq({('z', k): 1 for k in range(len(pats)) if info[k][0] == 0}, NLINES - Lsz, 'notL')
    for u in U:
        co = {('z', k): info[k][1].get(u, 0) for k in range(len(pats))}; co[('n', u)] = -TH2; eq(co, 0, f'ptline{u}')
        co = {('z', k): info[k][1].get(u, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('n', u)] = -u; eq(co, 0, f'ptL{u}')
    for w in W:
        co = {('z', k): info[k][2].get(w, 0) for k in range(len(pats))}; co[('m', w)] = -TH2; eq(co, 0, f'plline{w}')
        co = {('z', k): info[k][2].get(w, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('m', w)] = -w; eq(co, 0, f'plL{w}')
    for (u, w), s in S.items():
        co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats))}; co[('N', u, w)] = -Q1; eq(co, 0, f'flag{u},{w}')
        co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('N', u, w)] = -s; eq(co, 0, f'flagL{u},{w}')
    for u in U:
        for w in W:
            if (u, w) not in S:
                co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats))}
                if any(co.values()): eq(co, 0, f'noflag{u},{w}')
    K = Q1*x + q*q - 1
    for u in U:
        co = {('N', u, w): 1 for w in W if (u, w) in S}; co[('n', u)] = -TH2; eq(co, 0, f'pt-planes{u}')
        co = {('N', u, w): w for w in W if (u, w) in S}; co[('n', u)] = -(q*u + Lsz); eq(co, 0, f'pt-planes-w{u}')
        co = {('N', u, w): S[u, w]*(w - 1) for w in W if (u, w) in S}; co[('n', u)] = -u*K; eq(co, 0, f'star2-{u}')
    for w in W:
        co = {('N', u, w): 1 for u in U if (u, w) in S}; co[('m', w)] = -TH2; eq(co, 0, f'pl-points{w}')
        co = {('N', u, w): u for u in U if (u, w) in S}; co[('m', w)] = -(q*w + Lsz); eq(co, 0, f'pl-points-u{w}')
        co = {('N', u, w): S[u, w]*(u - 1) for u in U if (u, w) in S}; co[('m', w)] = -w*K; eq(co, 0, f'plane2-{w}')
    return {'vars': names, 'rows': rows, 'patterns': pats, 'x': x, 'n': n}

def check_farkas(sm, y):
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

def main():
    certs = sys.argv[1]
    files = sorted(f for f in os.listdir(certs) if f.startswith('gm_q11_x') and f.endswith('.json'))
    allok = True; ncert = 0; bad = []
    for fn in files:
        d = json.load(open(os.path.join(certs, fn))); x = d['x']
        if d['q'] != q: bad.append((fn, 'q')); allok = False
        if residues(x) != d['residues']: bad.append((fn, 'residues')); allok = False
        for n in residues(x):
            c = d['certs'][str(n)]; ncert += 1
            sm = build(x, n)
            if len(sm['patterns']) != c['patterns'] or len(sm['vars']) != c['vars'] or len(sm['rows']) != c['rows']:
                bad.append((x, n, 'dims', len(sm['patterns']), c['patterns'], len(sm['vars']), c['vars'], len(sm['rows']), c['rows'])); allok = False; continue
            labels_ok = all(sm['rows'][int(i)][3] == lab for i, lab in c['labels'].items())
            y = {int(i): F(v) for i, v in c['y'].items()}
            ok, margin = check_farkas(sm, y)
            ok = ok and labels_ok
            print(f'q={q} x={x} n={n}: {len(sm["patterns"])} patterns, {len(sm["rows"])} rows; cert on {len(y)} rows: '
                  f'{"VALID" if ok else "INVALID"} (margin {margin})', flush=True)
            if not ok: bad.append((x, n, 'cert')); allok = False
    print(f'checked {ncert} certificates in {len(files)} files; bad {bad[:5]}')
    print('VERDICT:', 'all 32 PG(3,11) certificates valid (fresh system)' if allok and ncert == 32 else 'FAILED')
    sys.exit(0 if allok and ncert == 32 else 1)

if __name__ == '__main__':
    main()
