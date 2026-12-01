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
import Mathlib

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
