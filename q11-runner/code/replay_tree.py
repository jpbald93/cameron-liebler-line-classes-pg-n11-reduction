#!/usr/bin/env python3
"""Certified refutation of a hard case: SCIP (scip_tree.py, pure LP branch-and-bound) proposes the branching
tree; we replay it with our own LP solves (HiGHS) and attach an exact Farkas certificate to every leaf.
Leaves where this fails (and sides of a split that SCIP never created) are refuted by our own branch and bound
(pipeline.refute) from the bounds at that node.  The result is re-checked exactly by pipeline.check_tree.
usage: python3 replay_tree.py q mode r L [L ...]   -> runs/q{q}{mode}/hard_q{q}_{mode}_r{r}_L{L}.json.gz"""
import sys, json, gzip, time, math, threading, os
sys.setrecursionlimit(100000); threading.stack_size(1 << 28)
import pg4_classify as pc, system, pipeline, scip_tree

def replay(sm, nodes, depth=0):
    idx = {nm: j for j, (nm, _, _) in enumerate(sm['vars'])}
    children = {}
    root = None
    for nid, d in nodes.items():
        if d['parent'] is None: root = nid
        else: children.setdefault(d['parent'], []).append(nid)
    stats = {'leaves': 0, 'fallback': 0, 'internal': 0, 'leafstatus': {}, 'open': 0}
    FB = int(os.environ.get('FALLBACK_NODES', '20000'))

    def sub_with(bounds):
        sub = dict(sm); sub['vars'] = [(nm, bounds[j][0], bounds[j][1]) for j, (nm, _, _) in enumerate(sm['vars'])]
        return sub

    def own(bounds):
        stats['fallback'] += 1
        if depth < 3:
            for ft in (1e-5, 1e-4, 1e-3, 1e-9):
                sub = sub_with(bounds)
                st, nn, nd = scip_tree.solve_system(sub, 'pscost', 60, ft)
                print(f'      [depth {depth}] sub-SCIP feastol {ft}: {st}, {nn} nodes', flush=True)
                if st == 'infeasible' and len(nd) > 1 and all(list(d['ndomchg'])[1:] == [0, 0] for d in nd.values()):
                    t, sst = replay(sub, nd, depth + 1)
                    if sst['open'] == 0:
                        stats['sub_scip'] = stats.get('sub_scip', 0) + 1
                        return t
        st, tree, nn = pipeline.refute(sub_with(bounds), maxnodes=FB)
        if tree is None:
            stats['open'] += 1
            stats.setdefault('open_bounds', []).append([(j, lo, hi) for j, (lo, hi) in enumerate(bounds) if (lo, hi) != (sm['vars'][j][1], sm['vars'][j][2])])
            return {'open': st[:80]}
        return tree

    def leaf(bounds):
        stats['leaves'] += 1
        if any(lo > hi for lo, hi in bounds): return {'empty': True}
        sub = sub_with(bounds)
        for variant in (0, 1, 2, 3):
            h, scale, st = pipeline.lp_solve(sub, variant)
            stats['leafstatus'][f'{variant}:{st}'] = stats['leafstatus'].get(f'{variant}:{st}', 0) + 1
            if st == 'Infeasible':
                y = pipeline.leaf_cert(sub, h, scale)
                if y is not None: return {'cert': pipeline.int_cert(y)}
        return own(bounds)

    def rec(nid, bounds):
        ch = children.get(nid, [])
        if not ch: return leaf(bounds)
        stats['internal'] += 1
        # each child carries one branching bound change on the same variable
        info = []
        for c in ch:
            br = nodes[c]['branch']
            assert len(br) == 1, br
            nm, b, bt = br[0]
            nm = nm[2:] if nm.startswith('t_') else nm
            info.append((c, idx[nm], b, bt))
        j = info[0][1]; assert all(t[1] == j for t in info)
        down = [t for t in info if t[3] == 1]; up = [t for t in info if t[3] == 0]
        assert len(down) <= 1 and len(up) <= 1 and len(info) == len(down) + len(up)
        if down: s = int(round(down[0][2]))
        else: s = int(round(up[0][2])) - 1
        if down and up: assert int(round(up[0][2])) == s + 1
        b1 = list(bounds); b1[j] = (bounds[j][0], min(bounds[j][1], s))
        b2 = list(bounds); b2[j] = (max(bounds[j][0], s + 1), bounds[j][1])
        t1 = rec(down[0][0], b1) if down else (own(b1) if b1[j][0] <= b1[j][1] else {'empty': True})
        t2 = rec(up[0][0], b2) if up else (own(b2) if b2[j][0] <= b2[j][1] else {'empty': True})
        return {'var': j, 'split': s, 'le': t1, 'ge': t2}

    out = {}
    def work(): out['tree'] = rec(root, [(lo, hi) for _, lo, hi in sm['vars']])
    th = threading.Thread(target=work); th.start(); th.join()
    return out['tree'], stats

if __name__ == '__main__':
    q, mode, r = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    br = os.environ.get('BRANCHRULE', 'pscost')
    for L in map(int, sys.argv[4:]):
        t0 = time.time()
        X = pc.feasible_list(q, mode)
        S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
        kmin, kmax = pc.krange(q, r, S)
        sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in pc.trivial_sizes(q, r)))
        rf = os.environ.get('ROOT_FEASTOL'); ts = time.time()
        st, nn, nodes = scip_tree.solve_system(sm, br, 900, float(rf) if rf else None); sec = time.time() - ts
        nodes = {int(k): v for k, v in nodes.items()}
        assert st == 'infeasible', st
        assert all(list(d['ndomchg'])[1:] == [0, 0] and d['ndomchg'][0] == len(d['branch']) for d in nodes.values()), 'non-branching domain changes'
        tree, stats = replay(sm, nodes)
        ok = [None]
        def chk(): ok[0] = pipeline.check_tree(sm, tree)
        th = threading.Thread(target=chk); th.start(); th.join()
        fn = f'runs/q{q}{mode}/hard_q{q}_{mode}_r{r}_L{L}.json.gz'
        if stats.get('open_bounds'):
            json.dump(stats['open_bounds'], open(f'runs/open_leaves_q{q}_{mode}_r{r}_L{L}.json', 'w'))
        stats.pop('open_bounds', None)
        if ok[0]:
            with gzip.open(fn, 'wt') as fo: json.dump({'L': L, 'forced': L in pc.trivial_sizes(q, r), 'tree': tree, 'scip_branching': br}, fo)
        print(f'q={q} {mode} r={r} |L|={L}: SCIP {st} {nn} nodes ({sec:.1f}s); replay {stats}; exact check {ok[0]}; '
              f'{time.time()-t0:.0f}s', flush=True)
