# VERIFICATION — PaperCLN11 (task #44)

Paper: "Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations",
Draft v3 of 16 Dec 2026, AFM pipeline candidate Draft v1.1 (house format; v1.1 adds the exact-solve retry record).

## 1. Prior-art gate

`GATE.md` (frozen claim sheet `claims_frozen_at` 2026-12-16T18:08:00Z; prior art 18:09–18:11Z; 22 rows;
`formalization_started_at` after the gate) — decision **REFRAME**: the method (Theorem 2.2, Sigma_q, Pi_q),
the PG(3,11) parameter list (Theorem 2.3, 32 certificates), the general sieve `theta2_dvd`, the moment
identities and Farkas soundness are the author's earlier paper [CL8] and are cited/instance claims; the q=11
certified reduction and tables are `NONE-FOUND` as prior literature. The shipped Lean module is post-hoc for
this gate; the new declarations (`CLPG11Count.lean`, `Bridge.lean`) were written after it.
`check_gate.py AFM/PaperCLN11` -> GATE PASS.

## 2. What reproduced (own runs, 2026-12-16)

Shipped `verify.sh` on a fresh copy on the Linux host: **ALL CHECKS PASSED** (about 12 minutes, 2 cores; v3 README says
about 60): SHA256SUMS OK; sieve cross-check `pairs 10738; satisfying the sieve lemma 326; refuted by the non-integral
second moment 10412; VERDICT SIEVE OK`; 32 PG(3,11) certificates valid; `VERDICT: 98 pairs without exact
certificate`; `VERDICT: 11 integer solutions of Sigma_q valid`; ten conditional runs all pairs certified;
`VERDICT HARM: all maximal harmless sets certified`; Proposition 4.1 rational solution valid.

Fresh implementations (no import of shipped modules):

* `checks/fresh_check.py` -> ok True, no failures:
  - 10,738 admissible pairs; 326 sieve survivors; 98 open pairs; 49 representatives (complement map
    `(r,L) -> ((13-r)%12, 1964810-L)` fixed-point-free and closed; Table 1 and Table 2 exact);
  - 10,640 refutation trees; 228 exact leaf Farkas certificates valid; smallest normalised margin 239767;
  - 11 integer solutions of a freshly built Sigma_11 valid (bounded integers, all rows exact, non-trivial
    solid parameter used): (0,667584),(0,778848),(0,780312),(0,862296),(0,891576),(0,973560),(0,975024),
    (0,1057008),(0,1086288),(0,1169736),(3,632814);
  - harmful sets: 22 minimal, 65 avoiding subsets, 17 maximal harmless sets exactly as in Theorem 5.1.
* `checks/lean_literal_compare.py` -> all five Lean literal objects equal to their records (`open_pairs.json`,
  Table 3, Theorem 5.1 maximal sets): PASS.
* `checks/fresh_gm_check.py` -> all 32 PG(3,11) certificates valid against a freshly built line-pattern
  system Pi_11(x,nu) (patterns 20–6718, rows 288–338; margins positive).
* `records/gate_last.log`: gate PASS (57 declarations, standard axioms only); `records/tamper_last.log`:
  ALL 6 TAMPERING TESTS REJECTED.

## 3. Lean battery (Linux host, own repo ~/cln11/clpg11lean, Lean 4.25.0 / Mathlib v4.25.0 `1ccd71f89c`)

* build: 866 jobs, exit 0, 3 modules (`CameronLieblerPG11`, `CLPG11Count`, `Bridge`), no sorry.
* shipped declaration axioms: `theta2_dvd` [propext, Quot.sound]; `sieve11`, `sieve11_of_moment`
  [propext, Classical.choice, Quot.sound]; the three table/complement theorems (`S11_table`, `S11_empty`, `X11_complement`) axiom-free. All 57 gate
  declarations standard axioms only; sweep of every Segre constant: 0 nonstandard.
* layers 1–9 (full report `records/lean_battery_report.md`): gate PASS 57; tamper 6/6 rejected; baseline
  build 3/3 files ok; conclusion mutations 113/118 rejected, 5 survivors all literal mutations of
  `single_harmless_thm14` / `thm14_finite` (changed literal lists still true: benign statement weakenings);
  contradiction probe 0 contradictory (9 probed); hypothesis ablation 16 needed, 0 unused, 0 skipped;
  linter 0 warnings; satisfiability layer 8: 0 hypothesis-bearing statements to certify (0 unresolved;
  local-model 2b pass skipped with --fast); bridge inventory 4 of 23 has-bridge, 19 concrete list/function
  notions unbridged (listed in layer report).
* layers 10–12: `LAYER10_BRIDGES.md`; `STATEMENT_SHEET.md`; `REVIEW_TRIAGE.md` (reviews overlapping, full remit).
* layer 13: see `LAYER13_BLIND.md`.

## 4. Exact line-flag solves (v3 49 -> 42 question)

Solver SoPlex 8.1.0 built from source on the Linux host with GMP 6.3.0 and Boost 1.88. First pass: the four pairs were run
(3,1134966 4028 s; 4,1121912 5678 s; 6,1183644 2999 s; 6,1349076 2369 s): all failed without a usable rational
dual (logged retry at 6,1349076: "Basis is singular (numerical troubles)", status error [unspecified]); no
certificate was produced. Full log in `RECORD_SOLVES.md`.

Retry (2026-12-16, requested after the first pass): rows scaled by powers of ten, presolve on, 3 h cap, one core each.
All four abort again inside SoPlex's floating base solve — (3,1134966) 2422 s / 356 035 it, (4,1121912) 2830 s /
358 542 it, (6,1183644) 1536 s / 320 933 it ("Abort solving due to looping"), (6,1349076) 1811 s / 341 516 it —
status `error [unspecified]`, no rational dual in any run. Two further exact formulations (one in two variants) were built: an exact
Dantzig–Wolfe master with exact block pricing (fails in the degenerate master after 7 rounds, phase-one
125 207 → 24 929) and a cutting-plane repair of the dual in the 923 linking-row multipliers (Farkas margin
−2.80e10 → −1.18e3, all 1 181 live block prices driven to +5.09e-7 = 1/1 964 810, the reciprocal of the ℓ_t
bound — the bound-magnification barrier, no certificate). Multiprecision (`--arithmetic=2`) ran 1 h without
exception but far from convergence; recorded as inconclusive. No certificate at any pair: **no pair is removed,
49 stands (98 pairs, 49 up to complement)**, and the paper's Section 4.3 is unchanged in substance. Full table and failure
texts in `records/RECORD_SOLVES_retry.md`.

## 4b. Reviews

Round 1 on PAPER.md sha256 8563c1b6…: Astra (13 findings) and Opus (12 findings), all dispositioned and applied
in rev2 (see REVIEW_TRIAGE.md). Round 2 on rev2 sha256 35cfa40f…: Astra (re-review), Neon and Fable 5.2 full
remit concurrently; reports in `reviews/REVIEW2_*.md`; dispositions appended to REVIEW_TRIAGE.md.

Round 3 was a delta review of v1.1 by Astra (`reviews/REVIEW3_ASTRA_v11.md`). Round 4 is the final
overlapping full-remit review of the deposited text, PAPER.md sha256 d9a34151…, before the v1.2 corrections:
Astra, Fable 5.2 and Grok 4.6 were dispatched together (00:25:47Z; Astra returned 00:28:52Z, Fable and Grok
00:36Z) and all reports are in `reviews/REVIEW4_*.md`; dispositions are appended to REVIEW_TRIAGE.md. The
v1.2 text was re-checked by Astra on the changed passages after the corrections. Rounds 5–8 (delta) were run
concurrently on each successive frozen revision (Astra, Fable 5.2, Grok 4.6); every finding was applied, and the
last two wording corrections (the named pairs of the further formulations and the "exact" qualifier on the
row-scaled variant) were checked against the reviewers' own proposed wording rather than re-dispatched. Final
text: PAPER.md sha256 `3d3a74c9…`, 15 pp, format gate 0 FAIL / 1 accepted WARN (the title does not say "in Lean
4" because the paper is a certified reduction with a Lean core, not a formalisation paper).

## 5. Not re-run / coverage limits

* Table 4 bound tightening (`lobbt.py`) was not re-run (shipped record).
* The local-model 2b satisfiability pass was skipped (`--fast`).
* Layers 1–8 establish proof acceptance and axiom cleanliness, not that the formal statements match the
  prose; layers 9–12 and the reviews address that interpretation gap in part.
* PG(3,11) line-pattern systems were rebuilt by our fresh implementation; the shipped `check_gm.py` also ran.
