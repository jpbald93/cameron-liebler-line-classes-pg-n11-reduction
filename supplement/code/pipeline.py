#!/usr/bin/env python3
"""Certified elimination for Cameron-Liebler line classes of PG(4,q).

usage: python3 pipeline.py q {gm|modular} outdir r [r ...]

For each plane residue r and each admissible size |L| (C = |L|/theta_3 = t - q r/(q+1), t integer), the exact
system of system.build is refuted by a branch-and-bound tree whose leaves carry exact Farkas certificates
(checked in rational arithmetic by system.check_farkas).  Sizes of trivial classes are run with the extra
constraint 'at least one solid with nontrivial parameter'.  Results: outdir/summary_q{q}_{mode}_r{r}.json and
outdir/certs_q{q}_{mode}_r{r}.jsonl.gz (one line per size: branching tree with integer multipliers).
Cases that cannot be certified (LP feasible with integral solution, depth limit) are reported as OPEN.
"""
import sys, json, gzip, time, math, os
from fractions import Fraction as F
import numpy as np
import system, certify, pg4_classify as pc

MAXNODES = int(os.environ.get("MAXNODES", "60"))
LPTIME = float(os.environ.get("LPTIME", "0"))      # optional HiGHS time limit per LP (seconds); 0 = none
VERBOSE = os.environ.get("VERBOSE", "") == "1"


def lp_solve(sysm, variant=0):
    h, scale = certify.lp(sysm)
    if variant == 1:
        h.setOptionValue('presolve', 'off')
    elif variant == 2:
        h.setOptionValue('presolve', 'off'); h.setOptionValue('simplex_strategy', 4)
    elif variant == 3:
        h.setOptionValue('simplex_scale_strategy', 0)
    if LPTIME > 0: h.setOptionValue('time_limit', LPTIME)
    h.run()
    st = h.modelStatusToString(h.getModelStatus())
    return h, scale, st


def leaf_cert(sysm, h, scale):
    _s, ok, ray = h.getDualRay()
    if not ok: return None
    ray = list(ray); mx = max(abs(v) for v in ray) or 1.0
    for tol in (0.0, 1e-13, 1e-11, 1e-9):
        for sign in (1, -1):
            y = {i: sign*F(v)*scale[i] for i, v in enumerate(ray) if abs(v) > tol*mx}
            good, margin = system.check_farkas(sysm, y)
            if good: return y
    return None


def int_cert(y):
    D = 1
    for v in y.values(): D = D*v.denominator//math.gcd(D, v.denominator)
    yi = {i: int(v*D) for i, v in y.items()}
    g = 0
    for v in yi.values(): g = math.gcd(g, v)
    return {str(i): v//g for i, v in yi.items()}


def branch_order(sysm):
    # prefer aggregated counts, then local incidence counts
    pri = {c: i for i, c in enumerate(os.environ.get('BRANCH', 'NnMaeb'))}
    return sorted(range(len(sysm['vars'])), key=lambda j: pri.get(sysm['vars'][j][0][0], 9))


def refute(sysm, maxnodes=MAXNODES):
    """Returns (status, tree).  tree: {'cert': {...}} or {'trivial': label} or {'var': j, 'split': s, 'le': t1, 'ge': t2}"""
    lab = system.trivially_infeasible(sysm)
    if lab is not None: return 'INFEASIBLE', {'trivial': lab}, 0
    order = branch_order(sysm)
    count = [0]

    def rec(bounds):
        count[0] += 1
        if count[0] > maxnodes: raise RuntimeError('node limit')
        sub = dict(sysm); sub['vars'] = [(nm, bounds[j][0], bounds[j][1]) for j, (nm, _, _) in enumerate(sysm['vars'])]
        if any(lo > hi for lo, hi in bounds): return {'empty': True}
        st = None
        for variant in (0, 1, 2, 3):
            h, scale, st = lp_solve(sub, variant)
            if st == 'Infeasible':
                y = leaf_cert(sub, h, scale)
                if y is not None: return {'cert': int_cert(y)}
            elif st == 'Optimal':
                break
            elif 'Time limit' in st:
                raise RuntimeError('LP time limit')
        if st != 'Optimal':
            # numerical trouble: split the widest-domain variable in the branching order and continue
            for j in order:
                lo, hi = bounds[j]
                if lo < hi:
                    s = (lo + hi)//2
                    b1 = list(bounds); b1[j] = (lo, s)
                    b2 = list(bounds); b2[j] = (s + 1, hi)
                    return {'var': j, 'split': s, 'le': rec(b1), 'ge': rec(b2)}
            raise RuntimeError('LP status ' + str(st))
        xv = list(h.getSolution().col_value)
        for j in order:
            v = xv[j]
            if abs(v - round(v)) > 1e-6:
                s = math.floor(v)
                b1 = list(bounds); b1[j] = (bounds[j][0], s)
                b2 = list(bounds); b2[j] = (s + 1, bounds[j][1])
                return {'var': j, 'split': s, 'le': rec(b1), 'ge': rec(b2)}
        raise RuntimeError('integral LP point (possible solution) ' +
                           str({sysm['vars'][j][0]: round(xv[j]) for j in range(len(xv)) if round(xv[j]) and sysm['vars'][j][0][0] in 'nNM'}))

    try:
        tree = rec([(lo, hi) for _, lo, hi in sysm['vars']])
        return 'INFEASIBLE', tree, count[0]
    except RuntimeError as ex:
        return 'OPEN: ' + str(ex)[:300], None, count[0]


def check_tree(sysm, tree, bounds=None):
    """Independent exact re-check of a refutation tree."""
    if bounds is None: bounds = [(lo, hi) for _, lo, hi in sysm['vars']]
    if 'trivial' in tree: return system.trivially_infeasible(sysm) is not None
    if 'empty' in tree: return any(lo > hi for lo, hi in bounds)
    if 'cert' in tree:
        sub = dict(sysm); sub['vars'] = [(nm, bounds[j][0], bounds[j][1]) for j, (nm, _, _) in enumerate(sysm['vars'])]
        y = {int(i): F(v) for i, v in tree['cert'].items()}
        return system.check_farkas(sub, y)[0]
    j, s = tree['var'], tree['split']
    b1 = list(bounds); b1[j] = (bounds[j][0], min(bounds[j][1], s))
    b2 = list(bounds); b2[j] = (max(bounds[j][0], s + 1), bounds[j][1])
    return check_tree(sysm, tree['le'], b1) and check_tree(sysm, tree['ge'], b2)


def sizes(q, r):
    th3 = q**3+q**2+q+1; nlines = (q**5-1)*(q**4-1)//((q**2-1)*(q-1))
    out = []
    for t in range(0, nlines + 2):
        C = t - F(q*r, q+1)
        if C < 0: continue
        L = C*th3
        if L > nlines: break
        assert L.denominator == 1
        out.append(int(L))
    return out


def main():
    q = int(sys.argv[1]); mode = sys.argv[2]; outdir = sys.argv[3]; rs = [int(a) for a in sys.argv[4:]]
    os.makedirs(outdir, exist_ok=True)
    X = pc.feasible_list(q, mode)
    print(f'q={q} mode={mode} nontrivial PG(3,q) parameters allowed: {X}', flush=True)
    for r in rs:
        t0 = time.time()
        S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
        summ = {'q': q, 'mode': mode, 'r': r, 'S': S, 'results': {}}
        if not S:
            summ['note'] = 'no admissible solid parameter'
            print(f'r={r}: no admissible solid parameter', flush=True)
            json.dump(summ, open(f'{outdir}/summary_q{q}_{mode}_r{r}.json', 'w'), indent=1); continue
        kmin, kmax = pc.krange(q, r, S)
        summ['k'] = [kmin, kmax]
        triv = pc.trivial_sizes(q, r)
        Ls = sizes(q, r)
        nodes_tot = 0; opens = []
        with gzip.open(f'{outdir}/certs_q{q}_{mode}_r{r}.jsonl.gz', 'wt') as fo:
            for L in Ls:
                forced = L in triv
                sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=forced)
                res = refute(sm)
                st, tree, nodes = res
                nodes_tot += nodes
                summ['results'][L] = {'status': st, 'forced': forced, 'nodes': nodes}
                if VERBOSE: print(f'   r={r} |L|={L}: {st} ({nodes} nodes, {time.time()-t0:.0f}s)', flush=True)
                if tree is not None:
                    fo.write(json.dumps({'L': L, 'forced': forced, 'tree': tree}) + '\n')
                else:
                    opens.append(L); print(f'   r={r} |L|={L}{" (forced)" if forced else ""}: {st}', flush=True)
        summ['open'] = opens; summ['n_sizes'] = len(Ls); summ['nodes'] = nodes_tot; summ['seconds'] = round(time.time() - t0)
        json.dump(summ, open(f'{outdir}/summary_q{q}_{mode}_r{r}.json', 'w'), indent=1)
        print(f'r={r}: S={S} k in [{kmin},{kmax}]; {len(Ls)} sizes; LP nodes {nodes_tot}; open {opens} ({time.time()-t0:.0f}s)', flush=True)


if __name__ == '__main__':
    main()
