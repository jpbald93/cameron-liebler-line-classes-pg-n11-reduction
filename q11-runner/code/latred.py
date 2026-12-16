"""Do the equations of the reduced line-flag system (dead line types removed) have an integer solution at all?
lattice.reform (unit elimination + HNF, FLINT).  If not, CL8's check_lattice_infeasible certificate is returned."""
import sys, time, json, pickle, gzip
import reduce_flags, lattice
r, L = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time()
A, red, keep, dead, _ = reduce_flags.reduce(r, L)
print(f'reduced {len(red["vars"])} x {len(red["rows"])}, {time.time()-t0:.0f}s', flush=True)
ref = lattice.reform(red, weights=[1]*len(red['vars']))
print('keys', list(ref.keys()), f'{time.time()-t0:.0f}s', flush=True)
if 'lattice_infeasible' in ref:
    u = {int(i): tuple(v) for i, v in ref['lattice_infeasible'].items()}
    print('LATTICE INFEASIBLE; certificate on', len(u), 'rows; check', lattice.check_lattice_infeasible(red, u), flush=True)
    pickle.dump({'r': r, 'L': L, 'dead': dead, 'u': u}, gzip.open(f'../runs/dwfull/latinf_{r}_{L}.pkl.gz', 'wb'))
elif 'Q' in ref:
    print('integer solutions of the equations exist; lattice dimension', len(ref['Q']), flush=True)
