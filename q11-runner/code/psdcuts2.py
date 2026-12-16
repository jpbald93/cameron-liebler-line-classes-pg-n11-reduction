#!/usr/bin/env python3
"""Moment-matrix cuts for the line-flag system (Section 11).

For the solids of parameter x, let p(T) = (p_k(T))_k be the numbers of points of each index in the solid T.  For every
integer vector (v_0, v_k):  sum_T (v_0 + sum_k v_k p_k(T))^2 >= 0, and
   sum_T p_k(T) p_k'(T) = sum_t m_k(t) m_k'(t) mu[t,x]          (k != k': two points lie on exactly one line)
   sum_T p_k(T)^2       = sum_t m_k(t)(m_k(t)-1) mu[t,x] + a[k,x],
so the cut  sum_t mu[t,x] ((v.m(t))^2 - sum_k v_k^2 m_k(t)) + sum_k (v_k^2 + 2 v_0 v_k) a[k,x] + v_0^2 N_x >= 0
is valid.  The same holds for the planes of type j with lambda[t,j], b[k,j], M_j.  Cuts are separated from the current
LP solution (exact, SoPlex) by eigenvectors of the moment matrices, rounded to integers.
usage: python3 psdcuts.py MODE r,L [maxiter]"""
import sys, time, json, math
import numpy as np
from fractions import Fraction as F
import pg4_classify as pc, system, lines_ext2, soplex_primal, soplex_cert
q = 9

def flag_system(mode, r, L, withH=False):
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    smx = lines_ext2.extend(sm)
    if not withH: smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
    return smx

def groups(smx):
    """moment groups: ('solid', x) and ('plane', j) with the variable indices needed for the cuts."""
    V = smx['vars']; idx = {nm: i for i, (nm, _, _) in enumerate(V)}
    types = smx['line_types']; S = smx['S']
    js = sorted(int(nm[1:]) for nm, _, _ in V if nm.startswith('M'))
    ks = sorted(int(nm[1:]) for nm, lo, hi in V if nm.startswith('n') and nm[1:].lstrip('-').isdigit() and hi > 0)
    G = []
    for x in S:
        cnt = idx[f'N{x}']; pt = {k: idx[f'a{k}_{x}'] for k in ks if f'a{k}_{x}' in idx}
        inc = [(idx[f'mu{i}_{x}'], t) for i, (t, chi) in enumerate(types) if f'mu{i}_{x}' in idx]
        G.append((('solid', x), cnt, pt, inc))
    for j in js:
        cnt = idx[f'M{j}']; pt = {k: idx[f'b{k}_{j}'] for k in ks if f'b{k}_{j}' in idx}
        inc = [(idx[f'lam{i}_{j}'], t) for i, (t, chi) in enumerate(types) if f'lam{i}_{j}' in idx]
        G.append((('plane', j), cnt, pt, inc))
    return G

def moment_matrix(g, xval):
    name, cnt, pt, inc = g; ks = sorted(pt)
    n = len(ks); M = np.zeros((n + 1, n + 1))
    M[0, 0] = float(xval.get(cnt, 0))
    for a, k in enumerate(ks):
        M[0, a + 1] = M[a + 1, 0] = float(xval.get(pt[k], 0)); M[a + 1, a + 1] += float(xval.get(pt[k], 0))
    for vi, t in inc:
        w = float(xval.get(vi, 0))
        if not w: continue
        m = np.array([t.count(k) for k in ks], dtype=float)
        M[1:, 1:] += w*(np.outer(m, m) - np.diag(m))
    return ks, M

def cut_row(g, ks, v):
    name, cnt, pt, inc = g; v0 = v[0]; vk = dict(zip(ks, v[1:]))
    co = {}
    if v0: co[cnt] = v0*v0
    for k in ks:
        c = vk[k]*vk[k] + 2*v0*vk[k]
        if c: co[pt[k]] = co.get(pt[k], 0) + c
    for vi, t in inc:
        s = sum(vk[k]*t.count(k) for k in ks); c = s*s - sum(vk[k]*vk[k]*t.count(k) for k in ks)
        if c: co[vi] = co.get(vi, 0) + c
    return (co, 0, None, f'psd_{name[0]}{name[1]}_' + '_'.join(map(str, v)))

def separate(G, xval, maxcuts=60, scale=60):
    cuts = []
    for g in G:
        ks, M = moment_matrix(g, xval)
        if M[0, 0] <= 0: continue
        d = np.sqrt(np.maximum(np.diag(M), 1.0)); Mn = M/np.outer(d, d)
        w, U = np.linalg.eigh(Mn)
        for e in range(len(w)):
            if w[e] > -1e-9: break
            u = U[:, e]/d
            u = u/np.max(np.abs(u))
            for sc in (scale, 6*scale, 36*scale):
                v = [int(round(sc*c)) for c in u]
                if not any(v): continue
                row = cut_row(g, ks, v)
                val = sum(F(c)*xval.get(i, 0) for i, c in row[0].items())
                if val < 0:
                    cuts.append((float(val), row)); break
    # integer variance cuts: sum_T (p_k(T) - c)(p_k(T) - c - 1) >= 0 with c = floor(mean), for every group and index
    for g in G:
        name, cnt, pt, inc = g
        Nv = xval.get(cnt, 0)
        if not Nv: continue
        ks = sorted(pt)
        for k in ks:
            av = xval.get(pt[k], 0); c = math.floor(av/Nv)
            co = {}
            for vi, t in inc:
                mk = t.count(k)
                if mk > 1: co[vi] = co.get(vi, 0) + mk*(mk - 1)
            co[pt[k]] = co.get(pt[k], 0) + 1 - (2*c + 1)
            co[cnt] = co.get(cnt, 0) + c*(c + 1)
            val = sum(F(cc)*xval.get(i, 0) for i, cc in co.items())
            if val < 0: cuts.append((float(val), ({i: cc for i, cc in co.items() if cc}, 0, None, f'ivar_{name[0]}{name[1]}_{k}_{c}')))
    cuts.sort(key=lambda c: c[0])
    return [r for _, r in cuts[:maxcuts]]

if __name__ == '__main__':
    mode = sys.argv[1]; r, L = map(int, sys.argv[2].split(',')); maxit = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    smx = flag_system(mode, r, L); G = groups(smx)
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    for it in range(maxit):
        t = time.time(); xv = soplex_primal.primal(smx, lo, hi, tl=5000)
        if xv is None:
            st, y = soplex_cert.farkas(smx, lo, hi, tl=5000)
            print(json.dumps({'iter': it, 'status': st, 'support': len(y) if y else None, 'cuts': sum(1 for rw in smx['rows'] if rw[3].startswith(('psd', 'ivar')))}), flush=True)
            if st == 'cert':
                json.dump({'mode': mode, 'r': r, 'L': L, 'cuts': [[{str(i): c for i, c in rw[0].items()}, rw[3]] for rw in smx['rows'] if rw[3].startswith(('psd', 'ivar'))]},
                          open(f'runs/psd_{mode.replace(":", "_")}_{r}_{L}.json', 'w'))
            break
        cuts = separate(G, xv)
        ns = {smx['vars'][i][0]: round(float(v), 2) for i, v in xv.items() if smx['vars'][i][0][0] in 'n' and smx['vars'][i][0][1:].lstrip('-').isdigit() and v}
        print(json.dumps({'iter': it, 'lp_sec': round(time.time() - t), 'new_cuts': len(cuts), 'n': ns}), flush=True)
        if not cuts: print('no violated cut found'); break
        smx['rows'] += cuts
