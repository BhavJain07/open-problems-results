/-
# The EPA PM NowCast: exact witnesses

TAD (May 2026) / AirNow-Tech: for the last 12 hourly PM readings c_h (h = hours ago),
  w = max(1/2, 1 − (max − min)/max),   NowCast = Σ_h w^h c_h / Σ_h w^h,
missing hours are left out of both sums (the AirNow-Tech worked example's result), the
NowCast is truncated to 0.1 µg/m³ and converted with the PM2.5 rows of App. G:
  9.1–35.4 → 51–100 (Moderate), 35.5–55.4 → 101–150 (Unhealthy for Sensitive Groups).

Results:
* N1  Non-monotonicity: raising the oldest reading from 47 to 48 µg/m³ lowers the NowCast from
      35.74 to 35.49 and the category from USG (AQI 101) to Moderate (AQI 100).
* N2  One missing hour: losing that 48 µg/m³ reading (the highest) raises the category back to
      USG.
* N3  Missing-hour conventions: for [12, –, 60 × 10] the "skip" convention gives a Moderate
      NowCast (< 35.5) while re-indexing the valid readings gives USG (≥ 35.5).
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Rat.Floor

namespace AQI.NowCast

/-- Σ c_h w^h over the valid readings, the list starting at hour `h`. -/
def num (w : ℚ) : List (Option ℚ) → ℕ → ℚ
  | [], _ => 0
  | some c :: t, h => c * w ^ h + num w t (h + 1)
  | none :: t, h => num w t (h + 1)

/-- Σ w^h over the valid readings. -/
def den (w : ℚ) : List (Option ℚ) → ℕ → ℚ
  | [], _ => 0
  | some _ :: t, h => w ^ h + den w t (h + 1)
  | none :: t, h => den w t (h + 1)

def vals : List (Option ℚ) → List ℚ
  | [] => []
  | some c :: t => c :: vals t
  | none :: t => vals t

def weight (lo hi : ℚ) : ℚ := max (1 / 2) (1 - (hi - lo) / hi)

/-- `lo` and `hi` are the minimum and maximum of the valid readings. -/
def MinMax (xs : List (Option ℚ)) (lo hi : ℚ) : Prop :=
  lo ∈ vals xs ∧ hi ∈ vals xs ∧ ∀ x ∈ vals xs, lo ≤ x ∧ x ≤ hi

def nowcast (xs : List (Option ℚ)) (lo hi : ℚ) : ℚ :=
  num (weight lo hi) xs 0 / den (weight lo hi) xs 0

/-- truncation to 0.1 -/
def trunc1 (x : ℚ) : ℚ := (⌊10 * x⌋ : ℚ) / 10

def rep (n : ℕ) (x : ℚ) : List (Option ℚ) := List.replicate n (some x)

/-- readings, current hour first -/
def before : List (Option ℚ) := some 24 :: rep 11 47
def after : List (Option ℚ) := some 24 :: rep 10 47 ++ [some 48]
def missing : List (Option ℚ) := some 24 :: rep 10 47 ++ [none]

theorem mm_before : MinMax before 24 47 := by
  refine ⟨by simp [before, rep, vals], by simp [before, rep, vals], ?_⟩
  simp only [before, rep, List.replicate]
  simp only [vals]
  norm_num

theorem mm_after : MinMax after 24 48 := by
  refine ⟨by simp [after, rep, vals], by simp [after, rep, vals], ?_⟩
  simp only [after, rep, List.replicate, List.cons_append, List.nil_append]
  simp only [vals]
  norm_num

theorem mm_missing : MinMax missing 24 47 := by
  refine ⟨by simp [missing, rep, vals], by simp [missing, rep, vals], ?_⟩
  simp only [missing, rep, List.replicate, List.cons_append, List.nil_append]
  simp only [vals]
  norm_num

theorem w_before : weight 24 47 = 24 / 47 := by norm_num [weight]
theorem w_after : weight 24 48 = 1 / 2 := by norm_num [weight]

/-! ## N1 -/

theorem n1_before_value : 355 / 10 ≤ nowcast before 24 47 ∧ nowcast before 24 47 < 358 / 10 := by
  rw [nowcast, w_before]
  constructor <;> norm_num [before, rep, num, den]

theorem n1_after_value : nowcast after 24 48 < 355 / 10 ∧ 354 / 10 ≤ nowcast after 24 48 := by
  rw [nowcast, w_after]
  constructor <;> norm_num [after, rep, num, den]

/-- the oldest hour went up, the reported concentration went down -/
theorem n1_nonmonotone : (47 : ℚ) < 48 ∧ nowcast after 24 48 < nowcast before 24 47 := by
  refine ⟨by norm_num, ?_⟩
  linarith [n1_before_value.1, n1_after_value.1]

/-- truncated values: ≥ 35.5 (USG row) before, exactly 35.4 (Moderate row) after -/
theorem n1_truncated :
    355 / 10 ≤ trunc1 (nowcast before 24 47) ∧ trunc1 (nowcast after 24 48) = 354 / 10 := by
  constructor
  · have h := n1_before_value
    unfold trunc1
    have : (355 : ℤ) ≤ ⌊10 * nowcast before 24 47⌋ := Int.le_floor.mpr (by push_cast; linarith)
    have h' : ((355 : ℤ) : ℚ) ≤ (⌊10 * nowcast before 24 47⌋ : ℚ) := by exact_mod_cast this
    push_cast at h'; linarith
  · have h := n1_after_value
    unfold trunc1
    have : ⌊10 * nowcast after 24 48⌋ = 354 := by
      rw [Int.floor_eq_iff]; push_cast; constructor <;> linarith
    rw [this]; norm_num

/-! ## N2: losing the highest (oldest) reading raises the NowCast back above 35.5 -/

theorem n2_missing_value : 355 / 10 ≤ nowcast missing 24 47 := by
  rw [nowcast, w_before]; norm_num [missing, rep, num, den]

theorem n2_category_flip :
    nowcast after 24 48 < 355 / 10 ∧ 355 / 10 ≤ nowcast missing 24 47 :=
  ⟨n1_after_value.1, n2_missing_value⟩

/-! ## N3: two conventions for a missing hour -/

def gap : List (Option ℚ) := some 12 :: none :: rep 10 60
/-- the same valid readings re-indexed (missing hour removed, older hours moved up) -/
def reindexed : List (Option ℚ) := some 12 :: rep 10 60

theorem w_gap : weight 12 60 = 1 / 2 := by norm_num [weight]

theorem n3_skip_moderate : nowcast gap 12 60 < 355 / 10 := by
  rw [nowcast, w_gap]; norm_num [gap, rep, num, den]

theorem n3_reindex_usg : 355 / 10 ≤ nowcast reindexed 12 60 := by
  rw [nowcast, w_gap]; norm_num [reindexed, rep, num, den]

end AQI.NowCast
