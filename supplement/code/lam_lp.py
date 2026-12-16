#!/usr/bin/env python3
"""Write the lattice-reformulated problem (lattice.lam_model) as an LP file with free integer variables l0..l{d-1}."""
def write(lm, fn, header=''):
    def term(c, j): return f'{"+" if c > 0 else "-"} {abs(c)} l{j}'
    with open(fn, 'w') as f:
        f.write('\\ ' + header + '\n')
        f.write('Minimize\n obj: 0 l0\nSubject To\n')
        for i, (co, lo, hi, lab) in enumerate(lm['rows']):
            lhs = ' '.join(term(c, j) for j, c in sorted(co.items()))
            if lo is not None: f.write(f' c{i}g: {lhs} >= {lo}\n')
            if hi is not None: f.write(f' c{i}l: {lhs} <= {hi}\n')
        f.write('Bounds\n')
        for j in range(len(lm['vars'])): f.write(f' l{j} free\n')
        f.write('General\n')
        for j in range(len(lm['vars'])): f.write(f' l{j}\n')
        f.write('End\n')
