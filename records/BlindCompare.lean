/-
Layer 13 statement comparison for PaperCLN11.
Blind writer: gemini-4-neon (reviews/BLIND_RESTATEMENT_NEON.md), read only the prose extract.
Comparer: Genspark (different model). Every R→B and B→R proof uses only the premise (the real or
blind statement as a hypothesis), unfolding and general Mathlib lemmas; no library theorem of the
paper is used in a proof body.
-/
import Segre.CLPG11Count

namespace CLPG11

def R1 : Prop :=
  ∀ (q D s : ℤ), (q ^ 2 + q + 1) * s = q * D * ((q + 1) ^ 2 * (q ^ 2 + 1) - D) →
    (q ^ 2 + q + 1) ∣ D * (q + 1 - D)

def B1 : Prop :=
  ∀ (q : ℕ), True → ∀ (D : ℤ),
    (∃ s : ℤ, ((q : ℤ) ^ 2 + q + 1) * s = q * D * (((q : ℤ) + 1) ^ 2 * ((q : ℤ) ^ 2 + 1) - D)) →
    ((q : ℤ) ^ 2 + q + 1) ∣ D * ((q : ℤ) + 1 - D)

/-- real = generic over ℤ; blind restricts to Nat prime powers: R→B only (real is more general) -/
theorem R1_to_B1 (h : R1) : B1 := by
  intro q _hq D hD
  rcases hD with ⟨s, hs⟩
  exact h (q : ℤ) D s (by exact_mod_cast hs)

def R2 : Prop :=
  ∀ (D : ℤ), (133 : ℤ) ∣ D * (12 - D) ↔
    (D % 133 = 0 ∨ D % 133 = 12 ∨ D % 133 = 19 ∨ D % 133 = 126)

def B2 : Prop :=
  ∀ (D : ℤ), (133 : ℤ) ∣ D * (12 - D) ↔
    (D % 133 = 0 ∨ D % 133 = 12 ∨ D % 133 = 19 ∨ D % 133 = 126)

theorem R2_to_B2 (h : R2) : B2 := h
theorem B2_to_R2 (h : B2) : R2 := h

def R3 : Prop :=
  ∀ (q C S2 Ul T2 : ℚ), Ul = C ^ 2 - S2 →
    T2 = th3q q * S2 + th2q q * Ul → T2 = q ^ 3 * S2 + th2q q * C ^ 2

def B3 : Prop :=
  ∀ (q T_2 S_2 U_l C : ℚ),
    T_2 = (q^3 + q^2 + q + 1) * S_2 + (q^2 + q + 1) * U_l →
    U_l = C^2 - S_2 →
    T_2 = q^3 * S_2 + (q^2 + q + 1) * C^2

theorem R3_to_B3 (h : R3) : B3 := by
  intro q T S U C hT hU
  have h' := h q C S U T hU (by simp only [th3q, th2q]; exact hT)
  simpa only [th3q, th2q] using h'

theorem B3_to_R3 (h : B3) : R3 := by
  intro q C S2 Ul T2 hU hT
  have hT' : T2 = (q ^ 3 + q ^ 2 + q + 1) * S2 + (q ^ 2 + q + 1) * Ul := by
    simpa only [th3q, th2q] using hT
  have h' := h q T2 S2 Ul C hT' hU
  simpa only [th3q, th2q] using h'

def R4 : Prop :=
  ∀ (q x S2 : ℚ), q ≠ 0 → q + 1 ≠ 0 →
    S2 = (th2q q * x - x ^ 2) / (q ^ 2 + q) → (q ^ 2 + q) * S2 = th2q q * x - x ^ 2

def B4 : Prop :=
  ∀ (q x S_2 : ℚ), q^2 + q ≠ 0 →
    S_2 = ((q^2 + q + 1) * x - x^2) / (q^2 + q) →
    (q^2 + q) * S_2 = (q^2 + q + 1) * x - x^2

theorem R4_to_B4 (hR : R4) : B4 := by
  intro q x S2 hq hS
  have hq0 : q ≠ 0 := by intro h0; apply hq; simp [h0]
  have hq1 : q + 1 ≠ 0 := by
    intro h1
    apply hq
    have hqeq : q = -1 := by linarith
    rw [hqeq]; norm_num
  have hS' : S2 = (th2q q * x - x ^ 2) / (q ^ 2 + q) := by simpa only [th2q] using hS
  have hr := hR q x S2 hq0 hq1 hS'
  simpa only [th2q] using hr

theorem B4_to_R4 (hB : B4) : R4 := by
  intro q x S2 hq0 hq1 hS
  have hq : q ^ 2 + q ≠ 0 := by
    have : q ^ 2 + q = q * (q + 1) := by ring
    rw [this]; exact mul_ne_zero hq0 hq1
  have hS' : S2 = ((q ^ 2 + q + 1) * x - x ^ 2) / (q ^ 2 + q) := by simpa only [th2q] using hS
  have hb := hB q x S2 hq hS'
  simpa only [th2q] using hb

def R5 : Prop :=
  ∀ (q c cp x : ℚ), (q ^ 2 + q) * c + x + (q + 1) * cp = x + (q + 1) * (q * c + cp)

def B5 : Prop :=
  ∀ (q c c' x : ℚ), (q^2 + q) * c + x + (q + 1) * c' = x + (q + 1) * (q * c + c')

theorem R5_to_B5 (h : R5) : B5 := h
theorem B5_to_R5 (h : B5) : R5 := h

end CLPG11
