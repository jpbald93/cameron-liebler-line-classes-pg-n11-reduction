# SCOUT — PaperCLN11

*Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations*
(Josh Bald, Draft v3, 16 December 2026)

Scout run: **2026-12-16, 18:09Z–18:11Z**, by Genspark, for the AFM prior-art gate (Stage 0), building on the
same-day front-line records of `AFM/PaperCLPG78/SCOUT.md` (2026-12-09) and the 2026-12-15 scouts for the
PG(3,7) and q=9 papers.

**Timing disclosure.** The shipped supplement already contains `lean/Segre/CameronLieblerPG11.lean` (six
declarations, no sorry) and `runs/` certificates. This is a **post-hoc audit** for those; it is a
pre-formalisation gate for every declaration/record this task adds. Nothing written before this scout existed
in this task's workspace.

---

## §0 Dated log

| # | time (UTC) | source | query / action | result |
|---|---|---|---|---|
| 1 | 18:05 | package | unpacked `cl-pg-n11-v3.zip` (451 files), `q11-runner.zip`, read `paper.tex` (586 lines), README, `verify.sh`, `lean/Segre/CameronLieblerPG11.lean`, `scripts/sieve_check.py` | claims C1–C19 catalogued; shipped Lean 6 decls |
| 2 | 18:09 | arXiv API | `search_query=all:"Cameron-Liebler"`, sorted date desc, 30 of 33 hits; `abs:"Cameron-Liebler" AND abs:"11"` | 33 CL papers, newest 2503.08260 (Klein quadric); survey 2411.16288v2; no q=11 PG(4,11) reduction; second query 0 hits |
| 3 | 18:09 | arXiv API | `id_list=2612.11396,2606.23465,2503.08260` | papers exist: Filmus–Ihringer *The Structure of Low Degree Boolean Functions on Grassmann Graphs*; Filmus *Boolean degree one functions on the Grassmann scheme*; D'haeseleer–Mannaert–Storme |
| 4 | 18:09 | GitHub API | `search/code q='CameronLiebler language:Lean'`, `'"Cameron-Liebler" language:Lean'`, `'sieve11 OR theta2_dvd language:Lean'` | 0 / 0 / 0 hits |
| 5 | 18:09 | GitHub API | `users/jpbald93/repos` | no q=11 repository (cl-pg-n7-n8-lean, pg37, affine q=9, etc. only) |
| 6 | 18:10 | GitHub API | `YuvalFilmus/grassmann-degree-one` README + tree | Lean 4 formalisation of the Grassmann-scheme exposition (eventual Ihringer classification, F₂, F₃); not the PG(4,11) reduction or its tables |
| 7 | 18:10 | web search | `"Cameron-Liebler" "PG(4,11)" OR "PG(n,11)" OR "q=11"`; `Cameron-Liebler line classes PG(4,q) reduction Farkas certificate integer program 2025 2026` | no prior q=11 reduction; hits are classical PG(3,q) constructions/classification (Cossidente–Pavese, Gavrilyuk–Matkin, Feng et al.) and general optimisation literature |
| 8 | 18:10 | the verification host | Mathlib at `~/pg37x18lean/.lake/packages/mathlib`, HEAD `1ccd71f89c`: grep `cameron.?liebler`, `farkas`, `Grassmann` | no CL file; no Farkas lemma (only `Analysis/Convex/Cone/*`); `RingTheory/Grassmannian.lean` unrelated |
| 9 | 18:11 | Zenodo API | `q=Cameron-Liebler` | **HTTP 403 unusual traffic** (gap recorded); 2026-12-09 scout §0 #12 found only the author's own records |
| 10 | 18:11 | prior scout | `AFM/PaperCLPG78/SCOUT.md` (2026-12-09, 20 steps: arXiv, GitHub, PaperLib, atlas-lean, Mathlib, AFP, HOL Light, Rocq, Mizar, web) | P8 q=11 parameter list `NONE-FOUND`; P1–P10 verdicts reused here where they apply; no CL development in AFP/HOL/Rocq/Mizar |

---

## §1 Verdict table (one row per claim)

| id | claim | verdict | locator / evidence |
|---|---|---|---|
| C1 | Theorem 1.1: 10,738 → 10,412 sieve → 228 Farkas → 98 (49 up to complement) | `NONE-FOUND` | no source; arXiv 33 entries; gh 0; web; gaps §4 |
| C2 | Corollary 1.2 conditional triviality for n ≥ 4 | `EXISTS-PARTIAL` | assembly of C1 + [CL8] Thm B + [Fil26] + [DIMS21]; Filmus repo formalises Grassmann scheme facts |
| C3 | Theorem 1.3: 11 integer solutions of Σ_11 | `NONE-FOUND` | new computation |
| C4 | Theorem 1.4: A_11 ⊆ {48,61,a} ⇒ trivial | `NONE-FOUND` | new computation + prose |
| C5 | Theorem 6.1: 22 minimal harmful sets | `NONE-FOUND` | new table/computation |
| C6 | Proposition 5.1: line–solid rational solution at (0,667584) | `NONE-FOUND` | new exact solution |
| C7 | §5.3 v3 line-flag 42 feasible / 7 FP-infeasible | `NONE-FOUND` | new floating-point guidance |
| C8 | Lemma 4.1 sieve, generic and q=11 | `EXISTS-FULL` / `EXISTS-PARTIAL` | [CL8] Lean `theta2_dvd`, `sieve7/8/9`; `sieve11` is the q=11 instance |
| C9 | Table 1 S_r, residues 2,5,8,11 empty, X_11 complement | `EXISTS-PARTIAL` | CL8 method + C10 list; table arithmetic new |
| C10 | Theorem 3.1 = [CL8] Thm D(d) PG(3,11) parameter list, 32 certs | `EXISTS-FULL` | [CL8] v1.2.4 / Zenodo 25093408, `pg3sys`; re-checked here |
| C11 | Theorem B of [CL8]: reduction to Σ_q | `EXISTS-FULL` | [CL8] Theorem B + Lean core |
| C12 | Table 2 / complement map | `NONE-FOUND` / `EXISTS-PARTIAL` | table new; complement formula classical |
| C13 | 228 Farkas certificates; Farkas soundness | `EXISTS-FULL` / `NONE-FOUND` | soundness in [CL8] Lean `farkas_sound`; 228 certs new |
| C14 | Moment identities (§4) | `EXISTS-FULL` | [CL8] Lean `Segre/Moments.lean` |
| C15 | Complementarity 98 → 49 pairing | `NONE-FOUND` | elementary finite check, formalise |
| C16 | §6 numbers (162 runs, 22 harmful, 30 maximal harmless, 65 subsets) | `NONE-FOUND` | new computation + finite check |
| C17 | Maximal harmless set combinatorics | `NONE-FOUND` | formalise by decide |
| C18 | §7 shipped Lean module | `EXISTS-PARTIAL` maths / `NONE-FOUND` q=11 formalisation | Mathlib pin no CL; gh 0; post-hoc |
| C19 | §5.1 lattice numbers / Table 4 | `NONE-FOUND` | re-derive from runs |

## §2 Competitor sources read in detail

- `YuvalFilmus/grassmann-degree-one` (GitHub, README + tree): Lean 4 formalisation of Filmus's exposition on the
  Grassmann scheme — definitions of `Grassmannian`, `HasDegreeOne`, `IsTrivial`, eventual Ihringer theorem,
  F₂/F₃ classification, Johnson scheme. No Cameron–Liebler PG(4,11) table and no q=11 reduction.
- `AFM/PaperCLPG78` (author's earlier paper, [CL8], published tree at pin `dbdce529…`, Zenodo 25093408): contains
  Theorem B (Σ_q reduction), Theorem D(d) PG(3,11) list and its 32 certificates, the linear-flag system, and
  Lean moment/Farkas modules. Cited as method; not a q=11 reduction paper.
- `AFM/PaperPG37X18` (q=7 parameter 18) and `AFM/PaperCLN7` (q=9 affine two-intersection): different parameters;
  no q=11 overlap.

## §3 Published mathematics

Cameron–Liebler (1982), Penttila (1991), Drudge (1998), Metsch (2010), Gavrilyuk–Metsch (2014),
Gavrilyuk–Matkin (2018), Filmus–Ihringer (2019), D'haeseleer–Ihringer–Mannaert–Storme (2021),
Feng–Momihara–Rodgers–Xiang–Zou (2021), Cossidente–Pavese (2019), Ihringer (2024, 2026), Filmus (2026),
Marshall (2026, PG(3,9)). None states a PG(4,11) reduction or the 49 configurations.

## §4 Gaps

- Zenodo API HTTP 403 on 2026-12-16; a new Zenodo-only record could be missed (2026-12-09 scout found only the author's own).
- zbMATH/OpenAlex/MathSciNet not re-queried; paywalled 2025–26 issues only via indexing.
- AFP/HOL/Rocq/Mizar not re-crawled today; 2026-12-09 full crawl found none.
- GitHub code search covers public repos only.

## §5 What the paper may claim and may not

May claim: the certified reduction and its exact tables at q=11 (C1, C3, C12); the conditional theorems and the
harmful-set table (C4, C5, C17); Proposition 5.1 and the v3 feasibility record (C6, C7), the latter labelled
floating-point guidance; the new finite Lean declarations (C15–C17).
May not claim: the method (Theorem B / Σ_q / Π_q), the PG(3,11) parameter list (Theorem D(d)) or the Farkas
moment formalisation as new — all [CL8]. No first-ness language for the sieve identity (`theta2_dvd` already in
[CL8] Lean). First-at-q = 11 framing is allowed only as "smallest open prime order" with the q ≤ 9 frontier cited.
