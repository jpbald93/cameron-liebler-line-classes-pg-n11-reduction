/-
Layer 10 definition bridges for PaperCLN11: each locally defined notion is tied here to the
standard notion (List membership, definitional unfolding) it denotes.
-/
import Segre.CameronLieblerPG11
import Segre.CLPG11Count

namespace CLPG11

/-- `th2q` is the plane order `q^2 + q + 1` -/
theorem th2q_eq (q : ℚ) : th2q q = q ^ 2 + q + 1 := rfl

/-- `th3q` is the solid order `q^3 + q^2 + q + 1` -/
theorem th3q_eq (q : ℚ) : th3q q = q ^ 3 + q ^ 2 + q + 1 := rfl

/-- `nlines11` is the number of lines of PG(4,11) -/
theorem nlines11_eq : nlines11 = 1964810 := rfl

/-- `comp11` is the pair map `(r,L) -> ((1-r) mod 12, 1964810 - L)` -/
theorem comp11_apply (p : ℕ × ℕ) : comp11 p = ((13 - p.1) % 12, 1964810 - p.2) := rfl

/-- `subsetList A B` is list inclusion -/
theorem subsetList_iff (A B : List ℕ) : subsetList A B = true ↔ ∀ x ∈ A, x ∈ B := by
  simp [subsetList]

/-- `harmless11` says that no harmful set is contained in `A` -/
theorem harmless11_iff (A : List ℕ) :
    harmless11 A = true ↔ ∀ H ∈ harmful11, ¬ (∀ x ∈ H, x ∈ A) := by
  simp [harmless11, subsetList_iff]

/-- the open-pair pairing as an iff -/
theorem open_reps_pairing_iff :
    (∀ p ∈ openPairs11, p ∈ openReps11 ∨ comp11 p ∈ openReps11) ∧
    (∀ p ∈ openReps11, p ∈ openPairs11) := by decide

end CLPG11
