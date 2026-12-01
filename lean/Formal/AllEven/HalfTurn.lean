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

end AllEven

#print axioms AllEven.not_isAllEven_of_halfTurn
#print axioms AllEven.not_isAllEven_of_centrallySymmetric
