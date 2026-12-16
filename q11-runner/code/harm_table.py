"""Summarise ../runs/harm/harm.jsonl: relevant parameters, minimal harmful sets and maximal harmless sets per residue;
prints a LaTeX table and a JSON summary (../runs/harm/summary.json)."""
import json, itertools
import pg4_classify as pc
U = [37, 40, 41, 42, 45, 49, 50, 53, 56, 57, 58]
res = {}
for l in open('../runs/harm/harm.jsonl'):
    d = json.loads(l); res[(d['r'], tuple(d['A']))] = d['open']
out = {}; rows = []
for r in (0, 3, 4, 6):
    R = [x for x in U if r in pc.residues(11, x) or r in pc.residues(11, 122 - x)]
    tested = {A: op for (rr, A), op in res.items() if rr == r}
    harm = [A for A, op in tested.items() if op]
    minimal = sorted([A for A in harm if not any(set(B) < set(A) for B in harm)], key=lambda A: (len(A), A))
    ok = [A for A, op in tested.items() if op == []]
    maximal = []
    for A in ok:
        ext = [tuple(sorted(set(A) | {x})) for x in R if x not in A]
        if all(any(set(B) <= set(E) for B in minimal) for E in ext): maximal.append(A)
    # completeness: every set with no harmful subset has been tested
    complete = all(any(set(B) <= set(A) for B in minimal) or A in tested
                   for k in range(1, len(R) + 1) for A in itertools.combinations(R, k))
    out[r] = {'relevant': R, 'minimal_harmful': minimal, 'maximal_harmless': sorted(maximal), 'complete': complete,
              'open': {','.join(map(str, A)): tested[A] for A in minimal}}
    print(r, 'relevant', R, 'complete', complete); print('  minimal harmful', minimal); print('  maximal harmless', sorted(maximal))
json.dump({str(k): {kk: (vv if kk != 'minimal_harmful' and kk != 'maximal_harmless' else [list(a) for a in vv]) for kk, vv in v.items()} for k, v in out.items()},
          open('../runs/harm/summary.json', 'w'), indent=1)
fmt = lambda A: '\\{' + ','.join(map(str, A)) + '\\}'
allmin = {}
for r in (0, 3, 4, 6):
    for A in out[r]['minimal_harmful']: allmin.setdefault(A, []).append(r)
glob_ = sorted([A for A in allmin if not any(set(B) < set(A) for B in allmin)], key=lambda A: (len(A), A))
json.dump([[list(A), allmin[A]] for A in glob_], open('../runs/harm/global_minimal.json', 'w'))
print('global minimal harmful sets:', len(glob_), glob_)
print(r'\begin{table}[ht]' '\n' r'\centering\footnotesize' '\n' r'\begin{tabular}{@{}lp{0.78\textwidth}@{}}' '\n' r'\toprule')
print(r'size & minimal harmful sets $F$ (residues $r$ at which $F$ leaves pairs open)\\' '\n' r'\midrule')
for k in sorted({len(A) for A in glob_}):
    print(f'${k}$ & ' + ', '.join('$' + fmt(A) + '$\\,(' + ','.join(map(str, allmin[A])) + ')' for A in glob_ if len(A) == k) + r'\\')
print(r'\bottomrule' '\n' r'\end{tabular}')
print(r'\caption{The minimal sets $F\subseteq X_{11}\setminus\{48,61\}$ for which the pipeline with $A=\{48,61\}\cup F$ '
      r'leaves pairs open, over all residues (the residues $r\in\{0,3,4,6\}$ represent the complementary pairs). '
      r'Every set of parameters containing none of them is covered by Theorem~\ref{thm:need}.}\label{tab:harm}' '\n' r'\end{table}')
