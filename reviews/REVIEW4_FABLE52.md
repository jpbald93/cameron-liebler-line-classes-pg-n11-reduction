**Verdict: minor revision.** No BLOCKER. The theorems, counts and tables hold up under recomputation, but two printed sentences are factually wrong against the paper's own tables and records (F1, F2) and must be corrected before deposit. The rest are record and label reconciliations.

## Findings

**F1 — MAJOR — §4.4, last two sentences before Table 4.**
The text says "None of these four is among the 11 pairs of Table 3; the three that are open pairs of Table 2 remain open, consistent with Theorem 1.3 not asserting their closure." This is false against the paper's own tables.
- Table 4's pairs are (0,667584), (0,696864), (0,778848), (0,780312).
- Three of them are in Table 3: (0,667584) is its first row, and (0,778848), (0,780312) are in its "other" row. Only (0,696864) is not.
- All four, not three, are open pairs of Table 2.
- §4.1 itself uses bound tightening at (0,667584) as a Table 3 pair.

*Fix:* replace with "Three of these four, (0,667584), (0,778848) and (0,780312), are among the 11 pairs of Table 3, so no contradiction can occur there; all four are open pairs of Table 2 and remain open." Delete the "consistent with Theorem 1.3…" clause.

**F2 — MINOR (must fix) — §4.3, "Exact solves in this revision".**
The pairs are listed as (3,1134966), (4,1121912), (6,1183644), (6,1349076), with times "2369 s, 2999 s, 4028 s and 5678 s respectively". `RECORD_SOLVES.md` and VERIFICATION §4 give 4028 s, 5678 s, 2999 s, 2369 s in that pair order. The paper sorted the times but kept "respectively".

*Fix:* print "4028 s, 5678 s, 2999 s and 2369 s respectively".

**F3 — MINOR — `RECORD_SOLVES.md`, "Retry" paragraph.**
It says "three of the four reduced-system solves aborted again … after 1 536–2 422 s and 320k–356k iterations". The retry record, VERIFICATION §4 and the paper all say four aborted, with (4,1121912) at 2830 s and 358,542 iterations, which is outside both ranges.

*Fix:* "all four … after 1 536–2 830 s and 320 933–358 542 iterations".

**F4 — MINOR — `VERIFICATION.md`, apparatus residue.**
- (a) §2 reads "Proposition 5.1 rational solution valid". The paper has no Proposition 5.1; the result is Proposition 4.1. This is leftover numbering from an earlier layout.
- (b) §3 says "the four table/complement theorems axiom-free". Paper §1.2 gives the shipped module six declarations: three sieve results and three table/complement results (`S11_table`, `S11_empty`, `X11_complement`). Three plus four is not six. Name the four, or correct the count.
- (c) Paper §6 says "layer 13 is reported there", where "there" grammatically points to `REVIEW_TRIAGE.md`. VERIFICATION points to `LAYER13_BLIND.md`. Cite that file by name.
- (d) VERIFICATION §4b stops at the rev2 hash 35cfa40f…. Record the frozen hash d9a34151… and this review round.

**F5 — MINOR — §6 table row "Section 4.3 exact line-flag solves … checked computation, negative record"; §4.3 "Two further exact formulations".**
- The retry record states that the LP files and `dwcert.py`, `ycut.py`, `highs_dual.py` "stay on the machine that ran them". The diagnostic figures (margin −2.80×10¹⁰ → −1.18×10³, price 5.09×10⁻⁷, phase-one 125,207 → 24,929) therefore cannot be re-checked from the deposit. "Checked computation" overstates this. *Fix:* relabel as "run record (logs shipped; not independently reproducible from the deposit)", or ship the scripts.
- The heading says "two" further formulations, but the paragraph and record §3 describe three: exact Dantzig–Wolfe master, scaled master with exact pricing, cutting-plane repair. Say "three", or mark the scaled master as a variant of the first.
- "Days of exact simplex time on a larger machine" (§4.3 Outcome) has no support in the records. Soften to "substantially more exact simplex time".

**F6 — MINOR — §6 bullet "all 32 PG(3,11) certificates valid against a freshly built line-pattern system (14 to 162 rows, up to 6,718 patterns)".**
As written, the system has 14–162 rows. VERIFICATION §2 records system rows 288–338 and patterns 20–6718. The figure 14–162 is the certificate support quoted from §2 of the paper, and no supplied record of the fresh run contains it.

*Fix:* "(systems of 288–338 rows and 20–6,718 patterns; certificate supports of 14–162 rows as shipped)".

**F7 — MINOR — §7 and Abstract/§1.1, prior art and scope.**
- (a) The search reported in §7 gives "newest 2503.08260" for `all:"Cameron-Liebler"`. The paper's own bibliography has two 2026 arXiv items on the same problem in degree-one language: [Fil26] 2606.23465 and [FI26] 2612.11396. So the query visibly missed the paper's nearest prior art. The "first certified reduction" sentence should say the search covered only the string "Cameron-Liebler" in a two-minute window. Add a query in "Boolean degree one / Grassmann" terminology, or list this as a gap.
- (b) The Abstract and §1.1 call q = 7, 8 "known" on the strength of [CL8], the author's own preprint, while flagging only [Mar26] as unrefereed. Give [CL8] the same qualifier.
- (c) §7 "What is not claimed" should state that Theorems 1.1, 1.4, 5.1 and Corollary 1.2 are conditional on [CL8] Theorem B. That is a prose result, with the row generator validated only on trivial classes of PG(4,2) and PG(4,3).

**F8 — MINOR — §5, proof of Theorem 5.1 and the 162/30 counts.**
- The proof says F "contains no set harmful for representative residue r". The hypothesis only excludes the globally minimal sets of Table 5. The step is valid only if Table 5 is exactly the set of inclusion-minimal elements of the union of the four per-residue harmful families. Say so in one sentence.
- The 30 residue-local maximal sets and the 162 runs cannot be reconstructed from the paper. Reading Table 5's residue annotations as the full local families gives 4 + 6 + 4 + 3 = 17 local maximal sets for r = 0, 3, 4, 6, not 30. The gap is presumably locally-minimal harmful sets that contain a Table 5 set of another residue. Print the per-residue breakdown of the 162 and the 30, or state that the local families are larger than the annotations show.

**F9 — MINOR — provenance of unlisted figures; record tidiness.**
- §6's "not re-derived" list omits several printed figures with no supplied record:
  - the multiplier sizes 147 and 199 bits;
  - 34,549 × 61,664 and 263 non-zeros (Proposition 4.1);
  - 346,806 / 262,492 (full line-flag system at (0,667584));
  - 876–1,315 linking equations;
  - 11,473–48,658 line types.
  Add them to that list.
- The run of `checks/lean_literal_compare.py` cited in §6 is not recorded in VERIFICATION §2.
- `RECORD_SOLVES.md` gives the same reduced size 59683 × 33303 for (6,1183644) and (6,1349076), with different removed-type counts (23578 vs 10292). Confirm this is not a copy error.
- The (3,1134966) cell of that table contains a stray working note: "28689 line-type blocks? no: …".
- The retry record carries process IDs, an unrelated job, a personal name and a doubled host phrase. Clean before deposit.

**F10 — MINOR — wording.**
- §1.1: "exact reduced-system solves were attempted twice, with rescaled rows and presolve" reads as if both passes were rescaled. Only the retry was.
- §1.1: "we re-check them (Section 2)". The re-check is reported in §6.
- §1.2 says `Bridge.lean` "ties the local definitions to their standard meaning", but §6 reports only 4 of 23 notions bridged. Add "for four of 23 notions" in §1.2.
- §6 Dantzig–Wolfe row: cite `records/solves_retry/` alongside `records/solves/`.

## What I checked and found correct

**Apparatus.** The ten numbered results (Theorems 1.1, 1.3, 1.4, 2.2, 2.3, 5.1; Corollary 1.2; Lemmas 2.1, 3.1; Proposition 4.1) and Tables 1–5 are uniquely numbered. Every in-paper cross-reference resolves to a statement of the right kind. §1.2, §1.3 and the §6 table agree, and each result has a label. All 24 references are cited. `STATEMENT_SHEET.md`, the layer reports, `GATE.md` and the Lean sources were not supplied, so their contents are unchecked.

**Counts, recomputed by hand.**
- θ₂, θ₃, θ₄ and 1,964,810 lines.
- 2·1343 + 6·1342 = 10,738 admissible pairs.
- The sieve classes 0, 12, 19, 126 mod 133 and exactly 326 survivors; hence 10,412, 228, 98 and 10,640.
- All 49 Table 2 entries have D = |L|/122 with the right residue mod 12 and an allowed class mod 133; row sizes are 14 + 12 + 12 + 11.
- The complement map, the residues {1,10,9,7}, 1,964,810 − 778,848 = 1,185,962, the 0.31–0.69 range and the r = 0 symmetry about 665.5.

**Table 1.** Recomputed in full from the modular condition for r = 0, 1, 3, 6; the eight listed entries verified for r = 4; and r = 7, 9, 10 equal 122 − S for r = 6, 4, 3. Also checked: all index ranges, Σ|R₁₁(x)| = 32, and the 25-element complement-closed list.

**Table 3.** The 11 pairs match the verification record, with 10 of 14 at r = 0. The (3,632814) row sums to 16,105 solids and to Σ x·Nₓ = 632,814 exactly. The three r = 0 rows leave 29, 8 and 9 trivial solids with first-moment remainders 726, 242 and 605, each a multiple of 121.

**Theorem 5.1.** 22 minimal sets, 65 avoiding subsets and exactly the 17 printed maximal sets, by full hand enumeration. The 17-element example set, and six or seven relevant parameters per residue, also check.

**Mathematics.** The Lemma 3.1 congruence argument and all eight moment identities of §2 were re-derived. The complement steps in Corollary 1.2 and Theorem 1.4 are sound, as is the §4.4 bound argument.

**Evidence.** The retry figures in §4.3 match the retry record: iterations, times, three singular-basis and one looping abort, 923/712/356, 1,181 live types, and 1/1,964,810 ≈ 5.09×10⁻⁷. No theorem rests on a floating-point status. The 42/7 split and the "13 of 14" remark are consistently labelled as guidance.