# GATE concordance (added after review; the frozen GATE.md is unchanged)

The frozen `GATE.md` was written against the draft-v3 numbering; PAPER.md (house format) has the following
correspondences:

| gate row | draft-v3 label | PAPER.md label |
|---|---|---|
| C5 | Theorem 6.1 / §6 | Theorem 5.1 / §5 |
| C6 | Proposition 5.1 | Proposition 4.1 |
| C7 | §5.3 | §4.3 |
| C8 | Lemma 4.1 | Lemma 3.1 |
| C10 | Theorem 3.1 / Theorem D(d) | Theorem 2.3 |
| C11 | Theorem B of [CL8] | Theorem 2.2 |
| C16–C17 | harmful-set combinatorics | part of Theorem 5.1 (no separate Thm 6.2) |

Also corrected here: GATE row C12b's verdict prose gave the PG(3,q) parameter complement as `q²+q+1−x`; the
correct complement is `q²+1−x` (at q = 11, `122−x`), which is what PAPER.md uses. The lean `X11_complement`
statement is about the 25-element complement-closed list `X11 ∪ (122−X11)`; the printed 13-element list is its
lower half. Frozen gate rows are not edited; this concordance is the record.

Gate row C16's "30 maximal harmless sets" is the number of residue-local maximal-harmless run directories
checked by `check_harm.py`; the distinct global maximal harmless sets are 17 (14 of size 3 or 4 and 3 pairs),
as in PAPER.md Theorem 5.1 and `maxHarmless11` (17 entries).

Rev2 re-review corrections appended to the concordance: C1 refers to the 49 printed pairs and their 98 total
when adjoined to complements; C5's finite count (65 avoiding subsets, 17 maximal harmless sets) is an additional
finite conclusion, not an equivalent formulation of geometric triviality; final Lean names are those checked by
`lean/gate.sh` (`theta2_dvd`, `sieve11`, `sieve11_of_moment`, `S11_table`, `S11_empty`, `X11_complement`,
`openPairs11_split`, `comp11_involutive`, `comp11_closed`, `comp11_no_fixed`, `open_reps_pairing`,
`intsol11`, `intsol11_table`, `harmless_count`, `maxHarmless11_ok`, `harmless_covered`,
`single_harmless_thm14`, `thm14_finite`, moment lemmas 8, and Bridge lemmas 7).
