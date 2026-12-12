/-
# MIL-HDBK-217F (Notice 2): two certified statements

1. Section 6.2 (page 6-5, Revision F; not superseded by Notices 1–2), PIN diode power rating
   factor: `π_R = 0.326 ln(P_r) − 0.25`. The accompanying table gives `π_R = 0.50` for
   `P_r ≤ 10 W`, but the formula itself is *negative* for every `P_r ≤ 2 W`
   (indeed for `P_r < e^{0.25/0.326} ≈ 2.15 W`), so a part-stress prediction that evaluates
   the formula (as software implementations do) yields a negative failure rate.

2. Section 15.1 (Notice 2, page 15-2), default connector insert temperature rise
   `ΔT = 0.989 i^{1.85}` (22-gauge contacts): the table prints 57 °C at 9 A, but
   `0.989 · 9^{1.85} = 57.616…`, which rounds to 58. (A last-digit rounding slip; the
   certificate shows how irrational table entries are handled exactly: raise to the 20th power.)
-/
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Complex.ExponentialBounds

namespace StandardsAudit

open Real

/-- PIN diode `π_R` formula of MIL-HDBK-217F §6.2. -/
noncomputable def pinPiR (P : ℝ) : ℝ := 0.326 * Real.log P - 0.25

theorem pin_piR_negative {P : ℝ} (hP : 0 < P) (h2 : P ≤ 2) : pinPiR P < 0 := by
  unfold pinPiR
  have h1 : Real.log P ≤ Real.log 2 := Real.log_le_log hP h2
  have h3 := Real.log_two_lt_d9
  nlinarith

/-- At the most common small-signal rating, 1 W, the formula gives exactly −0.25. -/
theorem pin_piR_one : pinPiR 1 = -0.25 := by
  unfold pinPiR; simp

/-- The 22-gauge default insert temperature rise at 9 A is above 57.5 °C, so the printed 57
is not the rounded formula value. -/
theorem connector_deltaT_22ga_9A : (57.5 : ℝ) < 0.989 * (9 : ℝ) ^ ((37 : ℝ) / 20) := by
  set y : ℝ := (9 : ℝ) ^ ((37 : ℝ) / 20) with hy
  have hy0 : 0 ≤ y := by positivity
  have hpow : y ^ (20 : ℕ) = (9 : ℝ) ^ (37 : ℕ) := by
    rw [hy, ← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]
    norm_num
  by_contra hcon
  push Not at hcon
  have hle : y ≤ 57.5 / 0.989 := by
    rw [le_div_iff₀ (by norm_num)]; linarith
  have h20 : y ^ (20 : ℕ) ≤ (57.5 / 0.989 : ℝ) ^ (20 : ℕ) :=
    pow_le_pow_left₀ hy0 hle 20
  rw [hpow] at h20
  norm_num at h20

end StandardsAudit
