# LAYER10_BRIDGES — PaperCLN11

Module `Segre/Bridge.lean` (imported once from `Segre.lean`) gives a bridge lemma for each locally defined
notion that is not already definitional data:

| local notion | bridge | statement |
|---|---|---|
| `th2q` | `th2q_eq` | `th2q q = q^2 + q + 1` (rfl) |
| `th3q` | `th3q_eq` | `th3q q = q^3 + q^2 + q + 1` (rfl) |
| `nlines11` | `nlines11_eq` | `nlines11 = 1964810` (rfl) |
| `comp11` | `comp11_apply` | `comp11 p = ((13 - p.1) % 12, 1964810 - p.2)` (rfl) |
| `subsetList` | `subsetList_iff` | `subsetList A B = true ↔ ∀ x ∈ A, x ∈ B` |
| `harmless11` | `harmless11_iff` | `harmless11 A = true ↔ ∀ H ∈ harmful11, ¬ (∀ x ∈ H, x ∈ A)` |
| `openPairs11` / `openReps11` | `open_reps_pairing_iff` | `(∀ p ∈ openPairs11, p ∈ openReps11 ∨ comp11 p ∈ openReps11) ∧ (∀ p ∈ openReps11, p ∈ openPairs11)` |

Remaining notions in the layer-9 inventory (19 of 23) are concrete list/function data (`maskSetAux`, `maskSet`,
`countHarmlessAux`, `harmless11`, `maxHarmless11`, `harmful11`, `univ11`, `allMasks`, `openPairs11`, `openReps11`,
`intsol11`, `coveredAux`, `countHarmless`, `subsetList`, `maskSetAux`, etc.) whose meaning is their own
definition; the four inventory hits (`harmless11`, `subsetList`, `openPairs11`, `comp11`) are bridged above. No
discrepancy between a local definition and its intended meaning was found.
