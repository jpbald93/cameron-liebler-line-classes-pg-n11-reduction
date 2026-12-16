```lean
import Mathlib

theorem blind_1 (q : ℕ) (hq : IsPrimePow q) (D : ℤ)
    (h : ∃ s : ℤ, ((q : ℤ)^2 + q + 1) * s = q * D * (((q : ℤ) + 1)^2 * ((q : ℤ)^2 + 1) - D)) :
    ((q : ℤ)^2 + q + 1) ∣ D * ((q : ℤ) + 1 - D) := by sorry
-- AMBIGUOUS: q could be quantified over Int without IsPrimePow

theorem blind_2 (D : ℤ) :
    (133 : ℤ) ∣ D * (12 - D) ↔
      D % 133 = 0 ∨ D % 133 = 12 ∨ D % 133 = 19 ∨ D % 133 = 126 := by sorry

theorem blind_3 (q T_2 S_2 U_l C : ℚ)
    (h1 : T_2 = (q^3 + q^2 + q + 1) * S_2 + (q^2 + q + 1) * U_l)
    (h2 : U_l = C^2 - S_2) :
    T_2 = q^3 * S_2 + (q^2 + q + 1) * C^2 := by sorry
-- AMBIGUOUS: variables could be Int instead of Rat

theorem blind_4 (q x S_2 : ℚ) (hq : q^2 + q ≠ 0)
    (h : S_2 = ((q^2 + q + 1) * x - x^2) / (q^2 + q)) :
    (q^2 + q) * S_2 = (q^2 + q + 1) * x - x^2 := by sorry
-- AMBIGUOUS: q and x could be Nat or Int cast to Rat

theorem blind_5 (q c c' x : ℚ) :
    (q^2 + q) * c + x + (q + 1) * c' = x + (q + 1) * (q * c + c') := by sorry
```