#!/usr/bin/env python3
"""Run SCIP (pyscipopt) as a pure LP-based branch-and-bound on system.build(...) -- no presolve, no cuts,
no propagation, no conflict analysis, no dual reductions -- and record the branching tree, so that it can be
replayed with exact Farkas certificates at the leaves (replay_tree.py).  SCIP is only used as an oracle for
branching decisions; nothing it reports is trusted."""
import sys, json, time
from fractions import Fraction as F
import pyscipopt as ps
from pyscipopt import SCIP_PARAMSETTING, SCIP_EVENTTYPE
import pg4_classify as pc, system

def build_scip(sm, branching='relpscost'):
    m = ps.Model(); m.hideOutput()
    xs = [m.addVar(name=nm, vtype='I', lb=lo, ub=hi) for nm, lo, hi in sm['vars']]
    for coeffs, lo, hi, lab in sm['rows']:
        mx = max([abs(c) for c in coeffs.values()] + [1]); s = F(1, 2**mx.bit_length())
        expr = ps.quicksum(float(c*s)*xs[j] for j, c in coeffs.items())
        if lo is not None and hi is not None and lo == hi: m.addCons(expr == float(lo*s))
        else:
            if lo is not None: m.addCons(expr >= float(lo*s))
            if hi is not None: m.addCons(expr <= float(hi*s))
    m.setPresolve(SCIP_PARAMSETTING.OFF); m.setSeparating(SCIP_PARAMSETTING.OFF); m.setHeuristics(SCIP_PARAMSETTING.OFF)
    m.setParam('propagating/maxrounds', 0); m.setParam('propagating/maxroundsroot', 0)
    m.setParam('constraints/linear/propfreq', -1)
    m.setParam('conflict/enable', False)
    m.setParam('misc/allowstrongdualreds', False); m.setParam('misc/allowweakdualreds', False)
    m.setParam('randomization/randomseedshift', 0)
    if branching != 'relpscost':
        m.setParam(f'branching/{branching}/priority', 10**6)
    return m, xs

class Recorder(ps.Eventhdlr):
    def eventinit(self):
        self.model.catchEvent(SCIP_EVENTTYPE.NODEFOCUSED, self)
    def eventexit(self):
        self.model.dropEvent(SCIP_EVENTTYPE.NODEFOCUSED, self)
    def eventexec(self, event):
        node = event.getNode()
        par = node.getParent()
        pb = node.getParentBranchings()
        vs, bds, bts = pb if pb is not None else ([], [], [])
        self.nodes[node.getNumber()] = {'parent': par.getNumber() if par is not None else None,
                                         'branch': [(v.name, b, int(bt)) for v, b, bt in zip(vs, bds, bts)],
                                         'ndomchg': node.getNDomchg()}

def solve_system(sm, branching='pscost', tl=600, feastol=None):
    m, xs = build_scip(sm, branching)
    m.setParam('limits/time', tl)
    if feastol is not None:
        m.setParam('numerics/feastol', feastol); m.setParam('numerics/dualfeastol', feastol)
        m.setParam('numerics/lpfeastolfactor', 1.0)
    rec = Recorder(); rec.nodes = {}
    m.includeEventhdlr(rec, 'rec', 'record nodes')
    m.optimize()
    return m.getStatus(), m.getNNodes(), rec.nodes

def run(q, mode, r, L, branching='relpscost', tl=600):
    X = pc.feasible_list(q, mode)
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    kmin, kmax = pc.krange(q, r, S); triv = pc.trivial_sizes(q, r)
    sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
    m, xs = build_scip(sm, branching)
    m.setParam('limits/time', tl)
    rec = Recorder(); rec.nodes = {}
    m.includeEventhdlr(rec, 'rec', 'record nodes')
    t = time.time(); m.optimize()
    return m.getStatus(), m.getNNodes(), time.time() - t, rec.nodes, sm

if __name__ == '__main__':
    q, mode, r, L = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    br = sys.argv[5] if len(sys.argv) > 5 else 'relpscost'
    st, nn, sec, nodes, sm = run(q, mode, r, L, br)
    print(q, mode, r, L, br, st, 'nodes', nn, f'{sec:.1f}s', 'recorded', len(nodes))
    json.dump(nodes, open(f'runs/scip_tree_q{q}_{mode}_r{r}_L{L}_{br}.json', 'w'))
