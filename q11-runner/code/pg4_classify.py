#!/usr/bin/env python3
"""Moment/ILP elimination for Cameron-Liebler line classes of PG(4,q).

usage: python3 pg4_classify.py q {gm|modular} r [r ...]

For every plane residue r (all planes contain = r mod q+1 lines of L), the solid parameters lie in
S_r = {x in X : r in R(x)} (plus trivial types for r in {0,1}), where X is the list of possible parameters of
Cameron-Liebler line classes in PG(3,q):
  modular: x <= 2 or x >= q^2-1 (trivial), or q < x < q^2+1-q with the Gavrilyuk-Metsch modular equality
           solvable (Metsch 2010 excludes 2 < x <= q, complements included);
  gm:      for q = 7, 8 the lists left open by Gavrilyuk-Matkin.
Stage 1: for every |L| with the integrality conditions, CP-SAT tests the aggregated moment system
         (moments_ilp.run).  Stage 2: survivors are tested with the local model (local_ilp.model); for
         sizes of trivial classes we additionally require at least one nontrivial solid.
"""
import sys, time
from math import comb
from fractions import Fraction as F
sys.setrecursionlimit(10000)
import moments_ilp, local_ilp
from ortools.sat.python import cp_model

GM = {3: [5], 4: [7], 5: [10, 13], 7: [18, 21, 24, 25], 8: [22, 25, 27, 28, 29, 31]}  # q <= 5: complete lists (Drudge; Govaerts-Penttila; Gavrilyuk-Matkin)

# GM pattern-only: keep the parameters that Gavrilyuk-Matkin exclude only by their Gurobi computation
GMPAT = {8: [11, 18, 19, 20, 22, 25, 27, 28, 29, 31]}

# subsets of the Gavrilyuk-Matkin exclusions, to find which ones the PG(4,8) argument needs:
# mode 'gm+<x>+<y>...' allows the listed parameters (and complements) in addition to GM's open list
GMSUB = True

# parameters of PG(3,q) (x <= (q^2+1)/2) NOT excluded by the certified PG(3,q) line-pattern system (gm/gmsys.py)
PG3TEST = True  # mode 'pg3test:a+b+...' admits exactly the listed non-trivial parameters (and complements)
PG3SYS = {7: [18, 21, 24, 25], 8: [22, 25, 27, 28, 29, 31], 9: [26, 30, 32, 36, 37, 40, 41], 11: [37, 40, 41, 42, 45, 48, 49, 50, 53, 56, 57, 58, 61]}

def feasible_list(q, mode):
    N = q*q + 1
    if mode.startswith('gm+'):
        extra = [int(t) for t in mode.split('+')[1:]]
        half = sorted(set(GM[q]) | set(extra))
        return sorted(set(half) | {N - x for x in half})
    if mode.startswith('pg3test'):
        half = [int(t) for t in mode.split(':')[1].split('+')]
        return sorted(set(half) | {N - x for x in half})
    if mode == 'pg3sys':
        half = PG3SYS[q]
        return sorted(set(half) | {N - x for x in half})
    if mode == 'gm':
        half = GM[q]
    elif mode == 'gmpat':
        half = GMPAT[q]
    else:
        half = [x for x in range(q+1, N//2 + 1) if any((comb(x, 2) + n*(n - x)) % (q+1) == 0 for n in range(q+1))]
    nontriv = sorted(set(half) | {N - x for x in half})
    return nontriv

def residues(q, x):
    return [n for n in range(q+1) if (comb(x, 2) + n*(n - x)) % (q+1) == 0]

def trivial_types(q, r):
    N = q*q + 1
    if r == 1: return [1, 2, N-1, N]
    if r == 0: return [0, 1, N-2, N-1]
    return []

def krange(q, r, S):
    lo, hi = 10**9, -10**9
    for x in S:
        # 0 <= (q+1)k - r + x <= q^2+q+1
        a = -((x - r) // (q+1)) if (x - r) % (q+1) == 0 else -((x - r) // (q+1))
        kmin = -((x - r) // (q+1))
        kmin = (r - x + q) // (q+1) if (r - x) > 0 else -((x - r) // (q+1))
        # robust:
        kmin = min(k for k in range(-q*q, q*q) if (q+1)*k - r + x >= 0)
        kmax = max(k for k in range(-q*q, q*q) if (q+1)*k - r + x <= q*q+q+1)
        lo, hi = min(lo, kmin), max(hi, kmax)
    return lo, hi

def trivial_sizes(q, r):
    th3 = q**3+q**2+q+1; nl = (q**5-1)*(q**4-1)//((q**2-1)*(q-1)); hyp = (q**2+1)*(q**2+q+1)
    if r == 1: return {hyp, hyp + th3, nl - th3, nl}
    if r == 0: return {0, th3, nl - hyp, nl - hyp - th3}
    return set()

def main():
    q = int(sys.argv[1]); mode = sys.argv[2]; rs = [int(a) for a in sys.argv[3:]]
    X = feasible_list(q, mode)
    print(f'q={q} mode={mode} nontrivial parameters: {X}', flush=True)
    for r in rs:
        t0 = time.time()
        S = sorted(set([x for x in X if r in residues(q, x)]) | set(trivial_types(q, r)))
        if not [x for x in S]:
            print(f'r={r}: no admissible solid parameter -> impossible', flush=True); continue
        kmin, kmax = krange(q, r, S)
        surv = moments_ilp.run(q, r, S, kmin, kmax)
        print(f'r={r}: S={S} k in [{kmin},{kmax}]; stage 1 survivors: {surv}  ({time.time()-t0:.0f}s)', flush=True)
        triv = trivial_sizes(q, r)
        for item in surv:
            L = item[0]
            st, sol = local_ilp.model(q, r, S, kmin, kmax, L, tl=600, extra=True, force_nontrivial=(L in triv))
            print(f'   |L|={L}{" (trivial size, nontrivial solid forced)" if L in triv else ""}: {st}', sol if sol else '', flush=True)
        print(f'r={r} done ({time.time()-t0:.0f}s)', flush=True)

if __name__ == '__main__':
    main()
