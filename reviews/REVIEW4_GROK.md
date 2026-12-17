**minor revision**

**F1** — MAJOR — Section 4.4, the two sentences immediately after Table 4.  
The paper says: “None of these four is among the 11 pairs of Table 3; the three that are open pairs of Table 2 remain open, consistent with Theorem 1.3 not asserting their closure.” Table 4 lists (0,667584), (0,696864), (0,778848), (0,780312). Three of those four — (0,667584), (0,778848), (0,780312) — are among the 11 pairs of Table 3, and all four are open pairs of Table 2. The comparison as written is false.  
**Fix:** Replace with a sentence that matches the tables, e.g. that three of the four pairs already have integer solutions in Table 3 (so no contradiction in Table 4 is consistent with Theorem 1.3), and that (0,696864) remains open.

**F2** — MINOR — Section 4.3, paragraph “Exact solves in this revision.”  
The first-pass wall times are attached with “respectively” to the list (3,1134966), (4,1121912), (6,1183644), (6,1349076) as 2369 s, 2999 s, 4028 s, 5678 s. The solve record assigns 4028 s, 5678 s, 2999 s, 2369 s to those four pairs in that order. Retry timings, named per pair, match the record.  
**Fix:** Drop “respectively” or assign each first-pass time to the pair the record names.

**F3** — MINOR — VERIFICATION.md §2, “Proposition 5.1 rational solution valid”.  
No Proposition 5.1 is printed. The exact rational line–solid vector is Proposition 4.1; Theorem 5.1 is the harmful-set statement. Residual numbering.  
**Fix:** Write Proposition 4.1 in that log line.

**F4** — MINOR — Section 1.1, “What is used.”  
“we re-check them (Section 2)” points at the wrong section: Section 2 only states Theorem 2.3 and defers the re-check; the 32 certificates are re-checked in Section 6.  
**Fix:** Cite Section 6 (or “Section 2, with the check in Section 6”).

Checked and found correct: printed numbered results are Theorem 1.1, Corollary 1.2, Theorem 1.3, Theorem 1.4, Lemma 2.1, Theorem 2.2, Theorem 2.3, Lemma 3.1, Proposition 4.1, Theorem 5.1, and Tables 1–5, with no duplicated numbers. Numbered cross-references in the paper resolve to those items (aside from F4). §1.2, §1.3, Section 6, and the verification record agree on Lean vs checked computation vs prose; Lemma 3.1’s arithmetic, Table 1 sets, the 98/49 pairing, the 11-pair list, moment identities, and the 22/65/17 harmful combinatorics are the Lean core; Theorems 1.1, 1.3, 1.4, 5.1, 2.3, and Proposition 4.1 are not claimed as Lean. No numbered theorem uses a floating-point verdict; 42/7, per-type counts, and Table 4 feasibility are labelled guidance or numerical. Counts recomputed internally: 2·1343+6·1342=10738, 10738−10412=326, 326−228=98, 98/2=49, 10412+228=10640, Table 2 rows 14+12+12+11=49, Table 3 = 10+1=11 with 10 of 14 for r=0, Table 5 = 2+11+8+1=22, maximal harmless 14+3=17, complement 1964810−778848=1185962, 1/1964810=5.09×10⁻⁷, CRT residues 0,12,19,126 (mod 133), θ₂,θ₃,θ₄ and 16105·122=1964810. Retry/failure figures in §4.3 match the solve record; 49 is not reduced. Theorem 1.1 is only PG(4,11) with a non-trivial solid; n≥4, Grassmann, and affine are the cited conditionals 1.2, 1.4, 5.1. Section 7 matches the REFRAME gate: method and PG(3,11) list are [CL8], q=11 tables not claimed as prior method novelty.