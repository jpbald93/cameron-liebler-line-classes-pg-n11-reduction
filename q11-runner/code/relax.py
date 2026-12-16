"""IPM infeasibility test of relaxations of the line-flag system (rows dropped by label prefix). Guidance only.
usage: python3 relax.py r L DROP1,DROP2,...   (prefixes of row labels to drop)"""
import sys, time, re, numpy as np, highspy
import flagcert
q = 11; r, L = int(sys.argv[1]), int(sys.argv[2]); drop = [d for d in sys.argv[3].split(',') if d]
t0 = time.time(); smx = flagcert.flag_system(q, r, L)
keep = [i for i, rw in enumerate(smx['rows']) if rw[0] and not any(re.match(d + r'(_|\d|$)', rw[3]) for d in drop)]
used = sorted({j for i in keep for j in smx['rows'][i][0]})
print('drop', drop, 'rows', len(keep), 'of', len(smx['rows']), 'vars used', len(used), f'{time.time()-t0:.0f}s', flush=True)
solver = sys.argv[4] if len(sys.argv) > 4 else 'ipm'
h, sc = flagcert.highs_model(smx, keep, solver, 900.0)
if solver == 'ipm': h.setOptionValue('run_crossover', 'off')
h.run(); print('LP', h.modelStatusToString(h.getModelStatus()), f'{time.time()-t0:.0f}s', flush=True)
