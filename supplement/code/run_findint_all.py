"""Run findint.py on every open pair (worker w of 2); skips pairs that already have a solution file."""
import json, os, sys, subprocess, time
w = int(sys.argv[1]); NW = int(sys.argv[2])
d = json.load(open('../runs/p11/open_pairs.json'))
pairs = [(int(r), L) for r in ['0', '3', '4', '6'] for L in d[r]]
for i, (r, L) in enumerate(pairs):
    if i % NW != w: continue
    out = f'../runs/intsol/r{r}_L{L}.json'
    if os.path.exists(out): continue
    t0 = time.time()
    p = subprocess.run(['timeout', '900', 'python3', 'findint.py', str(r), str(L), 'none', '600', 'highs', out],
                       capture_output=True, text=True)
    lines = [l for l in p.stdout.splitlines() if not l.startswith(('Running HiGHS', 'Includes', 'Copyright'))]
    st = [l for l in lines if l.startswith(('highs', 'exact'))]
    print(r, L, 'FOUND' if os.path.exists(out) else 'none', ' | '.join(st), f'{time.time()-t0:.0f}s', flush=True)
