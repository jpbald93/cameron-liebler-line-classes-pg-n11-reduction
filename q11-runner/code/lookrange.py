import sys, json, time
import pg4_classify as pc, system, lines_ext2, soplex_primal
q = 9; mode = sys.argv[1]; r, L = map(int, sys.argv[2].split(','))
X = pc.feasible_list(q, mode)
S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
kmin, kmax = pc.krange(q, r, S)
sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
smx = lines_ext2.extend(sm); smx['rows'] = [rw for rw in smx['rows'] if not rw[3].startswith('H')]
lo = [v[1] for v in smx['vars']]; hi = [v[2] for v in smx['vars']]; V = smx['vars']
x = soplex_primal.primal(smx, lo, hi)
print('feasible point:', {V[i][0]: float(v) for i, v in x.items() if V[i][0][0] in 'nNM' and v}, flush=True)
print('  line types used:', {V[i][0]: float(v) for i, v in x.items() if V[i][0].startswith('l') and not V[i][0].startswith('lam') and v}, flush=True)
for nm in [v[0] for v in V if v[0].startswith('n') and v[2] > 0] + [f'N{x}' for x in S]:
    j = next(i for i, v in enumerate(V) if v[0] == nm)
    a = soplex_primal.primal(smx, lo, hi, obj={j: 1}); b = soplex_primal.primal(smx, lo, hi, obj={j: -1})
    print(nm, float(a.get(j, 0)) if a else None, float(b.get(j, 0)) if b else None, flush=True)
