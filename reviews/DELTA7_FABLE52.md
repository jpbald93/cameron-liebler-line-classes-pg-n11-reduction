**Verdict: minor revision.** Items (c), (e), (f) and the mathematics of (a) are now correct. Item (b) is still inconsistent on the pairs, and (c) and (d) leave small residues. No new mathematical error was found; the new issues are wording, provenance and one conditionality mismatch.

**Status of the six points**

- **(a)** Fixed in substance. The proof now uses Table 5 as the global inclusion-minimal family and picks a per-residue maximal harmless set M. The counts 4 + 9 + 14 + 3 = 30 are explained as per-residue maxima, distinct from the 17 global maxima. See F3, F4.
- **(b)** Count is consistent ("two, one in two variants") in §1.1 and §4.3, and compatible with the abstract and §6. The pairs are not consistent. See F1.
- **(c)** Abstract now carries the hypothesis. See F2 for the theorem statements.
- **(d)** Consistent in the abstract, §4.3, §4.5 and §6. Two residues remain. See F5.
- **(e)** Correct: "smallest prime order not covered by the results above" is true given the list q ≤ 5, 7, 8, 9.
- **(f)** Correct: "impossible at 11 of the 49 representative pairs" matches Theorem 1.3 and Table 3.

**Findings**

**F1 (moderate) — pairs for the further formulations disagree across §1.1, §4.3 and §6.**
- §1.1 says they "were tried at one of them and at other pairs".
- §4.3 never names the main pair, and says of the Dantzig–Wolfe master only that "the same happens at two other pairs", also unnamed.
- §6 (last paragraph) says they "were tried at (6,1349076)" and mentions no other pair.
- The "Multiprecision mode" sentence in §4.3 does not say which formulation or pair it belongs to.
- Fix: name the pair in the §4.3 paragraph, name the two other pairs and say which formulation ran there, and say whether they are among the seven. Then make §1.1 and §6 repeat exactly that. Attach the multiprecision run to its formulation and pair.

**F2 (moderate) — the reduction hypothesis is visible in the abstract but not in the theorem statements, and is named two ways.**
- §1.1 "What is used" says Theorem B of [CL8] is "used here as a hypothesis" and that Theorems 1.1, 1.4, 5.1 and Corollary 1.2 rest on it.
- Theorems 1.1 and 1.4 and Corollary 1.2 are nevertheless stated unconditionally.
- Theorem 5.1 is headed "(assuming Theorem 2.2)", not Theorem B. Its proof uses both the triviality step (Theorem 2.2) and the passage to Σ₁₁ ("the derivation in [CL8]").
- Fix: add the same parenthetical hypothesis to the statements of 1.1, 1.2 and 1.4. State once whether Theorem 2.2 is [CL8, Thm B] or a separate ingredient, and make the 5.1 header list everything assumed.
- Also: the §6 opening sentence ("Every numbered result is one of: Lean / checked computation / prose proof") should add "modulo the cited [CL8] reduction".

**F3 (minor) — the explanatory sentence in §5 before Theorem 5.1 states the reason backwards, and 19/23 have no provenance.**
- The text reads "a set harmful at one residue need not be minimal there, so the per-residue families are larger".
- The actual reason is that a set minimal harmful at one residue may contain a set harmful at another residue, so it is not globally minimal and is absent from Table 5.
- Fix: reword accordingly.
- The new figures 19 and 23 appear in neither §6 list (re-derived or not re-derived). Fix: add them to the appropriate list, with the 162/30 run counts if they are shipped records.

**F4 (minor) — proof of Theorem 5.1, order and redundancy.**
- "Then F contains no set harmful for representative residue r, so it lies in a maximal such set M" is asserted two sentences before its justification, and is then repeated ("F therefore contains no harmful set…").
- "Maximal such set" reads as "maximal harmful set".
- Fix: move the Table 5 argument first, state the conclusion once, and write "a maximal harmless subset M of U_r, which is one of the 4/9/14/3 tested sets".
- Optional: where §5 defines the search, note that skipped supersets are counted as harmful by convention (they were not run). This is harmless for the theorem, since only harmless certificates are used.
- Optional: "14" now denotes both the 14 global maxima of size 3–4 and the 14 maximal harmless sets at r = 4. A half-sentence saying these are different families would prevent confusion.

**F5 (minor) — hedging residues.**
- §1.1: "we can solve its linear relaxation in minutes" is unhedged. Fix: add "in floating point".
- §4.3 warning: "a floating-point infeasibility status carries no weight" sits against the same section's use of the seven floating-point infeasible statuses as "priority candidates". Fix: "carries no evidential weight; we use it only to prioritise".

**F6 (minor) — "three routes" is used in two senses.**
- §4.3 Outcome: "the three routes" means the reduced solve, the exact Dantzig–Wolfe master and the cutting-plane repair.
- §4.5: "Three possible routes remain" means line-flag, solid types and PG(3,11) classes.
- Beside "two further formulations", the first use can read as a count mismatch. Fix: in §4.3 write "none of the three approaches (reduced solve, exact DW master, cutting-plane repair)".

**F7 (low) — abstract wording.**
- "end without a certificate, as do two further exact formulations, neither of which produced a certificate" is tautological. Fix: delete the last clause.
- The abstract and §1.1 speak of four exact solves, while §4.3 also records earlier unfinished exact runs at (0,696864) and (3,632814). This is not a contradiction. Optional fix: add "(two earlier runs at other pairs did not finish)" in §1.1.

**F8 (low, query) — §6 "all 10,640 refutation trees and all 228 leaf Farkas certificates".**
- With a pipeline that allows up to six branch-and-bound nodes, exactly 228 leaves for 228 pairs means no tree branched.
- Fix: say so explicitly, or give the true leaf count. Also clarify that 10,412 of the "trees" are sieve removals.

**What I checked**

Arithmetic and cross-section consistency: 10,738 − 10,412 − 228 = 98; 10,640 trees; 22 sets in Table 5; 14 + 3 = 17 maxima, each verified by hand to be harmless and maximal against Table 5; the worked example set; residue pairing under r ↦ 1 − r mod 12; ten conditional sets; 4 + 9 + 14 + 3 = 30, with r = 0 and r = 6 consistent with the Table 5 annotations; 7 + 42 = 49 and 13 of 14 at r = 0; 1/1,964,810 ≈ 5.09 × 10⁻⁷ and margin ≈ 1,181 × 1. I also checked the wording of (a)–(f) in the abstract, §1.1, §4.3, §4.5, §5 and §6. I did not recompute the 65 avoiding subsets, the per-residue counts 19, 23, 9 and 14, or any solver output, and I did not re-run any certificate or the Lean build.