import sys, time
import export_lp, system
q, mode, r = 11, 'pg3sys', int(sys.argv[1]); tl = float(sys.argv[2])
for L in map(int, sys.argv[3:]):
    sm = export_lp.build(q, mode, r, L); t0 = time.time()
    st, sol = system.solve_cpsat(sm, tl=tl, workers=1)
    info = ''
    if sol is not None:
        info = {nm: v for (nm, lo, hi), v in zip(sm['vars'], sol) if v and nm[0] in 'nNM'}
    print(r, L, st, f'{time.time()-t0:.0f}s', info, flush=True)
