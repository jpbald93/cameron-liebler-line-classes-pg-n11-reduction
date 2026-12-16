import sys, json, itertools, subprocess, time
import pg4_classify as pc, system, lines_ext2, soplex_cert, pipeline
q = 9
def opens_for(mode, r):
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    if not S: return S, []
    kmin, kmax = pc.krange(q, r, S); triv = pc.trivial_sizes(q, r); out = []
    for L in pipeline.sizes(q, r):
        sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in triv)
        st, tree, nodes = pipeline.refute(sm)
        if tree is None: out.append(L)
    return S, out
def flags(mode, r, L):
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    smx = lines_ext2.extend(sm); smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
    lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]
    st, y = soplex_cert.farkas(smx, lo, hi, tl=3000)
    return st
extras = [int(a) for a in sys.argv[2].split(',')]; k = int(sys.argv[1])
for combo in itertools.combinations(extras, k):
    mode = 'pg3test:' + '+'.join(map(str, (40, 41) + combo))
    for r in (0, 5):
        t = time.time(); S, op = opens_for(mode, r)
        res = {L: flags(mode, r, L) for L in op}
        print(json.dumps({'mode': mode, 'r': r, 'S': S, 'open': op, 'flags': res, 'sec': round(time.time() - t)}), flush=True)
