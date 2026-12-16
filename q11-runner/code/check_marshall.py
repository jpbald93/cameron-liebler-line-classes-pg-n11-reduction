#!/usr/bin/env python3
"""Exact check of the certificates that use the theorem of Marshall [Mar26] (q = 9): files two_{r}_{L}, marshall_{r}_{L}
and mod3_{r}_{L} in a run directory.  The extra rows are rebuilt here from their definitions (Lemma 11.3 of the paper):
  T: at most limit-1 points have an index outside {a,b}, with (limit-1)*theta_3 < theta_4 (then some solid has only
     indices a, b);
  M: for every solid parameter x and every pair (a,b) as in Lemma 11.3(c):  sum_{k not in {a,b}} a[k,x] >= N_x;
  X: as M, but for a, b = r (mod 3) the stronger row  sum_{k != r mod 3} a[k,x] + 92 sum_{k = r mod 3, k not in {a,b}} a[k,x]
     >= 92 N_x  (Lemma 11.3(b),(c)), and the neighbouring-parameter rows of Lemma 11.3(a).
The pair condition (index-a points per line in a solid with indices a, b only form a non-empty subset of {2,5} or of
{5,8}) is recomputed here.  Returns 'T', 'M', 'X' or None."""
import os, json, gzip
from fractions import Fraction as F
import system, cert_flags, pg4_classify as pc

def check(q, mode, rundir, r, L, files=None):
    fT, fM, fX = (files or {}).get('T', f'{rundir}/two_{r}_{L}.json.gz'), (files or {}).get('M', f'{rundir}/marshall_{r}_{L}.json.gz'), \
        (files or {}).get('X', f'{rundir}/mod3_{r}_{L}.json.gz')
    have = [k for k, f in (('T', fT), ('M', fM), ('X', fX)) if os.path.exists(f)]
    if not have: return None
    assert q == 9
    th2, th3, th4 = q*q + q + 1, 1 + q + q*q + q**3, 1 + q + q*q + q**3 + q**4
    def types(a, b):   # numbers t of index-a points on a line of a solid all of whose points have index a or b
        return {t for t in range(q + 2) if a*t + b*(q + 1 - t) in (r, r + q)}
    def marshall_ok(a, b):
        t = types(a, b); return bool(t) and (t <= {2, 5} or t <= {5, 8})
    smx = cert_flags.flag_system(mode, r, L, with_bounds=True)
    idx = {nm: i for i, (nm, _, _) in enumerate(smx['vars'])}
    kind = have[0]
    c = json.load(gzip.open({'T': fT, 'M': fM, 'X': fX}[kind], 'rt')); assert (c['r'], c['L']) == (r, L)
    if kind == 'T':
        a, b, lim = c['a'], c['b'], c['limit']
        if not (marshall_ok(a, b) and (lim - 1)*th3 < th4): return None
        co = {idx[nm]: 1 for nm, lo, hi in smx['vars'] if nm[0] == 'n' and nm[1:].lstrip('-').isdigit() and int(nm[1:]) not in (a, b) and hi > 0}
        smx['rows'] = smx['rows'] + [(co, lim, None, f'two_{a}_{b}')]
    else:
        rows = list(smx['rows'])
        for x in smx['S']:
            ks = sorted(int(nm[1:].split('_')[0]) for nm in idx if nm[0] == 'a' and nm.endswith(f'_{x}'))
            for i, a in enumerate(ks):
                for b in ks[i + 1:]:
                    if not marshall_ok(a, b): continue
                    if kind == 'X' and (a - r) % 3 == 0 and (b - r) % 3 == 0:
                        co = {idx[f'a{k}_{x}']: (1 if (k - r) % 3 else th2 + 1) for k in ks if k not in (a, b)}
                        co[idx[f'N{x}']] = -(th2 + 1); rows.append((co, 0, None, f'M3R_{x}_{a}_{b}'))
                    else:
                        co = {idx[f'a{k}_{x}']: 1 for k in ks if k not in (a, b)}; co[idx[f'N{x}']] = -1
                        rows.append((co, 0, None, f'M3_{x}_{a}_{b}'))
        if kind == 'X':
            Xadm = set(pc.feasible_list(q, mode)) | {0, 1, 2, q*q - 1, q*q, q*q + 1}
            for x in smx['S']:
                for nm in idx:
                    if nm[0] == 'a' and nm.endswith(f'_{x}'): deg = (q + 1)*int(nm[1:].split('_')[0]) - r + x
                    elif nm[0] == 'e' and nm[1:].split('_')[0] == str(x): deg = (q + 1)*int(nm.split('_')[1]) + r
                    else: continue
                    if (deg == 0 and x + 1 not in Xadm) or (deg == th2 and x - 1 not in Xadm):
                        rows.append(({idx[nm]: 1}, 0, 0, f'D_{nm}'))
        smx['rows'] = rows
    if not all(int(i) < len(smx['rows']) and smx['rows'][int(i)][3] == lab for i, lab in c['labels'].items()): return None
    return kind if system.check_farkas(smx, {int(i): F(v) for i, v in c['y'].items()})[0] else None
