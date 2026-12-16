#!/usr/bin/env python3
"""Pair constraints for the line-type extension of Sigma_q (lines_ext):
every two distinct points lie on exactly one line, so for indices k <= k'
   sum_tau m_k(tau) m_k'(tau) l_tau = n_k n_k'      (k < k'),
   sum_tau m_k(tau) (m_k(tau) - 1) l_tau = n_k (n_k - 1)   (k = k').
The products are relaxed with McCormick inequalities for the current bounds of n_k (and tangent cuts for the
squares), which is valid for every integer point with n in the box.  Functions:
  base(r, L)            -> line-type system (lines_ext.extend of system.build) for q = 9, mode pg3sys
  with_pairs(sm, box)   -> sm plus w-variables and envelope rows for the box {k: (lo, hi)} of the n_k."""
import system, pg4_classify as pc, lines_ext
q = 9
X = pc.feasible_list(q, 'pg3sys')

def base(r, L, planes=False, mode='pg3sys'):
    XX = pc.feasible_list(q, mode)
    S = sorted(set(x for x in XX if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    return lines_ext.extend(sm, planes=planes)

def nindex(sm):
    return {int(nm[1:]): j for j, (nm, lo, hi) in enumerate(sm['vars']) if nm.startswith('n') and nm[1:].lstrip('-').isdigit() and hi > 0}

def with_pairs(sm, box, tangents=(), cross=True):
    V = list(sm['vars']); rows = list(sm['rows'])
    ni = nindex(sm); ks = sorted(ni)
    types = sm['line_types']; base_l = next(j for j, (nm, _, _) in enumerate(V) if nm.startswith('l') and not nm.startswith('lam'))
    for a in ks:
        for b in ks:
            if b < a or (a != b and not cross): continue
            la, ha = box[a]; lb, hb = box[b]
            w = len(V); V.append((f'w{a}_{b}', 0, ha*hb))
            co = {}
            for i, (t, chi) in enumerate(types):
                c = t.count(a)*(t.count(b) - (1 if a == b else 0))
                if c: co[base_l + i] = c
            co[w] = -1; rows.append((co, 0, 0, f'pair{a}_{b}'))
            na, nb = ni[a], ni[b]
            if a == b:
                # w = n(n-1):  w >= (2t-1) n - t^2 (tangents at integers t), w <= secant through lo, hi
                for t in set(tangents) | {la, ha, (la + ha)//2}:
                    rows.append(({w: 1, na: -(2*t - 1)}, -t*t, None, f'tan{a}_{t}'))
                rows.append(({w: 1, na: -(la + ha - 1)}, None, -la*ha, f'sec{a}'))
            else:
                # McCormick for w = n_a n_b
                rows.append(({w: 1, na: -lb, nb: -la}, -la*lb, None, f'mc1_{a}_{b}'))
                rows.append(({w: 1, na: -hb, nb: -ha}, -ha*hb, None, f'mc2_{a}_{b}'))
                rows.append(({w: 1, na: -lb, nb: -ha}, None, -ha*lb, f'mc3_{a}_{b}'))
                rows.append(({w: 1, na: -hb, nb: -la}, None, -la*hb, f'mc4_{a}_{b}'))
    out = dict(sm); out['vars'] = [(nm, (box[int(nm[1:])][0] if j in ni.values() else lo), (box[int(nm[1:])][1] if j in ni.values() else hi)) for j, (nm, lo, hi) in enumerate(V)]
    out['rows'] = rows
    return out
