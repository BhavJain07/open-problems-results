/-
Parrondo atlas, target (b): the open-loop reduction.

What is modelled.  Capital-dependent games on the integers: in game `a`, from capital `x` the
player wins one unit with probability `W a (x mod M)` and loses one unit otherwise.  A
deterministic game sequence `s : ℕ → α` is fixed in advance (open loop).  The process up to time
`T` is described exactly by its finite path space: an outcome path is `ω : Fin T → Bool`
(`true` = win at step `u`), the capital along the path is `capital x₀ ω t`, and the probability
of the path is the product of the one-step transition probabilities, `pathProb`.  The expected
gain is the finite sum `expectedGain = ∑_ω P(ω) (X_T(ω) - x₀)`.

Theorems.
* `marginal_eq` : the law of `X_T mod M` under `pathProb` is the belief vector
  `dist T = π₀ P_{s 0} ⋯ P_{s (T-1)}` (with `π₀ = δ_{x₀ mod M}` and `P` the ring-walk matrices).
* `expectedGain_eq` : `E[X_T - X_0] = ∑_{t<T} π_t ⬝ r_{s t}` with `r_a(i) = 2 W a i - 1`.
* `dist_isProb` : for win probabilities in `[0,1]`, every `π_t` is a probability vector.
-/
import Formal.Parrondo.Bellman

open Finset Matrix

namespace Parrondo

section Ring

variable {𝕜 : Type*} [CommRing 𝕜] {M : ℕ} [NeZero M] {α : Type*}

/-- Ring-walk transition matrix on `ZMod M`: `i → i+1` w.p. `w i`, `i → i-1` w.p. `1 - w i`. -/
def ringP (w : ZMod M → 𝕜) : Matrix (ZMod M) (ZMod M) 𝕜 := fun i j =>
  (if j = i + 1 then w i else 0) + (if j = i - 1 then 1 - w i else 0)

/-- Expected one-step gain in residue class `i`: `2 w i - 1`. -/
def ringR (w : ZMod M → 𝕜) : ZMod M → 𝕜 := fun i => 2 * w i - 1

/-- One step of capital: `+1` on a win, `-1` on a loss. -/
def stepZ (b : Bool) : ℤ := if b then 1 else -1

/-- Capital at time `t` along the outcome path `ω`, starting from `x₀`. -/
def capital (x₀ : ℤ) {T : ℕ} (ω : Fin T → Bool) (t : ℕ) : ℤ :=
  x₀ + ∑ u : Fin T, if (u : ℕ) < t then stepZ (ω u) else 0

/-- Probability of outcome `b` in a game with win probabilities `w`, from residue class `i`. -/
def trans (w : ZMod M → 𝕜) (i : ZMod M) (b : Bool) : 𝕜 := if b then w i else 1 - w i

/-- Probability of the outcome path `ω` when game `s u` is played at step `u`. -/
def pathProb (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) {T : ℕ} (ω : Fin T → Bool) : 𝕜 :=
  ∏ u : Fin T, trans (W (s u)) ((capital x₀ ω u : ℤ) : ZMod M) (ω u)

/-- Expected gain `E[X_T - X_0]` after `T` games of the sequence `s`, from capital `x₀`. -/
def expectedGain (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) (T : ℕ) : 𝕜 :=
  ∑ ω : Fin T → Bool, pathProb W s x₀ ω * ((capital x₀ ω T - x₀ : ℤ) : 𝕜)

/-- The belief (law of capital mod `M`) recursion: `π₀ = δ_{x₀}`, `π_{t+1} = π_t P_{s t}`. -/
def dist (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) : ℕ → ZMod M → 𝕜 :=
  traj (fun a => ringP (W a)) s (Pi.single ((x₀ : ℤ) : ZMod M) 1)

lemma ringP_mulVec (w : ZMod M → 𝕜) (f : ZMod M → 𝕜) (i : ZMod M) :
    (ringP w *ᵥ f) i = w i * f (i + 1) + (1 - w i) * f (i - 1) := by
  simp [ringP, mulVec, dotProduct, add_mul, Finset.sum_add_distrib, ite_mul]

lemma sum_trans_mul (w : ZMod M → 𝕜) (f : ZMod M → 𝕜) (x : ℤ) :
    ∑ b : Bool, trans w (x : ZMod M) b * f (((x + stepZ b : ℤ)) : ZMod M) =
      (ringP w *ᵥ f) (x : ZMod M) := by
  rw [ringP_mulVec]
  simp [trans, stepZ, sub_eq_add_neg, add_comm]

lemma capital_snoc_le {x₀ : ℤ} {T : ℕ} (ω : Fin T → Bool) (b : Bool) {t : ℕ} (ht : t ≤ T) :
    capital x₀ (Fin.snoc ω b : Fin (T + 1) → Bool) t = capital x₀ ω t := by
  simp only [capital, Fin.sum_univ_castSucc, Fin.snoc_castSucc, Fin.val_castSucc, Fin.snoc_last,
    Fin.val_last]
  have : ¬ T < t := by omega
  simp [this]

lemma capital_full {x₀ : ℤ} {T : ℕ} (ω : Fin T → Bool) :
    capital x₀ ω T = x₀ + ∑ u : Fin T, stepZ (ω u) := by
  simp [capital, Fin.is_lt]

lemma capital_snoc_succ {x₀ : ℤ} {T : ℕ} (ω : Fin T → Bool) (b : Bool) :
    capital x₀ (Fin.snoc ω b : Fin (T + 1) → Bool) (T + 1) = capital x₀ ω T + stepZ b := by
  rw [capital_full, capital_full, Fin.sum_univ_castSucc]
  simp [Fin.snoc_castSucc, Fin.snoc_last]
  ring

omit [NeZero M] in
lemma pathProb_snoc (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) {T : ℕ} (ω : Fin T → Bool)
    (b : Bool) :
    pathProb W s x₀ (Fin.snoc ω b : Fin (T + 1) → Bool) =
      pathProb W s x₀ ω * trans (W (s T)) ((capital x₀ ω T : ℤ) : ZMod M) b := by
  rw [pathProb, Fin.prod_univ_castSucc, pathProb]
  congr 1
  · refine prod_congr rfl fun u _ => ?_
    rw [Fin.snoc_castSucc, Fin.val_castSucc, capital_snoc_le ω b u.isLt.le]
  · rw [Fin.snoc_last, Fin.val_last, capital_snoc_le ω b le_rfl]

lemma sum_paths_succ {T : ℕ} (G : (Fin (T + 1) → Bool) → 𝕜) :
    ∑ ω, G ω = ∑ ω : Fin T → Bool, ∑ b : Bool, G (Fin.snoc ω b) := by
  rw [← (Fin.snocEquiv (fun _ => Bool)).sum_comp, Fintype.sum_prod_type, Finset.sum_comm]
  simp [Fin.snocEquiv_apply]

/-- The law of `X_T mod M` is the belief vector `dist T`: for every test function `f`,
`∑_ω P(ω) f(X_T(ω) mod M) = π_T ⬝ f`. -/
theorem marginal_eq (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) (T : ℕ) (f : ZMod M → 𝕜) :
    ∑ ω : Fin T → Bool, pathProb W s x₀ ω * f ((capital x₀ ω T : ℤ) : ZMod M) =
      dist W s x₀ T ⬝ᵥ f := by
  induction T generalizing f with
  | zero =>
    simp [pathProb, capital, dist]
  | succ T ih =>
    rw [sum_paths_succ]
    have : ∀ ω : Fin T → Bool, ∑ b : Bool, pathProb W s x₀ (Fin.snoc ω b : Fin (T + 1) → Bool) *
        f ((capital x₀ (Fin.snoc ω b : Fin (T + 1) → Bool) (T + 1) : ℤ) : ZMod M) =
        pathProb W s x₀ ω * (ringP (W (s T)) *ᵥ f) ((capital x₀ ω T : ℤ) : ZMod M) := by
      intro ω
      rw [← sum_trans_mul, Finset.mul_sum]
      refine sum_congr rfl fun b _ => ?_
      rw [pathProb_snoc, capital_snoc_succ, mul_assoc]
    simp only [this, ih, dist, traj_succ, dotProduct_mulVec]

/-- `dist T i` is the probability that `X_T ≡ i (mod M)`. -/
theorem dist_eq_prob (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) (T : ℕ) (i : ZMod M) :
    dist W s x₀ T i = ∑ ω : Fin T → Bool,
      pathProb W s x₀ ω * (if ((capital x₀ ω T : ℤ) : ZMod M) = i then 1 else 0) := by
  rw [marginal_eq W s x₀ T (fun j => if j = i then (1 : 𝕜) else 0)]
  simp [dotProduct]

/-- **Open-loop reduction**: `E[X_T - X_0] = ∑_{t<T} π_t ⬝ r_{s t}`. -/
theorem expectedGain_eq (W : α → ZMod M → 𝕜) (s : ℕ → α) (x₀ : ℤ) (T : ℕ) :
    expectedGain W s x₀ T = ∑ t ∈ range T, dist W s x₀ t ⬝ᵥ ringR (W (s t)) := by
  induction T with
  | zero => simp [expectedGain, capital]
  | succ T ih =>
    rw [sum_range_succ, ← ih, ← marginal_eq, expectedGain, sum_paths_succ, expectedGain,
      ← Finset.sum_add_distrib]
    refine sum_congr rfl fun ω _ => ?_
    simp only [pathProb_snoc, capital_snoc_succ, Fintype.sum_bool, trans, stepZ, ringR]
    simp only [ite_true, ite_false, Bool.false_eq_true]
    push_cast
    ring

end Ring

section Ordered

variable {𝕜 : Type*} [Field 𝕜] [LinearOrder 𝕜] [IsStrictOrderedRing 𝕜] {M : ℕ} [NeZero M]
  {α : Type*}

lemma ringP_isStochastic {w : ZMod M → 𝕜} (h0 : ∀ i, 0 ≤ w i) (h1 : ∀ i, w i ≤ 1) :
    IsStochastic (ringP w) := by
  refine ⟨fun i j => ?_, fun i => ?_⟩
  · have := h0 i; have := h1 i
    simp only [ringP]
    split_ifs <;> linarith
  · simp [ringP, Finset.sum_add_distrib]

theorem dist_isProb {W : α → ZMod M → 𝕜} (h0 : ∀ a i, 0 ≤ W a i) (h1 : ∀ a i, W a i ≤ 1)
    (s : ℕ → α) (x₀ : ℤ) (t : ℕ) : IsProb (dist W s x₀ t) := by
  refine traj_isProb (fun a => ringP_isStochastic (h0 a) (h1 a)) s ⟨fun i => ?_, ?_⟩ t
  · by_cases h : i = ((x₀ : ℤ) : ZMod M) <;> simp [h]
  · simp

end Ordered

end Parrondo
