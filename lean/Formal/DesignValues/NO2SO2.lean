/-
# 40 CFR Part 50 Appendices S (NO2) and T (SO2): boundary gaps in the validation rules

Design values are whole ppb after rounding (App. S 4.2(c), App. T 4.1(c)).

* S1 (`s1_gap`)  App. S 3.2: the 1-hour NO2 NAAQS is met when the DV is ≤ 100 ppb (3.2(a)), but
       the three routes that validate an incomplete DV need a DV "above" 100 ((c)(i), (c)(iii))
       or a DV and a test DV "below" 100 ((c)(ii)(A)-(B)). An incomplete record whose DV is
       exactly 100 ppb (meets the standard) can be validated by none of them, whatever its test
       design value; e.g. annual P98s 99.0, 100.5, 100.5 give DV 100.
* T1 (`t1_conflict`)  App. T 3.1(c)(ii): sub-paragraph (A) validates when the test DV is "below
       the level", sub-paragraph (B) when it is "less than or equal to the level" (75 ppb). At a
       test DV of exactly 75 ppb the two sentences of the same paragraph disagree. The same holds
       for the annual secondary standard in 3.2(c)(ii) at 10 ppb.
-/
import Mathlib.Tactic.NormNum

namespace DesignValues.NO2SO2

/-- 1-hour DV from three annual P98s given in tenths of ppb, rounded half up (App. S 4.2(c)) -/
def dvS (a b c : ℕ) : ℕ := (a + b + c + 15) / 30

/-- App. S 3.2(c) validation routes, read literally (level 100 ppb). `cap` = the 75 %-of-days
condition of (c)(i); `tdvHi`, `tdvLo` = test DVs of (c)(ii) and (c)(iii). -/
def validS (cap : Bool) (dv tdvHi tdvLo : ℕ) : Prop :=
  (cap = true ∧ 100 < dv) ∨ (dv < 100 ∧ tdvHi < 100) ∨ (100 < dv ∧ 100 < tdvLo)

instance (cap : Bool) (dv a b : ℕ) : Decidable (validS cap dv a b) := by
  unfold validS; infer_instance

def meetsS (dv : ℕ) : Prop := dv ≤ 100

theorem s1_example : dvS 990 1005 1005 = 100 := by decide

theorem s1_gap (cap : Bool) (tdvHi tdvLo : ℕ) : meetsS 100 ∧ ¬ validS cap 100 tdvHi tdvLo := by
  unfold meetsS validS; omega

/-- for comparison, 99 can be validated (with a test DV of 99) -/
theorem s1_99 : validS false 99 99 0 := by decide

/-- App. T 3.1(c)(ii): sub-paragraph (A) and (B) -/
def passA (tdv level : ℕ) : Prop := tdv < level
def passB (tdv level : ℕ) : Prop := tdv ≤ level

theorem t1_conflict : passB 75 75 ∧ ¬ passA 75 75 := by unfold passA passB; omega
theorem t1_conflict_annual : passB 10 10 ∧ ¬ passA 10 10 := by unfold passA passB; omega

end DesignValues.NO2SO2
