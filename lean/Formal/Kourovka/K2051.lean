/-
Kourovka Notebook Problem 20.51 (D. MacHale).

Statement copied verbatim from google-deepmind/formal-conjectures,
`FormalConjectures/Kourovka/20_51.lean`, at commit
7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc:

    theorem kourovka_20_51 :
        ∀ t > 3, Odd t → ∃ (G : Type) (_ : Group G), Finite G ∧ (∃ a b : G, a * b ≠ b * a) ∧
          Odd (Nat.card G) ∧ Nat.card (ConjClasses G) = t := by
      sorry

We do NOT settle it unconditionally. This file proves (sorry-free, standard axioms):

* `card_conjClasses_frob`: for a prime `p` and a subgroup `U ≤ (ZMod p)ˣ` of order `n`,
  the affine group `Frob p U = ZMod p ⋊ U` satisfies `n * k(G) + 1 = p + n^2`,
  i.e. `k(G) = n + (p-1)/n` (Frobenius group `C_p ⋊ C_n`).
* `card_conjClasses_prod_mul`: `k(G × C_s) = k(G) * s`.
* `KPred t` (= the inner existential of `kourovka_20_51`) holds whenever
  `t = n + (p-1)/n` with `p` prime, `n` odd, `3 ≤ n`, `n ∣ p - 1` (`kpred_frob`),
  and is closed under multiplication by odd `s ≥ 1` (`kpred_mul`).
* `kourovka_20_51_of_primes`: the full statement follows from the hypothesis that every
  prime `q ≥ 5` has an odd `n ≥ 3`, `n < q`, with `n * (q - n) + 1` prime.
  (Verified numerically for all primes q ≤ 10^10 in `open-problems/kourovka-20.51/`.)
* Small cases `kpred_5`, `kpred_7`, `kpred_9`, and `kpred_le_200`: the statement holds
  unconditionally for every odd `t` with `3 < t ≤ 200`.
* `three_dvd_of_three_dvd`, `bm_problem7_counterexample_21`: Buckley–MacHale (2013) Problem 7,
  read literally (prime `p`), fails at `n = 21` (and whenever `3 ∣ n` and `3n - 8` is composite).

Axioms: `propext`, `Classical.choice`, `Quot.sound` only.
-/
import Mathlib

namespace Kourovka2051

noncomputable section

open scoped Classical

/-- The inner predicate of `kourovka_20_51`. -/
def KPred (t : ℕ) : Prop :=
  ∃ (G : Type) (_ : Group G), Finite G ∧ (∃ a b : G, a * b ≠ b * a) ∧
    Odd (Nat.card G) ∧ Nat.card (ConjClasses G) = t

/-! ### The affine (Frobenius) group `ZMod p ⋊ U` -/

variable {p : ℕ} (U : Subgroup (ZMod p)ˣ)

/-- Underlying type `ZMod p × U`, multiplication `(a,u)(b,v) = (a + u b, u v)`. -/
def Frob (p : ℕ) (U : Subgroup (ZMod p)ˣ) : Type := ZMod p × U

/-- value of a subgroup element in `ZMod p` -/
abbrev cv {U : Subgroup (ZMod p)ˣ} (u : U) : ZMod p := ((u : (ZMod p)ˣ) : ZMod p)

lemma cv_mul {U : Subgroup (ZMod p)ˣ} (u v : U) : cv (u * v) = cv u * cv v := by
  simp [cv]

lemma cv_one : cv (1 : U) = 1 := by simp [cv]

lemma cv_inv_mul {U : Subgroup (ZMod p)ˣ} (u : U) : cv u⁻¹ * cv u = 1 := by
  rw [← cv_mul]; simp [cv]

namespace Frob
variable {U}
/-- first coordinate -/
def a (x : Frob p U) : ZMod p := Prod.fst (α := ZMod p) (β := U) x
/-- second coordinate -/
def u (x : Frob p U) : U := Prod.snd (α := ZMod p) (β := U) x
/-- constructor -/
def mk (a : ZMod p) (u : U) : Frob p U := ((a, u) : ZMod p × U)
@[simp] lemma a_mk (a : ZMod p) (u : U) : (mk a u).a = a := rfl
@[simp] lemma u_mk (a : ZMod p) (u : U) : (mk a u).u = u := rfl
lemma ext' {x y : Frob p U} (h1 : x.a = y.a) (h2 : x.u = y.u) : x = y := Prod.ext h1 h2
end Frob

instance : Mul (Frob p U) := ⟨fun x y => Frob.mk (x.a + cv x.u * y.a) (x.u * y.u)⟩
instance : One (Frob p U) := ⟨Frob.mk 0 1⟩
instance : Inv (Frob p U) := ⟨fun x => Frob.mk (-(cv x.u⁻¹ * x.a)) x.u⁻¹⟩

@[simp] lemma mul_a (x y : Frob p U) : (x * y).a = x.a + cv x.u * y.a := rfl
@[simp] lemma mul_u (x y : Frob p U) : (x * y).u = x.u * y.u := rfl
@[simp] lemma one_a : (1 : Frob p U).a = 0 := rfl
@[simp] lemma one_u : (1 : Frob p U).u = 1 := rfl
@[simp] lemma inv_a (x : Frob p U) : x⁻¹.a = -(cv x.u⁻¹ * x.a) := rfl
@[simp] lemma inv_u (x : Frob p U) : x⁻¹.u = x.u⁻¹ := rfl

instance : Group (Frob p U) where
  mul_assoc x y z := Frob.ext' (by simp only [mul_a, mul_u, cv_mul]; ring)
    (by simp only [mul_u]; exact mul_assoc _ _ _)
  one_mul x := Frob.ext' (by simp [cv]) (by simp)
  mul_one x := Frob.ext' (by simp) (by simp)
  inv_mul_cancel x := Frob.ext' (by simp only [mul_a, inv_a, inv_u, one_a]; ring)
    (by simp)

/-- Commutation criterion. -/
lemma frob_commute_iff (x y : Frob p U) :
    Commute x y ↔ x.a + cv x.u * y.a = y.a + cv y.u * x.a := by
  constructor
  · intro h
    have := congrArg Frob.a (show x * y = y * x from h)
    simpa using this
  · intro h
    show x * y = y * x
    refine Frob.ext' (by simpa using h) ?_
    simp only [mul_u]
    apply Subtype.ext
    simp only [Subgroup.coe_mul]
    exact mul_comm _ _

/-- The fibre over `(u, v)` in the commuting-pair count. -/
def Fib (w : U × U) : Type :=
  {ab : ZMod p × ZMod p // ab.1 + cv w.1 * ab.2 = ab.2 + cv w.2 * ab.1}

/-- Commuting pairs are a sigma type over `U × U`. -/
def commEquiv : {q : Frob p U × Frob p U // Commute q.1 q.2} ≃ (Σ w : U × U, Fib U w) where
  toFun q := ⟨(q.1.1.u, q.1.2.u), ⟨(q.1.1.a, q.1.2.a), (frob_commute_iff U _ _).1 q.2⟩⟩
  invFun s := ⟨(Frob.mk s.2.1.1 s.1.1, Frob.mk s.2.1.2 s.1.2),
    (frob_commute_iff U _ _).2 s.2.2⟩
  left_inv q := rfl
  right_inv s := rfl

variable [hp : Fact p.Prime]

instance (w : U × U) : Fintype (Fib U w) := by unfold Fib; infer_instance

instance : Fintype (Frob p U) := inferInstanceAs (Fintype (ZMod p × U))

instance : Finite (Frob p U) := inferInstance

lemma card_frob : Nat.card (Frob p U) = p * Nat.card U := by
  rw [show Nat.card (Frob p U) = Nat.card (ZMod p × U) from rfl, Nat.card_prod, Nat.card_zmod]

lemma card_fib_one : Fintype.card (Fib U (1, 1)) = p * p := by
  have : Fintype.card (Fib U (1, 1)) = Fintype.card (ZMod p × ZMod p) := by
    apply Fintype.card_congr
    exact { toFun := fun x => x.1
            invFun := fun ab => ⟨ab, by simp [cv]; ring⟩
            left_inv := fun x => rfl
            right_inv := fun ab => rfl }
  rw [this, Fintype.card_prod, ZMod.card]

lemma cv_ne_one {u : U} (hu : u ≠ 1) : cv u ≠ 1 := by
  intro h
  apply hu
  apply Subtype.ext
  apply Units.ext
  simpa [cv] using h

lemma card_fib_ne (w : U × U) (hw : w ≠ (1, 1)) : Fintype.card (Fib U w) = p := by
  obtain ⟨u, v⟩ := w
  by_cases hu : u = 1
  · subst hu
    have hv : v ≠ 1 := by
      intro hv; exact hw (by rw [hv])
    have hv' : cv v - 1 ≠ 0 := sub_ne_zero.2 (cv_ne_one U hv)
    refine (Fintype.card_congr ?_).trans (ZMod.card p)
    refine { toFun := fun x => x.1.2
             invFun := fun b => ⟨(0, b), by simp [cv]⟩
             left_inv := ?_
             right_inv := fun b => rfl }
    rintro ⟨⟨a, b⟩, h⟩
    have h1 : (cv v - 1) * a = 0 := by
      simp only [cv_one] at h
      linear_combination -h
    have ha : a = 0 := (mul_eq_zero.1 h1).resolve_left hv'
    subst ha
    rfl
  · have hu' : cv u - 1 ≠ 0 := sub_ne_zero.2 (cv_ne_one U hu)
    refine (Fintype.card_congr ?_).trans (ZMod.card p)
    refine { toFun := fun x => x.1.1
             invFun := fun a => ⟨(a, (cv v - 1) / (cv u - 1) * a), ?_⟩
             left_inv := ?_
             right_inv := fun a => rfl }
    · show a + cv u * ((cv v - 1) / (cv u - 1) * a) = (cv v - 1) / (cv u - 1) * a + cv v * a
      field_simp
      ring
    · rintro ⟨⟨a, b⟩, h⟩
      have h' : a + cv u * b = b + cv v * a := h
      have hb : b = (cv v - 1) / (cv u - 1) * a := by
        field_simp
        linear_combination h'
      subst hb
      rfl

/-- Number of commuting pairs: `p^2 + (n^2 - 1) p`. -/
lemma card_comm_frob :
    Nat.card {q : Frob p U × Frob p U // Commute q.1 q.2} + p =
      p * p + Nat.card U * Nat.card U * p := by
  rw [Nat.card_congr (commEquiv U), Nat.card_eq_fintype_card, Fintype.card_sigma]
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ ((1 : U), (1 : U)))]
  rw [card_fib_one]
  have hs : ∑ w ∈ (Finset.univ : Finset (U × U)).erase (1, 1), Fintype.card (Fib U w)
      = ∑ w ∈ (Finset.univ : Finset (U × U)).erase (1, 1), p := by
    apply Finset.sum_congr rfl
    intro w hw
    exact card_fib_ne U w (Finset.ne_of_mem_erase hw)
  rw [hs, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ _), Finset.card_univ,
    Fintype.card_prod, smul_eq_mul, Nat.card_eq_fintype_card (α := U)]
  have h1 : 1 ≤ Fintype.card U * Fintype.card U :=
    Nat.one_le_iff_ne_zero.2 (by positivity)
  zify [h1]
  ring

/-- **Class number of the Frobenius group** `C_p ⋊ C_n`: `n * k = p + n^2 - 1`. -/
theorem card_conjClasses_frob :
    Nat.card U * Nat.card (ConjClasses (Frob p U)) + 1 = p + Nat.card U * Nat.card U := by
  have h := card_comm_frob U
  rw [card_comm_eq_card_conjClasses_mul_card, card_frob] at h
  have hp0 : 0 < p := hp.out.pos
  generalize Nat.card (ConjClasses (Frob p U)) = k at h ⊢
  generalize Nat.card U = n at h ⊢
  -- h : k * (p * n) + p = p * p + n * n * p
  have : (n * k + 1) * p = (p + n * n) * p := by
    calc (n * k + 1) * p = k * (p * n) + p := by ring
      _ = p * p + n * n * p := h
      _ = (p + n * n) * p := by ring
  exact Nat.eq_of_mul_eq_mul_right hp0 this

lemma frob_nonabelian (hU : 2 ≤ Nat.card U) : ∃ a b : Frob p U, a * b ≠ b * a := by
  obtain ⟨u, hu⟩ : ∃ u : U, u ≠ 1 := by
    by_contra h
    push_neg at h
    haveI : Nontrivial U := Finite.one_lt_card_iff_nontrivial.mp (by omega)
    obtain ⟨u, hu⟩ := exists_ne (1 : U)
    exact hu (h u)
  refine ⟨Frob.mk 0 u, Frob.mk 1 1, ?_⟩
  intro h
  have := congrArg Frob.a h
  simp only [mul_a, Frob.a_mk, Frob.u_mk] at this
  apply cv_ne_one U hu
  simpa [cv] using this

/-- Existence of a subgroup of `(ZMod p)ˣ` of order `n` for `n ∣ p - 1`. -/
lemma exists_subgroup_card (n : ℕ) (hn : n ∣ p - 1) :
    ∃ U : Subgroup (ZMod p)ˣ, Nat.card U = n := by
  have hn' : n ∣ Fintype.card (ZMod p)ˣ := by rwa [ZMod.card_units]
  have hc := IsCyclic.card_orderOf_eq_totient hn'
  have hpos : 0 < n := Nat.pos_of_dvd_of_pos hn (by have := hp.out.two_le; omega)
  have htot : 0 < Nat.totient n := Nat.totient_pos.2 hpos
  rw [← hc] at htot
  obtain ⟨a, ha⟩ := Finset.card_pos.1 htot
  simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha
  exact ⟨Subgroup.zpowers a, by rw [Nat.card_zpowers, ha]⟩

/-- Frobenius witnesses: if `p` prime, `n` odd, `3 ≤ n`, `n ∣ p - 1` then
`KPred (n + (p - 1) / n)`. -/
theorem kpred_frob (p n : ℕ) (hp : p.Prime) (hn : Odd n) (h3 : 3 ≤ n) (hd : n ∣ p - 1) :
    KPred (n + (p - 1) / n) := by
  haveI : Fact p.Prime := ⟨hp⟩
  obtain ⟨U, hU⟩ := exists_subgroup_card (p := p) n hd
  have hp2 : p ≠ 2 := by
    rintro rfl
    have := Nat.le_of_dvd (by norm_num) hd
    omega
  refine ⟨Frob p U, inferInstance, inferInstance, frob_nonabelian U (by omega), ?_, ?_⟩
  · rw [card_frob, hU]
    exact (hp.odd_of_ne_two hp2).mul hn
  · have h := card_conjClasses_frob U
    rw [hU] at h
    obtain ⟨m, hm⟩ := hd
    have hp1 : 1 ≤ p := hp.one_lt.le
    have hn0 : 0 < n := by omega
    rw [hm, Nat.mul_div_cancel_left _ hn0]
    -- n * k + n*n = p + n*n*n, p = n*m + 1
    have hpm : p = n * m + 1 := by omega
    generalize Nat.card (ConjClasses (Frob p U)) = k at h ⊢
    rw [hpm] at h
    have : n * k = n * (n + m) := by rw [mul_add]; linarith
    exact Nat.eq_of_mul_eq_mul_left hn0 this

/-! ### Direct products with cyclic groups -/

theorem card_conjClasses_prod_mul (G : Type) [Group G] [Finite G] (s : ℕ) [NeZero s] :
    Nat.card (ConjClasses (G × Multiplicative (ZMod s))) = Nat.card (ConjClasses G) * s := by
  have h := commProb_prod G (Multiplicative (ZMod s))
  have hM : Nat.card (Multiplicative (ZMod s)) = s := by
    rw [show Nat.card (Multiplicative (ZMod s)) = Nat.card (ZMod s) from rfl, Nat.card_zmod]
  rw [commProb_def', commProb_def', commProb_eq_one, mul_one, Nat.card_prod, hM] at h
  have hG : (Nat.card G : ℚ) ≠ 0 := by exact_mod_cast Nat.card_pos.ne'
  have hs0 : (s : ℚ) ≠ 0 := by exact_mod_cast NeZero.ne s
  push_cast at h
  rw [div_eq_div_iff (mul_ne_zero hG hs0) hG] at h
  have h2 : (Nat.card (ConjClasses (G × Multiplicative (ZMod s))) : ℚ) =
      Nat.card (ConjClasses G) * s := by
    apply mul_right_cancel₀ hG
    linear_combination h
  exact_mod_cast h2

theorem kpred_mul {d : ℕ} (hd : KPred d) (s : ℕ) (hs : Odd s) : KPred (d * s) := by
  obtain ⟨G, _, hfin, ⟨a, b, hab⟩, hodd, hk⟩ := hd
  haveI : NeZero s := ⟨by rintro rfl; simp at hs⟩
  refine ⟨G × Multiplicative (ZMod s), inferInstance, inferInstance,
    ⟨(a, 1), (b, 1), ?_⟩, ?_, ?_⟩
  · intro h; exact hab (congrArg Prod.fst h)
  · rw [Nat.card_prod, show Nat.card (Multiplicative (ZMod s)) = Nat.card (ZMod s) from rfl,
      Nat.card_zmod]
    exact hodd.mul hs
  · rw [card_conjClasses_prod_mul, hk]

/-! ### Small cases and the reduction -/

theorem kpred_5 : KPred 5 := by
  simpa using kpred_frob 7 3 (by norm_num) (by decide) le_rfl (by norm_num)

theorem kpred_7 : KPred 7 := by
  simpa using kpred_frob 13 3 (by norm_num) (by decide) le_rfl (by norm_num)

theorem kpred_9 : KPred 9 := by
  simpa using kpred_frob 19 3 (by norm_num) (by decide) le_rfl (by norm_num)

/-- `n * (q - n) + 1` prime gives `KPred q`. -/
theorem kpred_of_witness (q n : ℕ) (hn : Odd n) (h3 : 3 ≤ n) (hnq : n < q)
    (hP : (n * (q - n) + 1).Prime) : KPred q := by
  have h := kpred_frob (n * (q - n) + 1) n hP hn h3 (by simp)
  have hn0 : 0 < n := by omega
  rwa [Nat.add_sub_cancel, Nat.mul_div_cancel_left _ hn0, Nat.add_sub_cancel' hnq.le] at h

/-- **Reduction (pointwise).** If every prime factor `q ≥ 5` of an odd `t > 3` is attained,
then `t` is attained. -/
theorem kpred_of_prime_dvd (t : ℕ) (ht : 3 < t) (hodd : Odd t)
    (hprim : ∀ q, q.Prime → 5 ≤ q → q ∣ t → KPred q) : KPred t := by
  by_cases h : ∃ q, q.Prime ∧ 5 ≤ q ∧ q ∣ t
  · obtain ⟨q, hq, hq5, hqt⟩ := h
    obtain ⟨s, rfl⟩ := hqt
    exact kpred_mul (hprim q hq hq5 (dvd_mul_right _ _)) s (Nat.Odd.of_mul_right hodd)
  · -- all prime factors of t are 3 (t odd), so t = 3^k with k ≥ 2, hence 9 ∣ t
    push_neg at h
    have h3 : ∀ q, q.Prime → q ∣ t → q = 3 := by
      intro q hq hqt
      have h5 : q < 5 := by
        by_contra hc; exact h q hq (by omega) hqt
      have h2 : q ≠ 2 := by
        rintro rfl
        exact (Nat.not_even_iff_odd.2 hodd) (even_iff_two_dvd.2 hqt)
      interval_cases q <;> first | rfl | exact absurd rfl h2 | (exfalso; norm_num at hq)
    have ht0 : t ≠ 0 := by omega
    have hpow : t = 3 ^ t.primeFactorsList.length :=
      Nat.eq_prime_pow_of_unique_prime_dvd ht0 (fun hd hdt => h3 _ hd hdt)
    generalize t.primeFactorsList.length = k at hpow
    subst hpow
    have hk : 2 ≤ k := by
      by_contra hc
      push_neg at hc
      interval_cases k <;> simp at ht
    have h9 : 3 ^ k = 9 * 3 ^ (k - 2) := by
      conv_lhs => rw [show k = 2 + (k - 2) by omega]
      rw [pow_add]; norm_num
    rw [h9]
    exact kpred_mul kpred_9 _ (Odd.pow (by decide))

/-- **Reduction.** If every prime `q ≥ 5` is attained, every odd `t > 3` is attained. -/
theorem kpred_of_primes (hprim : ∀ q, q.Prime → 5 ≤ q → KPred q) :
    ∀ t > 3, Odd t → KPred t :=
  fun t ht hodd => kpred_of_prime_dvd t ht hodd (fun q hq h5 _ => hprim q hq h5)

/-- **Conditional resolution of Kourovka 20.51**: it suffices that every prime `q ≥ 5`
admits an odd `n`, `3 ≤ n < q`, with `n * (q - n) + 1` prime. -/
theorem kourovka_20_51_of_primes
    (hyp : ∀ q, q.Prime → 5 ≤ q → ∃ n, Odd n ∧ 3 ≤ n ∧ n < q ∧ (n * (q - n) + 1).Prime) :
    ∀ t > 3, Odd t → ∃ (G : Type) (_ : Group G), Finite G ∧ (∃ a b : G, a * b ≠ b * a) ∧
      Odd (Nat.card G) ∧ Nat.card (ConjClasses G) = t := by
  apply kpred_of_primes
  intro q hq hq5
  obtain ⟨n, hn, h3, hnq, hP⟩ := hyp q hq hq5
  exact kpred_of_witness q n hn h3 hnq hP

/-- Unconditional small range: every odd `t` with `3 < t ≤ 200` is attained
(explicit Frobenius witnesses `C_P ⋊ C_n`, `n ∈ {3,5,7,9}`). -/
theorem kpred_le_200 : ∀ t, 3 < t → t ≤ 200 → Odd t → KPred t := by
  intro t ht htB hodd
  apply kpred_of_prime_dvd t ht hodd
  intro q hq h5 hqt
  have hqB : q ≤ 200 := (Nat.le_of_dvd (by omega) hqt).trans htB
  interval_cases q <;>
    first
    | (exfalso; norm_num at hq; done)
    | (refine kpred_of_witness _ 3 (by decide) le_rfl (by norm_num) ?_; norm_num; done)
    | (refine kpred_of_witness _ 5 (by decide) (by norm_num) (by norm_num) ?_; norm_num; done)
    | (refine kpred_of_witness _ 7 (by decide) (by norm_num) (by norm_num) ?_; norm_num; done)
    | (refine kpred_of_witness _ 9 (by decide) (by norm_num) (by norm_num) ?_; norm_num; done)

/-! ### Buckley–MacHale (2013), Problem 7, read literally, fails -/

/-- If `3 ∣ n` and `p ≠ 3` is prime, then `3 ∣ p * (n - p) + 1` (for `p < n`). -/
theorem three_dvd_of_three_dvd (n p : ℕ) (hn : 3 ∣ n) (hp : p.Prime) (hp3 : p ≠ 3) (hpn : p < n) :
    3 ∣ p * (n - p) + 1 := by
  have hp3' : ¬ 3 ∣ p := by
    intro h
    exact hp3 ((Nat.prime_dvd_prime_iff_eq (by norm_num) hp).1 h).symm
  obtain ⟨m, rfl⟩ := hn
  have hmod : p % 3 = 1 ∨ p % 3 = 2 := by omega
  have key : (p * (3 * m - p) + 1) + p * p = 3 * (p * m) + 1 := by
    have : p ≤ 3 * m := hpn.le
    zify [this]
    ring
  have hsq : (p * p) % 3 = 1 := by
    rcases hmod with h | h <;> rw [Nat.mul_mod, h]
  generalize p * (3 * m - p) = a at key ⊢
  generalize p * p = b at key hsq
  generalize p * m = c at key
  omega

/-- `n = 21` is not of the form `p + (q-1)/p` with primes `2 < p < q`, `p ∣ q - 1`:
no odd prime `p < 21` makes `p * (21 - p) + 1` prime. -/
theorem bm_problem7_counterexample_21 :
    ∀ p, p < 21 → p.Prime → p ≠ 2 → ¬ (p * (21 - p) + 1).Prime := by
  intro p hp hpp hp2
  interval_cases p <;> revert hpp hp2 <;> norm_num

end

end Kourovka2051
