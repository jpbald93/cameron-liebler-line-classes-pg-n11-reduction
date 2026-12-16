#!/usr/bin/env python3
"""LaTeX table of the exact SCIP / VIPR runs from runs/exact/*.log (and certificate sizes if present)."""
import re, os, glob
rows = []
for h in sorted(glob.glob('runs/exact/q8_r*_L*.sha256')):
    b = h[:-7]; m = re.search(r'q8_r(\d)_L(\d+)', b); r, L = int(m.group(1)), int(m.group(2))
    scip = open(b + '.scip.log').read(); chk = open(b + '.viprchk.log').read(); cmp_ = open(b + '.compare.log').read()
    nodes = int(re.search(r'Solving Nodes\s*:\s*(\d+)', scip).group(1))
    t = float(re.search(r'Solving Time \(sec\)\s*:\s*([\d.]+)', scip).group(1))
    st = re.search(r'SCIP Status\s*:\s*(.*)', scip).group(1).strip()
    ok = 'Successfully verified infeasibility.' in chk
    tc = re.search(r'Completed in ([\d.]+) seconds', chk); tc = float(tc.group(1)) if tc else float('nan')
    f = b + '_complete.vipr.opt'
    size = os.path.getsize(f)/1e6 if os.path.exists(f) else float('nan')
    nder = None
    if os.path.exists(f):
        with open(f) as fh:
            for line in fh:
                if line.startswith('DER'): nder = int(line.split()[1]); break
    agree = 'all implied by system.build' in cmp_
    rows.append((r, L, nodes, t, st, nder, size, tc, ok, agree))
    print(r, L, nodes, t, st, nder, f'{size:.0f}MB', tc, ok, agree)
with open('paper/exact_table.tex', 'w') as fo:
    fo.write('\\begin{table}[ht]\n\\centering\\small\n\\begin{tabular}{@{}rrrrrrc@{}}\n\\toprule\n')
    fo.write('$r$ & $|\\cL|$ & nodes & time (s) & derived steps & size (MB) & \\texttt{viprchk}\\\\\n\\midrule\n')
    for r, L, nodes, t, st, nder, size, tc, ok, agree in rows:
        fo.write(f'{r} & {L} & {nodes} & {t:.0f} & {nder} & {size:.0f} & {"verified" if ok and agree else "FAILED"} ({tc:.0f}\\,s)\\\\\n')
    fo.write('\\bottomrule\n\\end{tabular}\n\\caption{Exact SCIP runs (branch-and-bound nodes, solving time on one core of a shared 2-core machine) and VIPR certificates (number of derived constraints, size of the completed and tightened certificate, verification time).}\\label{tab:exact}\n\\end{table}\n')
