# Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations

This is the supplement to the paper of the same title (`paper.pdf`, source `paper.tex`), by Josh Bald,
Draft v3, 16 December 2026.

## Results

**Theorem 1.1.** Let L be a Cameron–Liebler line class of PG(4,11) with residue r, and suppose some solid section is
non-trivial. Then r lies in {0,1,3,4,6,7,9,10}, and (r, |L|) is one of 98 pairs (49 up to complementation), listed
in `runs/p11/open_pairs.json` and Table 2 of the paper.

| Pairs | How they are excluded |
|---|---|
| 10,412 | divisibility sieve: 133 divides D(12 − D) |
| 228 | exact Farkas certificates |
| 98 | open |

**Corollary 1.2 (conditional).** If none of the 49 configurations is realised, every class of PG(n,11), n ≥ 4, is
trivial.

**Theorem 1.3 (new in v2).** At 11 of the open pairs the counting system Σ_11 has non-negative integer solutions
(`runs/intsol/*.json`, checked by `code/check_intsol.py`). So counting alone cannot close these configurations.

**Theorem 1.4 (new in v2).** Let A_11 be the set of x in X_11 = {37,40,41,42,45,48,49,50,53,56,57,58,61} such
that PG(3,11) has a class with parameter x or 122 − x. The parameters 48 and 61 are realised by known classes. If
A_11 ⊆ {48, 61, a} for some a other than 37 and 49, then every class of PG(n,11), n ≥ 4, is trivial.
(`runs/known`, `runs/known_a`; each re-checked by `code/check_certs.py`: "all pairs certified".)

**Theorem 6.1 (new in v2).** If A_11 \ {48,61} contains none of the 22 sets of Table 5
(`runs/harm/global_minimal.json`), then every class of PG(n,11), n ≥ 4, is trivial. The search
(`code/harmful.py`, 162 pipeline runs, record in `runs/harm/harm.jsonl`, summary `runs/harm/summary.json`) found
the minimal "harmful" sets for each representative residue 0, 3, 4, 6. The 30 runs for the maximal harmless sets are
in `runs/harm/r*_*/` and are re-checked by `code/check_harm.py`.

**Proposition 5.1 (new in v2).** At (0, 667584), the subsystem of the line-flag system of the PG(n,7)/PG(n,8) paper
formed by Σ_11, the line types and the line–solid pairs has a non-negative rational solution
(`runs/flags/ls_solution_0_667584.json.gz`, found by SoPlex in exact mode, re-checked by `code/check_ls.py`).

## New in v3: the line-flag system by decomposition (Section 5.3; floating point, guidance only)

* `code/dwfull.py`: Dantzig–Wolfe decomposition of the line-flag system of CL8 Sec. 11 by line type (block rows (F2),
  (F3) per line type; 876–1315 linking rows). One to six minutes per pair. Results in `runs/dwfull/summary.txt`:
  * all but 1181–2895 line types have no block point with l_t = 1, so they cannot occur;
  * the LP relaxation is infeasible (floating point) at 7 representatives: (0,696864), (3,632814), (3,1134966),
    (4,732488), (4,1121912), (6,1183644), (6,1349076); feasible at the other 42.
  * `runs/dwfull/dwstate_*.pkl.gz`: final columns and duals at the 7 infeasible pairs.
* `code/redcert.py`: exact certificate route (SoPlex exact on the reduced system, block multipliers recomputed exactly
  with `exactdw.block_lp`, checked on the full line-flag system; output `flags_r_L.json.gz`, which
  `code/check_certs.py 11 pg3sys runs/p11 DIR` accepts). The runs at (0,696864) and (3,632814) had not finished
  after more than an hour each, so no pair is removed from the list in v3.
* Other files: `aggflags.py` (aggregated relaxation), `dwflags.py`, `exactdw.py` (exact master; too slow),
  `reduce_flags.py`, `flagmip*.py`, `latred.py` (integer questions on the reduced system; exploratory).

## Inputs

* **Method and code.** The code is that of the PG(n,7)/PG(n,8) paper (Zenodo 10.5281/zenodo.25093408).
  Changes and additions:
  * `code/pg4_classify.py`: the PG(3,11) parameter list of Theorem D(d) is added to `PG3SYS`;
  * `code/check_certs.py`: line-flag certificates use the q of the run (`cert_flags.q = q`), and the optional
    environment variable `RESIDUES` restricts the check to some residues;
  * new: `lobbt.py` (certified bound tightening in lattice coordinates, Section 5.3), `width.py` and `findint.py`
    (width-reduced lattice coordinates and the integer-solution search, Section 5.1), `check_intsol.py`,
    `ls_feasible.py` and `check_ls.py` (Proposition 5.1), `harmful.py`, `harm_table.py`, `check_harm.py`
    (Section 6), `flagcert.py`, `relax.py`, `flaglp.py`, `soplex_chunks.py` (attempts on the line-flag system).
* **Theorem D(d) of that paper**: 32 certificates in `pg3sys/certs/gm_q11_*.json`, re-checked by `pg3sys/check_gm.py`.
* **Published results.** Cameron–Liebler, Penttila, Metsch (2 < x ≤ q), Gavrilyuk–Metsch (the modular equality).

## Verify

```
pip install highspy==1.16.0 ortools==9.15.6755 numpy python-flint
./verify.sh      # about 60 minutes on 2 cores
```

The script runs, and stops at the first failure:
1. the checksums;
2. `scripts/sieve_check.py` (326 of 10,738 pairs survive the sieve);
3. `pg3sys/check_gm.py`: the 32 certificates of Theorem D(d);
4. `code/check_certs.py 11 pg3sys runs/p11`: "VERDICT: 98 pairs without exact certificate";
5. `code/check_intsol.py`: 11 integer solutions of Σ_11 valid (Theorem 1.3);
6. `code/check_certs.py` for the ten conditional runs: "all pairs certified" (Theorem 1.4);
7. `code/check_harm.py`: all 30 maximal harmless sets certified (Theorem 6.1);
8. `code/check_ls.py`: the rational solution of Proposition 5.1.

## Lean

`lean/` is a Lake project (Lean 4.25.0, Mathlib v4.25.0) with the module `Segre/CameronLieblerPG11.lean`:
`theta2_dvd`, `sieve11`, `sieve11_of_moment`, `S11_table`, `S11_empty`, `X11_complement`. No `sorry`; the only axioms
are propext, Classical.choice and Quot.sound.

```
cd lean && lake exe cache get && lake build && lake env lean Check.lean
```

## Reproduce the computations

* Theorem 1.1: `cd code && MAXNODES=6 LPTIME=20 python3 pipeline.py 11 pg3sys ../runs/p11 0 1 3 4 6 7 9 10`
  (about 15 minutes).
* Theorem 1.3: `python3 findint.py r L none 600 highs OUT.json` (HiGHS MIP in width-reduced lattice coordinates;
  1 to 10 minutes per pair; search only, the result is checked exactly).
* Theorem 1.4: `MAXNODES=6 LPTIME=20 python3 pipeline.py 11 pg3test:48+61+a OUTDIR 0 1 3 4 6 7 9 10`.
* Theorem 6.1: `python3 harmful.py 0 4` and `python3 harmful.py 3 6` (resumable), then `python3 harm_table.py`.
* Proposition 5.1: `python3 ls_feasible.py 0 667584` (needs SoPlex 8 at `/tmp/soplex/build/bin/soplex` or `$SOPLEX`).
* Table 4: `python3 lobbt.py 11 pg3sys r L OUTBASE`.

## Floating point

No floating-point result is used in any proof. Note (Section 5.2 of the paper): the HiGHS interior-point method
reported the full line-flag system infeasible at all 14 open pairs with r = 0 (`runs/flags/flaglp_all.txt`), and also
the line–solid subsystem, which is feasible by Proposition 5.1. These statuses are not reliable at this size.
