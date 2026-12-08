import Mathlib

/-!
Rigorous rational bounds on `Real.log 10`, used to state the `log Kf` column identity
`log Kf = -ΔfG / (R T ln 10)` exactly.  `log 10 = 3 log 2 - log (4/5)`, and `log (4/5)` is
enclosed by the Mercator series with Mathlib's explicit remainder bound.
-/

namespace ThermoFarkas
open Real Finset

theorem log_four_fifths_near :
    |(∑ i ∈ range 14, (1/5 : ℝ) ^ (i + 1) / (i + 1)) + log (1 - 1/5)| ≤ (1/5 : ℝ) ^ 15 / (1 - 1/5) := by
  have h := abs_log_sub_add_sum_range_le (x := (1/5 : ℝ)) (by norm_num [abs_of_pos]) 14
  rwa [abs_of_pos (by norm_num : (0:ℝ) < 1/5)] at h

theorem log_ten_eq : log 10 = 3 * log 2 - log (1 - 1/5) := by
  have h8 : log 8 = 3 * log 2 := by
    rw [show (8:ℝ) = 2 ^ 3 by norm_num, log_pow]; norm_num
  rw [show (1:ℝ) - 1/5 = 8 / 10 by norm_num, log_div (by norm_num) (by norm_num), h8]
  ring

theorem log_ten_gt : (2.302585092 : ℝ) < log 10 := by
  have h := log_four_fifths_near
  have h2 := log_two_gt_d9
  rw [log_ten_eq]
  norm_num [sum_range_succ] at h ⊢
  rw [abs_le] at h
  linarith [h.1, h.2]

theorem log_ten_lt : log 10 < (2.302585094 : ℝ) := by
  have h := log_four_fifths_near
  have h2 := log_two_lt_d9
  rw [log_ten_eq]
  norm_num [sum_range_succ] at h ⊢
  rw [abs_le] at h
  linarith [h.1, h.2]

end ThermoFarkas
