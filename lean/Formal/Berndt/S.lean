/-
Berndt–Bhat–Meyer–Xie–Zaharescu, arXiv:2501.03234, Conjecture 1.1: S(k) > 0 for odd primes k.

Definitions copied from google-deepmind/formal-conjectures,
`FormalConjectures/Arxiv/2501.03234/ArithmeticSumS.lean` at commit
7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc.

Status: the conjecture is OPEN (see open-problems/berndt-S/STATUS_CHECK.md). This file
formalises only (a) the statement, as a `Prop`, and (b) a reduction of `S'` to natural-number
division, which turns every finite case into a kernel computation. With it, Conjecture 1.1 is
checked by `decide` for all odd primes k < 40. There is no `sorry` and no `native_decide`.
-/
import Mathlib

namespace Berndt

open Finset

/-- Copied from formal-conjectures. -/
def S' (h k : ℕ) : ℤ := ∑ j ∈ Finset.Ico 1 k, (-1 : ℤ) ^ (j + 1 + ⌊(h * j : ℚ) / k⌋₊)

/-- Copied from formal-conjectures. -/
def S (k : ℕ) : ℤ := ∑ h ∈ Finset.Ico 1 k, S' h k

/-- The statement of `conjecture_1_1` in formal-conjectures, as a proposition. -/
def Conjecture_1_1 : Prop := ∀ k : ℕ, k.Prime → Odd k → 0 < S k

/-- Nat-division form of `S'`. -/
def S'n (h k : ℕ) : ℤ := ∑ j ∈ Finset.Ico 1 k, (-1 : ℤ) ^ (j + 1 + h * j / k)

def Sn (k : ℕ) : ℤ := ∑ h ∈ Finset.Ico 1 k, S'n h k

lemma S'_eq (h k : ℕ) : S' h k = S'n h k := by
  unfold S' S'n
  refine Finset.sum_congr rfl fun j _ => ?_
  congr 2
  have : ((h * j : ℕ) : ℚ) / (k : ℚ) = (h * j : ℚ) / k := by push_cast; ring
  rw [← this, Nat.floor_div_eq_div]

lemma S_eq (k : ℕ) : S k = Sn k := by
  unfold S Sn; exact Finset.sum_congr rfl fun h _ => S'_eq h k

/-- Conjecture 1.1 for all odd primes below 40, by kernel evaluation. -/
theorem conjecture_1_1_lt_40 (k : ℕ) (hk : k < 40) (hp : k.Prime) (ho : Odd k) : 0 < S k := by
  rw [S_eq]
  have key : ∀ k < 40, k.Prime → Odd k → 0 < Sn k := by
    intro k hk hp ho
    interval_cases k <;> first
      | (exfalso; norm_num at hp; done)
      | (exfalso; revert ho; decide)
      | (unfold Sn S'n; decide +kernel)
  exact key k hk hp ho

end Berndt
