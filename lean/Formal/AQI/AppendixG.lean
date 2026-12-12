/-
# US AQI (40 CFR Part 58, Appendix G, as revised 6 March 2024): exact checks

Equation 1 of Appendix G:  I = (I_hi − I_lo)/(BP_hi − BP_lo) · (C − BP_lo) + I_lo,
with C the truncated concentration, then "round the index to the nearest integer".
`rnd x = ⌊x + 1/2⌋` is round-half-up; `rndEven` is round-half-to-even.

Results:
* G1  The worked example of App. G §3.4(d) (89 FR 16405, Equation 4) uses the obsolete 8-h ozone
      row 0.116–0.374 ppm. With the row actually in Table 2 (0.106–0.200 ppm) the 8-h index of
      0.130 ppm is 226, not 206, so the example's AQI "206" is wrong under the current table.
* G2  The TAD example (2018, 2024, 2026 editions) "1-hr 0.162 ppm → 148" is wrong: Equation 1
      gives 5752/39 ≈ 147.487, which rounds to 147.
* G3  Exact ties exist: 8-h ozone 0.072 ppm gives exactly 104.5, CO 3.3 ppm gives exactly 37.5,
      so the unstated tie rule matters (half-up 105 / half-even 104).
* G4  AirNow's calculator evaluates CO 3.3 ppm in IEEE double arithmetic, obtains a value
      strictly below 37.5 and reports 37; every exact tie rule gives 38. The IEEE steps are
      certified below (each double is the unique nearest double to the exact result).
* G5  Footnote 3 says AQI values of 200 or greater come from 24-h SO2, but the 1-h row
      186–304 ppb → 151–200 gives exactly 200 at 304 ppb.
* G6  Tie rules never change the category: inside a row [I_lo, I_hi] with integer ends, both
      roundings of a value of the row stay in the row.
* G7  The PM2.5 rows are contiguous on the 0.1 grid (no gap, no overlap after truncation).
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Algebra.Order.Floor.Ring
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Rat.Floor

namespace AQI.AppendixG

/-- Equation 1 of Appendix G. -/
def eq1 (bpLo bpHi iLo iHi c : ℚ) : ℚ := (iHi - iLo) / (bpHi - bpLo) * (c - bpLo) + iLo

/-- round half up -/
def rnd (x : ℚ) : ℤ := ⌊x + 1 / 2⌋

/-! ## G1: the regulation's own worked example -/

/-- 8-h O3 0.130 ppm with the Table 2 row 0.106–0.200 → 201–300. -/
theorem g1_current_value : eq1 (106 / 1000) (200 / 1000) 201 300 (130 / 1000) = 10635 / 47 := by
  norm_num [eq1]

theorem g1_current_index : rnd (eq1 (106 / 1000) (200 / 1000) 201 300 (130 / 1000)) = 226 := by
  rw [g1_current_value, rnd, Int.floor_eq_iff]; norm_num

/-- What Equation 4 of the CFR computes: the 2008-era row 0.116–0.374. -/
theorem g1_cfr_equation4 : rnd (eq1 (116 / 1000) (374 / 1000) 201 300 (130 / 1000)) = 206 := by
  rw [rnd, Int.floor_eq_iff]; norm_num [eq1]

/-- 0.130 ppm lies in the current row and not in the row used by the example's
breakpoints in Table 2 (0.116 is not a breakpoint of the current table). -/
theorem g1_row_membership : (106 / 1000 : ℚ) ≤ 130 / 1000 ∧ (130 / 1000 : ℚ) ≤ 200 / 1000 := by
  norm_num

/-- PM10 210 → 128 and 1-h O3 0.156 → 140 (the other two parts of the example are right). -/
theorem g1_other_parts :
    rnd (eq1 155 254 101 150 210) = 128 ∧ rnd (eq1 (125 / 1000) (164 / 1000) 101 150 (156 / 1000)) = 140 := by
  constructor <;> (rw [rnd, Int.floor_eq_iff]; norm_num [eq1])

theorem g1_example_max_is_226 : max (max (128 : ℤ) 140) 226 = 226 := by norm_num

/-! ## G2: the TAD 1-hour ozone example -/

theorem g2_value : eq1 (125 / 1000) (164 / 1000) 101 150 (162 / 1000) = 5752 / 39 := by
  norm_num [eq1]

theorem g2_index : rnd (eq1 (125 / 1000) (164 / 1000) 101 150 (162 / 1000)) = 147 := by
  rw [g2_value, rnd, Int.floor_eq_iff]; norm_num

theorem g2_not_148 : rnd (eq1 (125 / 1000) (164 / 1000) 101 150 (162 / 1000)) ≠ 148 := by
  rw [g2_index]; norm_num

/-! ## G3: exact ties -/

theorem g3_o3_tie : eq1 (71 / 1000) (85 / 1000) 101 150 (72 / 1000) = 209 / 2 := by norm_num [eq1]
theorem g3_co_tie : eq1 0 (44 / 10) 0 50 (33 / 10) = 75 / 2 := by norm_num [eq1]
theorem g3_tad_example_tie : eq1 (71 / 1000) (85 / 1000) 101 150 (78 / 1000) = 251 / 2 := by norm_num [eq1]

/-- half-up gives 105 at 0.072 ppm; half-to-even gives 104 (python-aqi 1.1.0). -/
theorem g3_half_up : rnd (209 / 2) = 105 := by rw [rnd, Int.floor_eq_iff]; norm_num
theorem g3_half_even : ⌊(209 / 2 : ℚ)⌋ = 104 ∧ (104 : ℤ) % 2 = 0 := by
  constructor
  · rw [Int.floor_eq_iff]; norm_num
  · norm_num
/-- the TAD's only tie example (125.5 → 126) cannot distinguish the two rules: 126 is even. -/
theorem g3_tad_tie_uninformative : rnd (251 / 2) = 126 ∧ (126 : ℤ) % 2 = 0 := by
  constructor
  · rw [rnd, Int.floor_eq_iff]; norm_num
  · norm_num

/-! ## G4: IEEE-754 certificate for the AirNow calculator at CO 3.3 ppm

`Linear(50,0,4.4,0,3.3)` computes `((3.3-0)/(4.4-0))*(50-0)+0` in binary64 and applies
`Math.round`. The doubles below were read off with Python `fractions.Fraction(float)`;
here we check that each is a binary64 number and the unique nearest one to the exact
result of its operation (error strictly below half an ulp), so no tie-breaking is involved. -/

def d33 : ℚ := 7430939385161318 / 2 ^ 51   -- the double "3.3"
def d44 : ℚ := 4953959590107546 / 2 ^ 50   -- the double "4.4"
def dq : ℚ := 6755399441055743 / 2 ^ 53    -- fl(d33 / d44)
def dr : ℚ := 5277655813324799 / 2 ^ 47    -- fl(dq * 50)

/-- each significand has 53 bits -/
theorem g4_significands :
    (2 : ℕ) ^ 52 ≤ 7430939385161318 ∧ 7430939385161318 < (2 : ℕ) ^ 53 ∧
    (2 : ℕ) ^ 52 ≤ 4953959590107546 ∧ 4953959590107546 < (2 : ℕ) ^ 53 ∧
    (2 : ℕ) ^ 52 ≤ 6755399441055743 ∧ 6755399441055743 < (2 : ℕ) ^ 53 ∧
    (2 : ℕ) ^ 52 ≤ 5277655813324799 ∧ 5277655813324799 < (2 : ℕ) ^ 53 := by
  norm_num

/-- the input conversions: |33/10 − d33| < ulp/2 = 2^-52 (binade [2,4)), |44/10 − d44| < 2^-51 -/
theorem g4_inputs : |(33 / 10 : ℚ) - d33| < 1 / 2 ^ 52 ∧ |(44 / 10 : ℚ) - d44| < 1 / 2 ^ 51 := by
  constructor <;> (rw [abs_lt]; constructor <;> norm_num [d33, d44])

/-- division: dq ∈ [1/2,1), |d33/d44 − dq| < 2^-54 -/
theorem g4_div : |d33 / d44 - dq| < 1 / 2 ^ 54 := by
  rw [abs_lt]; constructor <;> norm_num [d33, d44, dq]

/-- multiplication by 50: dr ∈ [32,64), |dq·50 − dr| < 2^-48 -/
theorem g4_mul : |dq * 50 - dr| < 1 / 2 ^ 48 := by
  rw [abs_lt]; constructor <;> norm_num [dq, dr]

/-- the double result is below 37.5, so Math.round gives 37 -/
theorem g4_airnow_37 : dr < 75 / 2 ∧ rnd dr = 37 := by
  constructor
  · norm_num [dr]
  · rw [rnd, Int.floor_eq_iff]; norm_num [dr]

/-- the regulation's exact value is 37.5; half-up and half-even both give 38 -/
theorem g4_regulation_38 : rnd (eq1 0 (44 / 10) 0 50 (33 / 10)) = 38 ∧ (38 : ℤ) % 2 = 0 := by
  constructor
  · rw [g3_co_tie, rnd, Int.floor_eq_iff]; norm_num
  · norm_num

/-! ## G5: SO2 footnote 3 against the 1-hour row -/

theorem g5_so2_304 : eq1 186 304 151 200 304 = 200 := by norm_num [eq1]

/-! ## G6: tie rules cannot change the category -/

theorem g6_round_stays_in_row (iLo iHi : ℤ) (x : ℚ) (h1 : (iLo : ℚ) ≤ x) (h2 : x ≤ iHi) :
    iLo ≤ rnd x ∧ rnd x ≤ iHi ∧ iLo ≤ ⌈x - 1 / 2⌉ ∧ ⌈x - 1 / 2⌉ ≤ iHi := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold rnd; apply Int.le_floor.mpr; linarith
  · unfold rnd; apply Int.floor_le_iff.mpr; linarith
  · apply Int.le_ceil_iff.mpr; linarith
  · apply Int.ceil_le.mpr; linarith

/-- Equation 1 maps a row onto its index interval. -/
theorem g6_eq1_in_row (a b i j c : ℚ) (hab : a < b) (hij : i ≤ j) (hc1 : a ≤ c) (hc2 : c ≤ b) :
    i ≤ eq1 a b i j c ∧ eq1 a b i j c ≤ j := by
  unfold eq1
  have hba : 0 < b - a := by linarith
  have hk : 0 ≤ (j - i) / (b - a) := div_nonneg (by linarith) hba.le
  constructor
  · nlinarith [mul_nonneg hk (by linarith : (0 : ℚ) ≤ c - a)]
  · have : (j - i) / (b - a) * (c - a) ≤ (j - i) / (b - a) * (b - a) :=
      mul_le_mul_of_nonneg_left (by linarith) hk
    rw [div_mul_cancel₀ _ (ne_of_gt hba)] at this
    linarith

/-! ## G7: the 2024 PM2.5 table is contiguous on the 0.1 grid -/

/-- (BP_lo, BP_hi, I_lo, I_hi) rows of Table 2, PM2.5 (the last one with the AQI-500 point). -/
def pm25 : List (ℚ × ℚ × ℤ × ℤ) :=
  [(0, 9, 0, 50), (91 / 10, 354 / 10, 51, 100), (355 / 10, 554 / 10, 101, 150),
   (555 / 10, 1254 / 10, 151, 200), (1255 / 10, 2254 / 10, 201, 300), (2255 / 10, 3254 / 10, 301, 500)]

def contiguous (q : ℚ) : List (ℚ × ℚ × ℤ × ℤ) → Prop
  | r :: s :: rest => s.1 = r.2.1 + q ∧ s.2.2.1 = r.2.2.2 + 1 ∧ contiguous q (s :: rest)
  | _ => True

theorem g7_pm25_contiguous : contiguous (1 / 10) pm25 := by
  simp only [pm25, contiguous]; norm_num

end AQI.AppendixG
