# REVIEW_TRIAGE — PaperCLN11

## Round 1 — frozen revision PAPER.md sha256 `8563c1b6be9ba10a0ded00c4451b87e8e9f53c072feef8fc6ec23f814e85965b`

Two overlapping vendors were dispatched on this same revision with the full remit (statement apparatus,
statement-to-code, mathematics, numbers, claims, scope, prior art):

* **Astra** (`gpt-6.2-astra`, effort high): report `reviews/REVIEW_ASTRA.md` — 13 findings (F1–F13: 8 MAJOR,
  5 MINOR), no BLOCKER. It also listed the counts it checked and found consistent.
* **Opus** (`claude-opus-4-5`): report `reviews/REVIEW_OPUS.md` — see below (first two attempts returned no text
  at 20k token budget; retry with 60k).
* A third report was not needed unless the two disagreed materially; the dispositions below record any residual.

Disposition (each fix applied to PAPER.md rev2, sha256 `5dff1d9b36893a4a0ef165d5508430acbddca622e4da57173d87e02aa7b953b3`):

| finding | severity | disposition | fix |
|---|---|---|---|
| A-F1 Theorem 1.1 "98 pairs of Table 2" / non-trivial-section qualification | MAJOR | APPLIED | "one of the 49 pairs in Table 2 or the complement of one of those 49 pairs"; abstract qualified; Cor 1.2 proof adds "or its complement" |
| A-F2 false intermediate congruence in Lemma 3.1 proof | MAJOR | APPLIED | replaced by $(q+1)^2\equiv q$, $q^2+1\equiv -q$, product $\equiv -q^2\equiv q+1$ mod $\theta_2$ |
| A-F3 floating-point wording in abstract/§1.1/§4.3 | MAJOR | APPLIED | "reported numerically infeasible/feasible"; seven are candidates only; exact feasibility limited to exact rational solutions |
| A-F4 Table 2 caption "feasible LP relaxation", Table 4 caption | MAJOR | APPLIED | Table 2 "not refuted by the certified counting-system pipeline" + 48/one locator note; Table 4 "fixpoint with no contradiction detected (numerical feasibility)" |
| A-F5 $J_{11}(a,b)$ notation; Thm 5.1 transfer to n≥4 | MAJOR | APPLIED | $J_{11}(n,k)$, n≥5, 2≤k≤n−2; transfer sentence added at end of Thm 5.1 proof |
| A-F6 harmful definition / domain mismatch 48,61 | MAJOR | APPLIED | defined for representative residues 0,3,4,6 via complement transfer; $U_r\subseteq X_{11}\setminus\{48,61\}$; proof rewritten with $F=(A_{11}\setminus\{48,61\})\cap U_r$ and restriction |
| A-F7 §6 verification table incomplete; Lemma 2.1 missing; index ranges; Table 1 | MAJOR | APPLIED | Lemma 2.1 row added; Table 1 split into Lean sets vs checked arithmetic index range; Lemma 3.1 labelled conditional arithmetic with cited geometric premise; "not formalised" list reconciled |
| A-F8 X11_complement ambiguity; layer 13 partial | MAJOR | APPLIED | §1.2 states 26-element list and lower half; Table 2 caption names `openPairs11_split`; §6 labels layer 13 partial |
| A-F9 "Proposition 4.2" and "Section 4" moment reference; gate numbering | MINOR | APPLIED | fixed to Proposition 4.1 and Section 2; `GATE_CONCORDANCE.md` added (old→new labels) |
| A-F10 duplicated maximal-set pairs; "30 maximal harmless sets" | MINOR | APPLIED | list split into 14 + 3 pairs (17 total); §6 says 30 residue-local run directories = 17 distinct global maxima |
| A-F11 reflection observation for all residues; "only shorten" | MINOR | APPLIED | reflection restricted to r=0, between-residue complement map named; deeper search can change minimal list |
| A-F12 S_r defined via q=11 Theorem for general q; local moment notation | MINOR | APPLIED | S_r scoped to q=11; local sums/weights redefined inside a solid |
| A-F13 "No number failed to reproduce" scope; gate C12b complement formula | MINOR | APPLIED | bounded to checked core; Table 4/lattice/per-type LP shipped records named; concordance corrects q²+1−x |

## Round 2 — final revision (concurrent re-review on PAPER.md rev2)

See the addendum below for the two vendor reports on the revised frozen text and their dispositions.

### Round 1 second vendor — Opus (same frozen revision)

**Opus** (`claude-opus-4-5`, report `reviews/REVIEW_OPUS.md`): 12 findings (3 MAJOR counting duplicates of
Astra's, 9 MINOR), no BLOCKER. Two initial attempts at 20k token budget returned no text (all budget spent on
reasoning); the 60k retry produced the report, recorded as a received review. Dispositions:

| finding | severity | disposition | fix |
|---|---|---|---|
| O-F1 / O-F2 duplicated maximal-set pairs; "30 maximal harmless sets" | MAJOR | APPLIED | same as A-F10; §6 says 30 residue-local run directories = 17 distinct global maxima; gate C16 wording clarified in `GATE_CONCORDANCE.md` |
| O-F3 `pg3_incident_degree` printed as tautology | MAJOR | APPLIED | stated as the regrouping $u_P=(q^2+q)c_P+x$, $w_\pi=(q+1)c'$, $s=qc_P+c'$; no false nontrivial claim |
| O-F4 350,000 lower bound vs 346,806 | MINOR | APPLIED | "about 346,000 to 540,000 unknowns" |
| O-F5 complement residue missing modulus | MINOR | APPLIED | "residue (1−r) mod 12" in Table 2 caption and Thm 5.1 proof |
| O-F6 exact-solve split vs v3 attempts | MINOR | APPLIED | "In this revision we did not retry (0,696864) and (3,632814)"; all four outcomes now stated (all failed, no certificate) |
| O-F7 (0,1281000) bookkeeping | MINOR | APPLIED | added "(0,1281000) or the open pairs with r ∈ {3,4,6}" |
| O-F8 49 vs 57 declarations | MINOR | APPLIED | 57 = all public declarations including helper definitions/auxiliary lemmas not printed in §1.2 |
| O-F9 r=6 row has 11 entries | MINOR | APPLIED | sentence added ("one fewer than r = 3 and r = 4") |
| O-F10 Table 3 last row mini-table | MINOR | APPLIED | caption: four rows above + seven pairs in last row = 11 pairs |
| O-F11 32 certificate count breakdown | MINOR | APPLIED | parenthetical that 32 is across twelve parameters and their residues; per-(x,ν) counts in cert files |
| O-F12 §1.2 unqualified bridge scope | MINOR | APPLIED | cross-reference to §6 interpretation-gap caveat added |

No disagreement between Astra and Opus on any material point; both agreed the core counts and reduction
reproduce. No third vendor was required by disagreement; round 2 is a full concurrent re-review of rev2 by
Astra, Neon and Fable 5.2.

### Round 2 — frozen revision rev2 (PAPER.md sha256 `35cfa40f3bb8ed84ba2a700f1c21309baa2c5321995a1e06fcdeb14fa714275e`)

Three full-remit reports on the same revision, concurrent: Astra (`REVIEW2_ASTRA.md`, re-review after applying
round 1; 9 findings, 1 MAJOR), Neon (`REVIEW2_NEON.md`, first full review in this pipeline; 9 findings, 5 MAJOR),
Fable 5.2 (`REVIEW2_FABLE52.md`, first full review; see addendum). Note: the reviewers received the frozen paper
and the evidence appendix, not the source files; no reviewer confirmed a literal source-level diff; the
statement-to-code check is our Statement Sheet and the fresh checkers.

| finding (Astra2 / Neon2) | severity | disposition | fix in rev3 (`1d6f6684…`) |
|---|---|---|---|
| A1 / N5 numerical feasibility over-claimed; Abstract lacks exact-solve outcome | MAJOR | APPLIED | abstract now "reported numerically feasible… four attempted solves failed numerically… all 49 open"; §4.5 numerical; §4.3 "would give a Farkas certificate" |
| A1 (4,732488) unaccounted | MAJOR | APPLIED | §4.3 states the seventh candidate was not attempted |
| A2 / N2 (3,632814) contradiction in §4.1 | MINOR/MAJOR | APPLIED | "other open pairs with r∈{3,4,6}, apart from (3,632814)" |
| N1 / A6 §3 pointer Section 4.4 | MAJOR/MINOR | APPLIED | pointer to Table 2 caption and `runs/p11` |
| A3 25 vs 26 elements in X11∪(122−X11) | MINOR | APPLIED | §1.2 says 25-element complement-closed set, 61 fixed; concordance fixed |
| A4 / N7 §5 trivial-section restriction and Thm 5.1 proof r∈{2,5,8,11} | MINOR | APPLIED | Thm 5.1 proof starts with trivial-section case; refuted pairs restricted to non-trivial solid section; Theorem 2.2 general note added |
| A5 harmful-set Lean claim narrowed | MINOR | APPLIED | §1.2 says finite avoidance implication for encoded list; identification with search is checked computation |
| A7 / N8 §6 coverage wording, arrow sequence, 42/7 record | MINOR | APPLIED | Table 1 parameter sets; arrow chain; 42/7 shipped record named; "no exact certificates produced"; v3 wording replaced |
| A8 / N6 gate concordance + citation keys | MINOR | APPLIED | concordance appended; reference keys printed, [Ih23] PAMS, [Ih24] survey; "cited results" |
| N3 `openPairs11_split` missing from §1.2 | MAJOR | APPLIED | added to complementarity bullet |
| N4 AG(n,11) n≥4; proof sentence | MAJOR | APPLIED | Corollary 1.2 n≥4; proof "either L or its complement would realise…" |
| N9 §1.3 missing Lemma 2.1/Cor 1.2; "a priori"; X11 formatting | MINOR | APPLIED | added to §1.3; "10,738 admissible pairs"; math formatting |

### Round 2 third vendor — Fable 5.2 (same rev2)

**Fable 5.2** (`claude-fable-5-2`, report `reviews/REVIEW2_FABLE52.md`): 19 findings (3 MAJOR, 16 MINOR), no
BLOCKER; received on the 80k-token retry (first 20k-token call returned empty, all budget on reasoning).
Dispositions (fixes in rev4, PAPER.md sha256 `5f132912fca110a798ee9452cb363e839e5f789fdfaded180f749df6e243f3ea`):

| finding | severity | disposition | fix |
|---|---|---|---|
| F1 (3,632814) contradiction | MAJOR | APPLIED | "other open pairs with r∈{3,4,6}, apart from (3,632814)" (A2/N2) |
| F2 floating feasibility used as exact | MAJOR | APPLIED | abstract/§1.1/§4.3/§4.5 now "reported numerically feasible/infeasible"; "would need integrality" conditional |
| F3 layer 8 not effective | MAJOR | APPLIED (disclosed) | §6 explicitly says layer 8 picked up 0 hypothesis-bearing statements, was not effective, consistency rests on contradiction probe (9) and 16 ablation jobs |
| F4 §4.4 pointer + 48/1 split | MINOR | APPLIED | pointer fixed; 48/one split in Table 2 caption/runs/p11 and §6 shipped-record row |
| F5 openPairs11_split missing in §1.2 | MINOR | APPLIED | added (N3) |
| F6 bridge counts & literal comparison | MINOR | APPLIED | §1.2 says bridges tie local definitions (not all 23); `checks/lean_literal_compare.py` run, all 5 literal lists match, log in records |
| F7 26 vs 25-element X11 | MINOR | APPLIED | 25 parameters, 61 fixed (A3) |
| F8 11-pair table / finite avoidance labels | MINOR | APPLIED | abstract/§1.2 relabelled; mutation survivors are benign literal weakenings; no iff strengthening done (declined as unnecessary) |
| F9 solve log wording/per-run reasons/(4,732488) | MINOR | APPLIED | verbatim status `error [unspecified]`, one failure text captured, (4,732488) stated not attempted, §6 "no exact certificates produced" |
| F10 version labels | MINOR | APPLIED | v3 wording replaced by "earlier runs included in the deposit"; header stays Draft v1.0 |
| F11 gate numbering/concordance | MINOR | APPLIED | `GATE_CONCORDANCE.md` appended (A8/N6) |
| F12 residue-local lists/162/30 | MINOR | APPLIED | §5 points to `runs/harm/r*_*/`; 162/30 named as shipped records; per-residue clean-up covered by fresh checker 22/65/17 and verify.sh |
| F13 conditional-run certificates asymmetry | MINOR | APPLIED | §6 states they were re-checked by shipped verify.sh, fresh checker covered combinatorics only |
| F14 node limit and tree count | MINOR | APPLIED | §3 adds `MAXNODES=6`, 228 single-node root certificates, 10,640 = 10,412 sieve leaves + 228 cert trees |
| F15 "these configurations" | MINOR | APPLIED | "these 11 configurations" |
| F16 §1.3 missing Lemma 2.1/Cor 1.2 | MINOR | APPLIED | added (N9) |
| F17 reference keys / [PA] | MINOR | APPLIED | keys on every reference; [Ih23]/[Ih24] disambiguated; [PA] has no supplied DOI in the package, left as preprint (open item) |
| F18 prior-art search window | MINOR | APPLIED | §7 states two-minute re-query and reliance on 2026-12-09 scout; Zenodo 403 gap kept |
| F19 wording/notation | MINOR | APPLIED (selected) | Table 4 remark restricted, Prop 4.1 range explained, 32 = sum |R11(x)|; full symbol renaming not done (declined, clarity unaffected) |

### Round 3 — Astra on the v1.1 edit (exact-solve retry)

The v1.1 draft changes only the reporting of the exact line-flag solves: abstract clause, one sentence in §1.1,
most of §4.3, one sentence in §4.5, one table row and one paragraph in §6. **Astra** (`gpt-6.2-astra`, report
`reviews/REVIEW3_ASTRA_v11.md`, prompt `reviews/prompt_review_v11.txt` — the changed passages plus
`records/RECORD_SOLVES_retry.md`) returned minor revision with six findings. All applied.

| finding | severity | disposition | fix |
|---|---|---|---|
| A1 "the seven are the only candidates" / "the other 42 need integrality" still asserts a categorical conclusion from float | MAJOR | APPLIED | §4.3 now "priority candidates"; integrality explicitly conditional on certified feasibility. This is the residue of round 2 F2, which was recorded applied but one sentence escaped; corrected |
| A2 "at the seven, exact solves were attempted twice" and "the exact stack has been exhausted on them" overstate coverage | MAJOR | APPLIED | §1.1: "At four of the seven ... two further exact formulations were tried at one of them"; §4.5: names which route stopped where, "a different exact solver or much more exact simplex time is the next experiment" |
| A3 "all abort inside the solver" confuses abort with failure to obtain a certificate | MINOR | APPLIED | abstract: "end without a certificate"; §4.3 keeps the abort wording only for the four reduced-system retries and calls the cutting-plane run a diagnostic |
| A4 misc figures: "about 80,000 × 47,000" rough, power-of-ten scaling, 5.09e-7 rounded | MINOR | APPLIED | size 59,683 × 33,303 to 96,712 × 56,293; "power of ten nearest the magnitude"; "the reciprocal 1/1,964,810 ... to three figures" |
| A5 cutting-plane interpretation sound, decimal equality needs care | MINOR | APPLIED | "still negative", "diagnostic, not a certificate"; margin and price stated as they are |
| A6 rational row-scaled master fails at once (omitted) | MINOR | APPLIED | added to the second-formulations paragraph |
