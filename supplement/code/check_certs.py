#!/usr/bin/env python3
"""Exact re-check of a certificate run: python3 check_certs.py q mode rundir [flagsdir]
flagsdir: optional further directory with line-flag certificates flags_r_L.json.gz (checked against the system of this mode).
Certificates of type T or M (q = 9) use Marshall's theorem [Mar26]; such pairs are listed in a NOTE line.
For every residue r: S_r is recomputed; if S_r is empty the residue is impossible.  Otherwise every admissible
size |L| must have a stored refutation tree (or be listed as open in the summary); every tree is re-checked
in exact rational arithmetic against a freshly built system (system.build), with the nontriviality row at
the sizes of trivial classes.  Prints one line per residue and a final verdict."""
import sys, json, gzip, os
import pg4_classify as pc, system, pipeline, lattice, check_obbt
q, mode, rundir = int(sys.argv[1]), sys.argv[2], sys.argv[3]
X = pc.feasible_list(q, mode)
allopen = []
certified = {}
pending = []
marshall_dep = []
nlines = (q**5-1)*(q**4-1)//((q**2-1)*(q-1))
RES = [int(t) for t in os.environ['RESIDUES'].split(',')] if os.environ.get('RESIDUES') else list(range(q+1))   # optional: check only these residues
for r in RES:
    S = sorted(set(x for x in X if r in pc.residues(q, x)) | set(pc.trivial_types(q, r)))
    if not S:
        pending.append((r, S, None, None, None, None, None)); continue
    kmin, kmax = pc.krange(q, r, S); triv = pc.trivial_sizes(q, r)
    summ = json.load(open(f'{rundir}/summary_q{q}_{mode}_r{r}.json'))
    assert summ['S'] == S, (summ['S'], S)
    trees = {}
    for line in gzip.open(f'{rundir}/certs_q{q}_{mode}_r{r}.jsonl.gz', 'rt'):
        d = json.loads(line); trees[d['L']] = d
    for fn in os.listdir(rundir):
        if fn.startswith(f'hard_q{q}_{mode}_r{r}_L'):
            d = json.load(gzip.open(f'{rundir}/{fn}', 'rt')); trees[d['L']] = d
    ok = 0; bad = []; missing = []
    for L in pipeline.sizes(q, r):
        if L not in trees: missing.append(L); continue
        d = trees[L]
        assert d['forced'] == (L in triv)
        sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
        if pipeline.check_tree(sm, d['tree']): ok += 1
        else: bad.append(L)
    vipr = []
    for L in list(missing):
        tag = '' if mode == 'gm' else '_' + mode.replace('+', 'p')
        b = f'{rundir}/../exact/q{q}{tag}_r{r}_L{L}'
        try:
            chk = open(b + '.viprchk.log').read(); cmp_ = open(b + '.compare.log').read()
        except OSError:
            continue
        if 'Successfully verified infeasibility.' in chk and 'all implied by system.build' in cmp_ and 'RTP infeas' in cmp_:
            vipr.append(L); missing.remove(L)
    lat = []
    for L in list(missing):
        b = f'{rundir}/../lat/q{q}_{mode}_r{r}_L{L}'
        if os.path.exists(b + '.obbt.json.gz'):
            sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
            kind, msg = check_obbt.check(q, mode, r, L, b, sm=sm)
            if kind == 'V':
                try: chk = open(b + '.obbt.viprchk.log').read()
                except OSError: continue
                if 'Successfully verified infeasibility.' not in chk: continue
            lat.append((L, 'O' + kind)); missing.remove(L)
            continue
        if os.path.exists(b + '.latinf.json'):
            c = json.load(open(b + '.latinf.json'))
            assert (c['q'], c['mode'], c['r'], c['L']) == (q, mode, r, L)
            sm = system.build(q, r, S, kmin, kmax, L, force_nontrivial=(L in triv))
            if lattice.check_lattice_infeasible(sm, {int(i): tuple(v) for i, v in c['u'].items()}):
                lat.append((L, 'Z')); missing.remove(L)
            continue
        try:
            chk = open(b + '.bb5.viprchk.log').read(); cmp_ = open(b + '.bb5.compare.log').read()
        except OSError:
            continue
        if 'Successfully verified infeasibility.' in chk and 'all implied by the reformulation' in cmp_ and 'RTP infeas' in cmp_:
            lat.append((L, 'V')); missing.remove(L)
    for L in list(missing):
        fn = f'{rundir}/flags_{r}_{L}.json.gz'
        if not os.path.exists(fn) and len(sys.argv) > 4: fn = f'{sys.argv[4]}/flags_{r}_{L}.json.gz'   # optional directory with
        if not os.path.exists(fn): continue                                                             # further line-flag certificates
        import cert_flags
        cert_flags.q = q          # the line-flag system of this q (cert_flags defaults to q = 9)
        from fractions import Fraction as F
        c = json.load(gzip.open(fn, 'rt'))
        assert (c['r'], c['L']) == (r, L)   # c['mode'] may name another mode with the same S_r; the check below uses this mode's system
        smx = cert_flags.flag_system(mode, r, L, with_bounds=c.get('with_bounds', False))
        if not all(smx['rows'][int(i)][3] == lab for i, lab in c['labels'].items()): continue
        if system.check_farkas(smx, {int(i): F(v) for i, v in c['y'].items()})[0]:
            lat.append((L, 'F')); missing.remove(L)
    for L in list(missing):
        # certificates that use Marshall's theorem [Mar26] (no set of type (2,5) w.r.t. lines in PG(3,9))
        import check_marshall
        tag = check_marshall.check(q, mode, rundir, r, L)
        if tag:
            lat.append((L, tag)); missing.remove(L); marshall_dep.append((r, L))
    for L in pipeline.sizes(q, r):
        if L not in missing: certified[(r, L)] = True
    pending.append((r, S, ok, bad, vipr, missing, lat))
for r, S, ok, bad, vipr, missing, lat in pending:
    if ok is None:
        print(f'r={r}: S_r empty -> no class with this residue'); continue
    comp = [L for L in missing if certified.get(((1 - r) % (q + 1), nlines - L))]
    marshall_dep += [(r, L) for L in comp if ((1 - r) % (q + 1), nlines - L) in marshall_dep]
    missing = [L for L in missing if L not in comp]
    allopen += [(r, L) for L in missing]
    print(f'r={r}: S_r={S}; {ok} sizes refuted by Farkas certificates re-checked exactly; failed {bad}; '
          f'VIPR-certified (viprchk + compare_cert logs) {vipr}; '
          f'lattice reformulation (Z = equations have no integer solution, re-checked exactly; V = VIPR certificate, '
          f'viprchk + compare_lat logs; O* = after exactly re-checked Farkas bound tightening; F = Farkas certificate for the line-flag system, re-checked exactly; T, M = the same with rows that use the theorem of Marshall [Mar26]; X = with Marshall, index sums mod 3 and neighbouring-parameter rows) {lat}; by complementation of a directly certified pair '
          f'(residue {(1-r)%(q+1)}, size {nlines}-L) {comp}; without certificate {missing}', flush=True)
    assert not bad
print('VERDICT:', 'all pairs certified' if not allopen else f'{len(allopen)} pairs without exact certificate: {allopen}')
if marshall_dep: print(f'NOTE: {len(marshall_dep)} pairs are certified assuming Marshall [Mar26] (no (2,5)-set in PG(3,9)): {sorted(marshall_dep)}')
print('(VIPR certificates are re-checked by scripts/exact_check.sh, which needs the certificate files and viprchk.)')
