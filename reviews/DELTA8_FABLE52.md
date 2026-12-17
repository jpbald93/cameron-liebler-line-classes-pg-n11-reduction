**Verdict: minor revision.** Corrections (i) and (iii) are confirmed; correction (ii) is not visible in the text supplied.

I checked only the four excerpts quoted. I could not check the sha256 or the surrounding text, including Section 4.3.

**Correction (i): confirmed.**
"A different exact solver, or much more exact simplex time, is the next experiment this route suggests" presents the failed exact runs as a suggested next step. It makes no claim of necessity and nothing more.

**Correction (iii): confirmed.**
"if that reported feasibility were exact, a refutation from this relaxation alone would be excluded, and integrality or additional constraints would be needed" is properly conditional and limited to this relaxation. It leaves exactly the two stated alternatives. The clause "every unknown is a count" supports the integrality option without adding a claim. The count is consistent: 42 pairs here plus 7 pairs at the barrier gives the 49 that "remain open".

**Finding 1 (minor): correction (ii) is not in the quoted sentences.**
- The first sentence still reads "were tried at one of them and at other pairs".
- The second still reads "the same happens at two other pairs".
- None of (6,1349076), (3,1134966) or (6,1183644) appears in any excerpt.
- Fix: insert the pair names at these two places. If they are already named in adjacent text not shown to me, this finding lapses, but as supplied the sentences do not say what correction (ii) states.
- Once named, check the wording matches: "one of them" should be (6,1349076), and the master's "two other pairs" should be (3,1134966) and (6,1183644).

**Finding 2 (low): "exact" is used loosely for the row-scaled master.**
- The abstract-level sentence says "two further exact formulations (one in two variants)".
- One variant is described as a row-scaled master that "solves in floating point" with only the pricing exact, so it is not fully an exact formulation.
- Fix: a small qualifier, for example "exact or exact-priced". This is optional.

**Finding 3 (low): mild tension within one sentence.**
- The row-scaled master "solves in floating point" but "becomes numerically unusable at round 2".
- Fix: say that it solves in the first round only, if that is what is meant. This is optional.

No other contradiction or overclaim was found. "None produced a certificate … so all 49 representatives remain open" is consistent with the rest.