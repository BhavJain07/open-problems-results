/-
Kotzig's perfect 1-factorisation conjecture, smallest open case K_64:
the counting step of the automorphism bound (open-problems/kotzig-k64/WRITEUP.md, §2).

What is formalised (standard axioms, no `native_decide`):
* `card_dvd_of_fixed_eq` (Burnside divisibility): if every non-identity element of a finite group
  `G` fixes exactly `f` points of a finite `G`-set `X`, then `|G| ∣ |X| - f`.
* Its instances for 64 vertices:
  - every involution fixes exactly 2 vertices ⟹ a 2-group of automorphisms has order ≤ 2;
  - every non-identity element fixes exactly 1 vertex ⟹ order ∣ 63;
  - exactly 2 fixed vertices ⟹ order ∣ 62.
* The prime-order arithmetic: a prime `p` with a `p`-element on 64 points fixing `f ≤ 2` points
  (so `p ∣ 64 - f`) is `2, 3, 7` or `31`.

What is NOT formalised: Ihrig's theorems on automorphisms of perfect 1-factorisations
(T1–T4 of Ivanov–Tertitski, arXiv 2611.01807, after Ihrig 1986 / Duncan–Ihrig 2000), which supply
the hypotheses "fixes ≤ 2 vertices", "no fixed-point-free involution and no element of order 4 when
2n ≡ 0 mod 4".  Nor the remaining group-theoretic steps (Sylow/transfer, the D_31 and
inversion cases).  Those are pen-and-paper in WRITEUP.md.
-/
import Mathlib

namespace Kotzig

open MulAction

/-- **Burnside divisibility.**  If every non-identity element fixes exactly `f` points of `X`, then
`|G|` divides `|X| - f`. -/
theorem card_dvd_of_fixed_eq {G X : Type*} [Group G] [MulAction G X] [Fintype G] [Fintype X]
    [∀ g : G, Fintype (fixedBy X g)] [Fintype (orbitRel.Quotient G X)] (f : ℕ)
    (hf : ∀ g : G, g ≠ 1 → Fintype.card (fixedBy X g) = f) :
    (Fintype.card G : ℤ) ∣ (Fintype.card X : ℤ) - f := by
  classical
  have hB := MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group G X
  have h1 : Fintype.card (fixedBy X (1 : G)) = Fintype.card X := by
    rw [← Set.toFinset_card]
    simp [fixedBy_one_eq_univ]
  have hsum : (∑ g : G, Fintype.card (fixedBy X g)) =
      Fintype.card X + (Fintype.card G - 1) * f := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ (1 : G)), h1]
    congr 1
    rw [Finset.sum_congr rfl (fun g hg => hf g (Finset.ne_of_mem_erase hg))]
    simp [Finset.card_erase_of_mem]
  rw [hsum] at hB
  have hpos : 1 ≤ Fintype.card G := Fintype.card_pos
  refine ⟨(Fintype.card (orbitRel.Quotient G X) : ℤ) - f, ?_⟩
  have hB' : (Fintype.card X : ℤ) + ((Fintype.card G : ℤ) - 1) * f =
      (Fintype.card (orbitRel.Quotient G X) : ℤ) * Fintype.card G := by
    have := congrArg (fun n : ℕ => (n : ℤ)) hB
    push_cast [Nat.cast_sub hpos] at this
    linarith
  linarith

/-- On 64 points: if every non-identity element fixes exactly two points, `|G| ∣ 62`. -/
theorem card_dvd_62 {G X : Type*} [Group G] [MulAction G X] [Fintype G] [Fintype X]
    [∀ g : G, Fintype (fixedBy X g)] [Fintype (orbitRel.Quotient G X)]
    (hX : Fintype.card X = 64) (hf : ∀ g : G, g ≠ 1 → Fintype.card (fixedBy X g) = 2) :
    Fintype.card G ∣ 62 := by
  have h := card_dvd_of_fixed_eq 2 hf
  rw [hX] at h
  exact Int.natCast_dvd_natCast.mp (by simpa using h)

/-- On 64 points: if every non-identity element fixes exactly one point, `|G| ∣ 63`. -/
theorem card_dvd_63 {G X : Type*} [Group G] [MulAction G X] [Fintype G] [Fintype X]
    [∀ g : G, Fintype (fixedBy X g)] [Fintype (orbitRel.Quotient G X)]
    (hX : Fintype.card X = 64) (hf : ∀ g : G, g ≠ 1 → Fintype.card (fixedBy X g) = 1) :
    Fintype.card G ∣ 63 := by
  have h := card_dvd_of_fixed_eq 1 hf
  rw [hX] at h
  exact Int.natCast_dvd_natCast.mp (by simpa using h)

/-- A 2-group acting on 64 points in which every involution (hence every non-identity element,
the group having exponent 2) fixes exactly two points has order at most 2. -/
theorem two_group_card_le_two {G X : Type*} [Group G] [MulAction G X] [Fintype G] [Fintype X]
    [∀ g : G, Fintype (fixedBy X g)] [Fintype (orbitRel.Quotient G X)]
    (hX : Fintype.card X = 64) (k : ℕ) (hG : Fintype.card G = 2 ^ k)
    (hf : ∀ g : G, g ≠ 1 → Fintype.card (fixedBy X g) = 2) :
    Fintype.card G ≤ 2 := by
  have h := card_dvd_62 hX hf
  rw [hG] at h ⊢
  have hk : k ≤ 5 := by
    by_contra hk
    have : 2 ^ 6 ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) (by omega)
    have := Nat.le_of_dvd (by norm_num) h
    omega
  interval_cases k <;> simp_all

/-- Prime orders available to an automorphism of a perfect 1-factorisation of `K_64`:
a `p`-element fixes `f ≤ 2` of the 64 vertices and its other cycles have length `p`. -/
theorem prime_orders (p f : ℕ) (hp : p.Prime) (hf : f ≤ 2) (hdvd : p ∣ 64 - f) :
    p = 2 ∨ p = 3 ∨ p = 7 ∨ p = 31 := by
  interval_cases f
  · -- p ∣ 64
    have : p ∣ 2 ^ 6 := by simpa using hdvd
    left; exact (Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp (hp.dvd_of_dvd_pow this)
  · -- p ∣ 63 = 3^2 * 7
    have h63 : p ∣ 3 ^ 2 * 7 := by simpa using hdvd
    rcases (Nat.Prime.dvd_mul hp).mp h63 with h | h
    · right; left; exact (Nat.prime_dvd_prime_iff_eq hp Nat.prime_three).mp (hp.dvd_of_dvd_pow h)
    · right; right; left; exact (Nat.prime_dvd_prime_iff_eq hp (by norm_num)).mp h
  · -- p ∣ 62 = 2 * 31
    have h62 : p ∣ 2 * 31 := by simpa using hdvd
    rcases (Nat.Prime.dvd_mul hp).mp h62 with h | h
    · left; exact (Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp h
    · right; right; right; exact (Nat.prime_dvd_prime_iff_eq hp (by norm_num)).mp h

end Kotzig
