**Verdict: minor revision.** No theorem appears to be wrong, but one count the delta introduces (F1) does not follow from Table 5 as printed, and the new conditionality on [CL8] Theorem B (F2) has not been propagated beyond §7.

The delta does not include Tables 1–3 or any shipped record, so I could not check the Table 4 pairs against Tables 2 and 3, the solve times against the logs, or the PG(3,11) sizes against the certificates. Those items are checked for internal consistency only.

## Findings

**F1 (major) — §5 last sentence before Table 5; §6 "What this run re-checked"; per-residue maximal-run counts "4, 9, 14 and 3".**
From Table 5's residue annotations I get 4, 6, 4, 3 inclusion-maximal harmless sets for r = 0, 3, 4, 6 (total 17), not 4, 9, 14, 3 (total 30).
- r = 4 has a single minimal harmful set, {41,42,56,58}, so there are exactly 4 maximal harmless sets regardless of how many free parameters are relevant.
- r = 3 has eight harmful triples on {40,42,45,53,56,58}; the maximal harmless sets are {42,45,56,58}, {40,53,56,58}, {40,42,58}, {40,45,58}, {40,42,53}, {40,45,53}, i.e. 6.
- r = 0 and r = 6 give 4 and 3, as stated.
- The same reading reproduces the 162 runs exactly (24 + 44 + 61 + 33, with 7, 6, 6, 7 relevant parameters and the empty set counted), so the reading of Table 5 appears right and the 9 and 14 are the anomaly.
- 14 equals the number of 4-element harmless subsets at r = 4, which suggests the directories count something other than inclusion-maximal sets.

Fix: either correct the counts, or state exactly what a "maximal run directory" is and why there are 9 and 14. If Table 5's residue annotations are incomplete, fix the table instead. The proof of Theorem 5.1 ("the search ran the pipeline for every maximal M") should cite whichever definition is actually used.

**F2 (major) — Abstract ("So every class of PG(n,11)… is trivial unless…"); §1.1 "Theorem B of [CL8], valid for every q"; §6 table rows for Theorem 1.1 and Theorem 2.2.**
§7 now says Theorems 1.1, 1.4, 5.1 and Corollary 1.2 are conditional on Theorem B, an unrefereed prose result whose row generator was validated only on trivial classes of PG(4,2) and PG(4,3). Three places still read otherwise:
- The abstract states the reduction unconditionally.
- §1.1 asserts "valid for every q" without qualification.
- The §6 table lists Theorem 1.1 as plain "checked computation" and gives "this paper" as where Theorem 2.2 is checked, although it is only cited.

Fix: add "assuming [CL8, Theorem B]" to the abstract sentence; change §1.1 to "stated in [CL8] for every q (unrefereed)"; mark the §6 rows "conditional on [CL8] Thm B; not re-proved here".

**F3 (moderate) — §5 first paragraph, "the derivation in [CL8] only needs S to contain every parameter that occurs".**
Theorem 2.2 as now stated fixes S as the admissible set S_r. The restricted system Σ₁₁(r, S_r(A), |L|) used in Theorems 1.4 and 5.1 therefore rests on the proof of Theorem B, not on its statement, and the support is one "only needs" sentence. Fix: state it as a labelled remark or lemma with a pointer to the exact step in [CL8], and cite that label in the proofs of Theorems 1.4 and 5.1.

**F4 (moderate) — Abstract "tried at (6,1349076)"; §1.1 "at one of them"; §6 final paragraph; versus §4.3 "the same happens at two other pairs".**
§4.3 says the exact Dantzig–Wolfe master was run at three pairs (and quotes a range of 876–923 linking equations), which contradicts the three other places. The count "two further formulations (one in two variants)" is also hard to match to §4.3, which describes an exact DW master, a row-scaled master with floating and rational variants, a cutting-plane repair, and a multiprecision run. Fix: name the two other pairs, give one explicit enumeration of the attempts in §4.3, and make the other three places agree with it.

**F5 (minor, overclaim) — §4.3 "Outcome": "Deciding them would need a different exact solver, or substantially more exact simplex time…, not another pass of the same stack."**
This is unsupported, and "more time than this stack has had" sits oddly beside "not another pass of the same stack". The paper's own diagnosis (magnification by the bound ℓ_t ≤ 1,964,810) points equally to reformulation. Fix: "the next experiments we would try are…". The same applies to §4.3 "so the abort is a conditioning failure", which should read "is consistent with".

**F6 (minor, floating-point wording) — three places.**
- §4.3 heading "*Most line types cannot occur.*" asserts what the paragraph says is floating-point screening. Fix: "Most line types are screened out numerically".
- §4.5 "since their relaxation is infeasible in floating point". Fix: "reported infeasible".
- §1.1 "we can solve its linear relaxation in minutes". Fix: add "numerically".

**F7 (minor) — Table 4 caption and columns.**
The caption says "the reported feasibility is numerical, not an exact witness", but the text says three of the four pairs have exact integer solutions. Fix: restrict the caveat to (0,696864). Also explain the "—" entries under "reduced dimension", and say whether "time" is one pass or the whole fixpoint, given "a pass takes one to three minutes".

**F8 (minor, priority) — §7 "this is the first certified reduction of the q = 11 case in the stated searches".**
This is still a "first" claim, awkwardly hedged. Fix: "the stated searches found no earlier reduction of the q = 11 case". The narrow-search wording is otherwise faithful.

**F9 (minor, [CL8] status) — §1.1 and §7.**
The abstract calls [CL8] a "preprint", §1.1 a "not yet refereed, paper", and §7 "the author's earlier paper". Fix: use "unrefereed preprint" throughout. "So q = 11 is the smallest open prime order" should add "given [CL8]". "Not counting artefacts" in §1.1 would be better as "not artefacts of solver weakness", since they are still only counting solutions.

**F10 (minor, consistency and formatting).**
- §1.1 "impossible at many pairs" should be "at 11 pairs".
- §5 writes "(r,L)" where the rest of the paper has (r,|L|).
- §4.3 "Outcome" has "three routes" (attempts) while §4.5 has "Three routes remain" (different routes); rename one.
- §4.3 "failure text … was not captured for all four" is ambiguous between none and some.
- §6 "were run again here, first as shipped" does not say whether the first pass was repeated.
- The §6 table row "exact line-flag solves" is broken by a line break.
- `RECORD_SOLVES.md` and `records/RECORD_SOLVES_retry.md` sit at different path levels; confirm both.
- §6 "The only discrepancy found" should be "The one discrepancy this run found".

## What I checked

From the delta alone I confirmed:
- **Sieve arithmetic:** 10,738 − 10,412 = 326 and 326 − 228 = 98, 49 up to complement.
- **Complement pair:** PG(4,11) has 1,964,810 lines, so (1,1185962) is the complement of (0,778848); the residue pairing r ↦ 1 − r mod 12 is closed on the excluded and representative residues.
- **Seven candidates:** 2 earlier + 4 run + 1 not attempted; the retry covers the same four pairs, with 3 singular-basis + 1 looping aborts. The "13 of 14" r = 0 statement agrees with (0,696864) being the one r = 0 candidate.
- **Diagnostic figures:** 1/1,964,810 ≈ 5.09 × 10⁻⁷, and 1,181 line types × about 1 matches the −1.18 × 10³ margin.
- **Table 5 and Theorem 5.1:** 22 minimal harmful sets; 65 avoiding subsets (recounted by hand); the 14 + 3 = 17 maximal sets are exactly right; the example parameter set matches {42,45,56,58}.
- **Run counts:** 162 reproduced from Table 5; "six or seven relevant parameters" is consistent; 4/9/14/3 is not (F1).
- **Cross-references:** theorem labels and the 32-certificate count agree across the abstract, §6 and §7.

Not checked: the Table 4 pairs against Tables 2 and 3; the PG(3,11) sizes (288–338 rows, 20–6,718 patterns, supports 14–162), which appear once and consistently; solve times and iteration counts against the logs; the Lean and AFM-layer figures.