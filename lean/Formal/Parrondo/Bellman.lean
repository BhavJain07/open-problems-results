/-
Parrondo atlas, target (a): the Bellman-certificate lemma (pure linear algebra).

Setting: a finite state type `ι`, an action type `α`, for each action a matrix `P a`
(row-stochastic, nonnegative) and a reward vector `r a`.  A *certificate* is a gain `g` and a
nonempty finite family of vectors `C : Fin (m+1) → ι → 𝕜` such that, for every action `a` and
every `j`, the vector `r a + P a *ᵥ C j - g • 1` is dominated componentwise by a convex
combination of the `C k` (this is exactly inequality (eq:dom) of the paper).

Conclusion: with `h π = max_j π ⬝ᵥ C j` and the belief trajectory `π_{t+1} = π_t ᵥ* P (s t)`,
for every action sequence `s` and every probability vector `π₀`,
  `∑_{t<T} π_t ⬝ᵥ r (s t) ≤ T g + h π₀ - h π_T`.
We also prove the cycle (equality) version used to show the bound is attained.
-/
import Mathlib

open Finset Matrix

namespace Parrondo

section Defs

variable {𝕜 : Type*} [CommRing 𝕜] {ι : Type*} [Fintype ι] {α : Type*}

/-- Belief (distribution) trajectory driven by an action sequence: `π_{t+1} = π_t P_{s_t}`. -/
def traj (P : α → Matrix ι ι 𝕜) (s : ℕ → α) (π₀ : ι → 𝕜) : ℕ → ι → 𝕜
  | 0 => π₀
  | t + 1 => traj P s π₀ t ᵥ* P (s t)

@[simp] lemma traj_zero (P : α → Matrix ι ι 𝕜) (s : ℕ → α) (π₀ : ι → 𝕜) :
    traj P s π₀ 0 = π₀ := rfl

@[simp] lemma traj_succ (P : α → Matrix ι ι 𝕜) (s : ℕ → α) (π₀ : ι → 𝕜) (t : ℕ) :
    traj P s π₀ (t + 1) = traj P s π₀ t ᵥ* P (s t) := rfl

end Defs

variable {𝕜 : Type*} [Field 𝕜] [LinearOrder 𝕜] [IsStrictOrderedRing 𝕜]
variable {ι : Type*} [Fintype ι] {α : Type*} {m : ℕ}

/-- `π` is a probability vector. -/
def IsProb (π : ι → 𝕜) : Prop := (∀ i, 0 ≤ π i) ∧ ∑ i, π i = 1

/-- `P` is a (row-)stochastic matrix. -/
def IsStochastic (P : Matrix ι ι 𝕜) : Prop := (∀ i j, 0 ≤ P i j) ∧ ∀ i, ∑ j, P i j = 1

/-- The piecewise-linear relative value function `h π = max_j π ⬝ᵥ C j`. -/
def hval (C : Fin (m + 1) → ι → 𝕜) (π : ι → 𝕜) : 𝕜 :=
  univ.sup' univ_nonempty (fun j => π ⬝ᵥ C j)

/-- The certificate condition (paper, eq. (dom)): for every action `a` and every `C j` there are
convex weights `lam` with `r a + P a *ᵥ C j - g ≤ ∑_k lam k • C k` componentwise. -/
def Dominates (P : α → Matrix ι ι 𝕜) (r : α → ι → 𝕜) (g : 𝕜) (C : Fin (m + 1) → ι → 𝕜) :
    Prop :=
  ∀ a j, ∃ lam : Fin (m + 1) → 𝕜, (∀ k, 0 ≤ lam k) ∧ ∑ k, lam k = 1 ∧
    ∀ i, r a i + (P a *ᵥ C j) i - g ≤ ∑ k, lam k * C k i

lemma IsProb.vecMul {π : ι → 𝕜} {P : Matrix ι ι 𝕜} (hπ : IsProb π) (hP : IsStochastic P) :
    IsProb (π ᵥ* P) := by
  refine ⟨fun j => ?_, ?_⟩
  · simp only [Matrix.vecMul, dotProduct]
    exact sum_nonneg fun i _ => mul_nonneg (hπ.1 i) (hP.1 i j)
  · simp only [Matrix.vecMul, dotProduct]
    rw [Finset.sum_comm]
    simp only [← Finset.mul_sum, hP.2, mul_one, hπ.2]

lemma traj_isProb {P : α → Matrix ι ι 𝕜} (hP : ∀ a, IsStochastic (P a)) (s : ℕ → α)
    {π₀ : ι → 𝕜} (h₀ : IsProb π₀) : ∀ t, IsProb (traj P s π₀ t)
  | 0 => h₀
  | t + 1 => (traj_isProb hP s h₀ t).vecMul (hP (s t))

omit [IsStrictOrderedRing 𝕜] in
/-- `π ⬝ᵥ (v - g) = π ⬝ᵥ v - g` for a probability vector. -/
lemma IsProb.dot_sub_const {π : ι → 𝕜} (hπ : IsProb π) (v : ι → 𝕜) (g : 𝕜) :
    ∑ i, π i * (v i - g) = π ⬝ᵥ v - g := by
  simp only [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hπ.2, one_mul, dotProduct]

lemma IsProb.dot_le {π : ι → 𝕜} (hπ : IsProb π) {v : ι → 𝕜} {U : 𝕜} (hv : ∀ i, v i ≤ U) :
    π ⬝ᵥ v ≤ U := by
  calc π ⬝ᵥ v = ∑ i, π i * v i := rfl
    _ ≤ ∑ i, π i * U := sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hv i) (hπ.1 i)
    _ = U := by rw [← Finset.sum_mul, hπ.2, one_mul]

lemma IsProb.le_dot {π : ι → 𝕜} (hπ : IsProb π) {v : ι → 𝕜} {L : 𝕜} (hv : ∀ i, L ≤ v i) :
    L ≤ π ⬝ᵥ v := by
  calc L = ∑ i, π i * L := by rw [← Finset.sum_mul, hπ.2, one_mul]
    _ ≤ ∑ i, π i * v i := sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hv i) (hπ.1 i)
    _ = π ⬝ᵥ v := rfl

/-- One Bellman step on the simplex: `π ⬝ r_a + h(π P_a) ≤ g + h(π)`. -/
theorem bellman_step {P : α → Matrix ι ι 𝕜} {r : α → ι → 𝕜} {g : 𝕜}
    {C : Fin (m + 1) → ι → 𝕜} (hC : Dominates P r g C) {π : ι → 𝕜} (hπ : IsProb π) (a : α) :
    π ⬝ᵥ r a + hval C (π ᵥ* P a) ≤ g + hval C π := by
  obtain ⟨j, -, hj⟩ := exists_mem_eq_sup' (univ_nonempty (α := Fin (m + 1)))
    (fun j => (π ᵥ* P a) ⬝ᵥ C j)
  obtain ⟨lam, hl0, hl1, hdom⟩ := hC a j
  have hjv : hval C (π ᵥ* P a) = π ⬝ᵥ (P a *ᵥ C j) := by
    rw [hval, hj, dotProduct_mulVec]
  have h1 : π ⬝ᵥ r a + π ⬝ᵥ (P a *ᵥ C j) - g ≤ ∑ k, lam k * (π ⬝ᵥ C k) := by
    calc π ⬝ᵥ r a + π ⬝ᵥ (P a *ᵥ C j) - g
        = ∑ i, π i * ((r a i + (P a *ᵥ C j) i) - g) := by
          rw [hπ.dot_sub_const]; simp only [dotProduct, mul_add, Finset.sum_add_distrib]
      _ ≤ ∑ i, π i * ∑ k, lam k * C k i :=
          sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (hdom i) (hπ.1 i)
      _ = ∑ k, lam k * (π ⬝ᵥ C k) := by
          simp only [dotProduct, Finset.mul_sum]
          rw [Finset.sum_comm]
          refine sum_congr rfl fun k _ => sum_congr rfl fun i _ => by ring
  have h2 : ∑ k, lam k * (π ⬝ᵥ C k) ≤ ∑ k, lam k * hval C π :=
    sum_le_sum fun k _ => mul_le_mul_of_nonneg_left
      (le_sup' (fun j => π ⬝ᵥ C j) (mem_univ k)) (hl0 k)
  rw [← Finset.sum_mul, hl1, one_mul] at h2
  rw [hjv]
  linarith

/-- **Bellman-certificate lemma** (paper, Lemma `lem:cert`): telescoped bound along any action
sequence, from any initial probability vector. -/
theorem bellman_telescope {P : α → Matrix ι ι 𝕜} {r : α → ι → 𝕜} {g : 𝕜}
    {C : Fin (m + 1) → ι → 𝕜} (hC : Dominates P r g C) (hP : ∀ a, IsStochastic (P a))
    (s : ℕ → α) {π₀ : ι → 𝕜} (h₀ : IsProb π₀) (T : ℕ) :
    ∑ t ∈ range T, traj P s π₀ t ⬝ᵥ r (s t) ≤ T * g + hval C π₀ - hval C (traj P s π₀ T) := by
  induction T with
  | zero => simp
  | succ T ih =>
    have hstep := bellman_step hC (traj_isProb hP s h₀ T) (s T)
    rw [sum_range_succ, traj_succ]
    push_cast
    linarith

/-- Upper/lower bounds for `h` on the simplex. -/
lemma hval_le {C : Fin (m + 1) → ι → 𝕜} {U : 𝕜} (hU : ∀ j i, C j i ≤ U) {π : ι → 𝕜}
    (hπ : IsProb π) : hval C π ≤ U :=
  sup'_le _ _ fun j _ => hπ.dot_le (hU j)

lemma le_hval {C : Fin (m + 1) → ι → 𝕜} {L : 𝕜} (j : Fin (m + 1)) (hL : ∀ i, L ≤ C j i)
    {π : ι → 𝕜} (hπ : IsProb π) : L ≤ hval C π :=
  (hπ.le_dot hL).trans (le_sup' (fun j => π ⬝ᵥ C j) (mem_univ j))

/-- Bellman bound with an explicit oscillation constant `U - L`. -/
theorem bellman_bound {P : α → Matrix ι ι 𝕜} {r : α → ι → 𝕜} {g : 𝕜}
    {C : Fin (m + 1) → ι → 𝕜} (hC : Dominates P r g C) (hP : ∀ a, IsStochastic (P a))
    {U L : 𝕜} (hU : ∀ j i, C j i ≤ U) (j₀ : Fin (m + 1)) (hL : ∀ i, L ≤ C j₀ i)
    (s : ℕ → α) {π₀ : ι → 𝕜} (h₀ : IsProb π₀) (T : ℕ) :
    ∑ t ∈ range T, traj P s π₀ t ⬝ᵥ r (s t) ≤ T * g + (U - L) := by
  have h1 := bellman_telescope hC hP s h₀ T
  have h2 := hval_le hU h₀
  have h3 := le_hval j₀ hL (traj_isProb hP s h₀ T)
  linarith

/-- **Cycle identity version.** If vectors `d t` satisfy `d t = r (s t) + P (s t) *ᵥ d (t+1) - g`
along the sequence `s` (e.g. `d t = c_{t mod L}` for an `L`-periodic `s`), the gain is exactly
`T g + π₀ ⬝ d 0 - π_T ⬝ d T`. -/
theorem cycle_telescope {P : α → Matrix ι ι 𝕜} {r : α → ι → 𝕜} {g : 𝕜}
    (hP : ∀ a, IsStochastic (P a)) (s : ℕ → α) (d : ℕ → ι → 𝕜)
    (hd : ∀ t i, d t i = r (s t) i + (P (s t) *ᵥ d (t + 1)) i - g)
    {π₀ : ι → 𝕜} (h₀ : IsProb π₀) (T : ℕ) :
    ∑ t ∈ range T, traj P s π₀ t ⬝ᵥ r (s t) =
      T * g + π₀ ⬝ᵥ d 0 - traj P s π₀ T ⬝ᵥ d T := by
  induction T with
  | zero => simp
  | succ T ih =>
    have hπ := traj_isProb hP s h₀ T
    have key : traj P s π₀ T ⬝ᵥ d T =
        traj P s π₀ T ⬝ᵥ r (s T) + traj P s π₀ (T + 1) ⬝ᵥ d (T + 1) - g := by
      have : traj P s π₀ T ⬝ᵥ d T =
          ∑ i, traj P s π₀ T i * ((r (s T) i + (P (s T) *ᵥ d (T + 1)) i) - g) := by
        simp only [dotProduct]; exact sum_congr rfl fun i _ => by rw [hd T i]
      rw [this, hπ.dot_sub_const, traj_succ, ← dotProduct_mulVec]
      simp only [dotProduct, mul_add, Finset.sum_add_distrib]
    rw [sum_range_succ, ih]
    push_cast
    linarith

end Parrondo
