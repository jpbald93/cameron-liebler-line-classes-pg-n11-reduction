/-
Arithmetic core for "Cameron–Liebler line classes of PG(n,11), n ≥ 4".

1. `theta2_dvd`    : the size sieve (q²+q+1) ∣ D((q+1) - D) for D = (q+1)C, from the Boolean second moment
                     (as in the PG(n,7)/PG(n,8) paper).
2. `sieve11`       : for q = 11, 133 ∣ D(12 - D) iff D ≡ 0, 12, 19, 126 (mod 133).
3. q = 11 tables   : the residue sets R(x) of the Gavrilyuk–Metsch modular equality for the parameters left by
                     Theorem D(d), the admissible solid parameters S_r, and S_2 = S_5 = S_8 = S_11 = ∅.
-/
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Data.Int.GCD
import Mathlib.RingTheory.Coprime.Basic
import Mathlib.Algebra.Ring.Divisibility.Basic
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.NormNum

namespace CLPG11

theorem theta2_dvd (q D s : ℤ)
    (h : (q ^ 2 + q + 1) * s = q * D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D)) :
    (q ^ 2 + q + 1) ∣ D * (q + 1 - D) := by
  have hcop : IsCoprime (q ^ 2 + q + 1) q := ⟨1, -(q + 1), by ring⟩
  have h1 : (q ^ 2 + q + 1) ∣ q * (D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D)) :=
    ⟨s, by rw [h]; ring⟩
  have h2 : (q ^ 2 + q + 1) ∣ D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D) := hcop.dvd_of_dvd_mul_left h1
  have h3 : D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D) - D * (q + 1 - D)
      = (q ^ 2 + q + 1) * (D * (q ^ 2 + q)) := by ring
  have h4 : (q ^ 2 + q + 1) ∣ D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D) - D * (q + 1 - D) := ⟨_, h3⟩
  have := dvd_sub h2 h4
  simpa using this

theorem sieve11 (D : ℤ) :
    (133 : ℤ) ∣ D * (12 - D) ↔ (D % 133 = 0 ∨ D % 133 = 12 ∨ D % 133 = 19 ∨ D % 133 = 126) := by
  rw [Int.dvd_iff_emod_eq_zero]
  have hD : 133 * (D / 133) + D % 133 = D := Int.mul_ediv_add_emod D 133
  have h0 : 0 ≤ D % 133 := Int.emod_nonneg _ (by norm_num)
  have h1 : D % 133 < 133 := Int.emod_lt_of_pos _ (by norm_num)
  generalize D / 133 = a at hD
  generalize D % 133 = b at hD h0 h1 ⊢
  have e : D * (12 - D) = b * (12 - b) + 133 * (12 * a - 133 * a * a - 2 * a * b) := by rw [← hD]; ring
  rw [e, Int.add_mul_emod_self_left]
  interval_cases b <;> decide

/-- For every class of PG(4,11), `D = (q+1)C` satisfies `D ≡ 0, 12, 19, 126 (mod 133)`. -/
theorem sieve11_of_moment (D s : ℤ)
    (h : (11 ^ 2 + 11 + 1) * s = 11 * D * ((11 + 1) ^ 2 * (11 ^ 2 + 1) - D)) :
    D % 133 = 0 ∨ D % 133 = 12 ∨ D % 133 = 19 ∨ D % 133 = 126 := by
  have := theta2_dvd 11 D s h
  norm_num at this
  exact (sieve11 D).1 this

/-- Gavrilyuk–Metsch residues: `n` (mod q+1) is allowed for parameter `x` iff `C(x,2) + n(n-x) ≡ 0`. -/
def allowed (q x n : ℕ) : Bool := ((x * (x - 1) / 2 + n * n + (q + 1) * x - n * x) % (q + 1) == 0)

def R (q x : ℕ) : List ℕ := (List.range (q + 1)).filter (allowed q x)

/-- non-trivial parameters of PG(3,11) left by Theorem D(d), with complements -/
def X11 : List ℕ := [37, 40, 41, 42, 45, 48, 49, 50, 53, 56, 57, 58, 61,
  64, 65, 66, 69, 72, 73, 74, 77, 80, 81, 82, 85]

theorem X11_complement : X11.map (fun x => 122 - x) = X11.reverse := by decide

/-- trivial parameters with their plane residue -/
def trivial11 (r : ℕ) : List ℕ := if r = 1 then [1, 2, 121, 122] else if r = 0 then [0, 1, 120, 121] else []

def S11 (r : ℕ) : List ℕ := (X11.filter fun x => (R 11 x).contains r) ++ trivial11 r

theorem S11_table :
    (List.range 12).map S11 =
      [[40, 48, 49, 57, 64, 72, 73, 81, 0, 1, 120, 121], [41, 49, 50, 58, 65, 73, 74, 82, 1, 2, 121, 122], [],
       [37, 42, 45, 58, 61, 66, 69, 82, 85], [40, 41, 49, 56, 64, 65, 73, 80], [],
       [37, 40, 45, 48, 61, 64, 69, 72, 85], [37, 50, 53, 58, 61, 74, 77, 82, 85], [],
       [42, 49, 57, 58, 66, 73, 81, 82], [37, 40, 53, 56, 61, 64, 77, 80, 85], []] := by decide

theorem S11_empty : S11 2 = [] ∧ S11 5 = [] ∧ S11 8 = [] ∧ S11 11 = [] := by decide

end CLPG11
