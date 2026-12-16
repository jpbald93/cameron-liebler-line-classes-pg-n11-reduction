import json, gzip, sys, collections
from fractions import Fraction as F
import pipeline
q, mode = int(sys.argv[1]), sys.argv[2]
th3 = q**3+q**2+q+1; th2 = q*q+q+1
tot = collections.Counter(); maxbits = 0; leaves = 0
for r in range(q+1):
    s = json.load(open(f'runs/q{q}{mode}/summary_q{q}_{mode}_r{r}.json'))
    if 'note' in s: print(r, 'no admissible parameter'); continue
    div = []; lp = []; bb = []
    for line in gzip.open(f'runs/q{q}{mode}/certs_q{q}_{mode}_r{r}.jsonl.gz', 'rt'):
        d = json.loads(line); t = d['tree']
        if 'trivial' in t: div.append(d['L'])
        elif 'cert' in t:
            lp.append(d['L']); leaves += 1
            maxbits = max(maxbits, max(abs(int(v)).bit_length() for v in t['cert'].values()))
        else: bb.append(d['L'])
    allL = pipeline.sizes(q, r)
    sieve = [L for L in allL if ((q+1)*F(L, th3)) % th2 in (0, q+1)]
    surv = sorted(set(allL) - set(div))
    print(f'r={r}: sizes {len(allL)}, divisibility {len(div)}, LP {len(lp)}, B&B {len(bb)}, open {s["open"]}; survivors==sieve: {surv == sieve}')
    tot['sizes'] += len(allL); tot['div'] += len(div); tot['lp'] += len(lp); tot['bb'] += len(bb); tot['open'] += len(s['open'])
print(dict(tot), 'max multiplier bits', maxbits)
