/-
Union-closed sets: the ceiling of the product method
(Costa–Sadhu arXiv:2610.02295, Theorem 7.1; Jiang arXiv:2609.08291, Prop. 4.1),
stated for finitely supported laws.

Inequality (55) of Costa–Sadhu, for a law `P = ∑ₐ pₐ δ_{zₐ}` on `[0,1]`:
  `m(P)/m · E_P H ≤ w0 E_{P⊗P} H(xy) + ∑ⱼ wⱼ (E_P ψⱼ)²`
with weights `w0 + ∑ wⱼ = 1`, profiles `ψⱼ(1) = 0`, `ψⱼ² ≤ log 2`.
If (55) holds for all finitely supported laws then for every `q ∈ [0,1]`
  `1 - m ≤ 1/2 - (q H(q) - H(q²)/2) / log 2`.
Maximising over `q` gives `1 - m ≤ C* = 0.3828852599667…` (the maximiser solves
`(1-q)log(1-q) + q log(1+q) = 0`).  Only laws on one or two points are used.
`H` is `Real.binEntropy` (natural logarithm).
-/
import Mathlib

open Finset Real Filter Topology

namespace UnionClosed

/-- Inequality (55) for the law `∑ₐ pₐ δ_{zₐ}` (finite support). -/
def Ineq55 {N : ℕ} (m w0 : ℝ) (w : Fin N → ℝ) (ψ : Fin N → ℝ → ℝ) {n : ℕ}
    (p z : Fin n → ℝ) : Prop :=
  (∑ a, p a * z a) / m * ∑ a, p a * binEntropy (z a)
    ≤ w0 * ∑ a, ∑ b, p a * p b * binEntropy (z a * z b)
      + ∑ j, w j * (∑ a, p a * ψ j (z a)) ^ 2

/-- A function that is affine in `η` and nonnegative on `(0,1)` is nonnegative at `0`. -/
lemma affine_nonneg_at_zero (f0 f1 : ℝ) (h : ∀ η, 0 < η → η < 1 → 0 ≤ f0 + f1 * η) :
    0 ≤ f0 := by
  have hc : Tendsto (fun η : ℝ => f0 + f1 * η) (𝓝[>] 0) (𝓝 (f0 + f1 * 0)) :=
    ((continuous_const.add (continuous_const.mul continuous_id)).tendsto 0).mono_left
      nhdsWithin_le_nhds
  have hev : ∀ᶠ η in 𝓝[>] (0:ℝ), 0 ≤ f0 + f1 * η := by
    filter_upwards [Ioo_mem_nhdsGT (show (0:ℝ) < 1 by norm_num)] with η hη
    exact h η hη.1 hη.2
  simpa using ge_of_tendsto hc hev

/-- Step 1 (boundary obstruction): the independent weight satisfies `2 m w0 ≥ 1`. -/
theorem endpoint_bound {N : ℕ} (m w0 : ℝ) (w : Fin N → ℝ) (ψ : Fin N → ℝ → ℝ)
    (hm : 0 < m) (hψ1 : ∀ j, ψ j 1 = 0)
    (h55 : ∀ p z : Fin 2 → ℝ, (∀ a, 0 ≤ p a) → ∑ a, p a = 1 →
      (∀ a, 0 ≤ z a ∧ z a ≤ 1) → Ineq55 m w0 w ψ p z) :
    1 ≤ 2 * m * w0 := by
  set y : ℝ := 2⁻¹
  set Hy : ℝ := binEntropy y
  have hHy : Hy = log 2 := by simp [Hy, y]
  have hHpos : 0 < Hy := by rw [hHy]; exact Real.log_pos (by norm_num)
  set S : ℝ := ∑ j, w j * ψ j y ^ 2
  -- the affine function of η obtained from the law (1-η) δ₁ + η δ_y, divided by η
  have key : ∀ η, 0 < η → η < 1 →
      0 ≤ (w0 * 2 * Hy - Hy / m)
          + (w0 * (binEntropy (y * y) - 2 * Hy) + S + (1 - y) * Hy / m) * η := by
    intro η h0 h1
    have h := h55 ![1 - η, η] ![1, y]
      (by intro a; fin_cases a <;> simp <;> linarith) (by simp)
      (by intro a; fin_cases a <;> simp [y] <;> norm_num)
    simp only [Ineq55, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one,
      mul_one, one_mul, binEntropy_one, mul_zero, zero_add, hψ1] at h
    have hS : ∑ j, w j * (η * ψ j y) ^ 2 = η ^ 2 * S := by
      simp only [S, Finset.mul_sum]; exact Finset.sum_congr rfl (fun j _ => by ring)
    rw [hS] at h
    -- h : ((1-η) + η y)/m * (η Hy) ≤ w0 ((1-η)η Hy + η(1-η) Hy + η² H(y y)) + η² S
    have hη : 0 < η := h0
    have e : ((1 - η) + η * y) / m * (η * Hy)
        = η * (Hy / m) - η ^ 2 * ((1 - y) * Hy / m) := by
      field_simp; ring
    rw [e] at h
    have h' : 0 ≤ η * ((w0 * 2 * Hy - Hy / m)
          + (w0 * (binEntropy (y * y) - 2 * Hy) + S + (1 - y) * Hy / m) * η) := by
      have hb : binEntropy y = Hy := rfl
      rw [hb] at h
      have eq : η * ((w0 * 2 * Hy - Hy / m)
          + (w0 * (binEntropy (y * y) - 2 * Hy) + S + (1 - y) * Hy / m) * η)
          = (w0 * ((1 - η) * η * Hy + (η * (1 - η) * Hy + η * η * binEntropy (y * y)))
              + η ^ 2 * S) - (η * (Hy / m) - η ^ 2 * ((1 - y) * Hy / m)) := by ring
      rw [eq]; linarith
    exact (mul_nonneg_iff_of_pos_left hη).mp h'
  have h0 := affine_nonneg_at_zero _ _ key
  have : Hy * (1 / m) ≤ Hy * (2 * w0) := by
    have : Hy / m ≤ w0 * 2 * Hy := by linarith
    calc Hy * (1 / m) = Hy / m := by ring
      _ ≤ w0 * 2 * Hy := this
      _ = Hy * (2 * w0) := by ring
  have h2 : 1 / m ≤ 2 * w0 := le_of_mul_le_mul_left this hHpos
  rw [div_le_iff₀ hm] at h2
  linarith

/-- **Ceiling of the product method** (Costa–Sadhu Thm 7.1, finite-support form). -/
theorem product_method_ceiling {N : ℕ} (m w0 : ℝ) (w : Fin N → ℝ) (ψ : Fin N → ℝ → ℝ)
    (hm : 0 < m) (hw : ∀ j, 0 ≤ w j) (hsum : w0 + ∑ j, w j = 1)
    (hψ1 : ∀ j, ψ j 1 = 0) (hψ2 : ∀ j x, ψ j x ^ 2 ≤ log 2)
    (h55 : ∀ (n : ℕ) (p z : Fin n → ℝ), (∀ a, 0 ≤ p a) → ∑ a, p a = 1 →
      (∀ a, 0 ≤ z a ∧ z a ≤ 1) → Ineq55 m w0 w ψ p z)
    (q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    1 - m ≤ 1 / 2 - (q * binEntropy q - binEntropy (q ^ 2) / 2) / log 2 := by
  have hE := endpoint_bound m w0 w ψ hm hψ1 (h55 2)
  -- Dirac law at q
  have hD := h55 1 ![1] ![q] (by intro a; fin_cases a; simp) (by simp)
    (by intro a; fin_cases a; simp [hq0, hq1])
  simp only [Ineq55, Fin.sum_univ_one, Matrix.cons_val_zero, one_mul, mul_one] at hD
  have hψsum : ∑ j, w j * ψ j q ^ 2 ≤ (1 - w0) * log 2 := by
    calc ∑ j, w j * ψ j q ^ 2 ≤ ∑ j, w j * log 2 :=
          Finset.sum_le_sum (fun j _ => mul_le_mul_of_nonneg_left (hψ2 j q) (hw j))
      _ = (1 - w0) * log 2 := by rw [← Finset.sum_mul]; congr 1; linarith
  have hHq2 : binEntropy (q * q) ≤ log 2 := binEntropy_le_log_two
  have hl2 : 0 < log 2 := Real.log_pos (by norm_num)
  -- q H(q) ≤ m (w0 H(q²) + (1-w0) log 2)
  have h1 : q * binEntropy q ≤ m * (w0 * binEntropy (q * q) + (1 - w0) * log 2) := by
    have := hD
    rw [div_mul_eq_mul_div, div_le_iff₀ hm] at this
    nlinarith [hψsum, hm]
  -- use m w0 ≥ 1/2 and H(q²) - log 2 ≤ 0
  have h2 : q * binEntropy q ≤ m * log 2 + (binEntropy (q * q) - log 2) / 2 := by
    have : m * w0 * (binEntropy (q * q) - log 2) ≤ (1 / 2) * (binEntropy (q * q) - log 2) := by
      apply mul_le_mul_of_nonpos_right _ (by linarith)
      linarith
    nlinarith [this, h1]
  have hsq : q ^ 2 = q * q := sq q
  have hA : (q * binEntropy q - binEntropy (q ^ 2) / 2) / log 2 ≤ m - 1 / 2 := by
    rw [div_le_iff₀ hl2, hsq]; linarith
  linarith

end UnionClosed
