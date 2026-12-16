#!/usr/bin/env python3
"""Counting system for a Cameron-Liebler line class L of PG(3,q) with parameter x (line-pattern system in the spirit
of Gavrilyuk-Matkin, J. Combin. Des. 26 (2018), Sec. 3, rederived from first principles).

Notation.  u_P = number of lines of L through the point P ("point weight"), w_pi = number of lines of L in the plane
pi ("plane weight"), s(P,pi) = number of lines of L through P in pi for P in pi.  Facts used (all classical):
  (F1) |L| = x(q^2+q+1); a line of L meets (q+1)x + q^2 - 1 other lines of L, a line not in L meets (q+1)x lines of L.
  (F2) for P in pi:  u_P + w_pi = x + (q+1) s(P,pi)                     (Penttila 1991)
  (F3) C(x,2) + w(w-x) = 0 (mod q+1) for every plane, and dually for points (Gavrilyuk-Metsch 2014); with (F2) all point
       weights are = n and all plane weights = x - n (mod q+1) for one residue n.
Pattern of a line l (points P_1..P_{q+1}, planes pi_1..pi_{q+1} through l):  t_ij = number of lines of L other than l
through P_i in pi_j.  With point weights c:  t_ij = alpha_i + beta_j (alpha normalised by min alpha = 0), 0 <= t_ij <= q,
sum alpha + sum beta = x + (q-1) chi,  sum t_ij^2 = x(q+x) (chi = 0) or x^2+(q-2)x+q^3+q^2-q+1 (chi = 1),  where chi = [l in L].
Row sums + chi are the weights of the points of l, column sums + chi the weights of the planes through l.

Unknowns: n_u (points of weight u), m_w (planes of weight w), N_uw (incident point-plane pairs of weights (u,w)),
z_p (lines with pattern p).  All equations below are linear with integer coefficients."""
import itertools, math, re
from collections import defaultdict

def row_group(lab):
    """equation group of a row label: P1 moments, P2 line counts, P3 point-line and plane-line incidences,
    P4 flag equations, P5 point-plane incidence equations, Q quadratic aggregates (optional)."""
    if lab in ('n0', 'n1', 'n2', 'm0', 'm1', 'm2'): return 'P1'
    if lab in ('L', 'notL'): return 'P2'
    if re.fullmatch(r'(ptline|ptL|plline|plL)\d+', lab): return 'P3'
    if re.fullmatch(r'(flag|flagL|noflag)\d+,\d+', lab): return 'P4'
    if re.fullmatch(r'(pt-planes|pt-planes-w|star2-|pl-points|pl-points-u|plane2-)\d+', lab): return 'P5'
    return 'Q'

def residues(q, x):
    return [m for m in range(q + 1) if (x*(x - 1)//2 + m*(m - x)) % (q + 1) == 0]

def patterns(q, x, n):
    """all (alpha, beta, chi) with the conditions above and row weights = n (mod q+1)."""
    Q1 = q + 1
    betas = defaultdict(list)                     # (B, B2) -> list of beta multisets
    for b in itertools.combinations_with_replacement(range(q + 1), Q1):
        betas[(sum(b), sum(v*v for v in b))].append(b)
    out = []
    for chi in (0, 1):
        tsum = x + (q - 1)*chi
        tsq = x*(q + x) if chi == 0 else x*x + (q - 2)*x + q**3 + q*q - q + 1
        for a in itertools.combinations_with_replacement(range(q + 1), Q1):
            if a[0] != 0: continue
            A = sum(a); A2 = sum(v*v for v in a); B = tsum - A
            if B < 0: continue
            rem = tsq - 2*A*B
            if rem % Q1: continue
            B2 = rem//Q1 - A2
            if (B + chi) % Q1 != n: continue
            for b in betas.get((B, B2), ()):
                if a[-1] + b[-1] <= q:
                    out.append((a, b, chi))
    return out

def weights(q, pat):
    a, b, chi = pat; Q1 = q + 1; A = sum(a); B = sum(b)
    return [Q1*ai + B + chi for ai in a], [A + Q1*bj + chi for bj in b]

def build(q, x, n, quad_aggregates=True):
    Q1 = q + 1; th2 = q*q + q + 1; th3 = (q**4 - 1)//(q - 1); nlines = (q*q + 1)*th2; Lsz = x*th2
    pats = patterns(q, x, n)
    U = [u for u in range(th2 + 1) if u % Q1 == n]
    W = [w for w in range(th2 + 1) if w % Q1 == (x - n) % Q1]
    names = []; idx = {}
    def var(nm, lo, hi): idx[nm] = len(names); names.append((nm, lo, hi))
    for u in U: var(('n', u), 0, th3)
    for w in W: var(('m', w), 0, th3)
    S = {}
    for u in U:
        for w in W:
            if (u + w - x) % Q1 == 0 and 0 <= (u + w - x)//Q1 <= Q1:
                S[u, w] = (u + w - x)//Q1; var(('N', u, w), 0, th3*th2)
    info = []
    for k, p in enumerate(pats):
        rw, cw = weights(q, p); var(('z', k), 0, nlines)
        r = defaultdict(int); c = defaultdict(int)
        for v in rw: r[v] += 1
        for v in cw: c[v] += 1
        info.append((p[2], dict(r), dict(c), [sum(v**e for v in rw) for e in range(5)], [sum(v**e for v in cw) for e in range(5)]))
    rows = []
    def eq(co, rhs, lab):
        co = {idx[k]: v for k, v in co.items() if v}
        rows.append((co, rhs, rhs, lab))
    def add(co, k, v): co[k] = co.get(k, 0) + v
    # (a)-(c) moments of point and plane weights
    for tag, X in (('n', U), ('m', W)):
        eq({(tag, u): 1 for u in X}, th3, f'{tag}0')
        eq({(tag, u): u for u in X}, Q1*Lsz, f'{tag}1')
        eq({(tag, u): u*(u - 1) for u in X}, Lsz*(Q1*x + q*q - 1), f'{tag}2')
    # (d) lines
    eq({('z', k): 1 for k in range(len(pats)) if info[k][0] == 1}, Lsz, 'L')
    eq({('z', k): 1 for k in range(len(pats)) if info[k][0] == 0}, nlines - Lsz, 'notL')
    # (e),(f) point-line and plane-line incidences
    for u in U:
        co = {('z', k): info[k][1].get(u, 0) for k in range(len(pats))}; co[('n', u)] = -th2; eq(co, 0, f'ptline{u}')
        co = {('z', k): info[k][1].get(u, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('n', u)] = -u; eq(co, 0, f'ptL{u}')
    for w in W:
        co = {('z', k): info[k][2].get(w, 0) for k in range(len(pats))}; co[('m', w)] = -th2; eq(co, 0, f'plline{w}')
        co = {('z', k): info[k][2].get(w, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('m', w)] = -w; eq(co, 0, f'plL{w}')
    # (g) incident point-plane-line flags
    for (u, w), s in S.items():
        co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats))}; co[('N', u, w)] = -Q1; eq(co, 0, f'flag{u},{w}')
        co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats)) if info[k][0] == 1}; co[('N', u, w)] = -s; eq(co, 0, f'flagL{u},{w}')
    for u in U:
        for w in W:
            if (u, w) not in S:
                co = {('z', k): info[k][1].get(u, 0)*info[k][2].get(w, 0) for k in range(len(pats))}
                if any(co.values()): eq(co, 0, f'noflag{u},{w}')
    # (h)-(j) incidences and in-plane / in-star moments
    K = Q1*x + q*q - 1
    for u in U:
        co = {('N', u, w): 1 for w in W if (u, w) in S}; co[('n', u)] = -th2; eq(co, 0, f'pt-planes{u}')
        co = {('N', u, w): w for w in W if (u, w) in S}; co[('n', u)] = -(q*u + Lsz); eq(co, 0, f'pt-planes-w{u}')
        co = {('N', u, w): S[u, w]*(w - 1) for w in W if (u, w) in S}; co[('n', u)] = -u*K; eq(co, 0, f'star2-{u}')
    for w in W:
        co = {('N', u, w): 1 for u in U if (u, w) in S}; co[('m', w)] = -th2; eq(co, 0, f'pl-points{w}')
        co = {('N', u, w): u for u in U if (u, w) in S}; co[('m', w)] = -(q*w + Lsz); eq(co, 0, f'pl-points-u{w}')
        co = {('N', u, w): S[u, w]*(u - 1) for u in U if (u, w) in S}; co[('m', w)] = -w*K; eq(co, 0, f'plane2-{w}')
    if quad_aggregates:
        # pairs of distinct points lie on exactly one line: sum over lines of sum_{P != Q on l} f(u_P) g(u_Q)
        # = (sum_P f(u_P))(sum_Q g(u_Q)) - sum_P f g (u_P); linear when sum f, sum g are known moments (deg <= 2).
        for tag, X, pos in (('n', U, 3), ('m', W, 4)):
            M = {0: th3, 1: Q1*Lsz, 2: Lsz*(Q1*x + q*q - 1) + Q1*Lsz}
            for i in range(3):
                for j in range(i, 3):
                    co = {('z', k): info[k][pos][i]*info[k][pos][j] - info[k][pos][i + j] for k in range(len(pats))}
                    rhs = M[i]*M[j]
                    for u in X: add(co, (tag, u), u**(i + j))           # move - sum_u u^(i+j) n_u to the left
                    eq(co, rhs, f'{tag}pair{i}{j}')
            # per weight u: sum over lines through points of weight u of sum_{Q != P on l} g(u_Q) = n_u (M_g - g(u))
            for u in X:
                for j in (1, 2):
                    key = 1 if tag == 'n' else 2
                    co = {('z', k): info[k][key].get(u, 0)*(info[k][pos][j] - u**j) for k in range(len(pats))}
                    co[(tag, u)] = -(M[j] - u**j); eq(co, 0, f'{tag}star{u},{j}')
    return {'vars': names, 'rows': rows, 'q': q, 'x': x, 'n': n, 'patterns': pats, 'U': U, 'W': W, 'S': S, 'idx': idx}

if __name__ == '__main__':
    import sys
    q, x = int(sys.argv[1]), int(sys.argv[2])
    for n in residues(q, x):
        sm = build(q, x, n)
        print(f'q={q} x={x} n={n}: patterns {len(sm["patterns"])} (chi=1: {sum(1 for p in sm["patterns"] if p[2])}), vars {len(sm["vars"])}, rows {len(sm["rows"])}')
