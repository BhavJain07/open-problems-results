/-
Erdős Problem 1073: composite `u` dividing some `n! + 1`.

The definition of `A` is copied from google-deepmind/formal-conjectures,
`FormalConjectures/ErdosProblems/1073.lean` at commit
7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc. `Nat.Composite` is copied from
`FormalConjecturesForMathlib/Data/Nat/Prime/Composite.lean`; here it is called `Composite`.

We do NOT settle the open question `A x ≤ x ^ o(1)`. This file proves the elementary
structural facts used in the writeup (`open-problems/erdos-1073/WRITEUP.md`):

* `lt_of_prime_dvd`: if `u ∣ n! + 1` then every prime factor of `u` is `> n`;
* `sq_lt`: if `u` is composite and `u ∣ n! + 1` then `n ^ 2 < u`;
* `wilson_mem`, `S_infinite`, `A_unbounded`: for primes `p ≥ 5`, `(p-1)! + 1` is a composite
  member, so the set is infinite and `A` is unbounded;
* `factorial_mul_reflect`: `k! (p-1-k)! = (-1)^(k+1)` in `ZMod p` (Wilson reflection);
* `odd_solution_pair`: an odd solution `n` of `n! ≡ -1 (mod p)` gives a second solution `p-1-n`;
* `half_factorial_sq_eq_one`: for `p ≡ 3 (mod 4)`, `((p-1)/2)!^2 = 1` in `ZMod p`,
  so `((p-1)/2)! = ±1` and `n = (p-1)/2` solves `n! ≡ -1` "half the time".
These last three are the deterministic solutions behind the corrected heuristic constant.
-/
import Mathlib

open Nat

namespace Erdos1073

/-- Copied from formal-conjectures (`Nat.Composite`). -/
abbrev Composite (n : ℕ) : Prop := 1 < n ∧ ¬n.Prime

/-- Copied from formal-conjectures. -/
noncomputable def A (x : ℕ) : ℝ := {u | Composite u ∧ ∃ n, n ! + 1 ≡ 0 [MOD u] ∧ u < x}.ncard

/-- The underlying set (without the bound `u < x`). -/
def S : Set ℕ := {u | Composite u ∧ ∃ n, n ! + 1 ≡ 0 [MOD u]}

lemma lt_of_prime_dvd {u n p : ℕ} (hp : p.Prime) (hpu : p ∣ u) (hu : u ∣ n ! + 1) : n < p := by
  by_contra h
  have h1 : p ∣ n ! := hp.dvd_factorial.mpr (not_lt.mp h)
  have h2 : p ∣ n ! + 1 := hpu.trans hu
  have h3 : p ∣ 1 := (Nat.dvd_add_right h1).mp h2
  exact hp.one_lt.ne' (Nat.dvd_one.mp h3)

lemma sq_lt {u n : ℕ} (hc : Composite u) (hu : u ∣ n ! + 1) : n ^ 2 < u := by
  have hm : u.minFac.Prime := Nat.minFac_prime (by omega)
  have h1 : n < u.minFac := lt_of_prime_dvd hm (Nat.minFac_dvd u) hu
  have h2 : u.minFac ^ 2 ≤ u := Nat.minFac_sq_le_self (by omega) hc.2
  calc n ^ 2 < u.minFac ^ 2 := Nat.pow_lt_pow_left h1 two_ne_zero
    _ ≤ u := h2

/-- Membership in the formal-conjectures set is just divisibility. -/
lemma mem_S_iff {u : ℕ} : u ∈ S ↔ Composite u ∧ ∃ n, u ∣ n ! + 1 := by
  simp only [S, Set.mem_ofPred_eq, Nat.modEq_zero_iff_dvd]

lemma wilson_dvd {p : ℕ} (hp : p.Prime) : p ∣ (p - 1)! + 1 := by
  have := Fact.mk hp
  rw [← ZMod.natCast_eq_zero_iff]
  push_cast
  rw [ZMod.wilsons_lemma]
  ring

lemma two_mul_le_factorial {p : ℕ} (h5 : 5 ≤ p) : 2 * (p - 1) ≤ (p - 1)! := by
  obtain ⟨m, rfl⟩ : ∃ m, p = m + 2 := ⟨p - 2, by omega⟩
  have hm : m + 2 - 1 = m + 1 := by omega
  rw [hm, Nat.factorial_succ]
  have : 2 ≤ m ! := le_trans (by omega) (Nat.self_le_factorial m)
  nlinarith

lemma wilson_mem {p : ℕ} (hp : p.Prime) (h5 : 5 ≤ p) : (p - 1)! + 1 ∈ S := by
  rw [mem_S_iff]
  have hd := wilson_dvd hp
  have hb := two_mul_le_factorial h5
  refine ⟨⟨by omega, fun hpr => ?_⟩, p - 1, dvd_rfl⟩
  rcases (Nat.dvd_prime hpr).mp hd with h | h
  · exact hp.one_lt.ne' h
  · omega

theorem S_infinite : S.Infinite := by
  refine Set.infinite_of_forall_exists_gt fun a => ?_
  obtain ⟨p, hap, hp⟩ := Nat.exists_infinite_primes (a + 5)
  refine ⟨(p - 1)! + 1, wilson_mem hp (by omega), ?_⟩
  have := two_mul_le_factorial (p := p) (by omega)
  omega

/-- `A` is unbounded (the trivial lower bound; the open question is about upper bounds). -/
theorem A_unbounded (N : ℕ) : ∃ x, (N : ℝ) ≤ A x := by
  obtain ⟨T, hTS, hTc⟩ := S_infinite.exists_subset_card_eq N
  refine ⟨T.sup id + 1, ?_⟩
  unfold A
  have hsub : (T : Set ℕ) ⊆ {u | Composite u ∧ ∃ n, n ! + 1 ≡ 0 [MOD u] ∧ u < T.sup id + 1} := by
    intro u hu
    obtain ⟨hc, n, hn⟩ := hTS hu
    exact ⟨hc, n, hn, Nat.lt_succ_of_le (Finset.le_sup (f := id) hu)⟩
  have hfin : {u | Composite u ∧ ∃ n, n ! + 1 ≡ 0 [MOD u] ∧ u < T.sup id + 1}.Finite := by
    refine (Set.finite_Iio (T.sup id + 1)).subset ?_
    rintro u ⟨-, -, -, hu⟩
    exact hu
  have := Set.ncard_le_ncard hsub hfin
  rw [Set.ncard_coe_finset, hTc] at this
  exact_mod_cast this

section Reflection

variable {p : ℕ} [hp : Fact p.Prime]

/-- Wilson reflection: `k! * (p-1-k)! = (-1)^(k+1)` in `ZMod p`, for `k < p`. -/
theorem factorial_mul_reflect : ∀ k, k < p →
    ((k ! : ℕ) : ZMod p) * (((p - 1 - k)! : ℕ) : ZMod p) = (-1) ^ (k + 1)
  | 0, _ => by simp [ZMod.wilsons_lemma]
  | k + 1, hk => by
    have ih := factorial_mul_reflect k (by omega)
    have e : p - 1 - k = (p - 1 - (k + 1)) + 1 := by omega
    rw [e, Nat.factorial_succ] at ih
    have hc : (((p - 1 - (k + 1) + 1 : ℕ)) : ZMod p) = -((k : ZMod p) + 1) := by
      have : p - 1 - (k + 1) + 1 + (k + 1) = p := by omega
      have h2 : (((p - 1 - (k + 1) + 1 : ℕ)) : ZMod p) + ((k + 1 : ℕ) : ZMod p) = 0 := by
        rw [← Nat.cast_add, this, ZMod.natCast_self]
      push_cast at h2 ⊢
      linear_combination h2
    rw [Nat.cast_mul, hc] at ih
    rw [Nat.factorial_succ, Nat.cast_mul, pow_succ]
    push_cast at ih ⊢
    linear_combination (-1 : ZMod p) * ih

/-- Odd solutions of `n! ≡ -1 (mod p)` come in pairs `n ↔ p - 1 - n`. -/
theorem odd_solution_pair {n : ℕ} (hn : n < p) (hodd : Odd n)
    (h : ((n ! : ℕ) : ZMod p) = -1) : (((p - 1 - n)! : ℕ) : ZMod p) = -1 := by
  have r := factorial_mul_reflect n hn
  rw [h, (show Even (n + 1) from hodd.add_one).neg_one_pow] at r
  linear_combination (-1 : ZMod p) * r

/-- For `p ≡ 3 (mod 4)`, `((p-1)/2)!^2 = 1` in `ZMod p`. -/
theorem half_factorial_sq_eq_one (h3 : p % 4 = 3) :
    ((((p - 1) / 2)! : ℕ) : ZMod p) ^ 2 = 1 := by
  have hodd : Odd p := Nat.odd_iff.mpr (by omega)
  have hm : Odd ((p - 1) / 2) := Nat.odd_iff.mpr (by omega)
  have w := ZMod.factorial_eq_neg_one_pow_mul_half_factorial_sq hodd
  rw [ZMod.wilsons_lemma, hm.neg_one_pow] at w
  linear_combination w

/-- Hence `((p-1)/2)! ≡ ±1 (mod p)` when `p ≡ 3 (mod 4)`. -/
theorem half_factorial_eq_pm_one (h3 : p % 4 = 3) :
    ((((p - 1) / 2)! : ℕ) : ZMod p) = 1 ∨ ((((p - 1) / 2)! : ℕ) : ZMod p) = -1 :=
  mul_self_eq_one_iff.mp (by rw [← pow_two]; exact half_factorial_sq_eq_one h3)

end Reflection

end Erdos1073
