#!/usr/bin/env python3
"""Rows from the neighbouring-parameter rule.  In PG(3,q) a Cameron-Liebler line class with parameter x and a
point P on no line of the class gives the class  L u Star(P)  with parameter x+1; a point on theta_2 lines of the
class gives  L \\ Star(P)  with parameter x-1; the same holds for a plane pi with no line, or all lines, of the
class (Line(pi)).  So in a solid section with parameter x, a point of degree 0 (resp. theta_2) or a plane of
degree 0 (resp. theta_2) can only occur if x+1 (resp. x-1) is an admissible parameter.  A point of index k has
degree (q+1)k - r + x in a solid with parameter x, a plane of type j has degree (q+1)j + r (Lemma index).
Admissible parameters: the parameters of the mode (with complements) and the trivial ones 0,1,2,q^2-1,q^2,q^2+1."""
import pg4_classify as pc

def allowed(q, mode):
    return set(pc.feasible_list(q, mode)) | {0, 1, 2, q*q - 1, q*q, q*q + 1}

def degree_rows(q, r, mode, smx):
    th2 = q*q + q + 1; ok = allowed(q, mode); idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}; out = []
    for x in smx['S']:
        for nm in idx:
            if nm[0] == 'a' and nm.endswith(f'_{x}'):
                k = int(nm[1:].split('_')[0]); u = (q + 1)*k - r + x
                if (u == 0 and x + 1 not in ok) or (u == th2 and x - 1 not in ok): out.append(({idx[nm]: 1}, 0, 0, f'D_{nm}'))
            if nm[0] == 'e' and nm[1:].split('_')[0] == str(x):
                j = int(nm.split('_')[1]); w = (q + 1)*j + r
                if (w == 0 and x + 1 not in ok) or (w == th2 and x - 1 not in ok): out.append(({idx[nm]: 1}, 0, 0, f'D_{nm}'))
    return out

def extend(smx, mode):
    out = dict(smx); out['rows'] = list(smx['rows']) + degree_rows(smx['q'], smx['r'], mode, smx); return out
