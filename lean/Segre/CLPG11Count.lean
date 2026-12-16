/-
Counting and finite-combinatorics core for "Cameron--Liebler line classes of PG(n,11), n ≥ 4:
a certified reduction to forty-nine configurations" (task #44 additions).

* complementarity of the 98-pair open table (49 representatives up to the map
  (r,L) ↦ ((1-r) mod 12, 1964810 - L));
* the 11-pair integer-solution table (Theorem 1.3, pair list only; the solution vectors are
  checked as exact computation in runs/intsol);
* the finite combinatorics of the harmful sets of Theorem 6.1 / Table 5: 22 minimal sets,
  65 of the 2^11 subsets avoid all of them, 17 maximal harmless sets, and the single-parameter
  case of Theorem 1.4;
* moment identities of Section 4, reused from [CL8]'s Lean module (as instances, not new).

The geometric statements (Theorems 1.1, 1.4, 6.1) are not formalised here; the finite parts
above and the arithmetic sieve are what this module proves.
-/
import Segre.CameronLieblerPG11
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith

set_option maxRecDepth 200000

namespace CLPG11

/-! ### Complementarity of the 98 open pairs -/

/-- total number of lines of PG(4,11) -/
def nlines11 : ℕ := 1964810

/-- the complement map on (residue, size) pairs: complement of a class with residue r and size L -/
def comp11 (p : ℕ × ℕ) : ℕ × ℕ := ((13 - p.1) % 12, 1964810 - p.2)

/-- the 49 open representatives, Table 2 of the paper -/
def openReps11 : List (ℕ × ℕ) :=
  [    (0, 667584), (0, 696864), (0, 778848), (0, 780312), (0, 862296), (0, 891576), (0, 973560),
    (0, 975024), (0, 1057008), (0, 1086288), (0, 1168272), (0, 1169736), (0, 1251720),
    (0, 1281000), (3, 632814), (3, 634278), (3, 716262), (3, 745542), (3, 910974), (3, 940254),
    (3, 1022238), (3, 1023702), (3, 1105686), (3, 1134966), (3, 1300398), (3, 1329678),
    (4, 732488), (4, 761768), (4, 843752), (4, 845216), (4, 927200), (4, 956480), (4, 1038464),
    (4, 1039928), (4, 1121912), (4, 1151192), (4, 1233176), (4, 1234640), (6, 681492), (6, 682956),
    (6, 764940), (6, 794220), (6, 959652), (6, 988932), (6, 1070916), (6, 1072380), (6, 1154364),
    (6, 1183644), (6, 1349076)]

/-- the 98 open pairs: representatives and their complements -/
def openPairs11 : List (ℕ × ℕ) :=
  [    (0, 667584), (0, 696864), (0, 778848), (0, 780312), (0, 862296), (0, 891576), (0, 973560),
    (0, 975024), (0, 1057008), (0, 1086288), (0, 1168272), (0, 1169736), (0, 1251720),
    (0, 1281000), (3, 632814), (3, 634278), (3, 716262), (3, 745542), (3, 910974), (3, 940254),
    (3, 1022238), (3, 1023702), (3, 1105686), (3, 1134966), (3, 1300398), (3, 1329678),
    (4, 732488), (4, 761768), (4, 843752), (4, 845216), (4, 927200), (4, 956480), (4, 1038464),
    (4, 1039928), (4, 1121912), (4, 1151192), (4, 1233176), (4, 1234640), (6, 681492), (6, 682956),
    (6, 764940), (6, 794220), (6, 959652), (6, 988932), (6, 1070916), (6, 1072380), (6, 1154364),
    (6, 1183644), (6, 1349076), (1, 1297226), (1, 1267946), (1, 1185962), (1, 1184498),
    (1, 1102514), (1, 1073234), (1, 991250), (1, 989786), (1, 907802), (1, 878522), (1, 796538),
    (1, 795074), (1, 713090), (1, 683810), (10, 1331996), (10, 1330532), (10, 1248548),
    (10, 1219268), (10, 1053836), (10, 1024556), (10, 942572), (10, 941108), (10, 859124),
    (10, 829844), (10, 664412), (10, 635132), (9, 1232322), (9, 1203042), (9, 1121058),
    (9, 1119594), (9, 1037610), (9, 1008330), (9, 926346), (9, 924882), (9, 842898), (9, 813618),
    (9, 731634), (9, 730170), (7, 1283318), (7, 1281854), (7, 1199870), (7, 1170590), (7, 1005158),
    (7, 975878), (7, 893894), (7, 892430), (7, 810446), (7, 781166), (7, 615734)]

theorem openReps11_length : openReps11.length = 49 := by decide
theorem openPairs11_length : openPairs11.length = 98 := by decide

/-- the 98 pairs split into the 49 representatives and their complements -/
theorem openPairs11_split :
    openPairs11 = openReps11 ++ openReps11.map comp11 := by decide

/-- complementation is an involution on the open table with no fixed point -/
theorem comp11_involutive : ∀ p ∈ openPairs11, comp11 (comp11 p) = p := by decide
theorem comp11_closed : ∀ p ∈ openPairs11, comp11 p ∈ openPairs11 := by decide
theorem comp11_no_fixed : ∀ p ∈ openPairs11, comp11 p ≠ p := by decide

/-- every open pair is a representative or the complement of one -/
theorem open_reps_pairing : ∀ p ∈ openPairs11, p ∈ openReps11 ∨ comp11 p ∈ openReps11 := by decide

/-- the four residues represented in Table 2 and their complement residues -/
theorem comp11_residues :
    comp11 (0, 667584) = (1, 1297226) ∧ comp11 (3, 632814) = (10, 1331996) ∧
    comp11 (4, 732488) = (9, 1232322) ∧ comp11 (6, 681492) = (7, 1283318) := by decide

/-! ### Theorem 1.3: the eleven pairs with integer solutions of Sigma_11 -/

def intsol11 : List (ℕ × ℕ) :=
  [    (0, 667584), (0, 778848), (0, 780312), (0, 862296), (0, 891576), (0, 973560), (0, 975024),
    (0, 1057008), (0, 1086288), (0, 1169736), (3, 632814)]

theorem intsol11_table :
    intsol11.length = 11 ∧ intsol11.Nodup ∧
    (∀ p ∈ intsol11, p ∈ openReps11) ∧
    (intsol11.filter (fun p => p.1 = 0)).length = 10 ∧
    (openReps11.filter (fun p => p.1 = 0)).length = 14 := by decide

/-! ### Harmful sets: Theorem 6.1 / Table 5 finite combinatorics -/

/-- X_11 minus the two realised parameters 48 and 61 -/
def univ11 : List ℕ := [37, 40, 41, 42, 45, 49, 50, 53, 56, 57, 58]

/-- the 22 minimal harmful sets of Table 5 -/
def harmful11 : List (List ℕ) := [[37], [49], [40, 41], [40, 50], [40, 53], [40, 57], [40, 58], [41, 50], [41, 57], [45, 50], [50, 57], [50, 58], [57, 58], [40, 42, 45], [40, 42, 56], [40, 45, 56], [42, 45, 53], [42, 53, 56], [42, 53, 58], [45, 53, 56], [45, 53, 58], [41, 42, 56, 58]]

def subsetList (A B : List ℕ) : Bool := A.all (fun x => B.contains x)

def harmless11 (A : List ℕ) : Bool :=
  !(harmful11.any (fun H => subsetList H A))

/-- bitmask -> subset of univ11 -/
def maskSetAux : List ℕ → ℕ → ℕ → List ℕ
  | [], _, _ => []
  | x :: xs, m, i => (if m.testBit i then [x] else []) ++ maskSetAux xs m (i + 1)

def maskSet (m : ℕ) : List ℕ := maskSetAux univ11 m 0

def allMasks : List ℕ := List.range (2 ^ 11)

/-- count the masks whose set is harmless (tail recursive, so `decide` does not exhaust the
recursion depth) -/
def countHarmlessAux : List ℕ → ℕ → ℕ
  | [], acc => acc
  | m :: ms, acc => countHarmlessAux ms (if harmless11 (maskSet m) then acc + 1 else acc)

def countHarmless : ℕ := countHarmlessAux allMasks 0

theorem harmful11_length : harmful11.length = 22 := by decide
theorem harmful11_subset : ∀ H ∈ harmful11, subsetList H univ11 := by decide

/-- 65 of the 2^11 subsets of X_11 \ {48,61} avoid all 22 harmful sets -/
theorem harmless_count : countHarmless = 65 := by decide

/-- the 17 maximal harmless sets listed in Section 6 -/
def maxHarmless11 : List (List ℕ) := [[41, 42, 45, 56], [41, 42, 45, 58], [41, 45, 56, 58], [41, 53, 56, 58], [42, 45, 56, 57], [42, 45, 56, 58], [41, 42, 53], [41, 45, 53], [42, 50, 53], [42, 50, 56], [42, 53, 57], [45, 53, 57], [50, 53, 56], [53, 56, 57], [40, 42], [40, 45], [40, 56]]

theorem maxHarmless11_ok :
    maxHarmless11.length = 17 ∧
    (∀ M ∈ maxHarmless11, subsetList M univ11 ∧ harmless11 M) ∧
    (∀ M ∈ maxHarmless11, ∀ M2 ∈ maxHarmless11, M2 ≠ M → !(subsetList M M2)) := by decide

/-- every harmless mask lies in one of the maximal harmless sets -/
def coveredAux : List ℕ → Bool
  | [] => true
  | m :: ms =>
      (if harmless11 (maskSet m) then maxHarmless11.any (fun M => subsetList (maskSet m) M) else true)
        && coveredAux ms

/-- every subset of X_11 \ {48,61} that avoids the 22 harmful sets lies in one of the 17 maximal
harmless sets (the finite core of Theorem 6.1) -/
theorem harmless_covered : coveredAux allMasks = true := by decide

/-- the single-parameter sets allowed by the hypothesis of Theorem 1.4 are harmless -/
theorem single_harmless_thm14 :
    ∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58], harmless11 [a] := by decide

theorem thm14_finite :
    ∀ a ∈ [40, 41, 42, 45, 50, 53, 56, 57, 58],
      ∃ M ∈ maxHarmless11, subsetList [a] M := by decide

/-! ### Moment identities (Section 4), reused from [CL8] -/

def th2q (q : ℚ) : ℚ := q ^ 2 + q + 1
def th3q (q : ℚ) : ℚ := q ^ 3 + q ^ 2 + q + 1

theorem th3q_sub_th2q (q : ℚ) : th3q q - th2q q = q ^ 3 := by
  unfold th3q th2q; ring

theorem th2q_sub_succ (q : ℚ) : th2q q - (q + 1) = q ^ 2 := by
  unfold th2q; ring

/-- Lemma 4.1 proof, solid second moment: T2 = q^3 S2 + theta2 C^2 -/
theorem global_solid_second (q C S2 Ul T2 : ℚ)
    (hUl : Ul = C ^ 2 - S2)
    (hT : T2 = th3q q * S2 + th2q q * Ul) :
    T2 = q ^ 3 * S2 + th2q q * C ^ 2 := by
  subst hT; subst hUl; unfold th3q th2q; ring

theorem global_solid_third (q C S3 T3 : ℚ)
    (hT : T3 = th3q q * S3 + th2q q * (th3q q * (C - S3))
        + (q + 1) * (C ^ 3 - S3 - th3q q * (C - S3))) :
    T3 = (th3q q - th2q q * th3q q + (q + 1) * (th3q q - 1)) * S3
        + th2q q * th3q q * C + (q + 1) * (C ^ 3 - th3q q * C) := by
  subst hT; unfold th3q th2q; ring

theorem global_plane_second (q C S2 Ul P2 : ℚ)
    (hUl : Ul = C ^ 2 - S2)
    (hP : P2 = (q ^ 2 + 1) * th2q q * S2 + th2q q * Ul) :
    P2 = ((q ^ 2 + 1) * th2q q - th2q q) * S2 + th2q q * C ^ 2 := by
  subst hP; subst hUl; ring

theorem global_plane_third (q C S3 P3 : ℚ)
    (hP : P3 = (q ^ 2 + 1) * th2q q * S3 + th2q q * (th3q q * (C - S3))
        + (C ^ 3 - S3 - th3q q * (C - S3))) :
    P3 = ((q ^ 2 + 1) * th2q q - th2q q * th3q q + th3q q - 1) * S3
        + th2q q * th3q q * C + C ^ 3 - th3q q * C := by
  subst hP; unfold th3q th2q; ring

theorem global_fourth (q C S4 T4 P4 Ul Upl Us : ℚ)
    (hUl : Ul = th3q q * (C - S4))
    (hP : P4 = (q ^ 2 + 1) * th2q q * S4 + th2q q * Ul + Upl)
    (hUs : Us = C ^ 4 - S4 - Ul - Upl)
    (hT : T4 = th3q q * S4 + th2q q * Ul + (q + 1) * Upl + Us) :
    T4 - q * P4 = q ^ 6 * S4 + (-(q ^ 3) * th3q q) * C + C ^ 4 := by
  subst hT; subst hUs; subst hP; subst hUl
  unfold th3q th2q; ring

theorem insolid_plane_second (q x S2 T2 : ℚ)
    (hT : T2 = th2q q * S2 + (q + 1) * (x ^ 2 - S2)) :
    T2 = q ^ 2 * S2 + (q + 1) * x ^ 2 := by
  subst hT; unfold th2q; ring

theorem insolid_point_second (q x S2 : ℚ) (hq : q ≠ 0) (hq1 : q + 1 ≠ 0)
    (h : S2 = (th2q q * x - x ^ 2) / (q ^ 2 + q)) :
    (q ^ 2 + q) * S2 = th2q q * x - x ^ 2 := by
  subst h
  have hd : (q ^ 2 + q : ℚ) ≠ 0 := by
    have : (q ^ 2 + q : ℚ) = q * (q + 1) := by ring
    rw [this]; exact mul_ne_zero hq hq1
  field_simp

theorem pg3_incident_degree (q c cp x : ℚ) :
    (q ^ 2 + q) * c + x + (q + 1) * cp = x + (q + 1) * (q * c + cp) := by ring

end CLPG11
