"""float LP bounds (guidance only) on p_u, h_w over Pi_q(x,nu); writes fb_q{q}_x{x}_n{nu}.json"""
import sys, json, math, time, numpy as np, highspy
import _paths, gmsys
q = int(sys.argv[1])
for tok in sys.argv[2:]:
    x, nu = map(int, tok.split(':')); t0 = time.time()
    sm = gmsys.build(q, x, nu, quad_aggregates=False)
    N = len(sm['vars']); lo0 = [v[1] for v in sm['vars']]; hi0 = [v[2] for v in sm['vars']]
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    h.addVars(N, np.array(lo0, dtype=float), np.array(hi0, dtype=float))
    for co, rl, rh, _ in sm['rows']:
        if not co: continue
        mx = max(abs(c) for c in co.values()); s = 1.0/mx
        ii = np.array(list(co.keys()), dtype=np.int32); vv = np.array([c*s for c in co.values()])
        h.addRow(rl*s, rh*s, len(ii), ii, vv)
    h.run(); st = h.modelStatusToString(h.getModelStatus())
    out = {}
    if st == 'Optimal':
        for j, (nm, _, _) in enumerate(sm['vars']):
            if nm[0] not in 'nm': continue
            res = []
            for sense in (1, -1):
                c = np.zeros(N); c[j] = sense; h.changeColsCost(N, np.arange(N, dtype=np.int32), c); h.run()
                res.append(h.getInfo().objective_function_value*sense)
            out[str(nm)] = [math.ceil(res[0] - 1e-6), math.floor(res[1] + 1e-6)]
    json.dump({'q': q, 'x': x, 'nu': nu, 'status': st, 'bounds': out}, open(f'fb_q{q}_x{x}_n{nu}.json', 'w'))
    print(x, nu, st, len(sm['patterns']), {k: v for k, v in out.items() if v[1] > 0}, f'{time.time()-t0:.0f}s', flush=True)
