# RECORD_SOLVES — four exact line-flag solves (v3 49 → 42 question)

The four pairs of `q11-runner`: (3,1134966), (4,1121912), (6,1183644), (6,1349076).

Solver: SoPlex 8.1.0 built from source on the Linux host (`~/cln11/soplex/build/bin/soplex`) with GMP 6.3.0
and Boost 1.88 (Ubuntu 26.04 libgmp-dev/libgmpxx4ldbl/libboost1.88-dev extracted under `~/cln11/deps`; CMake 4.5
via pip; a minimal BoostConfig.cmake pointing at the Boost headers). `--version` reports
`SoPlex version 8.1.0 [mode: optimized] [precision: 8 byte] [rational: GMP 6.3.0]`.

Runner: shipped `q11-runner/code/redcert.py` with `SOPLEX` set; each pair called as
`python3 redcert.py OUTDIR r,L`. Four single-core processes were started concurrently on the Linux host at 18:47Z
(2026-12-16) in separate out dirs; `soplex_cert.py`/`redcert.py` were later patched only to log the failure
message and raise the internal time limit from 30000 to 120000 s for retries.

| pair | attempt | result | wall | certificate |
|---|---|---|---|---|
| (3,1134966) | first | `reduced system: fail` (26219 line types removed; reduced 72228 x 39904) | 4028 s | none produced |
| (4,1121912) | first | `reduced system: fail` (reduced 96712 x 56293; 24639 line types removed) | 5678 s | none produced |
| (6,1183644) | first | `reduced system: fail` (23578 line types removed; reduced 59683 x 33303) | 2999 s | none produced |
| (6,1349076) | first | `reduced system: fail` (10292 line types removed; reduced 59683 x 33303 — the r = 6 matrix is the same for both |L|, only the right-hand side differs) | 2369 s | none produced |
| (6,1349076) | retry `_b` | `fail_rc0`: SoPlex floating pre-solve "Caught exception <Basis is singular (numerical troubles, feastol = 1e-09, opttol = 1e-09)> while solving Real LP"; status error [unspecified], no rational dual | 2299 s | none produced |
| (6,1183644) | retry `_b` | stopped manually at 39 min after the same `6,1349076` numerical failure had been logged; no certificate | ~2300 s | none |

No run produced a `flags_r_L.json.gz`, so no exact certificate was produced for any of the four; **no pair is
removed: 49 stands** (98 pairs, 49 up to complement). The v3 floating-point 42/7 status is unchanged. Logs:
`records/solves/`. The logged retry shows the cause is numerical trouble in SoPlex's floating pre-solve of the
exact rational solve (`problem is solved [error]`, no rational dual), not a proved feasibility or infeasibility
of the reduced system. This is reported plainly rather than as a certificate or a proof.

## Retry (2026-12-16, second attempt, Josh's pick on task #44)

All four pairs were retried on the Linux host with the LP rows scaled by powers of ten and SoPlex presolve enabled (the
first attempt used unscaled LPs with presolve off), plus two independent exact routes (an exact Dantzig–Wolfe
master with exact block pricing, and a cutting-plane repair of the dual in the linking-row multipliers). No route
produced an exact certificate; all four reduced-system solves aborted again inside SoPlex's floating base solve
("Basis is singular", "Abort solving due to looping") after 1 536–2 830 s and 320 933–358 542 iterations.
No pair is removed: 49 representatives stand. Full table, timings, the exact failure texts and the diagnostic
numbers are in `records/RECORD_SOLVES_retry.md`, and the solver logs of the four retry runs and of the two further
exact routes are shipped in `records/solves_retry/`. Draft v1.1 of the paper records this retry in Section 4.3; the
49 representatives stand.
