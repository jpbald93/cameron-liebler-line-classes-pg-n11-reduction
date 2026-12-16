import sys, time
from ortools.sat.python import cp_model
import system, pg4_classify as pc, lines_ext
q = 9; X = pc.feasible_list(q, 'pg3sys')
def get(r, L, planes=False, ext=True):
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=L in pc.trivial_sizes(q, r))
    return lines_ext.extend(sm, planes=planes) if ext else sm
def solve(sm, tl):
    m = cp_model.CpModel(); xs = [m.NewIntVar(int(lo), int(hi), str(nm)) for nm, lo, hi in sm['vars']]
    for co, lo, hi, _ in sm['rows']:
        e = sum(int(c)*xs[j] for j, c in co.items())
        if lo is not None and hi is not None and lo == hi: m.Add(e == int(lo))
        else:
            if lo is not None: m.Add(e >= int(lo))
            if hi is not None: m.Add(e <= int(hi))
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 2
    st = s.Solve(m); sol = None
    if st in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        sol = {nm: s.Value(v) for (nm, _, _), v in zip(sm['vars'], xs) if s.Value(v) and nm[0] in 'nNMl' and not nm.startswith('lam')}
    return s.StatusName(st), sol
if __name__ == '__main__':
    tl = float(sys.argv[1]); planes = sys.argv[2] == '1'; ext = sys.argv[3] == '1'
    for arg in sys.argv[4:]:
        r, L = map(int, arg.split(','))
        t = time.time(); st, sol = solve(get(r, L, planes, ext), tl)
        print(r, L, 'planes' if planes else '', 'ext' if ext else 'base', st, round(time.time() - t, 1), sol, flush=True)
