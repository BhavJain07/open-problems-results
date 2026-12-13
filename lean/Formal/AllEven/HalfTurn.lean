import Mathlib

/-!
# All-even sets in ℝ³: a symmetry obstruction

Kalmanovich–Nivasch (arXiv:2610.38864) call a finite nonempty `S ⊂ ℝ³` *all-even* if for
every direction `u ≠ 0` the number of planes perpendicular to `u` meeting `S`, i.e. the
number of distinct values of `p ↦ ⟪u, p⟫` on `S`, is even.  They observe that a
centrally symmetric set is never all-even.

Here we prove a general reversal criterion and deduce that **no set invariant under a
half-turn** (rotation by `π` about the `z`-axis, `(x,y,z) ↦ (-x,-y,z)`) is all-even, which
in particular rules out every symmetry group containing a 2-fold rotation (e.g. `T`, `T_d`,
`O`, `D_n`) for all-even sets.  (Line-all-even sets *can* have such symmetry: the 316-point
`T_d`-invariant line-all-even set refuting KN Conjecture 2.1.)
Central symmetry is recovered as a corollary.
-/

namespace AllEven

/-- Dot product on `ℝ³ = Fin 3 → ℝ`. -/
def dot (u p : Fin 3 → ℝ) : ℝ := u 0 * p 0 + u 1 * p 1 + u 2 * p 2

/-- Number of planes perpendicular to `u` that meet `S`. -/
noncomputable def planeCount (S : Finset (Fin 3 → ℝ)) (u : Fin 3 → ℝ) : ℕ :=
  (S.image (dot u)).card

/-- `S` is all-even: nonempty, and every nonzero direction meets an even number of planes. -/
def IsAllEven (S : Finset (Fin 3 → ℝ)) : Prop :=
  S.Nonempty ∧ ∀ u : Fin 3 → ℝ, u ≠ 0 → Even (planeCount S u)

/-- A finite set of reals closed under negation and containing `0` has odd cardinality. -/
theorem odd_card_of_neg_closed (V : Finset ℝ) (h0 : (0 : ℝ) ∈ V)
    (hneg : ∀ v ∈ V, -v ∈ V) : Odd V.card := by
  classical
  set P := V.filter (fun x => 0 < x) with hP
  set N := V.filter (fun x => x < 0) with hN
  have hNP : N = P.image (fun x => -x) := by
    ext x
    simp only [hN, hP, Finset.mem_filter, Finset.mem_image]
    constructor
    · rintro ⟨hx, hxneg⟩
      exact ⟨-x, ⟨hneg x hx, by linarith⟩, by ring⟩
    · rintro ⟨y, ⟨hy, hypos⟩, rfl⟩
      exact ⟨hneg y hy, by linarith⟩
  have hcardN : N.card = P.card := by
    rw [hNP]
    exact Finset.card_image_of_injective _ neg_injective
  have hsplit : V = insert 0 (P ∪ N) := by
    ext x
    simp only [hN, hP, Finset.mem_insert, Finset.mem_union, Finset.mem_filter]
    constructor
    · intro hx
      rcases lt_trichotomy x 0 with h | h | h
      · exact Or.inr (Or.inr ⟨hx, h⟩)
      · exact Or.inl h
      · exact Or.inr (Or.inl ⟨hx, h⟩)
    · rintro (rfl | ⟨hx, _⟩ | ⟨hx, _⟩)
      · exact h0
      · exact hx
      · exact hx
  have h0PN : (0 : ℝ) ∉ P ∪ N := by
    simp [hP, hN]
  have hdisj : Disjoint P N := by
    rw [Finset.disjoint_left]
    intro x hxP hxN
    simp only [hP, hN, Finset.mem_filter] at hxP hxN
    linarith [hxP.2, hxN.2]
  rw [hsplit, Finset.card_insert_of_notMem h0PN, Finset.card_union_of_disjoint hdisj, hcardN]
  exact ⟨P.card, by ring⟩

/-- **Reversal criterion.** If some direction `u ≠ 0` has `⟪u,p⟫ = 0` for a point `p ∈ S` and
the value set `{⟪u,q⟫ : q ∈ S}` is closed under negation, then `u` meets an odd number of
planes, so `S` is not all-even. -/
theorem not_isAllEven_of_reversal (S : Finset (Fin 3 → ℝ)) (u : Fin 3 → ℝ) (hu : u ≠ 0)
    (p : Fin 3 → ℝ) (hp : p ∈ S) (hup : dot u p = 0)
    (hrev : ∀ q ∈ S, ∃ q' ∈ S, dot u q' = - dot u q) : ¬ IsAllEven S := by
  classical
  rintro ⟨_, hall⟩
  have hodd : Odd (planeCount S u) := by
    apply odd_card_of_neg_closed
    · exact Finset.mem_image.mpr ⟨p, hp, hup⟩
    · intro v hv
      obtain ⟨q, hq, rfl⟩ := Finset.mem_image.mp hv
      obtain ⟨q', hq', h'⟩ := hrev q hq
      exact Finset.mem_image.mpr ⟨q', hq', h'⟩
  exact (Nat.not_even_iff_odd.mpr hodd) (hall u hu)

/-- The half-turn about the `z`-axis. -/
def halfTurn (q : Fin 3 → ℝ) : Fin 3 → ℝ := ![-q 0, -q 1, q 2]

/-- A horizontal direction orthogonal to `p` (nonzero). -/
noncomputable def perpH (p : Fin 3 → ℝ) : Fin 3 → ℝ :=
  if p 0 = 0 ∧ p 1 = 0 then ![1, 0, 0] else ![-p 1, p 0, 0]

lemma perpH_ne_zero (p : Fin 3 → ℝ) : perpH p ≠ 0 := by
  unfold perpH
  split_ifs with h
  · intro h1
    have := congrFun h1 0
    simp at this
  · intro h1
    have e0 := congrFun h1 0
    have e1 := congrFun h1 1
    simp at e0 e1
    exact h ⟨e1, e0⟩

lemma dot_perpH_self (p : Fin 3 → ℝ) : dot (perpH p) p = 0 := by
  unfold perpH dot
  split_ifs with h
  · simp [h.1]
  · simp; ring

lemma dot_perpH_halfTurn (p q : Fin 3 → ℝ) :
    dot (perpH p) (halfTurn q) = - dot (perpH p) q := by
  unfold perpH dot halfTurn
  split_ifs <;> simp <;> ring

/-- **No half-turn-symmetric set is all-even.** -/
theorem not_isAllEven_of_halfTurn (S : Finset (Fin 3 → ℝ))
    (hS : ∀ q ∈ S, halfTurn q ∈ S) : ¬ IsAllEven S := by
  rintro hAE
  obtain ⟨p, hp⟩ := hAE.1
  exact not_isAllEven_of_reversal S (perpH p) (perpH_ne_zero p) p hp (dot_perpH_self p)
    (fun q hq => ⟨halfTurn q, hS q hq, dot_perpH_halfTurn p q⟩) hAE

/-- **No centrally symmetric set is all-even** (KN, Section 1). -/
theorem not_isAllEven_of_centrallySymmetric (S : Finset (Fin 3 → ℝ))
    (hS : ∀ q ∈ S, -q ∈ S) : ¬ IsAllEven S := by
  rintro hAE
  obtain ⟨p, hp⟩ := hAE.1
  refine not_isAllEven_of_reversal S (perpH p) (perpH_ne_zero p) p hp (dot_perpH_self p)
    (fun q hq => ⟨-q, hS q hq, ?_⟩) hAE
  unfold dot
  simp only [Pi.neg_apply]
  ring


/-! ## General form: two reversed functionals

A map `σ` *reverses* a functional `u` about a centre `c` if `⟪u, σ q - c⟫ = -⟪u, q - c⟫` for
all `q`.  A half-turn about any axis through `c` reverses every functional orthogonal to the
axis, and the point reflection through `c` reverses every functional. -/

lemma dot_sub (u p q : Fin 3 → ℝ) : dot u (p - q) = dot u p - dot u q := by
  unfold dot; simp only [Pi.sub_apply]; ring

lemma dot_comb (a b : ℝ) (u v x : Fin 3 → ℝ) :
    dot (a • u - b • v) x = a * dot u x - b * dot v x := by
  unfold dot; simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]; ring

lemma dot_smul_sub (k : ℝ) (u a w : Fin 3 → ℝ) :
    dot u (k • a - w) = k * dot u a - dot u w := by
  unfold dot; simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]; ring

/-- Reversal criterion about an arbitrary centre value `t`. -/
theorem not_isAllEven_of_reversal_at (S : Finset (Fin 3 → ℝ)) (u : Fin 3 → ℝ) (hu : u ≠ 0)
    (t : ℝ) (p : Fin 3 → ℝ) (hp : p ∈ S) (hup : dot u p = t)
    (hrev : ∀ q ∈ S, ∃ q' ∈ S, dot u q' = 2 * t - dot u q) : ¬ IsAllEven S := by
  classical
  rintro ⟨_, hall⟩
  have hcard : ((S.image (dot u)).image (fun x => x - t)).card = (S.image (dot u)).card :=
    Finset.card_image_of_injective _ sub_left_injective
  have hodd : Odd ((S.image (dot u)).image (fun x => x - t)).card := by
    apply odd_card_of_neg_closed
    · exact Finset.mem_image.mpr ⟨t, Finset.mem_image.mpr ⟨p, hp, hup⟩, by ring⟩
    · intro v hv
      obtain ⟨w, hw, rfl⟩ := Finset.mem_image.mp hv
      obtain ⟨q, hq, rfl⟩ := Finset.mem_image.mp hw
      obtain ⟨q', hq', h'⟩ := hrev q hq
      exact Finset.mem_image.mpr ⟨dot u q', Finset.mem_image.mpr ⟨q', hq', rfl⟩, by rw [h']; ring⟩
  rw [hcard] at hodd
  exact (Nat.not_even_iff_odd.mpr hodd) (hall u hu)

/-- **Two reversed functionals.** If `σ` maps `S` into itself and reverses two linearly
independent functionals about a common centre `c`, then `S` is not all-even. -/
theorem not_isAllEven_of_two_reversed (S : Finset (Fin 3 → ℝ))
    (σ : (Fin 3 → ℝ) → (Fin 3 → ℝ)) (hS : ∀ q ∈ S, σ q ∈ S) (c u₁ u₂ : Fin 3 → ℝ)
    (h₁ : ∀ q, dot u₁ (σ q - c) = - dot u₁ (q - c))
    (h₂ : ∀ q, dot u₂ (σ q - c) = - dot u₂ (q - c))
    (hind : ∀ a b : ℝ, a • u₁ - b • u₂ = 0 → a = 0 ∧ b = 0) : ¬ IsAllEven S := by
  intro hAE
  obtain ⟨p, hp⟩ := hAE.1
  have key : ∀ u : Fin 3 → ℝ, u ≠ 0 → dot u (p - c) = 0 →
      (∀ q, dot u (σ q - c) = - dot u (q - c)) → False := by
    intro u hu hpu hrevu
    refine not_isAllEven_of_reversal_at S u hu (dot u c) p hp ?_ ?_ hAE
    · rw [dot_sub] at hpu; linarith
    · intro q hq
      refine ⟨σ q, hS q hq, ?_⟩
      have := hrevu q
      rw [dot_sub, dot_sub] at this; linarith
  by_cases h0 : dot u₂ (p - c) • u₁ - dot u₁ (p - c) • u₂ = 0
  · obtain ⟨_, hb⟩ := hind _ _ h0
    have hu1 : u₁ ≠ 0 := by
      intro h
      have := hind 1 0 (by simp [h])
      norm_num at this
    exact key u₁ hu1 hb h₁
  · refine key _ h0 ?_ ?_
    · rw [dot_comb]; ring
    · intro q; rw [dot_comb, dot_comb, h₁, h₂]; ring

/-- **Half-turn about an arbitrary axis.** Let `σ` be the half-turn about the line through `c`
with direction `a ≠ 0`, `σ q = c + (2⟪a,q-c⟫/⟪a,a⟫) a - (q - c)`.  Given any two linearly
independent `u₁, u₂ ⟂ a`, no `σ`-invariant finite set is all-even. -/
theorem not_isAllEven_of_halfTurn_axis (S : Finset (Fin 3 → ℝ)) (c a u₁ u₂ : Fin 3 → ℝ)
    (h1a : dot u₁ a = 0) (h2a : dot u₂ a = 0)
    (hind : ∀ x y : ℝ, x • u₁ - y • u₂ = 0 → x = 0 ∧ y = 0)
    (hS : ∀ q ∈ S, c + ((2 * dot a (q - c) / dot a a) • a - (q - c)) ∈ S) :
    ¬ IsAllEven S := by
  refine not_isAllEven_of_two_reversed S
    (fun q => c + ((2 * dot a (q - c) / dot a a) • a - (q - c))) hS c u₁ u₂ ?_ ?_ hind
  · intro q
    simp only [add_sub_cancel_left]
    rw [dot_smul_sub, h1a]; ring
  · intro q
    simp only [add_sub_cancel_left]
    rw [dot_smul_sub, h2a]; ring

end AllEven

#print axioms AllEven.not_isAllEven_of_halfTurn
#print axioms AllEven.not_isAllEven_of_centrallySymmetric
#print axioms AllEven.not_isAllEven_of_two_reversed
#print axioms AllEven.not_isAllEven_of_halfTurn_axis
