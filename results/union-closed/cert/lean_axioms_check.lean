import Mathlib
/-
Union-closed sets: the certificate-checking lemma of the "product method"
(Costa–Sadhu arXiv:2610.02295, Lemma 2.3 + Prop. 3.3 / 6.3; Jiang arXiv:2609.08291, §3.4–3.5),
for finitely supported laws.

For a finite union-closed family every conditional probability `x_i(X_{<i})` takes finitely many
values, so the laws `P` occurring in Liu's criterion are finitely supported, and the conditionally
i.i.d. induced laws are finite mixtures `ρ = ∑ₖ λₖ Qₖ ⊗ Qₖ` with `∑ₖ λₖ Qₖ = P`.

Setting.  Support points are indexed by a finite type `ι`; `P : ι → ℝ` is a probability vector,
`x i` the (complemented) conditional probability at point `i`, `h i = H(x i)` its entropy.
`H0 i j` stands for `H(x_i x_j)` (independent protocol), `K i j` for the entropy kernel of the
dependent protocol, `ψ` the product profile.

Pointwise certificate hypotheses:
  (K)  `ψ i * ψ j ≤ K i j`
  (M)  `x i * h j + x j * h i ≤ 2 m (α H0 i j + β ψ i ψ j)`.
Conclusion (Liu's criterion with the two protocols, weights α, β):
  `m(P) * E_P h ≤ m * (α E_{P⊗P} H0 + β E_ρ K)`,   `m(P) = ∑ P i * x i`.
No property of `H` is used: the lemma is pure finite algebra (Jensen for the square).
-/

open Finset

namespace UnionClosed

variable {ι κ : Type*} [Fintype ι] [Fintype κ]

/-- Weighted Jensen for the square: `(∑ λ a)² ≤ ∑ λ a²` for a probability vector `λ`. -/
lemma sq_sum_le_sum_sq_weighted (lam a : κ → ℝ) (hlam : ∀ k, 0 ≤ lam k)
    (hsum : ∑ k, lam k = 1) :
    (∑ k, lam k * a k) ^ 2 ≤ ∑ k, lam k * a k ^ 2 := by
  have h := Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul (s := (univ : Finset κ))
    (r := fun k => lam k * a k) (f := lam) (g := fun k => lam k * a k ^ 2)
    (fun k _ => hlam k) (fun k _ => mul_nonneg (hlam k) (sq_nonneg _))
    (fun k _ => by ring_nf; exact le_refl _)
  simpa [hsum] using h

/-- Lemma 2.3 (finite form): for a conditionally i.i.d. coupling `ρ = ∑ₖ λₖ Qₖ⊗Qₖ` with
marginal `P`, `∑ᵢⱼ ρᵢⱼ ψᵢ ψⱼ ≥ (∑ᵢ Pᵢ ψᵢ)²`. -/
lemma mixture_square_lower (lam : κ → ℝ) (Q : κ → ι → ℝ) (P ψ : ι → ℝ)
    (hlam : ∀ k, 0 ≤ lam k) (hsum : ∑ k, lam k = 1)
    (hmarg : ∀ i, ∑ k, lam k * Q k i = P i) :
    (∑ i, P i * ψ i) ^ 2 ≤ ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * (ψ i * ψ j) := by
  have hP : ∑ i, P i * ψ i = ∑ k, lam k * (∑ i, Q k i * ψ i) := by
    simp_rw [← hmarg, Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun k _ => Finset.sum_congr rfl (fun i _ => by ring))
  have hR : ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * (ψ i * ψ j)
      = ∑ k, lam k * (∑ i, Q k i * ψ i) ^ 2 := by
    calc ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * (ψ i * ψ j)
        = ∑ i, ∑ j, ∑ k, lam k * Q k i * Q k j * (ψ i * ψ j) := by
          simp_rw [Finset.sum_mul]
      _ = ∑ i, ∑ k, ∑ j, lam k * Q k i * Q k j * (ψ i * ψ j) :=
          Finset.sum_congr rfl (fun i _ => Finset.sum_comm)
      _ = ∑ k, ∑ i, ∑ j, lam k * Q k i * Q k j * (ψ i * ψ j) := Finset.sum_comm
      _ = ∑ k, lam k * (∑ i, Q k i * ψ i) ^ 2 := by
          refine Finset.sum_congr rfl (fun k _ => ?_)
          rw [sq, Finset.sum_mul_sum, Finset.mul_sum]
          refine Finset.sum_congr rfl (fun i _ => ?_)
          rw [Finset.mul_sum]
          exact Finset.sum_congr rfl (fun j _ => by ring)
  rw [hP, hR]
  exact sq_sum_le_sum_sq_weighted lam _ hlam hsum

/-- The certificate-checking lemma: pointwise (K) and (M) imply Liu's criterion for every
finitely supported law `P` and every conditionally i.i.d. coupling with marginal `P`. -/
theorem certificate_implies_criterion
    (lam : κ → ℝ) (Q : κ → ι → ℝ) (P x h ψ : ι → ℝ) (H0 K : ι → ι → ℝ)
    (m α β : ℝ) (hm : 0 < m) (hβ : 0 ≤ β)
    (hP : ∀ i, 0 ≤ P i) (hQ : ∀ k i, 0 ≤ Q k i)
    (hlam : ∀ k, 0 ≤ lam k) (hsum : ∑ k, lam k = 1)
    (hmarg : ∀ i, ∑ k, lam k * Q k i = P i)
    (hK : ∀ i j, ψ i * ψ j ≤ K i j)
    (hM : ∀ i j, x i * h j + x j * h i ≤ 2 * m * (α * H0 i j + β * (ψ i * ψ j))) :
    (∑ i, P i * x i) * (∑ i, P i * h i)
      ≤ m * (α * ∑ i, ∑ j, P i * P j * H0 i j
              + β * ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * K i j) := by
  -- Step 1: (K) integrated against the nonnegative coupling.
  have h1 : ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * (ψ i * ψ j)
      ≤ ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * K i j := by
    refine Finset.sum_le_sum (fun i _ => Finset.sum_le_sum (fun j _ => ?_))
    have : 0 ≤ ∑ k, lam k * Q k i * Q k j :=
      Finset.sum_nonneg (fun k _ => mul_nonneg (mul_nonneg (hlam k) (hQ k i)) (hQ k j))
    exact mul_le_mul_of_nonneg_left (hK i j) this
  -- Step 2: Jensen for the mixture.
  have h2 := mixture_square_lower lam Q P ψ hlam hsum hmarg
  -- Step 3: the right-hand side of (M) integrated against P ⊗ P.
  have h3 : ∑ i, ∑ j, P i * P j * (x i * h j + x j * h i)
      = 2 * ((∑ i, P i * x i) * (∑ i, P i * h i)) := by
    have e1 : ∑ i, ∑ j, P i * P j * (x i * h j + x j * h i)
        = ∑ i, ∑ j, (P i * x i) * (P j * h j) + ∑ i, ∑ j, (P j * x j) * (P i * h i) := by
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      rw [← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl (fun j _ => by ring)
    rw [e1, Finset.sum_comm (f := fun i j => (P j * x j) * (P i * h i))]
    simp_rw [← Finset.mul_sum, ← Finset.sum_mul]
    ring
  have h4 : ∑ i, ∑ j, P i * P j * (2 * m * (α * H0 i j + β * (ψ i * ψ j)))
      = 2 * m * (α * ∑ i, ∑ j, P i * P j * H0 i j + β * (∑ i, P i * ψ i) ^ 2) := by
    have e2 : (∑ i, P i * ψ i) ^ 2 = ∑ i, ∑ j, (P i * ψ i) * (P j * ψ j) := by
      rw [sq, Finset.sum_mul_sum]
    rw [e2, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib, Finset.mul_sum]
    exact Finset.sum_congr rfl (fun j _ => by ring)
  -- Step 4: integrate (M).
  have h5 : ∑ i, ∑ j, P i * P j * (x i * h j + x j * h i)
      ≤ ∑ i, ∑ j, P i * P j * (2 * m * (α * H0 i j + β * (ψ i * ψ j))) :=
    Finset.sum_le_sum (fun i _ => Finset.sum_le_sum (fun j _ =>
      mul_le_mul_of_nonneg_left (hM i j) (mul_nonneg (hP i) (hP j))))
  rw [h3, h4] at h5
  have h6 : β * (∑ i, P i * ψ i) ^ 2
      ≤ β * ∑ i, ∑ j, (∑ k, lam k * Q k i * Q k j) * K i j :=
    mul_le_mul_of_nonneg_left (h2.trans h1) hβ
  nlinarith [h5, h6, hm]

end UnionClosed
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
/-
Union-closed sets: the two polynomial certificates of Costa–Sadhu (arXiv:2610.02295),
Proposition A.2 (Lemma 4.3, Liu's parameter ell = 1) and Proposition A.4 (Lemma 6.1 at
ell0 = 1409/2000, tau0 = ell0^2 = 1985281/4000000), proved by an explicit Bernstein expansion
on the rescaled square (exact rational coefficients generated by
open-problems/union-closed/cert/gen_lean_bernstein.py; the identity is checked by `ring`).
These are the only computer-assisted steps in the proofs of the log-supermodularity lemmas
H(r(x,y))^2 >= H(g(x)) H(g(y)) used for the conditionally-i.i.d. (Example 5) term.
-/

namespace UnionClosed

/-- Prop. A.2 / Lemma 4.3: `W U V > 1 - r` on `[0,43/64]^2` (ell = 1). -/
theorem propA2_WUV_ge_one_sub_r (x y : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ ((43 : ℝ) / 64)) (hy0 : 0 ≤ y) (hy1 : y ≤ ((43 : ℝ) / 64)) :
    0 < (2 - x - y + x * y) * (2 - 2 * x - y + 2 * x * y) * (2 - x - 2 * y + 2 * x * y) - (1 - x * y * (2 - x - y + x * y)) := by
  -- Bernstein form on the rescaled square: x = c s, y = c t
  have key : ∀ s u t v : ℝ, 0 ≤ s → 0 ≤ u → 0 ≤ t → 0 ≤ v →
      0 ≤ ((896851 : ℝ) / 131072) * s ^ 0 * u ^ 3 * t ^ 0 * v ^ 3 + ((1281529 : ℝ) / 131072) * s ^ 0 * u ^ 3 * t ^ 1 * v ^ 2 + ((464185 : ℝ) / 131072) * s ^ 0 * u ^ 3 * t ^ 2 * v ^ 1 + ((1281529 : ℝ) / 131072) * s ^ 1 * u ^ 2 * t ^ 0 * v ^ 3 + ((2220907 : ℝ) / 131072) * s ^ 1 * u ^ 2 * t ^ 1 * v ^ 2 + ((127581 : ℝ) / 16384) * s ^ 1 * u ^ 2 * t ^ 2 * v ^ 1 + ((902785 : ℝ) / 2097152) * s ^ 1 * u ^ 2 * t ^ 3 * v ^ 0 + ((464185 : ℝ) / 131072) * s ^ 2 * u ^ 1 * t ^ 0 * v ^ 3 + ((127581 : ℝ) / 16384) * s ^ 2 * u ^ 1 * t ^ 1 * v ^ 2 + ((40234369 : ℝ) / 8388608) * s ^ 2 * u ^ 1 * t ^ 2 * v ^ 1 + ((334129049 : ℝ) / 536870912) * s ^ 2 * u ^ 1 * t ^ 3 * v ^ 0 + ((902785 : ℝ) / 2097152) * s ^ 3 * u ^ 0 * t ^ 1 * v ^ 2 + ((334129049 : ℝ) / 536870912) * s ^ 3 * u ^ 0 * t ^ 2 * v ^ 1 + ((3682203305 : ℝ) / 17179869184) * s ^ 3 * u ^ 0 * t ^ 3 * v ^ 0 := by
    intro s u t v hs hu ht hv; positivity
  set s := x / ((43 : ℝ) / 64) with hs_def
  set t := y / ((43 : ℝ) / 64) with ht_def
  have hxs : x = ((43 : ℝ) / 64) * s := by rw [hs_def]; field_simp
  have hyt : y = ((43 : ℝ) / 64) * t := by rw [ht_def]; field_simp
  have hs0 : 0 ≤ s := by rw [hs_def]; positivity
  have ht0 : 0 ≤ t := by rw [ht_def]; positivity
  have hs1 : 0 ≤ 1 - s := by rw [hs_def, sub_nonneg, div_le_one (by norm_num)]; exact hx1
  have ht1 : 0 ≤ 1 - t := by rw [ht_def, sub_nonneg, div_le_one (by norm_num)]; exact hy1
  have hk := key s (1 - s) t (1 - t) hs0 hs1 ht0 ht1
  have hmin : (0 : ℝ) < ((20653 : ℝ) / 131072) := by norm_num
  have expand : (2 - (((43 : ℝ) / 64) * s) - (((43 : ℝ) / 64) * t) + (((43 : ℝ) / 64) * s) * (((43 : ℝ) / 64) * t)) * (2 - 2 * (((43 : ℝ) / 64) * s) - (((43 : ℝ) / 64) * t) + 2 * (((43 : ℝ) / 64) * s) * (((43 : ℝ) / 64) * t)) * (2 - (((43 : ℝ) / 64) * s) - 2 * (((43 : ℝ) / 64) * t) + 2 * (((43 : ℝ) / 64) * s) * (((43 : ℝ) / 64) * t)) - (1 - (((43 : ℝ) / 64) * s) * (((43 : ℝ) / 64) * t) * (2 - (((43 : ℝ) / 64) * s) - (((43 : ℝ) / 64) * t) + (((43 : ℝ) / 64) * s) * (((43 : ℝ) / 64) * t)))
      = ((20653 : ℝ) / 131072) + (((896851 : ℝ) / 131072) * s ^ 0 * (1 - s) ^ 3 * t ^ 0 * (1 - t) ^ 3 + ((1281529 : ℝ) / 131072) * s ^ 0 * (1 - s) ^ 3 * t ^ 1 * (1 - t) ^ 2 + ((464185 : ℝ) / 131072) * s ^ 0 * (1 - s) ^ 3 * t ^ 2 * (1 - t) ^ 1 + ((1281529 : ℝ) / 131072) * s ^ 1 * (1 - s) ^ 2 * t ^ 0 * (1 - t) ^ 3 + ((2220907 : ℝ) / 131072) * s ^ 1 * (1 - s) ^ 2 * t ^ 1 * (1 - t) ^ 2 + ((127581 : ℝ) / 16384) * s ^ 1 * (1 - s) ^ 2 * t ^ 2 * (1 - t) ^ 1 + ((902785 : ℝ) / 2097152) * s ^ 1 * (1 - s) ^ 2 * t ^ 3 * (1 - t) ^ 0 + ((464185 : ℝ) / 131072) * s ^ 2 * (1 - s) ^ 1 * t ^ 0 * (1 - t) ^ 3 + ((127581 : ℝ) / 16384) * s ^ 2 * (1 - s) ^ 1 * t ^ 1 * (1 - t) ^ 2 + ((40234369 : ℝ) / 8388608) * s ^ 2 * (1 - s) ^ 1 * t ^ 2 * (1 - t) ^ 1 + ((334129049 : ℝ) / 536870912) * s ^ 2 * (1 - s) ^ 1 * t ^ 3 * (1 - t) ^ 0 + ((902785 : ℝ) / 2097152) * s ^ 3 * (1 - s) ^ 0 * t ^ 1 * (1 - t) ^ 2 + ((334129049 : ℝ) / 536870912) * s ^ 3 * (1 - s) ^ 0 * t ^ 2 * (1 - t) ^ 1 + ((3682203305 : ℝ) / 17179869184) * s ^ 3 * (1 - s) ^ 0 * t ^ 3 * (1 - t) ^ 0) := by ring
  rw [hxs, hyt, expand]
  linarith

/-- Prop. A.4: `W (r_x/y)(r_y/x) > tau0 (1 - r)` on `[0,45/64]^2` (ell0 = 1409/2000). -/
theorem propA4_bernstein (x y : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ ((45 : ℝ) / 64)) (hy0 : 0 ≤ y) (hy1 : y ≤ ((45 : ℝ) / 64)) :
    0 < (1 + ((1985281 : ℝ) / 4000000) * (1 - x) * (1 - y)) * (1 + ((1985281 : ℝ) / 4000000) * (1 - 2 * x) * (1 - y)) * (1 + ((1985281 : ℝ) / 4000000) * (1 - x) * (1 - 2 * y)) - ((1985281 : ℝ) / 4000000) * (1 - x * y * (1 + ((1985281 : ℝ) / 4000000) * (1 - x) * (1 - y))) := by
  -- Bernstein form on the rescaled square: x = c s, y = c t
  have key : ∀ s u t v : ℝ, 0 ≤ s → 0 ≤ u → 0 ≤ t → 0 ≤ v →
      0 ≤ ((3857497801154501347392273 : ℝ) / 1677721600000000000000000) * s ^ 0 * u ^ 3 * t ^ 0 * v ^ 3 + ((6328966161167130897649971 : ℝ) / 1677721600000000000000000) * s ^ 0 * u ^ 3 * t ^ 1 * v ^ 2 + ((2614072947159613262179923 : ℝ) / 1677721600000000000000000) * s ^ 0 * u ^ 3 * t ^ 2 * v ^ 1 + ((6328966161167130897649971 : ℝ) / 1677721600000000000000000) * s ^ 1 * u ^ 2 * t ^ 0 * v ^ 3 + ((11843867451549440328351129 : ℝ) / 1677721600000000000000000) * s ^ 1 * u ^ 2 * t ^ 1 * v ^ 2 + ((1169885299965883814340099 : ℝ) / 335544320000000000000000) * s ^ 1 * u ^ 2 * t ^ 2 * v ^ 1 + ((4924589589712803120222717 : ℝ) / 26843545600000000000000000) * s ^ 1 * u ^ 2 * t ^ 3 * v ^ 0 + ((2614072947159613262179923 : ℝ) / 1677721600000000000000000) * s ^ 2 * u ^ 1 * t ^ 0 * v ^ 3 + ((1169885299965883814340099 : ℝ) / 335544320000000000000000) * s ^ 2 * u ^ 1 * t ^ 1 * v ^ 2 + ((477489038454099358247654613 : ℝ) / 214748364800000000000000000) * s ^ 2 * u ^ 1 * t ^ 2 * v ^ 1 + ((2117054154936813655503919779 : ℝ) / 6871947673600000000000000000) * s ^ 2 * u ^ 1 * t ^ 3 * v ^ 0 + ((4924589589712803120222717 : ℝ) / 26843545600000000000000000) * s ^ 3 * u ^ 0 * t ^ 1 * v ^ 2 + ((2117054154936813655503919779 : ℝ) / 6871947673600000000000000000) * s ^ 3 * u ^ 0 * t ^ 2 * v ^ 1 + ((28072738366531548375311937189 : ℝ) / 219902325555200000000000000000) * s ^ 3 * u ^ 0 * t ^ 3 * v ^ 0 := by
    intro s u t v hs hu ht hv; positivity
  set s := x / ((45 : ℝ) / 64) with hs_def
  set t := y / ((45 : ℝ) / 64) with ht_def
  have hxs : x = ((45 : ℝ) / 64) * s := by rw [hs_def]; field_simp
  have hyt : y = ((45 : ℝ) / 64) * t := by rw [ht_def]; field_simp
  have hs0 : 0 ≤ s := by rw [hs_def]; positivity
  have ht0 : 0 ≤ t := by rw [ht_def]; positivity
  have hs1 : 0 ≤ 1 - s := by rw [hs_def, sub_nonneg, div_le_one (by norm_num)]; exact hx1
  have ht1 : 0 ≤ 1 - t := by rw [ht_def, sub_nonneg, div_le_one (by norm_num)]; exact hy1
  have hk := key s (1 - s) t (1 - t) hs0 hs1 ht0 ht1
  have hmin : (0 : ℝ) < ((4652778828628843621308587 : ℝ) / 8388608000000000000000000) := by norm_num
  have expand : (1 + ((1985281 : ℝ) / 4000000) * (1 - (((45 : ℝ) / 64) * s)) * (1 - (((45 : ℝ) / 64) * t))) * (1 + ((1985281 : ℝ) / 4000000) * (1 - 2 * (((45 : ℝ) / 64) * s)) * (1 - (((45 : ℝ) / 64) * t))) * (1 + ((1985281 : ℝ) / 4000000) * (1 - (((45 : ℝ) / 64) * s)) * (1 - 2 * (((45 : ℝ) / 64) * t))) - ((1985281 : ℝ) / 4000000) * (1 - (((45 : ℝ) / 64) * s) * (((45 : ℝ) / 64) * t) * (1 + ((1985281 : ℝ) / 4000000) * (1 - (((45 : ℝ) / 64) * s)) * (1 - (((45 : ℝ) / 64) * t))))
      = ((4652778828628843621308587 : ℝ) / 8388608000000000000000000) + (((3857497801154501347392273 : ℝ) / 1677721600000000000000000) * s ^ 0 * (1 - s) ^ 3 * t ^ 0 * (1 - t) ^ 3 + ((6328966161167130897649971 : ℝ) / 1677721600000000000000000) * s ^ 0 * (1 - s) ^ 3 * t ^ 1 * (1 - t) ^ 2 + ((2614072947159613262179923 : ℝ) / 1677721600000000000000000) * s ^ 0 * (1 - s) ^ 3 * t ^ 2 * (1 - t) ^ 1 + ((6328966161167130897649971 : ℝ) / 1677721600000000000000000) * s ^ 1 * (1 - s) ^ 2 * t ^ 0 * (1 - t) ^ 3 + ((11843867451549440328351129 : ℝ) / 1677721600000000000000000) * s ^ 1 * (1 - s) ^ 2 * t ^ 1 * (1 - t) ^ 2 + ((1169885299965883814340099 : ℝ) / 335544320000000000000000) * s ^ 1 * (1 - s) ^ 2 * t ^ 2 * (1 - t) ^ 1 + ((4924589589712803120222717 : ℝ) / 26843545600000000000000000) * s ^ 1 * (1 - s) ^ 2 * t ^ 3 * (1 - t) ^ 0 + ((2614072947159613262179923 : ℝ) / 1677721600000000000000000) * s ^ 2 * (1 - s) ^ 1 * t ^ 0 * (1 - t) ^ 3 + ((1169885299965883814340099 : ℝ) / 335544320000000000000000) * s ^ 2 * (1 - s) ^ 1 * t ^ 1 * (1 - t) ^ 2 + ((477489038454099358247654613 : ℝ) / 214748364800000000000000000) * s ^ 2 * (1 - s) ^ 1 * t ^ 2 * (1 - t) ^ 1 + ((2117054154936813655503919779 : ℝ) / 6871947673600000000000000000) * s ^ 2 * (1 - s) ^ 1 * t ^ 3 * (1 - t) ^ 0 + ((4924589589712803120222717 : ℝ) / 26843545600000000000000000) * s ^ 3 * (1 - s) ^ 0 * t ^ 1 * (1 - t) ^ 2 + ((2117054154936813655503919779 : ℝ) / 6871947673600000000000000000) * s ^ 3 * (1 - s) ^ 0 * t ^ 2 * (1 - t) ^ 1 + ((28072738366531548375311937189 : ℝ) / 219902325555200000000000000000) * s ^ 3 * (1 - s) ^ 0 * t ^ 3 * (1 - t) ^ 0) := by ring
  rw [hxs, hyt, expand]
  linarith

end UnionClosed
#print axioms UnionClosed.certificate_implies_criterion
#print axioms UnionClosed.product_method_ceiling
#print axioms UnionClosed.propA2_WUV_ge_one_sub_r
#print axioms UnionClosed.propA4_bernstein
