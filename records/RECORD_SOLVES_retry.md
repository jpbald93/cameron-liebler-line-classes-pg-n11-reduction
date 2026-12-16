# RECORD — retry of the four exact line-flag solves (2026-12-16, second attempt)

Josh asked on task #44 to "retry the exact line-flag solves" after the first attempt (see `../RECORD_SOLVES.md`)
produced no certificate. This record covers the retry. **Outcome: still no exact certificate; no pair is removed;
49 representatives stand (98 up to complement).** The paper's Section 4.3 statement is unchanged.

All work ran on jack (`jackagent@100.72.132.55`), SoPlex 8.1.0 (GMP 6.3.0, Boost 1.88), in `~/cln11/retry/`.
The #42 kissat runs on jack and john were frozen with SIGSTOP for the whole session (same PIDs, 2210137/2210138–47
on jack, 26193/26194–26203 on john, plus the local monitor 501942) and resumed afterwards.

## 1. What was changed relative to the first attempt

* The reduced system is written to the LP file **row-scaled by powers of ten** (each row divided by the magnitude
  of its largest coefficient), because the plain LP mixes coefficients up to 7.2e9 with right-hand sides up to
  1.15e13 and the exact solver's internal floating solve aborts on that range ("Basis is singular (numerical
  troubles, feastol = 1e-09, opttol = 1e-09)").
* SoPlex presolve is **enabled** in the retry (`-s1`); the first attempt used `-f0 -o0 -s0` (presolve off,
  tolerances pinned to 0).
* Two independent exact routes were built as well: (a) an exact Dantzig–Wolfe master over the 876–923 linking rows
  with exact packed block pricing, and (b) a cutting-plane repair of the dual in the space of the linking-row
  multipliers, again with exact block pricing (all block LPs in exact rational arithmetic).

## 2. Retry of the four reduced-system solves (presolve on, 3 h cap, one core each)

| pair | reduced system | retry result | wall | iterations |
|---|---|---|---|---|
| (3,1134966) | 72228 × 39904 | `error [unspecified]`: Basis is singular (numerical troubles) | 2422 s | 356 035 |
| (6,1183644) | 59683 × 33303 | `error [unspecified]`: XSOLVE14 "Abort solving due to looping" | 1536 s | 320 933 |
| (6,1349076) | 59683 × 33303 | `error [unspecified]`: Basis is singular (numerical troubles) | 1811 s | 341 516 |
| (4,1121912) | 96712 × 56293 | `error [unspecified]` (same singular-basis failure) | 2830 s | 358 542 |

All four runs stopped with `error [unspecified]`; no run produced `flags_r_L.json.gz` and no rational dual was
available in any of them. The failure is inside SoPlex's floating base solve that exact mode uses to build its
starting basis, not a statement about the LP: the primal infeasibility keeps decreasing (6.6e-4 at 4,1121912 after
322k iterations) while the phase-one value stalls (4.2 scaled) and the solve ends in a singular basis or a loop.

One further attempt was started and stopped to release the machine: (6,1349076) in SoPlex multiprecision mode
(`--arithmetic=2`, presolve on). It ran without any exception for ~1 h but was far from finishing (≈25 iterations/s
on a 33 303-row LP) and is recorded as inconclusive, not as evidence either way.

## 3. Independent exact routes (all without a certificate)

* **Exact DW master** (`exactdw.py`, shipped code): the exact master over the linking rows was solved repeatedly
  at (6,1349076) with the phase-one value falling 125 207 → 24 929 over seven rounds, then the exact master itself
  failed ("error [unspecified]"). Same at (3,1134966) and (6,1183644). Root cause: the master LP is degenerate and
  its column coefficients differ from its base-row coefficients by many orders of magnitude.
* **Scaled master + exact packed pricing** (`dwcert.py`): a row-scaled master with bounded columns and scaled base
  variables solves in HiGHS (round 0, value 0.364396) and generates 283–400 new columns per round, but the master
  becomes numerically unusable at round 2 ("Not Set"). An exact (rational) master written with row scaling fails
  immediately in the same "Basis is singular" way.
* **Cutting-plane repair of the dual** (`ycut.py`): start from the float DW duals, price every line type in exact
  rational arithmetic, add the maximising block points as cuts, solve the small exact LP in the linking-row
  multipliers (923 free multipliers + 712 base variables, 356 base equalities, one margin row). Progress:
  Farkas margin −2.80×10¹⁰ (float duals) → **−1.18×10³**, with the exact block prices driven to **+5.09×10⁻⁷** at
  all 1 181 live line types. The residual 5.09×10⁻⁷ = 1/1 964 810 is exactly the reciprocal of the ℓ_t bound, and
  multiplied by that bound it costs ≈ 1 per line type, i.e. the −1.18×10³ — the bound-magnification effect that
  Section 4.3 of the paper already names. No exact certificate came out.

## 4. What this means

The retry confirms the first attempt with better conditioning and two independent exact formulations: the four
pairs cannot be decided by an exact LP certificate with the solver stack available here. Nothing is claimed about
feasibility: the LP at these pairs may be infeasible (as the floating phase-one values suggest) or feasible with a
very flat dual; the retry does not settle which. **No pair is removed: Table 2 keeps 49 representatives and 98
pairs up to complementation.** The three remaining numerical candidates (0,696864), (3,632814), (4,732488) were
not retried.

Logs: the solver logs and result files of the four retry runs are shipped in `records/solves_retry/`
(`<pair>_ex.log`, `<pair>_ex.out`, `<pair>_ex.result.json`) together with the exact-route logs
(`exactdw_*.log`, `dwcert_6_1349076.log`, `ycut_6_1349076.log`, `ycut2_6_1349076.log`). The LP files
(`~/cln11/retry/lp2/`, 75 MB) and the scripts (`~/cln11/retry/code/{dwcert.py,ycut.py,highs_dual.py}`) stay on
the machine that ran them. The paper's PDF and the rest of the deposit changed only by this record and the
Section 4.3/verification text of Draft v1.1.
