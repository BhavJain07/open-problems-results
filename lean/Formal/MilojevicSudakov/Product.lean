/-
Milojević–Sudakov conjecture (arXiv:2606.30287, Conjecture 1):
for positive weights `w` summing to one and i.i.d. Bernoulli(p) coordinates,
`P[∑ wᵢ vᵢ ≥ p] ≥ p` for every `0 ≤ p ≤ 1/3`.

This file proves, for finitely many weights, the structural results of
`open-problems/milojevic-sudakov/WRITEUP.md`:
* `holds_mul`     : the set of good `p` is closed under multiplication (thinning coupling);
* `holds_half`    : `p = 1/2` is good (complement symmetry);
* `holds_of_approx` : the set of good `p` is closed under limits from the left;
* `holds_of_sixth_third` : the conjecture on `(1/6, 1/3]` implies it on `[0, 1/3]`;
* `holds_of_dense` : a dense set of good `p` in `(1/6, 1/3]` implies the full conjecture.

The probability is written as the finite sum `bmeas U p f = ∑_{S ⊆ U} f S p^|S| (1-p)^|U \ S|`.
-/
import Mathlib

namespace MilojevicSudakov

open Finset

section General

variable {α : Type*} [DecidableEq α]

/-- `bmeas U p f = E f(S)` where the random set `S ⊆ U` contains each element independently with
probability `p`. -/
noncomputable def bmeas (U : Finset α) (p : ℝ) (f : Finset α → ℝ) : ℝ :=
  ∑ S ∈ U.powerset, f S * (p ^ S.card * (1 - p) ^ (U \ S).card)

lemma bmeas_empty (p : ℝ) (f : Finset α → ℝ) : bmeas (∅ : Finset α) p f = f ∅ := by
  simp [bmeas]

lemma bmeas_insert {U : Finset α} {a : α} (ha : a ∉ U) (p : ℝ) (f : Finset α → ℝ) :
    bmeas (insert a U) p f = (1 - p) * bmeas U p f + p * bmeas U p (fun S => f (insert a S)) := by
  unfold bmeas
  rw [sum_powerset_insert ha, mul_sum, mul_sum]
  congr 1
  · apply sum_congr rfl
    intro S hS
    have haS : a ∉ S := fun h => ha (mem_powerset.1 hS h)
    have h1 : a ∉ U \ S := fun h => ha (mem_sdiff.1 h).1
    rw [insert_sdiff_of_notMem _ haS, card_insert_of_notMem h1]
    ring
  · apply sum_congr rfl
    intro S hS
    have haS : a ∉ S := fun h => ha (mem_powerset.1 hS h)
    rw [insert_sdiff_insert, sdiff_insert_of_notMem ha, card_insert_of_notMem haS]
    ring

lemma bmeas_congr {U : Finset α} (p : ℝ) {f g : Finset α → ℝ} (h : ∀ S ⊆ U, f S = g S) :
    bmeas U p f = bmeas U p g := by
  unfold bmeas
  exact sum_congr rfl (fun S hS => by rw [h S (mem_powerset.1 hS)])

lemma bmeas_mono {U : Finset α} {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1) {f g : Finset α → ℝ}
    (h : ∀ S ⊆ U, f S ≤ g S) : bmeas U p f ≤ bmeas U p g := by
  unfold bmeas
  apply sum_le_sum
  intro S hS
  have : 0 ≤ p ^ S.card * (1 - p) ^ (U \ S).card := by
    have : 0 ≤ 1 - p := by linarith
    positivity
  exact mul_le_mul_of_nonneg_right (h S (mem_powerset.1 hS)) this

lemma bmeas_nonneg {U : Finset α} {p : ℝ} (hp0 : 0 ≤ p) (hp1 : p ≤ 1) {f : Finset α → ℝ}
    (h : ∀ S ⊆ U, 0 ≤ f S) : 0 ≤ bmeas U p f := by
  unfold bmeas
  apply sum_nonneg
  intro S hS
  have : 0 ≤ 1 - p := by linarith
  have := h S (mem_powerset.1 hS)
  positivity

lemma bmeas_linear (U : Finset α) (p c d : ℝ) (f g : Finset α → ℝ) :
    bmeas U p (fun S => c * f S + d * g S) = c * bmeas U p f + d * bmeas U p g := by
  unfold bmeas
  rw [mul_sum, mul_sum, ← sum_add_distrib]
  exact sum_congr rfl (fun S _ => by ring)

lemma bmeas_const_mul (U : Finset α) (p c : ℝ) (f : Finset α → ℝ) :
    bmeas U p (fun S => c * f S) = c * bmeas U p f := by
  unfold bmeas
  rw [mul_sum]
  exact sum_congr rfl (fun S _ => by ring)

lemma bmeas_const (U : Finset α) (p c : ℝ) : bmeas U p (fun _ => c) = c := by
  induction U using Finset.induction_on with
  | empty => simp [bmeas]
  | insert a U ha ih =>
    rw [bmeas_insert ha, ih]; ring

/-- Thinning identity: a Bernoulli(`q r`) random subset is a Bernoulli(`q`) random subset of a
Bernoulli(`r`) random subset. -/
theorem bmeas_thin (U : Finset α) (q r : ℝ) (f : Finset α → ℝ) :
    bmeas U (q * r) f = bmeas U r (fun T => bmeas T q f) := by
  induction U using Finset.induction_on generalizing f with
  | empty => simp [bmeas]
  | insert a U ha ih =>
    rw [bmeas_insert ha, bmeas_insert ha, ih f, ih (fun S => f (insert a S))]
    have hc : bmeas U r (fun T => bmeas (insert a T) q f) =
        bmeas U r (fun T => (1 - q) * bmeas T q f + q * bmeas T q (fun S => f (insert a S))) := by
      apply bmeas_congr
      intro T hT
      exact bmeas_insert (fun h => ha (hT h)) q f
    rw [hc, bmeas_linear]
    ring

/-- Bernoulli measure of a monotone function is monotone in `p`. -/
theorem bmeas_mono_p {U : Finset α} {q p : ℝ} (hq : 0 ≤ q) (hqp : q ≤ p) (hp1 : p ≤ 1)
    {f : Finset α → ℝ} (hf : ∀ S T, S ⊆ T → T ⊆ U → f S ≤ f T) : bmeas U q f ≤ bmeas U p f := by
  rcases eq_or_lt_of_le (hq.trans hqp) with h0 | hp0
  · have : q = p := le_antisymm hqp (h0 ▸ hq)
    rw [this]
  · have hs0 : 0 ≤ q / p := div_nonneg hq hp0.le
    have hs1 : q / p ≤ 1 := (div_le_one hp0).2 hqp
    have hqe : q = q / p * p := by field_simp
    rw [hqe, bmeas_thin]
    apply bmeas_mono hp0.le hp1
    intro T hT
    calc bmeas T (q / p) f ≤ bmeas T (q / p) (fun _ => f T) :=
          bmeas_mono hs0 hs1 (fun S hS => hf S T hS hT)
      _ = f T := bmeas_const T _ _

end General

/-- Indicator of the event `∑_{i∈S} wᵢ ≥ t`. -/
noncomputable def ind (w : ℕ → ℝ) (t : ℝ) (S : Finset ℕ) : ℝ :=
  if t ≤ ∑ i ∈ S, w i then 1 else 0

lemma ind_nonneg (w : ℕ → ℝ) (t : ℝ) (S : Finset ℕ) : 0 ≤ ind w t S := by
  unfold ind; split_ifs <;> norm_num

/-- `Holds p`: Conjecture 1 at the parameter `p`, for every finite positive weight vector
summing to one. -/
def Holds (p : ℝ) : Prop :=
  ∀ (U : Finset ℕ) (w : ℕ → ℝ), (∀ i ∈ U, 0 < w i) → ∑ i ∈ U, w i = 1 → p ≤ bmeas U p (ind w p)

lemma holds_zero : Holds 0 := by
  intro U w _ _
  exact bmeas_nonneg le_rfl zero_le_one (fun S _ => ind_nonneg w 0 S)

/-- **Multiplicativity.** If the conjecture holds at `q` and at `r`, it holds at `q r`. -/
theorem holds_mul {q r : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1) (hr0 : 0 ≤ r) (hr1 : r ≤ 1)
    (hq : Holds q) (hr : Holds r) : Holds (q * r) := by
  intro U w hpos hsum
  have hqr0 : 0 ≤ q * r := mul_nonneg hq0 hr0
  rcases eq_or_lt_of_le hr0 with h0 | hrpos
  · rw [← h0, mul_zero]
    exact bmeas_nonneg le_rfl zero_le_one (fun S _ => ind_nonneg w 0 S)
  rw [bmeas_thin]
  have key : ∀ T ⊆ U, q * ind w r T ≤ bmeas T q (ind w (q * r)) := by
    intro T hTU
    unfold ind
    split_ifs with hT
    · -- the thinned weight vector has total `W ≥ r > 0`; apply `Holds q` to `w / W` on `T`.
      set W := ∑ i ∈ T, w i with hW
      have hWpos : 0 < W := lt_of_lt_of_le hrpos hT
      have h1 := hq T (fun i => w i / W) (fun i hi => div_pos (hpos i (hTU hi)) hWpos)
        (by rw [← sum_div, div_self hWpos.ne'])
      rw [mul_one]
      refine h1.trans (bmeas_mono hq0 hq1 ?_)
      intro S _
      unfold ind
      split_ifs with hS hS'
      · exact le_rfl
      · exfalso; apply hS'
        rw [← sum_div, le_div_iff₀ hWpos] at hS
        nlinarith
      · exact zero_le_one
      · exact le_rfl
    · rw [mul_zero]
      exact bmeas_nonneg hq0 hq1 (fun S _ => ind_nonneg _ _ S)
  calc q * r ≤ q * bmeas U r (ind w r) := mul_le_mul_of_nonneg_left (hr U w hpos hsum) hq0
    _ = bmeas U r (fun T => q * ind w r T) := (bmeas_const_mul U r q _).symm
    _ ≤ bmeas U r (fun T => bmeas T q (ind w (q * r))) := bmeas_mono hr0 hr1 key

/-- **`p = 1/2`.** By complementation `S ↦ U \ S`. -/
theorem holds_half : Holds (1 / 2) := by
  intro U w hpos hsum
  have hb : bmeas U (1 / 2) (ind w (1 / 2)) = (1 / 2) ^ U.card * ∑ S ∈ U.powerset, ind w (1 / 2) S := by
    unfold bmeas
    rw [mul_sum]
    apply sum_congr rfl
    intro S hS
    have hc := card_sdiff_add_card_eq_card (mem_powerset.1 hS)
    rw [show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, ← pow_add,
      show S.card + (U \ S).card = U.card by omega]
    ring
  have hswap : ∑ S ∈ U.powerset, ind w (1 / 2) S = ∑ S ∈ U.powerset, ind w (1 / 2) (U \ S) := by
    apply sum_nbij' (fun S => U \ S) (fun S => U \ S)
    · intro S _; exact mem_powerset.2 sdiff_subset
    · intro S _; exact mem_powerset.2 sdiff_subset
    · intro S hS; exact Finset.sdiff_sdiff_eq_self (mem_powerset.1 hS)
    · intro S hS; exact Finset.sdiff_sdiff_eq_self (mem_powerset.1 hS)
    · intro S hS; rw [Finset.sdiff_sdiff_eq_self (mem_powerset.1 hS)]
  have hpair : ∀ S ∈ U.powerset, 1 ≤ ind w (1 / 2) S + ind w (1 / 2) (U \ S) := by
    intro S hS
    have hsplit := sum_sdiff (f := w) (mem_powerset.1 hS)
    unfold ind
    split_ifs with h1 h2 h2
    · norm_num
    · norm_num
    · norm_num
    · exfalso; rw [not_le] at h1 h2; linarith
  have h2 : (2 : ℝ) ^ U.card ≤ 2 * ∑ S ∈ U.powerset, ind w (1 / 2) S := by
    calc (2 : ℝ) ^ U.card = ∑ S ∈ U.powerset, (1 : ℝ) := by simp [card_powerset]
      _ ≤ ∑ S ∈ U.powerset, (ind w (1 / 2) S + ind w (1 / 2) (U \ S)) := sum_le_sum hpair
      _ = 2 * ∑ S ∈ U.powerset, ind w (1 / 2) S := by rw [sum_add_distrib, ← hswap]; ring
  rw [hb]
  have hpow : (1 / 2 : ℝ) ^ U.card * 2 ^ U.card = 1 := by
    rw [← mul_pow]; norm_num
  have hpos2 : (0 : ℝ) < (1 / 2) ^ U.card := by positivity
  nlinarith


/-! ### Quantitative form: supermultiplicativity of the worst-case probability -/

/-- `HoldsWith p c`: for every finite positive weight vector summing to one,
`P_p[∑ wᵢ vᵢ ≥ p] ≥ c`.  Thus `α(p) ≥ c`, and `Holds p` is `HoldsWith p p`. -/
def HoldsWith (p c : ℝ) : Prop :=
  ∀ (U : Finset ℕ) (w : ℕ → ℝ), (∀ i ∈ U, 0 < w i) → ∑ i ∈ U, w i = 1 → c ≤ bmeas U p (ind w p)

lemma holds_iff_holdsWith (p : ℝ) : Holds p ↔ HoldsWith p p := Iff.rfl

/-- **Supermultiplicativity.** `α(q r) ≥ α(q) α(r)`. -/
theorem holdsWith_mul {q r a b : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1) (hrpos : 0 < r) (hr1 : r ≤ 1)
    (ha : 0 ≤ a) (hq : HoldsWith q a) (hr : HoldsWith r b) : HoldsWith (q * r) (a * b) := by
  intro U w hpos hsum
  rw [bmeas_thin]
  have key : ∀ T ⊆ U, a * ind w r T ≤ bmeas T q (ind w (q * r)) := by
    intro T hTU
    unfold ind
    split_ifs with hT
    · set W := ∑ i ∈ T, w i with hW
      have hWpos : 0 < W := lt_of_lt_of_le hrpos hT
      have h1 := hq T (fun i => w i / W) (fun i hi => div_pos (hpos i (hTU hi)) hWpos)
        (by rw [← sum_div, div_self hWpos.ne'])
      rw [mul_one]
      refine h1.trans (bmeas_mono hq0 hq1 ?_)
      intro S _
      unfold ind
      split_ifs with hS hS'
      · exact le_rfl
      · exfalso; apply hS'
        rw [← sum_div, le_div_iff₀ hWpos] at hS
        nlinarith
      · exact zero_le_one
      · exact le_rfl
    · rw [mul_zero]
      exact bmeas_nonneg hq0 hq1 (fun S _ => ind_nonneg _ _ S)
  calc a * b ≤ a * bmeas U r (ind w r) := mul_le_mul_of_nonneg_left (hr U w hpos hsum) ha
    _ = bmeas U r (fun T => a * ind w r T) := (bmeas_const_mul U r a _).symm
    _ ≤ bmeas U r (fun T => bmeas T q (ind w (q * r))) := bmeas_mono hrpos.le hr1 key

/-- **Ratio reduction (Theorem 4(c)).** A bound `α(p) ≥ c p` on `(1/6, 1/3]` propagates to
all of `(0, 1/3]`. -/
theorem ratio_of_sixth_third {c : ℝ}
    (h : ∀ p : ℝ, 1 / 6 < p → p ≤ 1 / 3 → HoldsWith p (c * p)) :
    ∀ p : ℝ, 0 < p → p ≤ 1 / 3 → HoldsWith p (c * p) := by
  have step : ∀ n : ℕ, ∀ p : ℝ, 1 / (6 * 2 ^ n) < p → p ≤ 1 / 3 → HoldsWith p (c * p) := by
    intro n
    induction n with
    | zero => intro p hp1 hp2; exact h p (by simpa using hp1) hp2
    | succ n ih =>
      intro p hp1 hp2
      by_cases hp : 1 / 6 < p
      · exact h p hp hp2
      · have hp0 : 0 < p := lt_of_le_of_lt (by positivity) hp1
        have h2p : HoldsWith (2 * p) (c * (2 * p)) := ih (2 * p) (by
            rw [pow_succ] at hp1
            have : (0 : ℝ) < 6 * 2 ^ n := by positivity
            rw [div_lt_iff₀ (by positivity)] at hp1
            rw [div_lt_iff₀ this]; nlinarith) (by linarith)
        have := holdsWith_mul (by norm_num) (by norm_num) (by linarith) (by linarith)
          (by norm_num) ((holds_iff_holdsWith _).1 holds_half) h2p
        rwa [show (1 : ℝ) / 2 * (2 * p) = p by ring,
          show (1 : ℝ) / 2 * (c * (2 * p)) = c * p by ring] at this
  intro p hpos hp1
  obtain ⟨n, hn⟩ := exists_pow_lt_of_lt_one (show 0 < 6 * p by linarith) (show (1 : ℝ) / 2 < 1 by norm_num)
  refine step n p ?_ hp1
  rw [div_lt_iff₀ (by positivity)]
  have : (1 / 2 : ℝ) ^ n * 2 ^ n = 1 := by rw [← mul_pow]; norm_num
  nlinarith [pow_pos (show (0 : ℝ) < 2 by norm_num) n]

/-- **Left limits.** If good parameters approach `p` from below, `p` is good. -/
theorem holds_of_approx {p : ℝ} (hp1 : p ≤ 1)
    (h : ∀ ε > 0, ∃ q, p - ε < q ∧ q ≤ p ∧ 0 ≤ q ∧ Holds q) : Holds p := by
  intro U w hpos hsum
  -- δ > 0 separates `p` from every subset sum below `p`
  obtain ⟨δ, hδ, hδS⟩ : ∃ δ > 0, ∀ S ⊆ U, ∑ i ∈ S, w i < p → ∑ i ∈ S, w i ≤ p - δ := by
    set L := U.powerset.filter (fun S => ∑ i ∈ S, w i < p)
    rcases L.eq_empty_or_nonempty with hL | hL
    · refine ⟨1, one_pos, fun S hS hlt => ?_⟩
      exfalso
      have : S ∈ L := mem_filter.2 ⟨mem_powerset.2 hS, hlt⟩
      rw [hL] at this; simp at this
    · obtain ⟨S0, hS0, hmin⟩ := L.exists_min_image (fun S => p - ∑ i ∈ S, w i) hL
      refine ⟨p - ∑ i ∈ S0, w i, by linarith [(mem_filter.1 hS0).2], fun S hS hlt => ?_⟩
      have := hmin S (mem_filter.2 ⟨mem_powerset.2 hS, hlt⟩)
      linarith
  apply le_of_forall_pos_lt_add
  intro ε hε
  obtain ⟨q, hq1, hq2, hq0, hq⟩ := h (min ε δ) (lt_min hε hδ)
  have hfeq : ∀ S ⊆ U, ind w p S = ind w q S := by
    intro S hS
    unfold ind
    by_cases hpS : p ≤ ∑ i ∈ S, w i
    · rw [ite_eq_left_iff.2 (fun h => absurd hpS h), ite_eq_left_iff.2 (fun h => absurd (hq2.trans hpS) h)]
    · rw [ite_eq_right_iff.2 (fun h => absurd h hpS), ite_eq_right_iff.2]
      have := hδS S hS (lt_of_not_ge hpS)
      have : min ε δ ≤ δ := min_le_right _ _
      intro hc; linarith
  have hmono : ∀ S T, S ⊆ T → T ⊆ U → ind w q S ≤ ind w q T := by
    intro S T hST hTU
    unfold ind
    have : ∑ i ∈ S, w i ≤ ∑ i ∈ T, w i :=
      sum_le_sum_of_subset_of_nonneg hST (fun i hi _ => (hpos i (hTU hi)).le)
    split_ifs with h1 h2
    · exact le_rfl
    · exfalso; rw [not_le] at h2; linarith
    · norm_num
    · exact le_rfl
  have hmin : min ε δ ≤ ε := min_le_left _ _
  calc p < q + ε := by linarith
    _ ≤ bmeas U q (ind w q) + ε := by linarith [hq U w hpos hsum]
    _ ≤ bmeas U p (ind w q) + ε := by linarith [bmeas_mono_p hq0 hq2 hp1 hmono]
    _ = bmeas U p (ind w p) + ε := by rw [bmeas_congr p hfeq]

/-- **Reduction.** Conjecture 1 on `(1/6, 1/3]` implies Conjecture 1 on `[0, 1/3]`. -/
theorem holds_of_sixth_third (h : ∀ p : ℝ, 1 / 6 < p → p ≤ 1 / 3 → Holds p) :
    ∀ p : ℝ, 0 ≤ p → p ≤ 1 / 3 → Holds p := by
  have step : ∀ n : ℕ, ∀ p : ℝ, 1 / (6 * 2 ^ n) < p → p ≤ 1 / 3 → Holds p := by
    intro n
    induction n with
    | zero => intro p hp1 hp2; exact h p (by simpa using hp1) hp2
    | succ n ih =>
      intro p hp1 hp2
      by_cases hp : 1 / 6 < p
      · exact h p hp hp2
      · have h2p : Holds (2 * p) := ih (2 * p) (by
            rw [pow_succ] at hp1
            have : (0 : ℝ) < 6 * 2 ^ n := by positivity
            rw [div_lt_iff₀ (by positivity)] at hp1
            rw [div_lt_iff₀ this]; nlinarith) (by linarith)
        have hp0 : 0 < p := lt_of_le_of_lt (by positivity) hp1
        have := holds_mul (by norm_num) (by norm_num) (by linarith) (by linarith) holds_half h2p
        rwa [show (1 : ℝ) / 2 * (2 * p) = p by ring] at this
  intro p hp0 hp1
  rcases eq_or_lt_of_le hp0 with h0 | hpos
  · rw [← h0]; exact holds_zero
  obtain ⟨n, hn⟩ := exists_pow_lt_of_lt_one (show 0 < 6 * p by linarith) (show (1 : ℝ) / 2 < 1 by norm_num)
  refine step n p ?_ hp1
  rw [div_lt_iff₀ (by positivity)]
  have : (1 / 2 : ℝ) ^ n * 2 ^ n = 1 := by rw [← mul_pow]; norm_num
  nlinarith [pow_pos (show (0 : ℝ) < 2 by norm_num) n]

/-- **Density form.** If good parameters are dense from the left in `(1/6, 1/3]`, then
Conjecture 1 holds for all `0 ≤ p ≤ 1/3`. -/
theorem holds_of_dense
    (h : ∀ p : ℝ, 1 / 6 < p → p ≤ 1 / 3 → ∀ ε > 0, ∃ q, p - ε < q ∧ q ≤ p ∧ Holds q) :
    ∀ p : ℝ, 0 ≤ p → p ≤ 1 / 3 → Holds p := by
  apply holds_of_sixth_third
  intro p hp1 hp2
  apply holds_of_approx (by linarith)
  intro ε hε
  obtain ⟨q, hq1, hq2, hq⟩ := h p hp1 hp2 (min ε (p - 1 / 6)) (lt_min hε (by linarith))
  refine ⟨q, by linarith [min_le_left ε (p - 1 / 6)], hq2, ?_, hq⟩
  linarith [min_le_right ε (p - 1 / 6)]

end MilojevicSudakov

#print axioms MilojevicSudakov.holds_of_dense
#print axioms MilojevicSudakov.holds_mul
#print axioms MilojevicSudakov.holdsWith_mul
#print axioms MilojevicSudakov.ratio_of_sixth_third
