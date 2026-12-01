/-
Erdős Problem 366 (with 364 and 137): consecutive powerful / 3-full numbers.

`Full` is copied from google-deepmind/formal-conjectures,
`FormalConjecturesForMathlib/Data/Nat/Full.lean`, at commit
7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc:

    def Full (k : ℕ) (n : ℕ) : Prop := ∀ p ∈ n.primeFactors, p^k ∣ n

The open statements in `FormalConjectures/ErdosProblems/366.lean` at that commit are

    theorem erdos_366 : ∃ n > 0, (2).Full n ∧ (3).Full (n + 1)
    theorem erdos_366.variants.weaker : ∃ n > 0, (3).Full n ∧ (3).Full (n + 1)

We do NOT settle them. The search in `open-problems/erdos-366/` found no example up to its
bound, so there is no witness to formalise. This file proves the two arithmetic facts that the
search's correctness argument rests on (see `open-problems/erdos-366/WRITEUP.md`, Section 2):

* `two_full_iff_of_rough`, the cofactor criterion: if every prime factor of `r` is `≥ q` and
  `r < q ^ 5`, then `r` is powerful iff `r = 1`, `r` is a square, or `r` is a cube.
* `two_full_mul_iff`, splitting off the smooth part: for coprime `s` and `r`,
  `Full 2 (s * r) ↔ Full 2 s ∧ Full 2 r`.

It also re-checks the two known reverse-orientation pairs, (8, 9) and (12167, 12168).
-/
import Mathlib

namespace Erdos366

/-- Copied from formal-conjectures (`Nat.Full`). -/
def Full (k : ℕ) (n : ℕ) : Prop := ∀ p ∈ n.primeFactors, p ^ k ∣ n

/-- Squares are powerful. -/
lemma two_full_of_isSquare {r : ℕ} (h : IsSquare r) : Full 2 r := by
  obtain ⟨m, rfl⟩ := h
  intro p hp
  have hpp := Nat.prime_of_mem_primeFactors hp
  have hdvd : p ∣ m * m := Nat.dvd_of_mem_primeFactors hp
  have hpm : p ∣ m := by
    rcases (Nat.Prime.dvd_mul hpp).1 hdvd with h | h <;> exact h
  rw [pow_two]; exact Nat.mul_dvd_mul hpm hpm

/-- Cubes are powerful. -/
lemma two_full_of_cube {c : ℕ} : Full 2 (c ^ 3) := by
  intro p hp
  have hpp := Nat.prime_of_mem_primeFactors hp
  have hpc : p ∣ c := hpp.dvd_of_dvd_pow (Nat.dvd_of_mem_primeFactors hp)
  exact (pow_dvd_pow_of_dvd hpc 2).trans (pow_dvd_pow c (by norm_num))

/-- For `r ≠ 0`, `Full 2 r` means every prime of `r` has exponent at least 2. -/
lemma two_le_factorization {r p : ℕ} (hr : r ≠ 0) (h : Full 2 r) (hp : p ∈ r.primeFactors) :
    2 ≤ r.factorization p :=
  ((Nat.prime_of_mem_primeFactors hp).pow_dvd_iff_le_factorization hr).1 (h p hp)

/-- **Cofactor criterion.** If every prime factor of `r` is at least `q ≥ 2` and `r < q ^ 5`,
then `r` is powerful iff it is `1`, a square, or a cube. -/
theorem two_full_iff_of_rough {r q : ℕ} (hq : 2 ≤ q) (hrough : ∀ p ∈ r.primeFactors, q ≤ p)
    (hr : r < q ^ 5) : Full 2 r ↔ (r = 1 ∨ IsSquare r ∨ ∃ c, c ^ 3 = r) := by
  constructor
  · intro hfull
    by_cases h0 : r = 0
    · exact Or.inr (Or.inl ⟨0, by simp [h0]⟩)
    set s := r.primeFactors with hs
    set f := r.factorization with hf
    -- q ^ (∑ f) ≤ r
    have hprod : (∏ p ∈ s, p ^ f p) = r := Nat.prod_factorization_pow_eq_self h0
    have hle : q ^ (∑ p ∈ s, f p) ≤ r := by
      rw [← Finset.prod_pow_eq_pow_sum, ← hprod]
      exact Finset.prod_le_prod fun p hp => Nat.pow_le_pow_left (hrough p hp) _
    have hsum : (∑ p ∈ s, f p) ≤ 4 := by
      have : q ^ (∑ p ∈ s, f p) < q ^ 5 := lt_of_le_of_lt hle hr
      have := (Nat.pow_lt_pow_iff_right (by omega)).1 this
      omega
    have h2 : ∀ p ∈ s, 2 ≤ f p := fun p hp => two_le_factorization h0 hfull hp
    have hle4 : ∀ p ∈ s, f p ≤ 4 := fun p hp =>
      le_trans (Finset.single_le_sum (fun _ _ => Nat.zero_le _) hp) hsum
    by_cases hev : ∀ p, p.Prime → Even (f p)
    · exact Or.inr (Or.inl (Nat.isSquare_iff_even_factorization.2 hev))
    · obtain ⟨p0, hp0, hodd⟩ : ∃ p0, p0.Prime ∧ ¬ Even (f p0) := by
        by_contra hc; apply hev; intro p hp; by_contra he; exact hc ⟨p, hp, he⟩
      have hp0s : p0 ∈ s := by
        rw [hs, ← Nat.support_factorization, Finsupp.mem_support_iff]
        intro h; apply hodd; rw [hf, h]; exact ⟨0, rfl⟩
      have h3 : f p0 = 3 := by
        have a := h2 p0 hp0s; have b := hle4 p0 hp0s
        rcases Nat.not_even_iff_odd.1 hodd with ⟨k, hk⟩
        omega
      -- no other prime divides r
      have hsingle : f = Finsupp.single p0 3 := by
        ext p
        by_cases hpp : p = p0
        · subst hpp; simp [h3]
        · rw [Finsupp.single_eq_of_ne hpp]
          by_contra hne
          have hps : p ∈ s := by
            rw [hs, ← Nat.support_factorization, Finsupp.mem_support_iff]; exact hne
          have hpair : f p0 + f p ≤ ∑ q ∈ s, f q := by
            have hsub : ({p0, p} : Finset ℕ) ⊆ s := by
              intro x hx; simp at hx; rcases hx with rfl | rfl <;> assumption
            have := Finset.sum_le_sum_of_subset (f := fun q => f q) hsub
            rwa [Finset.sum_pair (Ne.symm hpp)] at this
          have := h2 p hps
          omega
      exact Or.inr (Or.inr ⟨p0, (Nat.eq_pow_of_factorization_eq_single h0 hsingle).symm⟩)
  · rintro (h | h | ⟨c, rfl⟩)
    · subst h; intro p hp; simp at hp
    · exact two_full_of_isSquare h
    · exact two_full_of_cube

/-- **Smooth part splits off.** For coprime `s`, `r`: `s * r` is powerful iff both are. -/
theorem two_full_mul_iff {s r : ℕ} (hcop : Nat.Coprime s r) :
    Full 2 (s * r) ↔ Full 2 s ∧ Full 2 r := by
  constructor
  · intro h
    refine ⟨fun p hp => ?_, fun p hp => ?_⟩
    · have hpp := Nat.prime_of_mem_primeFactors hp
      have hr0 : r ≠ 0 := by
        rintro rfl; simp [Nat.coprime_zero_right] at hcop; subst hcop; simp at hp
      have hmem : p ∈ (s * r).primeFactors :=
        Nat.mem_primeFactors.2 ⟨hpp, (Nat.dvd_of_mem_primeFactors hp).mul_right r,
          mul_ne_zero ((Nat.mem_primeFactors.1 hp).2.2) hr0⟩
      have hpr : Nat.Coprime (p ^ 2) r :=
        Nat.Coprime.pow_left 2 (Nat.Coprime.coprime_dvd_left (Nat.dvd_of_mem_primeFactors hp) hcop)
      exact hpr.dvd_of_dvd_mul_right (h p hmem)
    · have hpp := Nat.prime_of_mem_primeFactors hp
      have hs0 : s ≠ 0 := by
        rintro rfl; simp [Nat.coprime_zero_left] at hcop; subst hcop; simp at hp
      have hmem : p ∈ (s * r).primeFactors :=
        Nat.mem_primeFactors.2 ⟨hpp, (Nat.dvd_of_mem_primeFactors hp).mul_left s,
          mul_ne_zero hs0 ((Nat.mem_primeFactors.1 hp).2.2)⟩
      have hps : Nat.Coprime (p ^ 2) s :=
        Nat.Coprime.pow_left 2
          (Nat.Coprime.coprime_dvd_left (Nat.dvd_of_mem_primeFactors hp) hcop.symm)
      exact hps.dvd_of_dvd_mul_left (h p hmem)
  · rintro ⟨hs, hr⟩ p hp
    have hpp := Nat.prime_of_mem_primeFactors hp
    rcases (Nat.Prime.dvd_mul hpp).1 (Nat.dvd_of_mem_primeFactors hp) with h | h
    · have hs0 : s ≠ 0 := by rintro rfl; simp at hp
      exact (hs p (Nat.mem_primeFactors.2 ⟨hpp, h, hs0⟩)).mul_right r
    · have hr0 : r ≠ 0 := by rintro rfl; simp at hp
      exact (hr p (Nat.mem_primeFactors.2 ⟨hpp, h, hr0⟩)).mul_left s

/-- The two known reverse-orientation pairs (3-full, then 2-full). -/
theorem eight_nine : Full 3 8 ∧ Full 2 9 := by
  constructor <;> norm_num +contextual [Full, Nat.primeFactors, Nat.primeFactorsList]

theorem golomb_pair : Full 3 12167 ∧ Full 2 12168 := by
  constructor <;> norm_num +contextual [Full, Nat.primeFactors, Nat.primeFactorsList]

end Erdos366
