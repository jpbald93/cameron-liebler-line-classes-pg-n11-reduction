---
paper: PaperCLN11
gate_version: 1
claims_frozen_at: 2026-12-16T18:08:00Z
prior_art_started_at: 2026-12-16T18:09:00Z
prior_art_finished_at: 2026-12-16T18:11:00Z
formalization_started_at: null
decision: REFRAME
---

# GATE — Cameron–Liebler line classes of PG(n,11), n ≥ 4: a certified reduction to forty-nine configurations

**Timing disclosure.** The shipped package (`cl-pg-n11-v3.zip`, Draft v3, 16 Dec 2026) already contains
`lean/Segre/CameronLieblerPG11.lean` (78 lines, six declarations). For that module and for the shipped
`runs/` certificates this gate is a **post-hoc audit**: the mathematics and the certificate computations
predate it. For every declaration and every verification record *this task* adds, `formalization_started_at`
is `null` at freeze time and no new `.lean` file has been written by this task; those rows are
pre-formalisation. The distinction is repeated in the paper and in `STATEMENT_SHEET.md`.

**Scope.** The headline theorems (Theorem 1.1, Corollary 1.2, Theorem 1.3, Theorems 1.4/6.1,
Proposition 5.1, and the v3 line-flag relaxation) are computer-assisted statements about PG(4,11) and
PG(3,11) with a Lean-supported arithmetic core. Rows are per statement / per declaration, not per section.

## Claim sheet (frozen at `claims_frozen_at`)

| id | claim (with hypotheses) | Lean name (if any) | relies on |
|----|--------------------------|--------------------|-----------|
| C1 | **Theorem 1.1.** Every CL line class of PG(4,11) with a non-trivial solid section has residue r ∈ {0,1,3,4,6,7,9,10} and (r,|L|) among the 98 pairs of Table 2 or the complement of one: 10,738 admissible pairs; divisibility sieve 133 ∣ D(12−D) removes 10,412; 228 exact Farkas certificates remove 228; 98 remain, 49 up to complementation | — (checked computation; sieve part `sieve11`, `sieve11_of_moment`) | C8, C10, C11, C13, C12 |
| C2 | **Corollary 1.2 (conditional).** If none of the 49 configurations is realised in PG(4,11), every CL line class of PG(n,11), n ≥ 4, is trivial; likewise Boolean degree-one functions on J_11(n,k), 2 ≤ k ≤ n−2, n ≥ 5, and AG(n,11) classes | — (prose, conditional on C1 + [CL8] Thm B + [Fil26] + [DIMS21]) | C1 + published results |
| C3 | **Theorem 1.3.** At 11 of the 49 open pairs, Σ_11(r,S_r,|L|) has a non-negative integer solution with non-trivial solid parameters | table in Lean (candidate `intsol11_table`) + checked computation | C11; exact check of solutions |
| C4 | **Theorem 1.4.** If A_11 ⊆ {48,61,a} for some a ∈ X_11\{37,49}, every CL line class of PG(n,11), n ≥ 4, is trivial (and the other conclusions of Corollary 1.2) | — (checked computation of ten pipeline runs + complementation; prose) | C10, C11, C13 |
| C5 | **Theorem 6.1 (need).** If A_11\{48,61} contains none of the 22 minimal harmful sets of Table 5 then every class of PG(n,11), n ≥ 4, is trivial; equivalently 65 of the 2^11 subsets contain none of them; maximal harmless sets listed in §6 | candidate `harmless_max` / `harmful_sets` (finite check) | C10, C11, C13 |
| C6 | **Proposition 5.1.** At (0,667584) the line–solid subsystem of the line-flag system has a non-negative rational solution (34,549 equations, 61,664 unknowns, 263 non-zeros) | — (checked computation: exact rational check) | C11 |
| C7 | **§5.3 (v3).** Dantzig–Wolfe line-flag relaxation is feasible at 42 of the 49 representatives and floating-point infeasible at 7: (0,696864),(3,632814),(3,1134966),(4,732488),(4,1121912),(6,1183644),(6,1349076); no pair removed in v3; four exact-certificate solves run here decide whether any of the four named pairs closes | — (checked computation; floating-point statuses labelled guidance only) | C11 |
| C8a | **Lemma 4.1 (Sieve), general q.** θ₂(q) ∣ D(q+1−D) from the second moment | `theta2_dvd` (shipped) | Boolean second moment [CL8] Lem. 5.1 |
| C8b | **Lemma 4.1 (Sieve), q=11.** 133 ∣ D(12−D) iff D ≡ 0,12,19,126 (mod 133) | `sieve11`, `sieve11_of_moment` (shipped) | C8a |
| C9 | **Table 1.** Admissible sets S_r for q=11; residues 2,5,8,11 impossible; complement X_11 ↦ 122−X_11 | `S11_table`, `S11_empty`, `X11_complement` (shipped) | C10 + Gavrilyuk–Metsch modular equality |
| C10 | **Theorem 3.1 = [CL8] Thm D(d).** A CL class of PG(3,11) with 2 < x < 120 has x or 122−x ∈ X_11 = {37,40,41,42,45,48,49,50,53,56,57,58,61}; 32 exact Farkas certificates (re-checked) | — (checked computation, re-check of CL8) | [CL8] |
| C11 | **Theorem B of [CL8].** A class of PG(4,q) with non-trivial solid section gives a non-negative integer solution of Σ_q(r,S_r,|L|) with Σ_{x non-trivial} N_x ≥ 1; derivation of Σ_q | (reuse of CL8 Lean moment identities; new `intsol` checker) | [CL8] |
| C12a | **Table 2.** 98 open pairs listed in `open_pairs.json` | — (checked computation) | C1 |
| C12b | **Complementation.** Complement map (r,|L|) ↦ (1−r, 1,964,810−|L|) is a fixed-point-free involution on the 98 pairs, giving 49 representatives in §4 | candidate `openPairs_complement` | elementary + C1 |
| C13a | **Farkas soundness.** If y ≥ 0 satisfies the certificate inequalities for a system, the system has no non-negative solution (used by `check_certs`) | `farkas_sound` in [CL8] Lean (instance claim) | C11; LP duality |
| C13b | **§4 certificates.** 228 exact Farkas certificates for the remaining PG(4,11) pairs (10,640 refuted including sieve), multipliers ≤ 147 bits | — (checked computation) | C11, C13a |
| C14 | **§4 moment identities.** Global/local/inside-solid/inside-plane moment identities of Σ_q come from χ_L²=χ_L and double counting | `global_solid_second`, `global_solid_third`, `insolid_*` in [CL8] Lean (reused) | [CL8] |
| C15 | **Complementarity (hand prose).** The 98-pair open table splits into 49 complement orbits; the four residues' tables are paired (0↔1, 3↔10, 4↔9, 6↔7) | new `openPairs_complement` (candidate) | C12 |
| C16 | **§6 numbers.** 162 pipeline runs; 22 minimal harmful sets; 30 maximal harmless sets; 65 of 2^11 subsets avoid all harmful sets; maximal harmless sets listed | new finite Lean check (candidate) | C5 |
| C17 | **Theorem 6.2/6.1 combinatorics.** Every subset of X_11\{48,61} avoiding the 22 sets lies in a maximal harmless set; listed maximal sets are exactly those | `maximal_harmless_table` (candidate) | C5, C16 |
| C18 | **§7 Lean module (shipped).** Six theorems, no sorry, axioms ⊆ {propext, Classical.choice, Quot.sound}; arithmetic core only, general sieve an instance of [CL8] | shipped module | C8a, C8b, C9 |
| C19 | **§5.1 lattice numbers.** Lattice dimensions d = 161 (r=0), 156 (r=3,6), 144 (r=4); bound-tightening Table 4 counts; integer-solution labels §5 | — (checked computation / prose) | C3 |

## Verdicts

| id | verdict | locator | consequence |
|----|---------|---------|-------------|
| C1 | `NONE-FOUND` | arXiv API `all:"Cameron-Liebler"` 33 entries (newest 2503.08260; survey 2411.16288); arXiv search `abs:"Cameron-Liebler" AND abs:"11"` 0; GitHub code search `CameronLiebler language:Lean` 0; web search "Cameron-Liebler PG(4,11)/PG(n,11)/q=11" no prior reduction; earlier scout `AFM/PaperCLPG78/SCOUT.md` (2026-12-09) P8 lists q=11 only as an open parameter list. **Gap:** zbMATH/Zenodo live quota blocked (403); paywalled 2025–26 issues via indexing only | headline; may claim first certified reduction at q=11 subject to gap; cite CL82/FI19/Met10/GaMe14/GaMa18/Mar26 frontier |
| C2 | `EXISTS-PARTIAL` | assembly of C1 with [CL8] Thm B, [Fil26] Prop 4.1/Lemma 4.2/Cor 4.3, [DIMS21] Thm 1.2; formalised Filmus `YuvalFilmus/grassmann-degree-one` covers the Grassmann scheme large-n facts | state as conditional corollary, no first-ness |
| C3 | `NONE-FOUND` | no source found; new computation (this task re-checks exactly) | claim as new; checked computation, not Lean proof |
| C4 | `NONE-FOUND` | no source found; new computation of ten conditional pipeline runs | claim as new conditional theorem; checked computation + prose |
| C5 | `NONE-FOUND` | no source found; new harmful-set table | claim as new conditional theorem; finite part Lean-formalised, pipeline part checked computation |
| C6 | `NONE-FOUND` | no published line–solid subsystem solution at q=11 | checked computation (exact rational solution) |
| C7 | `NONE-FOUND` | no published q=11 line-flag feasibility record; floating point only | label floating-point guidance; exact certificate only if a solve finishes |
| C8a | `EXISTS-FULL` | author's own earlier paper [CL8] Lean at pin `dbdce529…` (v1.2.4) has `theta2_dvd` | cite [CL8]; reframe as instance claim, no first-ness; shipped module disclosed post-hoc |
| C8b | `EXISTS-PARTIAL` | q=11 arithmetic instance of C8a (`sieve7/8/9` exist in [CL8] Lean for other q) | new arithmetic instance; cite method |
| C9 | `EXISTS-PARTIAL` | `S11_table`/`S11_empty` arithmetic instances of the CL8 method (parameter list from C10); exact table itself not found elsewhere | new arithmetic table; fine to formalise |
| C10 | `EXISTS-FULL` | [CL8] Theorem D(d), 32 certificates in its supplement; published in author's v1.2.4 tree (Zenodo 10.5281/zenodo.25093408) | cite; re-check here, no novelty claim |
| C11 | `EXISTS-FULL` | [CL8] Theorem B + its Lean module (`residue_lemma`, moments, `farkas_sound`, etc.) | cite as method; this task re-verifies instances |
| C12a | `NONE-FOUND` | 98-pair table only in the package; no earlier source | re-check the table |
| C12b | `EXISTS-PARTIAL` | complement of a CL class has parameter q²+q+1−x and residue 1−r (elementary/classical; in [CL8]); 98→49 finite pairing new | cite complement formula; formalise the finite pairing |
| C13a | `EXISTS-FULL` | [CL8] Lean `Segre/Farkas.lean` (`farkas_sound`) | instance claim; no first-ness |
| C13b | `NONE-FOUND` | 228 q=11 certificates are a new computation | re-check certificates exactly |
| C14 | `EXISTS-FULL` | [CL8] Lean `Segre/Moments.lean` (second/third/fourth moment identities, solid/plane) | reuse/import; no new theorem |
| C15 | `NONE-FOUND` | no source; elementary finite check | formalise; do not call the mathematics new |
| C16 | `NONE-FOUND` | no source; new finite search record | checked computation + finite Lean check |
| C17 | `NONE-FOUND` | no source; finite Boolean combinatorics | formalise by decide if feasible |
| C18 | `EXISTS-PARTIAL` | Mathlib at pin `1ccd71f89c`: no Cameron–Liebler / Grassmann degree-one file; GitHub Lean code search 0; Filmus repo formalises general Grassmann scheme theory not the PG(4,11) tables; general sieve formalised in [CL8] | post-hoc audit of shipped module; new declarations pre-formalisation |
| C19 | `NONE-FOUND` | numbers only in package; re-derive from runs | checked computation; do not lean on prose |

No `EXISTS-FULL` row is a headline claim: C8/C10/C11/C13/C14 are the author's own earlier paper [CL8] (the
method and the PG(3,11) input), and the paper cites them as such. No row is restated as new.

## Decision: `REFRAME`

The headline rows C1–C7 are `NONE-FOUND` or `EXISTS-PARTIAL`; the `EXISTS-FULL` rows C8a, C10, C11, C13a,
C14 are the author's own earlier paper [CL8] (general sieve, PG(3,11) parameter list, the Σ_q reduction,
Farkas soundness, moment identities). The paper is reframed accordingly: those are cited inputs and instance
claims owned by [CL8], never claimed as new, and no first-ness language is used for them. This task may start
its formalization/verification. C1–C7, C10, C13b, C19 are machine content or conditional prose;
C8b, C9, C12, C14–C17 are the Lean targets.

## Gaps of this search

- Zenodo API returned HTTP 403 ("unusual traffic") on 2026-12-16 18:09Z; the 2026-12-09 scout (`AFM/PaperCLPG78/SCOUT.md` §0 #12) found only the author's own records for CL at that date. A private or very recent Zenodo record not indexed by arXiv/GitHub could be missed.
- zbMATH / OpenAlex / MathSciNet were not re-queried today; paywalled 2025–26 journal issues are covered by arXiv/indexing only.
- AFP, HOL Light, Rocq, Mizar/Metamath: the 2026-12-09 scout found no Cameron–Liebler development in any of them; no new file was added to those libraries since (their public indices checked then; not re-crawled today).
- Mathlib at pin `1ccd71f89c` grepped for `Cameron.Liebler`, `farkas`, `Grassmann`: only `Analysis/Convex/Cone/*` (unrelated duality) and `RingTheory/Grassmannian.lean` (Plücker/Grassmannian, unrelated to Grassmann graphs). No degree-one Grassmann file.
- GitHub code search covers public repositories only; a private development cannot be excluded.
- The two 2026 arXiv papers cited (Filmus 2606.23465; Filmus–Ihringer 2612.11396) were pulled by id and exist; neither states the PG(4,11) reduction.
