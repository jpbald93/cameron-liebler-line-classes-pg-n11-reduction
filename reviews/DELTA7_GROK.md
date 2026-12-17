**Verdict: minor revision**

**F1.** Moderate. The required consistency on the further exact formulations is not yet achieved. Count is now “two” in the abstract, §1.1, the §4.3 heading and §6, but the pairs and the inventory of runs still disagree.

- Abstract: two further formulations, no pairs.
- §1.1: “two further exact formulations (one in two variants) were tried at one of them and at other pairs”.
- §4.3: exact Dantzig–Wolfe master “then fails in the degenerate master itself; the same happens at two other pairs”; a row-scaled master in two variants; then a cutting-plane dual repair and a multiprecision run in the same block. That is more than two formulations and at least three pairs, none named there.
- §6: “two further exact formulations were tried at (6,1349076)”.

Fix: freeze one inventory (two formulations, whether one has two variants, and the exact pair list). Use that list in the abstract, §1.1, §4.3 and §6. If §6 only re-ran a subset, say so and keep it a subset of the §4.3 list. Do not leave cutting-plane/multiprecision looking like extra uncounted formulations unless they are explicitly classified as diagnostics.

**(a), (c), (d), (e), (f)** now hold: Table 5 is global inclusion-minima, with 9 and 14 explained as per-residue maximal harmless sets at r = 3, 4 (and 4+9+14+3 = 30 in §6); the abstract states the reduction as a hypothesis; floating-point statuses are hedged; the prime-order claim is restricted to “results above”; “11 of the 49” is used. No new overclaim found beyond F1.

Checked: the six delta items in the abstract, §1.1, §4.3, §4.5, §5 (including the Theorem 5.1 proof and Table 5) and §6, plus cross-counts 10738/10412/326/228/98/49, 42/7, 11/49, 22/65/17 and 4/9/14/3.