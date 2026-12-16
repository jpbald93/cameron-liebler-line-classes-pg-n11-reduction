# LAYER13_BLIND — PaperCLN11 (timeboxed)

## Stage 1–2 — blind text and writer

The blind extract (`reviews/prompt_blind.txt`) states only the prose mathematics of the formalised algebraic
core: the sieve conditional, the q = 11 sieve equivalence, the solid second moment, the point second moment
inside a solid, and the incident-degree identity. The blind writer was **gemini-4-neon** (not the Lean author
and not one of the two paper reviewers): its output is `reviews/BLIND_RESTATEMENT_NEON.md`, five statements
`blind_1`–`blind_5` with `:= by sorry`, written without the Lean source. It self-reports two ambiguities
(q : ℕ with prime-power hypothesis, variables over ℚ) in comments.

## Stage 3–4 — pairing and comparison

Comparer: Genspark. `scratch/BlindCompare.lean` (in the Lean repo; no sorry/native_decide/axiom; compiled
exit 0) proves:

| pair | real | blind | R→B | B→R | difference |
|---|---|---|---|---|---|
| 1 | `theta2_dvd` (all q : ℤ, conditional on the second-moment equation) | `blind_1` (q : ℕ prime power, existential s) | proved (`R1_to_B1`) | not attempted | **REAL / Lean more general**: real quantifies over all integers; blind only natural prime powers. The arithmetic content agrees. |
| 2 | `sieve11` | `blind_2` | proved | proved | none |
| 3 | `global_solid_second` | `blind_3` | proved | proved | none (definitional unfolding of θ₂, θ₃) |
| 4 | `insolid_point_second` | `blind_4` | proved | proved | none (hypotheses q ≠ 0, q+1 ≠ 0 vs q²+q ≠ 0 equivalent over ℚ) |
| 5 | `pg3_incident_degree` | `blind_5` | proved | proved | none |

Note: the blind writer's `IsPrimePow q` hypothesis was replaced by `True` in the comparison statement because
the predicate is not available in the limited import; it is irrelevant to the arithmetic. The real sieve
statement is more general than the blind one, which is safe. The moment identities are stated in the paper only
as algebraic consequences of the tuple decomposition; the blind text included the decomposition explicitly to
make them formalisable.

## Stage 5 — limits

This layer is **timeboxed to the five algebraic statements**; the finite list computations (complementarity
of the 98 pairs, 11-pair table, harmful-set combinatorics, 22 sets / 65 subsets) were not blind-restated
because their prose depends on the tables, which the blind text redacts. The real declarations for those are
checked by `decide` and by the fresh Python checker. Statement count: 5; `lake env lean scratch/BlindCompare.lean`
exit 0; forbidden-token grep on the comparison file: 0 (`sorry` absent, `native_decide` absent, `axiom` absent).
