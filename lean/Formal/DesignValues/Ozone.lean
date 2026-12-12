/-
# 40 CFR Part 50 Appendix U (2015 8-hour ozone NAAQS): exact witnesses

Units: ppb = 0.001 ppm (natural numbers), since App. U 3(a) truncates hourly values to three
decimals in ppm. Level 0.070 ppm = 70 ppb.

Model:
* `avg8 w` (3(b)): ≥ 6 hours → truncated mean of the available hours; ≤ 5 hours → valid only if
  the sum exceeds 0.567 ppm, with value sum/8 truncated (zero substitution; the divisor-8 value is
  the AQS data-dictionary convention); `avg8avail` takes the available-hour divisor instead.
* `dayMax d` (3(c)-(d)): the 17 windows starting 07:00..23:00 of a 48-hour record; valid if ≥ 13
  windows are valid or if the maximum exceeds 70 ppb.
* DV (3(e)): truncated mean of three annual 4th-highest daily maxima.
* Completeness for DV ≤ level (4(b)): ≥ 90 % of season days on average, ≥ 75 % in each year.

Results:
* O1 (`o1_*`)  Raising one hourly value by 0.001 ppm turns "no valid DV" (DV 0.066, incomplete)
       into a VALID attaining DV, because the raised hour makes a sparse day valid (max > level)
       and that day completes the 75 % minimum. Holds under both divisor readings.
* O2 (`o2_*`)  The value of an 8-hour average with ≤ 5 hours is not fixed by the text; on the
       same data the DV is 0.067 (attainment) with divisor 8 and 0.081 (violation) with divisor 5.
-/
import Mathlib.Tactic.NormNum

namespace DesignValues.Ozone

def avg8 (w : List (Option ℕ)) : Option ℕ :=
  let av := w.filterMap id
  if 6 ≤ av.length then some (av.sum / av.length)
  else if 567 < av.sum then some (av.sum / 8) else none

def avg8avail (w : List (Option ℕ)) : Option ℕ :=
  let av := w.filterMap id
  if 6 ≤ av.length then some (av.sum / av.length)
  else if 567 < av.sum then some (av.sum / av.length) else none

/-- the 17 windows starting 07:00, ..., 23:00 of a 48-hour record (day and next day) -/
def windows (f : List (Option ℕ) → Option ℕ) (d : List (Option ℕ)) : List ℕ :=
  (List.range 17).filterMap (fun i => f ((d.drop (7 + i)).take 8))

def dayMax (f : List (Option ℕ) → Option ℕ) (d : List (Option ℕ)) : Option ℕ :=
  let v := windows f d
  match v.max? with
  | none => none
  | some m => if 13 ≤ v.length ∨ 70 < m then some m else none

/-- descending insertion sort and k-th largest -/
def insD (x : ℕ) : List ℕ → List ℕ
  | [] => [x]
  | y :: ys => if y ≤ x then x :: y :: ys else y :: insD x ys
def sortD : List ℕ → List ℕ
  | [] => []
  | x :: xs => insD x (sortD xs)
def kth (k : ℕ) (l : List ℕ) : ℕ := (sortD l).getD (k - 1) 0

/-- design value (ppb, truncated) from three annual 4th-highest values -/
def dv (a b c : ℕ) : ℕ := (a + b + c) / 3

/-- App. U 4(b) completeness for a season of `S` days -/
def complete (S v1 v2 v3 : ℕ) : Prop :=
  100 * (v1 + v2 + v3) ≥ 90 * (3 * S) ∧ 100 * v1 ≥ 75 * S ∧ 100 * v2 ≥ 75 * S ∧ 100 * v3 ≥ 75 * S

instance (S v1 v2 v3 : ℕ) : Decidable (complete S v1 v2 v3) := by unfold complete; infer_instance

/-! ## O1 -/

/-- a day with only five hours of data (12:00-16:00), next day missing -/
def sparseBefore : List (Option ℕ) :=
  List.replicate 12 none ++ [some 113, some 113, some 113, some 114, some 114] ++ List.replicate 31 none
def sparseAfter : List (Option ℕ) :=
  List.replicate 12 none ++ [some 113, some 113, some 113, some 114, some 115] ++ List.replicate 31 none

theorem o1_one_hour : sparseBefore.length = 48 ∧ sparseAfter.length = 48 ∧
    (List.zip sparseBefore sparseAfter).countP (fun p => p.1 ≠ p.2) = 1 := by decide +kernel

theorem o1_day : dayMax avg8 sparseBefore = none ∧ dayMax avg8 sparseAfter = some 71 ∧
    dayMax avg8avail sparseBefore = none ∧ dayMax avg8avail sparseAfter = some 113 := by
  decide +kernel

/-- other valid days of year 3: four at 0.068, 133 at 0.060 -/
def others : List ℕ := List.replicate 4 68 ++ List.replicate 133 60

/-- Season of 184 days; years 1 and 2 fully valid with 4th-highest 0.066. Before: year 3 has
137 valid days (74.5 %), DV 0.066 ≤ 0.070 is not valid. After: 138 valid days (75 %), the
4th-highest is unchanged, DV 0.066 is valid: attainment. -/
theorem o1_flip :
    kth 4 others = 68 ∧ kth 4 (71 :: others) = 68 ∧ kth 4 (113 :: others) = 68 ∧
    dv 66 66 68 = 66 ∧
    ¬ complete 184 184 184 (others.length) ∧ complete 184 184 184 (others.length + 1) := by
  decide +kernel

/-! ## O2 -/

def sparse114 : List (Option ℕ) := List.replicate 12 none ++ List.replicate 5 (some 114) ++ List.replicate 31 none

theorem o2_values : dayMax avg8 sparse114 = some 71 ∧ dayMax avg8avail sparse114 = some 114 := by
  decide +kernel

/-- Year 1 has four such days and 160 days at 0.060; years 2, 3 have 4th-highest 0.065. -/
theorem o2_dv :
    kth 4 (List.replicate 4 71 ++ List.replicate 160 60) = 71 ∧
    kth 4 (List.replicate 4 114 ++ List.replicate 160 60) = 114 ∧
    dv 71 65 65 = 67 ∧ dv 114 65 65 = 81 := by
  decide +kernel

end DesignValues.Ozone
