"""Cross-check of the sieve (Lemma 4.1): count the pairs (r, |L|) of PG(4,11) and those with D = 12C = 0, 12, 19, 126
mod 133; compare with the refutation labels in runs/p11 (sieve = non-integral right-hand side of the second moment)."""
import os, sys, json, gzip
from fractions import Fraction as F
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'code'))
import pipeline, pg4_classify as pc
q = 11; tot = surv = 0; sieved = 0
for r in range(q + 1):
    X = pc.feasible_list(q, 'pg3sys')
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    if not S: continue
    keep = set()
    for L in pipeline.sizes(q, r):
        tot += 1; D = F(12*L, 1464); assert D.denominator == 1
        if int(D) % 133 in (0, 12, 19, 126): surv += 1; keep.add(L)
    for line in gzip.open(os.path.join(R, 'runs', 'p11', f'certs_q11_pg3sys_r{r}.jsonl.gz'), 'rt'):
        d = json.loads(line)
        if d['tree'].get('trivial') == 'pt2':
            sieved += 1; assert d['L'] not in keep, (r, d['L'])
print(f'pairs {tot}; satisfying the sieve lemma {surv}; refuted by the non-integral second moment {sieved}')
print('VERDICT SIEVE', 'OK' if tot == 10738 and surv == 326 and sieved == tot - surv else 'FAILED')
