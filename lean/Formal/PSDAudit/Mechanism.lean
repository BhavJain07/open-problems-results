import Mathlib

/-!
# Two mechanism lemmas behind non-PSD regulatory correlation matrices

1. **Flooring can break PSD** (`floor_breaks_psd`): for *every* floor `c ∈ [0, 1)` there is a
   4×4 positive semidefinite correlation matrix `A` whose entrywise floor `max(A_ij, c)` is not
   positive semidefinite.  (So a rule of the form `max(f, c)` needs its own PSD argument.)

2. **The GIRR kernel itself is indefinite** (`ratio_kernel_not_psd`): the unfloored MAR21.46
   kernel `exp(-θ |s - t| / min(s, t))` restricted to the three regulatory tenors 0.5y, 3y, 15y
   is not PSD for *any* `θ ∈ (0, 1/29]`, which contains the prescribed `θ = 3%`.  The witness
   is the plain butterfly `(-1, 2, -1)`.  On these three tenors the 40% floor does not bind for
   `θ ≤ 3%`, so the floor is not what makes the prescribed GIRR matrix indefinite: the
   ratio distance `|s - t| / min(s, t)` violates the (angle) triangle inequality that a
   correlation function needs.  Re-calibrating `θ` downwards cannot repair it.
-/

namespace PSDAudit.Mechanism
open Real Finset Matrix

theorem quad_eq {n : ℕ} (M : ℕ → ℕ → ℝ) (x : ℕ → ℝ) :
    star (fun i : Fin n => x i) ⬝ᵥ ((Matrix.of fun k l : Fin n => M k l) *ᵥ (fun i : Fin n => x i))
      = ∑ k ∈ range n, ∑ l ∈ range n, x k * M k l * x l := by
  simp only [dotProduct, Matrix.mulVec, Matrix.of_apply, Pi.star_apply, star_trivial, Finset.mul_sum]
  rw [← Fin.sum_univ_eq_sum_range (fun k => ∑ l ∈ range n, x k * M k l * x l)]
  refine Finset.sum_congr rfl fun k _ => ?_
  rw [← Fin.sum_univ_eq_sum_range (fun l => x k * M k l * x l)]
  refine Finset.sum_congr rfl fun l _ => ?_
  ring

theorem not_psd_of {n : ℕ} (M : ℕ → ℕ → ℝ) (x : ℕ → ℝ)
    (h : ∑ k ∈ range n, ∑ l ∈ range n, x k * M k l * x l < 0) :
    ¬ (Matrix.of fun k l : Fin n => M k l).PosSemidef := by
  intro hM
  have h1 := hM.dotProduct_mulVec_nonneg (fun i : Fin n => x i)
  rw [quad_eq] at h1
  linarith

/-! ## 1. Flooring a PSD correlation matrix can destroy PSD -/

/-- Gram matrix of the unit vectors `e₁, e₂, (4/5, -3/5), (3/5, 4/5)`. -/
noncomputable def G : ℕ → ℕ → ℝ
  | 0, 0 => 1 | 0, 1 => 0 | 0, 2 => 4/5 | 0, 3 => 3/5
  | 1, 0 => 0 | 1, 1 => 1 | 1, 2 => -3/5 | 1, 3 => 4/5
  | 2, 0 => 4/5 | 2, 1 => -3/5 | 2, 2 => 1 | 2, 3 => 0
  | 3, 0 => 3/5 | 3, 1 => 4/5 | 3, 2 => 0 | _, _ => 1

/-- `A_c = c·J + (1 - c)·G`: a correlation matrix (unit diagonal) for every `c`. -/
noncomputable def A (c : ℝ) (k l : ℕ) : ℝ := c + (1 - c) * G k l

theorem A_diag (c : ℝ) (k : ℕ) (hk : k < 4) : A c k k = 1 := by
  interval_cases k <;> simp [A, G]

theorem A_psd (c : ℝ) (hc0 : 0 ≤ c) (hc1 : c ≤ 1) :
    (Matrix.of fun k l : Fin 4 => A c k l).PosSemidef := by
  refine Matrix.PosSemidef.of_dotProduct_mulVec_nonneg ?_ ?_
  · ext i j; fin_cases i <;> fin_cases j <;> simp [A, G]
  · intro x
    simp only [dotProduct, Matrix.mulVec, Matrix.of_apply, Pi.star_apply, star_trivial,
      Fin.sum_univ_four]
    simp [A, G]
    nlinarith [mul_nonneg hc0 (sq_nonneg (x 0 + x 1 + x 2 + x 3)),
      mul_nonneg (sub_nonneg.2 hc1) (sq_nonneg (x 0 + 4/5 * x 2 + 3/5 * x 3)),
      mul_nonneg (sub_nonneg.2 hc1) (sq_nonneg (x 1 - 3/5 * x 2 + 4/5 * x 3))]

/-- For every floor `c ∈ [0,1)` there is a PSD correlation matrix whose `c`-floor is not PSD. -/
theorem floor_breaks_psd (c : ℝ) (hc0 : 0 ≤ c) (hc1 : c < 1) :
    (Matrix.of fun k l : Fin 4 => A c k l).PosSemidef ∧
    ¬ (Matrix.of fun k l : Fin 4 => max (A c k l) c).PosSemidef := by
  refine ⟨A_psd c hc0 hc1.le, ?_⟩
  -- witness (1, 1, -1, -1): the floored quadratic form equals -(2/5)(1 - c) < 0
  refine not_psd_of (fun k l => max (A c k l) c) (fun i => if i < 2 then 1 else -1) ?_
  have h1 : 0 < 1 - c := by linarith
  simp only [sum_range_succ, sum_range_zero, A, G]
  have e0 : max (c + (1 - c) * 0) c = c := by simp
  have ed : max (c + (1 - c) * 1) c = 1 := by rw [mul_one, show c + (1 - c) = 1 by ring]; exact max_eq_left hc1.le
  have e1 : max (c + (1 - c) * (-3/5)) c = c := max_eq_right (by nlinarith)
  have e2 : max (c + (1 - c) * (4/5)) c = c + (1 - c) * (4/5) := max_eq_left (by nlinarith)
  have e3 : max (c + (1 - c) * (3/5)) c = c + (1 - c) * (3/5) := max_eq_left (by nlinarith)
  simp only [e0, ed, e1, e2, e3]
  norm_num
  nlinarith

/-! ## 2. The MAR21.46 ratio kernel is indefinite for every small θ -/

/-- GIRR tenors 0.5y, 3y, 15y. -/
noncomputable def T3 : ℕ → ℝ
  | 0 => 1/2 | 1 => 3 | _ => 15

/-- Unfloored MAR21.46 kernel `exp(-θ |T_k - T_l| / min(T_k, T_l))` on the three tenors. -/
noncomputable def kern (θ : ℝ) (k l : ℕ) : ℝ := exp (-θ * |T3 k - T3 l| / min (T3 k) (T3 l))

/-- The butterfly: short 0.5y, long 2× 3y, short 15y (weighted sensitivities). -/
noncomputable def bfly : ℕ → ℝ
  | 0 => -1 | 1 => 2 | _ => -1

theorem exp_neg_le_poly {u : ℝ} (h0 : 0 ≤ u) (h1 : u ≤ 1) :
    exp (-u) ≤ 1 - u + u^2/2 - u^3/6 + u^4 * (5/96) := by
  have hu : |(-u)| ≤ 1 := by rw [abs_neg, abs_of_nonneg h0]; exact h1
  have h := Real.exp_bound hu (n := 4) (by norm_num)
  rw [abs_neg, abs_of_nonneg h0] at h
  norm_num [sum_range_succ, Nat.factorial] at h
  rw [abs_le] at h
  nlinarith [h.1, h.2]

theorem poly_le_exp_neg {u : ℝ} (h0 : 0 ≤ u) (h1 : u ≤ 1) :
    1 - u + u^2/2 - u^3/6 - u^4 * (5/96) ≤ exp (-u) := by
  have hu : |(-u)| ≤ 1 := by rw [abs_neg, abs_of_nonneg h0]; exact h1
  have h := Real.exp_bound hu (n := 4) (by norm_num)
  rw [abs_neg, abs_of_nonneg h0] at h
  norm_num [sum_range_succ, Nat.factorial] at h
  rw [abs_le] at h
  nlinarith [h.1, h.2]

theorem ratio_kernel_quad_neg (θ : ℝ) (h0 : 0 < θ) (h1 : θ ≤ 1/29) :
    ∑ k ∈ range 3, ∑ l ∈ range 3, bfly k * kern θ k l * bfly l < 0 := by
  have k01 : kern θ 0 1 = exp (-(5 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_neg, min_def]; ring
  have k10 : kern θ 1 0 = exp (-(5 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_pos, min_def]; ring
  have k12 : kern θ 1 2 = exp (-(4 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_neg, min_def]; ring
  have k21 : kern θ 2 1 = exp (-(4 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_pos, min_def]; ring
  have k02 : kern θ 0 2 = exp (-(29 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_neg, min_def]; ring
  have k20 : kern θ 2 0 = exp (-(29 * θ)) := by
    unfold kern T3; congr 1; norm_num [abs_of_pos, min_def]; ring
  have kd : ∀ k, kern θ k k = 1 := fun k => by simp [kern]
  simp only [sum_range_succ, sum_range_zero, bfly, kd, k01, k10, k12, k21, k02, k20]
  have a := poly_le_exp_neg (u := 5 * θ) (by linarith) (by linarith)
  have b := poly_le_exp_neg (u := 4 * θ) (by linarith) (by linarith)
  have c := exp_neg_le_poly (u := 29 * θ) (by linarith) (by linarith)
  -- the resulting polynomial bound θ·(-22 + 759θ - (24011/3)θ² + (3545215/48)θ³) is negative
  have hθ2 : 0 < θ^2 := by positivity
  have hp : -22 + 759 * θ - 24011/3 * θ^2 + 3545215/48 * θ^3 < 0 := by
    nlinarith [mul_nonneg (sub_nonneg.2 h1) h0.le, mul_nonneg (mul_nonneg (sub_nonneg.2 h1) h0.le) h0.le,
      mul_nonneg (sub_nonneg.2 h1) (sub_nonneg.2 h1), pow_pos h0 3]
  have hq : θ * (-22 + 759 * θ - 24011/3 * θ^2 + 3545215/48 * θ^3) < 0 := mul_neg_of_pos_of_neg h0 hp
  nlinarith [a, b, c, hq]

/-- For every `θ ∈ (0, 1/29]` the MAR21.46 kernel on tenors (0.5, 3, 15) is not PSD. -/
theorem ratio_kernel_not_psd (θ : ℝ) (h0 : 0 < θ) (h1 : θ ≤ 1/29) :
    ¬ (Matrix.of fun k l : Fin 3 => kern θ k l).PosSemidef :=
  not_psd_of (kern θ) bfly (ratio_kernel_quad_neg θ h0 h1)

/-- In particular for the prescribed `θ = 3%`. -/
theorem ratio_kernel_not_psd_three_percent :
    ¬ (Matrix.of fun k l : Fin 3 => kern (3/100) k l).PosSemidef :=
  ratio_kernel_not_psd _ (by norm_num) (by norm_num)

end PSDAudit.Mechanism
