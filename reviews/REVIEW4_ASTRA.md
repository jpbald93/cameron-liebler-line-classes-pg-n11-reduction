major revision

**F1 — MAJOR — §4.4, last two sentences before Table 4.** The comparison with the two main result tables is false in both directions. **All four** Table 4 pairs are in Table 2. **Three**—\((0,667584)\), \((0,778848)\), and \((0,780312)\)—are in Table 3 and have exactly checked integer witnesses. Only \((0,696864)\) is absent from Table 3. This matters: at three of the four fixpoints, feasibility of the counting system is known, not merely suggested by the tightening run. Correct the intersection counts and distinguish what the tightening run established from what the separate witnesses established. All four remain open as *geometric configurations*.

**F2 — MINOR — Statement apparatus, especially `VERIFICATION.md` §2.** The paper’s internal statement references resolve, but the verification record still says “Proposition 5.1 rational solution valid.” There is no such proposition. The witness is for **Proposition 4.1**; **Theorem 5.1** concerns harmful sets. Correct the record and check the final statement sheet against the following inventories.

*Printed-result inventory:* Theorems 1.1, 1.3, 1.4, 2.2, 2.3, 5.1; Corollary 1.2; Lemmas 2.1, 3.1; Proposition 4.1. Ten statements, ten distinct numbers; no numbered definition or remark. All ten have entries in §6.

*Internal cross-reference inventory by source:* T, C, L, P denote theorem, corollary, lemma, proposition. Proof headings are included; repeated references to the same target within a row are grouped. Table and section targets are separated from statement targets.

| Source | Statement targets | Table targets | Section targets |
|---|---|---|---|
| §1.1 | T2.3, C1.2 | 2, 3 | 2, 4.3, 5 |
| §1.2 | T1.4 | — | 2, 6 |
| §1.3 | L2.1, C1.2, T2.2, T1.1, T1.4, T5.1, P4.1, T1.3, T2.3 | — | 6 |
| §2 | T2.3, T2.2 | 1 | 6 |
| §3 | L2.1, L3.1, T1.1, T2.3, T2.2, C1.2 | 1, 2 | 6 |
| §4 opening | L3.1 | 2 | — |
| §4.1 | T1.3 | 3 | 4.4 |
| §4.2 | — | — | — |
| §4.3 | P4.1 | 2 | — |
| §4.4 | T1.3 | 4, 3, 2 | — |
| §4.5 | T5.1 | 5 | 4.3 |
| §5 | T1.4, C1.2, T2.2, T2.3, T5.1 | 5, 1 | 3, 6 |
| §6 | L2.1, L3.1, T1.1, T1.3, T1.4, T5.1, T2.3, P4.1, T2.2, C1.2 | 1–5 | 1.2, 4.1, 4.3 |
| §7 | T2.2, T2.3, P4.1 | — | — |

The numbered external references are distinguishable from local ones: [CL8] Theorems A, B, D(d), Lemmas 2.2, 2.3, 3.1, 3.3, 5.1, Definition 3.4, §§2.3, 5.3, 11 and equations (F1)–(F4); [Fil26] Proposition 4.1, Lemma 4.2 and Corollary 4.3; [DIMS21] Theorem 1.2. In particular, [Fil26, Prop. 4.1] is not a mistaken appeal to the local rational witness. `STATEMENT_SHEET.md` itself was not supplied, so agreement of **that file** with the frozen paper cannot be signed off from this packet. Supply the final sheet or its statement-by-statement comparison before deposit.

**F3 — MINOR — §4.3, “Exact solves in this revision”; `RECORD_SOLVES.md`, retry summary.** The word “respectively” assigns the first-pass times to the wrong pairs. In the paper’s pair order the record gives **4028, 5678, 2999, 2369 seconds**, not 2369, 2999, 4028, 5678. Use explicit pair–time entries as in the retry paragraph. Conversely, the paper’s *retry* entries agree with the detailed retry table; it is the short retry summary in `RECORD_SOLVES.md` that says three aborts and omits the fourth, at 2830 seconds and 358,542 iterations. Correct that summary to four aborts: three singular-basis failures and one looping failure.

**F4 — MAJOR — §§1.1, 4.3 (“Most line types cannot occur,” “Outcome”), 4.5 (“The line-flag system”), and solve-record conclusions.** The numbered results do not use floating-point verdicts, but several unnumbered conclusions are stronger than their evidence. The homogeneous-block implication in §4.3 is valid; the assertion that it *applies* to the stated numbers of types is only a floating-point screening result. Likewise, §4.5 concludes that integrality “would be needed” at the 42 on the strength of numerical feasibility. The exact runs also do not establish that a different solver or days of simplex time are *necessary*. Label the type counts as **reported exclusions**, make the inference at the 42 conditional on exact feasibility and on retaining the same relaxation, and describe further solver work as an experiment. In `RECORD_SOLVES.md`, change “no exact certificate exists” to “no exact certificate was produced.” Throughout the solve and verification records, correct “98 up to complement” to **98 pairs, 49 up to complement**.

**F5 — MINOR — §6, fresh-check bullet on the 32 certificates and closing coverage paragraph.** “A freshly built line-pattern system (14 to 162 rows …)” confuses certificate support with system size. The record gives **288–338 system rows**, **20–6,718 patterns**; **14–162** is the number of rows supporting a certificate, as §2 correctly says. Also, “which are shipped floating-point records” incorrectly groups together the 42/7 statuses, lattice dimensions, directory counts and Table 4. Separate numerical LP statuses from discrete run metadata and from shipped exact bound checks that were **not independently rerun**. This preserves the useful distinction between the origin of a number and the extent of its reproduction.

**F6 — MINOR — §§1.2 and 6, Lean evidence and verification-file pointers; `VERIFICATION.md` §3.** The paper inventories six shipped declarations: three sieve declarations and **three** table/complement declarations (`S11_table`, `S11_empty`, `X11_complement`). The verification record instead refers to “the four table/complement theorems.” Reconcile this against the declaration log by name. In §6, identify the comparison source for `maxHarmless11`: the 17 maximal sets are printed in **Theorem 5.1**, not Table 5, which prints the 22 obstructions. If the comparison derives the former from the latter, say so rather than describing it as literal equality with the table. Point directly to `LAYER13_BLIND.md` for layer 13. Finally, report the contradiction probes and hypothesis ablations as diagnostics, not as a basis for asserting hypothesis consistency: failure to detect a contradiction and sensitivity to removing a hypothesis do not exhibit a satisfying assignment.

**F7 — MINOR — §2, definition of \(S_r\) and statement of Theorem 2.2.** The cited theorem is stated for general \(q\), but the preceding text defines \(S_r\) only for \(q=11\), using Theorem 2.3. Give the general admissible-parameter-set hypothesis from [CL8], then specify the Table 1 choice at 11; alternatively state only the required specialization. Write the modulus \(q+1\) explicitly in the defining congruence for \(R_q(x)\). This is a scope issue in the statement, not an objection to the Table 1 application.

**F8 — MINOR — Draft line beneath the title and §7, first paragraph.** The gate supports “no earlier certified \(q=11\) reduction found in the stated searches,” not an unqualified priority determination. Use the qualified wording of §7 also in the draft line. Likewise, specify that the gate preceded the **two new modules**, not the shipped module assessed post hoc. The attribution of the method, sieve, moment identities and PG(3,11) parameter list to [CL8] should stand.

I found the central reduction consistent: \(2(1343)+6(1342)=10{,}738\); the four CRT classes give 326 sieve survivors; the 228 exact exclusions leave 98 pairs, and the \(14+12+12+11=49\) printed representatives pair without fixed points with the complementary residues. The records support the minimum normalised margin 239,767, the 11 counting witnesses, the separate rational subsystem witness, the ten conditional runs, and the 22 obstructions, 65 avoiding subsets and 17 global maxima. The complement exception in the conditional proof is arithmetically correct. The passage to higher dimension, Grassmann graphs and affine classes is conditional on the PG(4,11) conclusion and explicitly uses cited transfer results; neither a counting witness nor a failed line-flag solve is a geometric realization.