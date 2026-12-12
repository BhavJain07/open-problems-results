/-
# 40 CFR Part 50 Appendix N (PM2.5): exact witnesses

Units: tenths of µg/m³ (natural numbers), since App. N 3.0(b) truncates every daily value to
0.1 µg/m³; quarterly and annual means are exact rationals.

Model (App. N as of 89 FR 16381):
* `day24 hrs` (3.0(c)): ≥ 18 hours → truncated mean of the available hours; < 18 hours → valid
  only if the zero-substituted mean (sum/24, truncated) is ≥ 35.5 µg/m³, with value sum/24 (the
  AQS data-dictionary convention); `day24avail` uses the available-hour divisor instead.
* `p98 vals cn` (4.5(a)): the `tableN cn`-th largest of all daily values.
* `dv24` (4.5(b), 4.3(b)): mean of three annual P98s rounded half up to 1 µg/m³.
* quarterly capture (definition): 100·cn/scheduled rounded to the nearest integer.

Results:
* P1 (`w1_*`)  Raising ONE hourly value by 0.1 µg/m³ turns a valid 24-h DV of 40 (violation)
       into a valid DV of 25 (attainment); under the other divisor reading, 30.
* P2 (`w2_*`)  Clause 4.2(b)/4.1(b): an incomplete year whose own statistic exceeds the level is
       "considered valid", so a DV ≤ level becomes valid (attainment); with a CLEANER incomplete
       year the same DV is invalid. Instantiated with the published Lansing-Filley 2023-2025
       values (EPA DV report, June 2026).
* P3 (`w3_*`)  The "maximum quarterly value" substitution can LOWER the statistic when the
       substituted days count towards cn (rank inflation): P98 40.0 → 15.0, DV 36 → TDV 28.
* P4 (`w4_*`)  The "minimum quarterly value" substitution can RAISE the annual DV when a whole
       quarter is empty: DV 8.3 → TDVmin 9.2.
* P5 (`w5_*`)  Rounding-order: the published St. Louis Park 2021 annual mean 9.0469… exceeds
       9.0 unrounded but not after the 4.3 rounding.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Data.Rat.Floor

namespace DesignValues.PM25

/-- App. N Table 1 (same transcription as `DesignValues.RankTable.tableN`; repeated so that the
file checks on its own). -/
def tableN (cn : ℕ) : ℕ :=
  if 1 ≤ cn ∧ cn ≤ 50 then 1 else if 51 ≤ cn ∧ cn ≤ 100 then 2
  else if 101 ≤ cn ∧ cn ≤ 150 then 3 else if 151 ≤ cn ∧ cn ≤ 200 then 4
  else if 201 ≤ cn ∧ cn ≤ 250 then 5 else if 251 ≤ cn ∧ cn ≤ 300 then 6
  else if 301 ≤ cn ∧ cn ≤ 350 then 7 else if 351 ≤ cn ∧ cn ≤ 366 then 8 else 0

/-- App. N 3.0(c), AQS convention for < 18 hours (value = sum/24). Hourly values in tenths. -/
def day24 (hrs : List (Option ℕ)) : Option ℕ :=
  let av := hrs.filterMap id
  if 18 ≤ av.length then some (av.sum / av.length)
  else if 355 ≤ av.sum / 24 then some (av.sum / 24) else none

/-- Same, with the available-hours divisor for the value of a < 18-hour day. -/
def day24avail (hrs : List (Option ℕ)) : Option ℕ :=
  let av := hrs.filterMap id
  if 18 ≤ av.length then some (av.sum / av.length)
  else if 355 ≤ av.sum / 24 then some (av.sum / av.length) else none

/-- descending insertion sort (structural, kernel-friendly) -/
def insD (x : ℕ) : List ℕ → List ℕ
  | [] => [x]
  | y :: ys => if y ≤ x then x :: y :: ys else y :: insD x ys

def sortD : List ℕ → List ℕ
  | [] => []
  | x :: xs => insD x (sortD xs)

/-- k-th largest (k ≥ 1) -/
def kth (k : ℕ) (l : List ℕ) : ℕ := (sortD l).getD (k - 1) 0

/-- annual 98th percentile: rank from the creditable count `cn`, value from all daily values -/
def p98 (vals : List ℕ) (cn : ℕ) : ℕ := kth (tableN cn) vals

/-- 24-h DV from three annual P98s in tenths: round half up of (a+b+c)/30 µg/m³. -/
def dv24 (a b c : ℕ) : ℕ := (a + b + c + 15) / 30

/-- quarterly capture rate, rounded half up to an integer percent -/
def capture (cn sched : ℕ) : ℕ := (200 * cn + sched) / (2 * sched)

/-! ## P1: one hourly value, +0.1 µg/m³, flips violation to attainment -/

def hoursBefore : List (Option ℕ) := List.replicate 16 (some 500) ++ [some 519] ++ List.replicate 7 none
def hoursAfter  : List (Option ℕ) := List.replicate 16 (some 500) ++ [some 520] ++ List.replicate 7 none

/-- the two hourly records differ in exactly one hour, by exactly 0.1 µg/m³ -/
theorem w1_one_hour : hoursBefore.length = 24 ∧ hoursAfter.length = 24 ∧
    (List.zip hoursBefore hoursAfter).countP (fun p => p.1 ≠ p.2) = 1 ∧
    hoursBefore[16]? = some (some 519) ∧ hoursAfter[16]? = some (some 520) := by decide +kernel

theorem w1_day_before : day24 hoursBefore = none ∧ day24avail hoursBefore = none := by decide +kernel
theorem w1_day_after : day24 hoursAfter = some 355 ∧ day24avail hoursAfter = some 501 := by
  decide +kernel

/-- Year 1 (daily continuous FEM, scheduled 90/91/92/92): 75 creditable days in each quarter,
six days at 80.0 in Q1, all others 10.0; day D (in Q4) is added when valid. -/
def q1 : List ℕ := List.replicate 6 800 ++ List.replicate 69 100
def q23 : List ℕ := List.replicate 75 100
def year1 (d : Option ℕ) : List ℕ := q1 ++ q23 ++ q23 ++ q23 ++ d.toList

theorem w1_complete_before : capture 75 90 = 83 ∧ capture 75 91 = 82 ∧ capture 75 92 = 82 := by decide
theorem w1_complete_after : capture 76 92 = 83 := by decide

theorem w1_cn : (year1 (day24 hoursBefore)).length = 300 ∧ (year1 (day24 hoursAfter)).length = 301 := by
  decide +kernel

theorem w1_p98 : p98 (year1 (day24 hoursBefore)) 300 = 800 ∧ p98 (year1 (day24 hoursAfter)) 301 = 355 ∧
    p98 (year1 (day24avail hoursAfter)) 301 = 501 := by decide +kernel

/-- Years 2 and 3 are complete with P98 = 20.0. Before: DV 40 > 35 (violation, valid since
complete). After the +0.1 change in one hour: DV 25 (AQS divisor) or 30 (available-hour divisor),
both ≤ 35 and complete: attainment. -/
theorem w1_flip : dv24 800 200 200 = 40 ∧ dv24 355 200 200 = 25 ∧ dv24 501 200 200 = 30 := by decide

/-! ## P2: exceedance-validated incomplete years (4.2(b) / 4.1(b)) -/

/-- Three-valued outcome. -/
inductive Outcome | violation | attainment | undetermined
  deriving DecidableEq, Repr

/-- 24-h NAAQS outcome when years 2 and 3 are complete and year 1 is incomplete with a deficient
quarter below 50 % (so the max-substitution test is barred): year 1 is valid iff its P98 or the
DV exceeds 35 (4.2(b)); a valid DV is compared with 35 (4.2(a)). P98s in tenths. -/
def outcome24 (p1 p2 p3 : ℕ) : Outcome :=
  let d := dv24 p1 p2 p3
  if 35 < d then .violation
  else if 350 < p1 then .attainment      -- year 1 validated by its own exceedance
  else .undetermined

/-- Lansing-Filley (AQS 26-065-0018), 2023-2025, as published by EPA (P98 48.2, 15.8, 32.8;
2023 Q1 capture 26 %): DV 32, valid, attainment. -/
theorem w2_lansing_published : dv24 482 158 328 = 32 ∧ outcome24 482 158 328 = .attainment := by decide

/-- The same site with a cleaner 2023 (P98 35.0): the DV falls to 28 but is no longer valid. -/
theorem w2_cleaner_is_invalid : dv24 350 158 328 = 28 ∧ outcome24 350 158 328 = .undetermined := by
  decide

/-- Non-monotonicity of the outcome: raising year 1's P98 from 35.0 to 35.1 moves the outcome
from undetermined to attainment. -/
theorem w2_raise_to_attain : outcome24 350 158 328 = .undetermined ∧ outcome24 351 158 328 = .attainment := by
  decide

/-- Annual standard (4.1(b), year 1 has ≥ 11 creditable samples per quarter, a quarter < 50 %):
published Lansing-Filley annual means 2023-2025. The DV rounds to 8.5 ≤ 9.0 and year 1 is valid
only because its mean exceeds 9.0. -/
theorem w2_lansing_annual :
    let m1 : ℚ := 10.968916797232
    let m2 : ℚ := 6.58952935651305
    let m3 : ℚ := 7.8166746031746
    9 < m1 ∧ ⌊(m1 + m2 + m3) / 3 * 10 + 1 / 2⌋ = 85 := by
  norm_num [Int.floor_eq_iff]

/-- Andersen School (AQS 27-053-0963), 2023-2025 annual: DV 9.043… rounds to exactly 9.0
(meets the 2024 standard), with the incomplete 2023 (Q3 capture 43 %) valid only because its mean
10.31 > 9.0. -/
theorem w2_andersen_annual :
    let m1 : ℚ := 10.314358974359
    let m2 : ℚ := 7.77884316770186
    let m3 : ℚ := 9.03570240749589
    9 < m1 ∧ 9 < (m1 + m2 + m3) / 3 ∧ ⌊(m1 + m2 + m3) / 3 * 10 + 1 / 2⌋ = 90 := by
  norm_num [Int.floor_eq_iff]


/-- Robustness of the published Andersen School 2023-2025 attainment DV: 2023 Q3 has 40
creditable days of 92 scheduled. If the 52 unmonitored days had averaged 0.15 µg/m³ more than the
40 monitored ones, the Q3 mean, the 2023 annual mean (Eq. 2: mean of four quarter means) and the
DV would have risen so that the DV rounds to 9.1 (violation); an excess of 0.14 keeps 9.0. -/
theorem w2_andersen_fragile :
    let m1 : ℚ := 10.314358974359
    let m2 : ℚ := 7.77884316770186
    let m3 : ℚ := 9.03570240749589
    let bump : ℚ → ℚ := fun δ => δ * 52 / 92 / 4
    ⌊(m1 + bump (15 / 100) + m2 + m3) / 3 * 10 + 1 / 2⌋ = 91 ∧
      ⌊(m1 + bump (14 / 100) + m2 + m3) / 3 * 10 + 1 / 2⌋ = 90 := by
  norm_num [Int.floor_eq_iff]

/-! ## P3: the maximum-quarterly-value test can lower the statistic -/

/-- Year 1: Q1 complete (seven days at 40.0, the rest 12.0), Q2 and Q4 complete at 12.0, Q3 has
60 of 92 days (65 %) at 10.0. The highest Q3 value over the three years is 15.0. -/
def y1 : List ℕ := List.replicate 7 400 ++ List.replicate 83 120 ++ List.replicate 91 120 ++
  List.replicate 60 100 ++ List.replicate 92 120

theorem w3_capture : capture 60 92 = 65 ∧ (y1.length = 333) := by decide +kernel

theorem w3_values :
    p98 y1 333 = 400 ∧                                         -- actual P98 = 40.0 (rank 7)
    p98 (y1 ++ List.replicate 32 150) 365 = 150 ∧              -- reading A: cn = 365, rank 8
    p98 (y1 ++ List.replicate 32 150) 333 = 400 := by          -- reading B: rank from cn = 333
  decide +kernel

/-- With other years at 34.0: DV 36 (> 35, valid under 4.2(b): violation), but TDVmax 28 ≤ 35
under reading A, so the literal 4.2(c)(i) procedure declares the NAAQS "met". -/
theorem w3_conflict : dv24 400 340 340 = 36 ∧ dv24 150 340 340 = 28 ∧ dv24 400 340 340 > 35 ∧
    dv24 150 340 340 ≤ 35 := by decide

/-! ## P4: the minimum-quarterly-value test can raise the annual DV -/

/-- Year 1: Q1 empty, Q2-Q4 at 6.0 → annual mean 6.0 over three quarters (Eq. 2 averages only
quarters with data). Years 2, 3: Q1 at 16.0, Q2-Q4 at 7.0, 7.0, 8.0 → mean 9.5. TDVmin puts 11
copies of the lowest Q1 value (16.0) into the empty quarter. -/
theorem w4_min_test_raises :
    let m1 : ℚ := (6 + 6 + 6) / 3
    let m2 : ℚ := (16 + 7 + 7 + 8) / 4
    let t1 : ℚ := (16 + 6 + 6 + 6) / 4
    ⌊(m1 + m2 + m2) / 3 * 10 + 1 / 2⌋ = 83 ∧ ⌊(t1 + m2 + m2) / 3 * 10 + 1 / 2⌋ = 92 ∧
      (m1 + m2 + m2) / 3 < (t1 + m2 + m2) / 3 := by
  norm_num [Int.floor_eq_iff]

/-! ## P5: rounding order in 4.1(b) -/

/-- St. Louis Park City Hall (AQS 27-053-2006) 2021 annual mean as published: greater than 9.0
unrounded, equal to 9.0 after rounding to the nearest tenth (4.3(a)). -/
theorem w5_stlouispark :
    let m : ℚ := 9.0469280167264
    9 < m ∧ (⌊m * 10 + 1 / 2⌋ : ℤ) = 90 := by
  norm_num [Int.floor_eq_iff]

end DesignValues.PM25
