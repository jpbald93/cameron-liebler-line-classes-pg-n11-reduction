#!/usr/bin/env python3
"""Minimal harmful sets of unknown PG(3,11) parameters, per representative residue.
A set A of parameters (half range, with complements implied) is harmful for residue r if the pipeline with mode
pg3test:48+61+A leaves pairs (r, L) open.  Feasibility of Sigma is monotone in S, so only sets with no harmful
subset are tested.  Results appended to ../runs/harm/harm.jsonl (resumable)."""
import itertools, json, os, re, subprocess, sys
import pg4_classify as pc
U = [37, 40, 41, 42, 45, 49, 50, 53, 56, 57, 58]
os.makedirs('../runs/harm', exist_ok=True); db = '../runs/harm/harm.jsonl'
done = {}
if os.path.exists(db):
    for l in open(db):
        d = json.loads(l); done[(d['r'], tuple(d['A']))] = d['open']
def relevant(r):
    return [x for x in U if r in pc.residues(11, x) or r in pc.residues(11, 122 - x)]
def run(r, A):
    if (r, tuple(A)) in done: return done[(r, tuple(A))]
    mode = 'pg3test:' + '+'.join(map(str, sorted([48, 61] + list(A))))
    out = f'../runs/harm/r{r}_' + '_'.join(map(str, A))
    env = dict(os.environ, MAXNODES='6', LPTIME='20')
    p = subprocess.run(['python3', 'pipeline.py', '11', mode, out, str(r)], capture_output=True, text=True, env=env)
    m = re.search(r'open \[([^\]]*)\]', p.stdout)
    op = [int(t) for t in m.group(1).split(',') if t.strip()] if m else ('none' if 'no admissible' in p.stdout else 'ERR')
    done[(r, tuple(A))] = op
    open(db, 'a').write(json.dumps({'r': r, 'A': list(A), 'open': op}) + '\n')
    print(r, A, op, flush=True)
    return op
for r in [int(a) for a in sys.argv[1:]] or [0, 3, 4, 6]:
    R = relevant(r); harm = []
    for size in range(1, len(R) + 1):
        cands = [A for A in itertools.combinations(R, size) if not any(set(h) <= set(A) for h in harm)]
        # only sets all of whose (size-1)-subsets are harmless (tested) are candidates
        if not cands: break
        for A in cands:
            op = run(r, A)
            if isinstance(op, list) and op: harm.append(A)
    print('r', r, 'relevant', R, 'minimal harmful', harm, flush=True)
