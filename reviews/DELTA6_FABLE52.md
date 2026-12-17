**Verdict: minor revision.** Most of the earlier items are fixed, but the 14 r = 4 frontier runs are still unexplained, and the count and location of the further exact formulations are still inconsistent. I found no new overclaim in a theorem, and every number I could recompute from the quoted tables agrees except the two frontier counts in F1.

**F1 (major, carried over, not resolved). §5 paragraph before Theorem 5.1; §6 "What this run re-checked"; §6 last paragraph ("30 maximal-harmless certificate sets").**
The counts "4, 9, 14 and 3 for r = 0, 3, 4, 6" are called "the maximal sets actually tested", and §6 calls them "maximal-harmless". Table 5 does not give those numbers for r = 3 and r = 4.

| r | inclusion-maximal harmless sets from Table 5 | paper |
|---|---|---|
| 0 | 4 | 4 |
| 6 | 3 | 3 |
| 3 | 6 | 9 |
| 4 | 4 | 14 |

- For r = 3 the six are {40,53,56,58}, {40,42,53}, {40,45,53}, {40,42,58}, {40,45,58}, {42,45,56,58}.
- For r = 4 the only harmful set is {41,42,56,58}, so the maximal harmless sets are U₄ minus one of its four elements.
- These counts do not depend on |U_r|: a relevant parameter in no harmful set joins every maximal set.
- 14 is exactly the number of harmless 4-subsets of a 6-element U₄ (15 − 1), which suggests the r = 4 frontier is a size level, not the maximal sets.
- The exhaustive procedure as described is otherwise consistent: it gives 24 + 80 + 61 + 33 = 162 runs with |U_r| = 7, 6, 6, 7 for r = 0, 3, 4, 6, counting the base set A = {48,61}. So the proof of Theorem 5.1 does not seem to need the frontier directories at all.

Fix: state exactly what the 30 directories are and why r = 3 and r = 4 give 9 and 14, or correct the counts. Drop "maximal-harmless" in §6 unless it is true. In the proof, rest the step "the search ran the pipeline for every maximal M" on the exhaustive 162-run records (F itself was tested), and confirm that `verify.sh` re-checks certificates for the genuinely maximal sets of each residue (the size-5 sets for r = 4).

**F2 (minor, carried over, partly fixed). Abstract; §1.1 last paragraph; §4.3 "Two further exact formulations" and "Outcome"; §6 last paragraph and table row.**
- Count: §4.3 describes three things under "two further exact formulations (one in two variants)": the exact Dantzig–Wolfe master, the row-scaled master (floating-point master, then exact rational master), and the cutting-plane dual repair. "Outcome" then says "three routes". The multiprecision run is counted nowhere. Fix: enumerate the formulations explicitly and use one count throughout.
- Location: §1.1 says they were tried "at one of them" and §6 says "at (6,1349076)", but §4.3 says of the exact master "the same happens at two other pairs". Fix: name the pairs for each formulation and align §1.1 and §6.
- The §6 table row covers only "first pass and retry"; add the further formulations to it.
- The Abstract says "as do two further exact formulations (one in two variants), none of which produced a certificate", which states the same thing twice. Delete one clause.

**F3 (minor). Abstract, "So every class of PG(n,11), n ≥ 4, is trivial unless one of these 49 explicit configurations is realised."**
§1.1 and §7 now say correctly that Theorems 1.1, 1.4, 5.1 and Corollary 1.2 rest on Theorem B of [CL8], which is unrefereed and validated only on trivial classes of PG(4,2) and PG(4,3). The Abstract states the reduction without that condition. Theorem 5.1 as displayed also carries no such hypothesis. Fix: insert "assuming the reduction theorem of [CL8]" in the Abstract sentence, and "Assume Theorem 2.2" in Theorem 5.1 or a standing-assumption sentence before it.

**F4 (minor). Hedging residue.**
- Abstract: "floating-point infeasible at 7" should read "reported numerically infeasible at 7", parallel to the 42.
- §4.3 heading "*Screening: most line types cannot occur.*" is unhedged while the body is hedged. Change to "are reported numerically impossible".
- §4.3 Outcome and §4.5: "the seven numerically infeasible candidates" should read "reported numerically infeasible".
- §4.3 warning: "13 of these 14 are numerically feasible" should read "reported numerically feasible".

**F5 (minor). §1.1, "So q = 11 is the smallest prime order not treated in [CL8]."**
Read literally this is false: q = 3 and q = 5 are also not treated in [CL8], they are settled by others. Fix: "the smallest prime order not covered by the results above".

**F6 (nit). §1.1, "For q = 11 this is impossible at many pairs:".**
The supporting statement is 11 of 49 representatives. Replace "many" with "11 of the 49 representative pairs".

**Resolved:**
- "Theorem B valid for every q" is now "stated for every q and used here as a hypothesis" (§1.1), with matching text in §7.
- "The only discrepancy" is scoped to "among the comparisons performed".
- The floating-point sentences in §4.3 and §6 are scoped to refutations, feasibility claims used as results, theorems and certified exclusions.
- No table row is split in the quoted tables.
- The Theorem 5.1 proof now explains minimality and skipped supersets, apart from F1.

**What I checked:** I recomputed from the quoted Table 5 the 22 minimal sets, the 65 avoiding subsets of the 2¹¹, the 17 maximal sets (6 + 8 + 3) and their maximality, the example parameter set, the per-residue maximal counts and the 162-run total; I also checked the 10,738/10,412/326/228/98/49 chain, the complement pair (1,1185962)/(0,778848) against 1,964,810 lines, residue pairing under r ↦ 1 − r, the 1/1,964,810 ≈ 5.09 × 10⁻⁷ and −1.18 × 10³ diagnostics, and cross-passage consistency of the hedging and conditionality wording; I did not see the full manuscript, the deposit, or Tables 1–3.