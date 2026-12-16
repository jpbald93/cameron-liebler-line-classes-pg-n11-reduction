#!/usr/bin/env python3
"""Write system.build(q, r, S_r, K, L) as a CPLEX-LP file with exact integer coefficients (variables v0..,
rows c0..; names map to system.build order).  usage: python3 export_lp.py q mode r L out.lp"""
import sys
import pg4_classify as pc, system

def build(q, mode, r, L):
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S)
    return system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in pc.trivial_sizes(q, r)))

def write_lp(sm, fn):
    def term(c, j): return f'{"+" if c > 0 else "-"} {abs(c)} v{j}'
    with open(fn, 'w') as f:
        f.write('\\ ' + f"q={sm['q']} r={sm['r']} L={sm['L']} S={sm['S']} forced={sm['forced']}\n")
        f.write('Minimize\n obj: 0 v0\nSubject To\n')
        for i, (coeffs, lo, hi, lab) in enumerate(sm['rows']):
            lhs = ' '.join(term(c, j) for j, c in sorted(coeffs.items()))
            if lo is not None and hi is not None and lo == hi: f.write(f' c{i}: {lhs} = {lo}\n')
            else:
                if lo is not None: f.write(f' c{i}g: {lhs} >= {lo}\n')
                if hi is not None: f.write(f' c{i}l: {lhs} <= {hi}\n')
        f.write('Bounds\n')
        for j, (nm, lo, hi) in enumerate(sm['vars']): f.write(f' {lo} <= v{j} <= {hi}\n')
        f.write('General\n')
        for j in range(len(sm['vars'])): f.write(f' v{j}\n')
        f.write('End\n')

if __name__ == '__main__':
    q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    sm = build(q, mode, r, L)
    assert system.trivially_infeasible(sm) is None
    write_lp(sm, out)
    print(out, len(sm['vars']), 'vars', len(sm['rows']), 'rows')
