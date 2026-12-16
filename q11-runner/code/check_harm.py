#!/usr/bin/env python3
"""Theorem 6.1: re-check, for every representative residue r and every maximal harmless set M (runs/harm/summary.json),
all certificates of the run with A = {48, 61} + M, residue r only (check_certs.py with RESIDUES=r).
Appends one line per run to ../runs/harm/check_harm.txt (resumable)."""
import json, subprocess, os, sys
summ = json.load(open('../runs/harm/summary.json'))
out = sys.argv[1] if len(sys.argv) > 1 else '../runs/harm/check_harm.txt'   # verify.sh passes a fresh file
done = open(out).read() if os.path.exists(out) else ''
allok = True
for r, v in sorted(summ.items(), key=lambda t: int(t[0])):
    if not v['complete']:
        print(f'r={r}: search incomplete'); allok = False; continue
    for M in v['maximal_harmless']:
        mode = 'pg3test:' + '+'.join(map(str, sorted([48, 61] + M)))
        key = f'r={r} {mode}'
        if key in done:
            line = [l for l in done.splitlines() if l.startswith(key + ' ')][0]
        else:
            p = subprocess.run(['python3', 'check_certs.py', '11', mode, f'../runs/harm/r{r}_' + '_'.join(map(str, M))],
                               capture_output=True, text=True, env=dict(os.environ, RESIDUES=r))
            verdict = [l for l in p.stdout.splitlines() if l.startswith('VERDICT')]
            line = f'{key} {verdict[0] if verdict else "ERROR " + p.stderr[-300:]}'
            open(out, 'a').write(line + '\n')
        print(line, flush=True)
        allok = allok and 'all pairs certified' in line
print('VERDICT HARM:', 'all maximal harmless sets certified' if allok else 'NOT all certified')
