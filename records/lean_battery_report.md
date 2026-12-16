# leancheck — clpg11lean (2026-12-16 19:46 UTC)

- path: /home/jackagent/clpg11lean
- HEAD: not a git repo
- uncommitted entries: 0

## Layers 1-2 — gate and tamper
```
PASS (57 declarations, standard axioms only)
ok sieve11 rejected
ok S11_table rejected
ok comp11 rejected
ok intsol11 rejected
ok harmful11 rejected
ok harmless_count rejected
ALL 6 TAMPERING TESTS REJECTED
```
## Layers 4,5,8 — mutations, contradiction probe, satisfiability
# Lean statement audit (jack)

Generated 2026-12-16 19:51 UTC

## TOTAL (per repo, duplicates counted in each repo)
{"thm": 65, "mut": 118, "killed": 113, "surv": 5, "tout": 0, "contra": 0, "sat": 0, "unres": 0, "nohyp": 0, "invalid": 0}

Baseline failures (files skipped): 0

## clpg11lean
- theorems: 65
- step 1 mutants: 118 | killed 113 | killed-timeout 0 | SURVIVED 5 | unattributed 0
- step 2a contradiction probe: CONTRADICTORY 0 | ok 9 | no-hyp 30 | invalid 0 | timeout 0
- step 2b satisfiable: CERTIFIED 0 | unresolved 0 | stmt-invalid 0 | llm-error 0
- step 2b+ satisfiable by linked hand-written witness (separate from CERTIFIED): 0 [0 of them not certified by step 2b] | rejected claims 0
  - SURVIVED detail: 
  - SURVIVOR `single_harmless_thm14` [lit40->41@12]: `∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58], harmless11 [a]` -> `∀ a ∈ [41, 41, 42, 45, 50, 53, 56, 57, 58], harmless11 [a]`
  - SURVIVED detail: 
  - SURVIVOR `single_harmless_thm14` [lit41->42@16]: `∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58], harmless11 [a]` -> `∀ a ∈ [40, 42, 42, 45, 50, 53, 56, 57, 58], harmless11 [a]`
  - SURVIVED detail: 
  - SURVIVOR `single_harmless_thm14` [lit42->43@20]: `∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58], harmless11 [a]` -> `∀ a ∈ [40, 41, 43, 45, 50, 53, 56, 57, 58], harmless11 [a]`
  - SURVIVED detail: 
  - SURVIVOR `thm14_finite` [lit40->41@12]: `∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58],
      ∃ M ∈ maxHarmless11, subsetList [a] M` -> `∀ a ∈ [41, 41, 42, 45, 50, 53, 56, 57, 58],
      ∃ M ∈ maxHarmless11, subsetList [a] M`
  - SURVIVED detail: 
  - SURVIVOR `thm14_finite` [lit41->42@16]: `∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58],
      ∃ M ∈ maxHarmless11, subsetList [a] M` -> `∀ a ∈ [40, 42, 42, 45, 50, 53, 56, 57, 58],
      ∃ M ∈ maxHarmless11, subsetList [a] M`
  - no mutants generated (manual look): comp11_closed, harmful11_subset, open_reps_pairing, open_reps_pairing_iff

## Layers 6,9 — hypothesis ablation and bridge inventory
# gap checks (ablation + bridge inventory)

## hypothesis ablation
jobs 16 | UNUSED 0 | NEEDED 16 | SKIP 0 | timeout 0 | bad-control decls 0


see inventory.md for the definition table
## Layer 7 — unused-variable linter
linter (library): 0 warnings in 3 files
linter (scratch): 0 warnings in 0 files

## Verdict
| check | result |
|---|---|
| gate (layer 1) | PASS (57 declarations, standard axioms only) |
| tamper (layer 2) | 6/6 planted defects rejected, ALL TAMPERING TESTS REJECTED |
| baseline build | 3 of 3 files ok |
| conclusion mutations (layer 4) | **113/118 rejected** (113 by error, 0 by timeout/heartbeat); 5 SURVIVED, 0 unattributed |
| contradiction probe (layer 5) | 0 contradictory, 9 probed ok — no-hyp 30 |
| satisfiability (layer 8) | 0/0 certified [0 with hypotheses, 0 hypothesis-free binders, 0 closed], 0 unresolved, 0 stmt-invalid |
| satisfiability by linked hand-written witness (layer 8b, separate) | 0 theorems linked (0 not certified by layer 8); 0 rejected claims; layer 8 + 8b: 0/0 credited, 0 unresolved |
| hypothesis ablation (layer 6) | 16 needed, **0 unused**, 0 skipped, 0 timeout; bad controls 0 |
| linter, library (layer 7) | 0 warnings in 3 files |
| linter, scratch (layer 7) | 0 warnings in 0 files |
| bridge inventory (layer 9) | 23 notions, 4 has-bridge, 19 NO-BRIDGE (see inventory.md) |

mutation survivors (classify by hand): `single_harmless_thm14` [lit40->41@12] ; `single_harmless_thm14` [lit41->42@16] ; `single_harmless_thm14` [lit42->43@20] ; `thm14_finite` [lit40->41@12] ; `thm14_finite` [lit41->42@16] 
LEANCHECK DONE Wed Dec 16 07:57:38 PM UTC 2026
