#!/usr/bin/env python3
"""Exact branch-and-bound on the lattice reformulation (lattice.lam_model) that writes a VIPR certificate.

Float LPs (HiGHS) only guide the search.  Every pruned node is closed by a Farkas combination computed with SoPlex in
exact rational arithmetic (and written to the certificate as a 'lin' derivation of 0 >= 1); branching and
strong-branching lemmas are 'asm'/'uns' derivations.  The certificate is verified independently by viprchk, and
compare_lat.py checks that its CON section is implied by the reformulated system.
usage: python3 bb5.py q mode r L OUT.vipr"""
import sys, os, re, math, time, subprocess, tempfile, pickle, threading, json
from fractions import Fraction as F
import numpy as np, highspy
import export_lp, lattice

SOPLEX = os.environ.get('SOPLEX', '/tmp/soplex/build/bin/soplex')
INF = highspy.kHighsInf

class Found(Exception): pass

class BB:
    def __init__(self, lm, maxnodes=10**6):
        self.lm = lm; self.d = d = len(lm['vars']); self.rows = lm['rows']
        self.cons = []; self.rowcon = []            # VIPR CON constraints; rowcon[i] = (idx_G or None, idx_L or None)
        for i, (co, lo, hi, lab) in enumerate(self.rows):
            g = l = None
            if lo is not None: g = len(self.cons); self.cons.append((f'c{i}g', 'G', F(lo), co))
            if hi is not None: l = len(self.cons); self.cons.append((f'c{i}l', 'L', F(hi), co))
            self.rowcon.append((g, l))
        self.ders = []
        self.h = highspy.Highs(); h = self.h; h.setOptionValue('output_flag', False)
        h.addVars(d, np.full(d, -INF), np.full(d, INF))
        for co, lo, hi, _ in self.rows:
            idx = np.array(list(co.keys()), dtype=np.int32); val = np.array([float(v) for v in co.values()])
            h.addRow(-INF if lo is None else float(lo), INF if hi is None else float(hi), len(idx), idx, val)
        self.st = {'nodes': 0, 'leaves': 0, 'lemmas': 0, 'lp': 0, 'soplex': 0, 'soplex_feas': 0}
        self.maxnodes = maxnodes; self.t0 = time.time()
        self.tmp = tempfile.mkdtemp()

    def der(self, name, sense, rhs, co, reason):
        self.ders.append((name, sense, F(rhs), co, reason)); return len(self.cons) + len(self.ders) - 1

    def lp(self, lo, hi):
        self.st['lp'] += 1
        self.h.changeColsBounds(self.d, np.arange(self.d, dtype=np.int32),
                                np.array([-INF if v is None else float(v) for v in lo]),
                                np.array([INF if v is None else float(v) for v in hi]))
        self.h.run(); s = self.h.modelStatusToString(self.h.getModelStatus())
        if s == 'Infeasible': return 'inf', None
        if s == 'Optimal': return 'feas', list(self.h.getSolution().col_value)
        self.h.clearSolver(); self.h.run(); s = self.h.modelStatusToString(self.h.getModelStatus())
        if s == 'Infeasible': return 'inf', None
        if s == 'Optimal': return 'feas', list(self.h.getSolution().col_value)
        return 'unk', None

    def soplex(self, lo, hi):
        """exact solve: ('inf', y) with y: row -> Fraction (dual Farkas ray), or ('feas', x) exact primal."""
        self.st['soplex'] += 1
        fn = os.path.join(self.tmp, 'n.lp')
        with open(fn, 'w') as f:
            f.write('Minimize\n obj: 0 l0\nSubject To\n')
            for i, (co, rlo, rhi, _) in enumerate(self.rows):
                lhs = ' '.join(f'{"+" if c > 0 else "-"} {abs(c)} l{j}' for j, c in sorted(co.items()))
                if rlo is not None: f.write(f' g{i}: {lhs} >= {rlo}\n')
                if rhi is not None: f.write(f' h{i}: {lhs} <= {rhi}\n')
            f.write('Bounds\n')
            for j in range(self.d):
                if lo[j] is None and hi[j] is None: f.write(f' l{j} free\n')
                elif lo[j] is None: f.write(f' -inf <= l{j} <= {hi[j]}\n')
                elif hi[j] is None: f.write(f' l{j} >= {lo[j]}\n')
                else: f.write(f' {lo[j]} <= l{j} <= {hi[j]}\n')
            f.write('End\n')
        out = subprocess.run([SOPLEX, '--readmode=1', '--solvemode=2', '-f0', '-o0', '-s0', '-Y', '-X', '-v3', fn],
                             capture_output=True, text=True).stdout
        if 'problem is solved [infeasible]' in out:
            sec = out.split('Dual ray (name, value):')[1]
            y = {}
            for m in re.finditer(r'^([gh])(\d+)\s+(-?\d+(?:/\d+)?)\s*$', sec, re.M):
                i = int(m.group(2)); y[i] = y.get(i, F(0)) + F(m.group(3))
            return 'inf', y
        if 'problem is solved [optimal]' in out:
            sec = out.split('Primal solution (name, value):')[1].split('All other')[0]
            x = [F(0)]*self.d
            for m in re.finditer(r'^l(\d+)\s+(-?\d+(?:/\d+)?)\s*$', sec, re.M): x[int(m.group(1))] = F(m.group(2))
            return 'feas', x
        raise RuntimeError('soplex: ' + out[-1500:])

    def farkas_leaf(self, lo, hi, loi, hii, y):
        """turn the dual ray y into a VIPR 'lin' derivation of 0 >= 1; returns its index or None."""
        mult = {}; beta = F(0); z = [F(0)]*self.d
        for i, yi in y.items():
            if yi == 0: continue
            co, rlo, rhi, _ = self.rows[i]; g, l = self.rowcon[i]
            if yi > 0:
                if g is None: return None
                mult[g] = mult.get(g, 0) + yi; beta += yi*rlo
            else:
                if l is None: return None
                mult[l] = mult.get(l, 0) + yi; beta += yi*rhi
            for j, c in co.items(): z[j] += yi*c
        ub = F(0)
        for j, zj in enumerate(z):
            if zj > 0:
                if hi[j] is None: return None
                mult[hii[j]] = mult.get(hii[j], 0) - zj; ub += zj*hi[j]
            elif zj < 0:
                if lo[j] is None: return None
                mult[loi[j]] = mult.get(loi[j], 0) - zj; ub += zj*lo[j]
        if beta - ub <= 0: return None
        s = 1/(beta - ub)
        mult = {k: v*s for k, v in mult.items() if v}
        self.st['leaves'] += 1
        return self.der(f'F{len(self.ders)}', 'G', 1, {}, ('lin', mult))

    def close(self, lo, hi, loi, hii):
        """exact attempt to close a node: index of a derived 0>=1, or ('feas', x)."""
        st, val = self.soplex(lo, hi)
        if st == 'inf':
            k = self.farkas_leaf(lo, hi, loi, hii, val)
            if k is None: raise RuntimeError('Farkas ray did not verify')
            return k
        self.st['soplex_feas'] += 1
        return ('feas', val)

    def node(self, lo, hi, loi, hii, depth=0):
        self.st['nodes'] += 1
        if self.st['nodes'] > self.maxnodes: raise RuntimeError('node limit')
        if self.st['nodes'] % 200 == 0:
            print(json.dumps({**self.st, 'depth': depth, 'sec': round(time.time()-self.t0)}), flush=True)
        lo, hi, loi, hii = list(lo), list(hi), list(loi), list(hii)
        while True:
            s, x = self.lp(lo, hi)
            exact_x = None
            if s != 'feas':
                c = self.close(lo, hi, loi, hii)
                if not isinstance(c, tuple): return c
                exact_x = c[1]; x = [float(v) for v in exact_x]
            frac = [j for j in range(self.d) if abs(x[j] - round(x[j])) > 1e-6]
            if not frac:
                xi = [round(v) for v in x]
                if self.is_solution(xi): raise Found(xi)
                if exact_x is not None:
                    frac = [j for j in range(self.d) if exact_x[j].denominator != 1]
                if not frac:
                    # float point integral but not feasible: branch on a variable whose exact LP value is fractional
                    st_, ex = self.soplex(lo, hi)
                    if st_ == 'inf':
                        return self.farkas_leaf(lo, hi, loi, hii, ex)
                    frac = [j for j in range(self.d) if ex[j].denominator != 1]
                    x = [float(v) for v in ex]
                    if not frac:
                        xi = [int(v) for v in ex]
                        assert self.is_solution(xi); raise Found(xi)
            # strong branching over the fractional candidates
            lemma = False; best = None
            for j in sorted(frac, key=lambda j: -j):
                sp = math.floor(x[j])
                h1 = list(hi); h1[j] = sp
                s1, x1 = self.lp(lo, h1)
                l2 = list(lo); l2[j] = sp + 1
                s2, x2 = self.lp(l2, hi)
                if s1 == 'inf' or s2 == 'inf':
                    side = 'le' if s1 == 'inf' else 'ge'
                    a_le = self.der(f'A{len(self.ders)}', 'L', sp, {j: 1}, ('asm',))
                    a_ge = self.der(f'A{len(self.ders)}', 'G', sp + 1, {j: 1}, ('asm',))
                    if side == 'le':
                        hh = list(hii); hh[j] = a_le
                        c = self.close(lo, h1, loi, hh)
                    else:
                        ll = list(loi); ll[j] = a_ge
                        c = self.close(l2, hi, ll, hii)
                    if isinstance(c, tuple): continue          # float said infeasible, exact says feasible
                    self.st['lemmas'] += 1
                    if side == 'le':
                        k = self.der(f'S{len(self.ders)}', 'G', sp + 1, {j: 1}, ('uns', c, a_le, a_ge, a_ge))
                        lo[j] = sp + 1; loi[j] = k
                    else:
                        k = self.der(f'S{len(self.ders)}', 'L', sp, {j: 1}, ('uns', a_le, a_le, c, a_ge))
                        hi[j] = sp; hii[j] = k
                    lemma = True; break
                if best is None: best = (j, sp)
            if lemma: continue
            j, sp = best
            a_le = self.der(f'A{len(self.ders)}', 'L', sp, {j: 1}, ('asm',))
            a_ge = self.der(f'A{len(self.ders)}', 'G', sp + 1, {j: 1}, ('asm',))
            h1 = list(hi); h1[j] = sp; hh = list(hii); hh[j] = a_le
            c1 = self.node(lo, h1, loi, hh, depth + 1)
            l2 = list(lo); l2[j] = sp + 1; ll = list(loi); ll[j] = a_ge
            c2 = self.node(l2, hi, ll, hii, depth + 1)
            return self.der(f'U{len(self.ders)}', 'G', 1, {}, ('uns', c1, a_le, c2, a_ge))

    def is_solution(self, xi):
        for co, lo, hi, _ in self.rows:
            a = sum(c*xi[j] for j, c in co.items())
            if (lo is not None and a < lo) or (hi is not None and a > hi): return False
        return True

    def write(self, fn):
        def fr(v): return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
        def lin(co): return f'{len(co)} ' + ' '.join(f'{j} {fr(F(c))}' for j, c in sorted(co.items()))
        with open(fn, 'w') as f:
            f.write(f'VER 1.0\nVAR {self.d}\n' + '\n'.join(f'l{a}' for a in range(self.d)) + '\n')
            f.write(f'INT {self.d}\n' + ' '.join(str(a) for a in range(self.d)) + '\n')
            f.write('OBJ min\n0\n')
            f.write(f'CON {len(self.cons)} 0\n')
            for name, s, rhs, co in self.cons: f.write(f'{name} {s} {fr(rhs)} {lin(co)}\n')
            f.write('RTP infeas\nSOL 0\n')
            f.write(f'DER {len(self.ders)}\n')
            for name, s, rhs, co, reason in self.ders:
                if reason[0] == 'asm': rs = '{ asm }'
                elif reason[0] == 'lin': rs = '{ lin ' + lin(reason[1]) + ' }'
                else: rs = '{ uns %d %d %d %d }' % reason[1:]
                f.write(f'{name} {s} {fr(rhs)} {lin(co)} {rs} -1\n')

def main():
    q, mode, r, L, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    sm = export_lp.build(q, mode, r, L)
    ref = pickle.load(open(out.replace('.bb5.vipr', '.ref.pkl'), 'rb'))
    lm = lattice.lam_model(sm, ref)
    bb = BB(lm, maxnodes=int(os.environ.get('MAXN', 10**6)))
    d = bb.d; t = time.time()
    res = {}
    def run():
        try: res['root'] = bb.node([None]*d, [None]*d, [None]*d, [None]*d)
        except Found as e: res['found'] = e.args[0]
        except Exception as e: res['err'] = repr(e)
    threading.stack_size(512*1024*1024); sys.setrecursionlimit(10**6)
    th = threading.Thread(target=run); th.start(); th.join()
    print(json.dumps({'q': q, 'r': r, 'L': L, **bb.st, 'sec': round(time.time()-t, 1),
                      **{k: (v if k != 'root' else int(v)) for k, v in res.items() if k != 'found'}, 'found': res.get('found')}), flush=True)
    if 'root' in res:
        assert res['root'] == len(bb.cons) + len(bb.ders) - 1
        bb.write(out)

if __name__ == '__main__':
    main()
