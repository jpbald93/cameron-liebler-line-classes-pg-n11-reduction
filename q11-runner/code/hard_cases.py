#!/usr/bin/env python3
"""Branch-and-bound with exact Farkas leaves for the sizes left open by pipeline.py (node limit raised)."""
import sys, json, gzip, time, os, threading
sys.setrecursionlimit(1000000); threading.stack_size(1 << 29)
import pg4_classify as pc, system, pipeline
q = int(sys.argv[1]); mode = sys.argv[2]; outdir = sys.argv[3]; r = int(sys.argv[4]); Ls = [int(a) for a in sys.argv[5:]]
X = pc.feasible_list(q, mode)
S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
kmin, kmax = pc.krange(q, r, S); triv = pc.trivial_sizes(q, r)
def work():
  for L in Ls:
    t = time.time()
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
    st, tree, nodes = pipeline.refute(sm, maxnodes=int(os.environ.get('MAXNODES', '200000')))
    ok = pipeline.check_tree(sm, tree) if tree else None
    print(f'q={q} {mode} r={r} |L|={L}: {st[:150]} nodes={nodes} exact-check={ok} ({time.time()-t:.0f}s)', flush=True)
    if tree:
        with gzip.open(f'{outdir}/hard_q{q}_{mode}_r{r}_L{L}.json.gz', 'wt') as fo:
            json.dump({'L': L, 'forced': L in triv, 'tree': tree}, fo)
th = threading.Thread(target=work); th.start(); th.join()
