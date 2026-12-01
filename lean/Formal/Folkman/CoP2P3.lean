/-
Existence of the edge Folkman number `F_e(3,3; H)` for `H = complement (P₂ ∪ P₃)`
(Hassan–Radziszowski–Van Overberghe, arXiv 2605.16542, Problem 1).

`H` lives on `Fin 5` with `0 = a, 1 = b, 2 = c, 3 = d, 4 = e`; it is `K₅` minus `ab, cd, de`,
i.e. edges `ac ad ae bc bd be ce` (`K_{2,3}` plus one edge in the 3-side).  `H_eq_compl` checks
by `decide` that this really is the complement of `P₂ ∪ P₃`.

What is proved here (standard axioms only, no `native_decide`):
* `not_contains_H_of`: every `K₄`-free graph in which every 4-cycle has a chord is `H`-free
  (`H` is understood as a not-necessarily-induced subgraph);
* `TriForest.noK4`, `TriForest.c4Chorded`: the union of a forest of triangles in the sense of
  Reiher–Rödl (Definition 1.5 with `F = K₃`; our `IsTriForest` is slightly more permissive) is
  `K₄`-free and has every 4-cycle chorded, hence is `H`-free;
* `exists_Hfree_arrowing_of_girthRamsey`: assuming the girth Ramsey theorem of Reiher–Rödl
  (arXiv 2308.15589, Theorem 1.6) specialised to `F = K₃`, `r = 2`, `n = 5`, stated as the
  hypothesis `GirthRamseyK3`, there is a finite `H`-free graph `G` with `G → (3,3)^e`.

The girth Ramsey theorem itself is *not* formalised; it is the trust base of the final step.
-/
import Mathlib

namespace FolkmanCoP2P3

/-! ### The graph `H` -/

/-- Edge predicate of `H` on `Fin 5` (symmetric by construction). -/
def hRel (i j : Fin 5) : Prop :=
  (i.val, j.val) ∈ ([(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,4)] : List (ℕ × ℕ)) ∨
  (j.val, i.val) ∈ ([(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,4)] : List (ℕ × ℕ))

instance : DecidableRel hRel := fun i j => by unfold hRel; infer_instance

/-- `H = complement (P₂ ∪ P₃)`, i.e. `K₅ − {ab, cd, de}`. -/
def H : SimpleGraph (Fin 5) where
  Adj := hRel
  symm := ⟨by intro i j h; unfold hRel at *; tauto⟩
  loopless := ⟨by intro i h; revert h; revert i; decide⟩

instance : DecidableRel H.Adj := fun i j => (inferInstance : Decidable (hRel i j))

/-- Edge predicate of `P₂ ∪ P₃` on `Fin 5`: `ab` and the path `c – d – e`. -/
def p23Rel (i j : Fin 5) : Prop :=
  (i.val, j.val) ∈ ([(0,1),(2,3),(3,4)] : List (ℕ × ℕ)) ∨
  (j.val, i.val) ∈ ([(0,1),(2,3),(3,4)] : List (ℕ × ℕ))

instance : DecidableRel p23Rel := fun i j => by unfold p23Rel; infer_instance

/-- The graph `P₂ ∪ P₃`. -/
def P23 : SimpleGraph (Fin 5) where
  Adj := p23Rel
  symm := ⟨by intro i j h; unfold p23Rel at *; tauto⟩
  loopless := ⟨by intro i h; revert h; revert i; decide⟩

instance : DecidableRel P23.Adj := fun i j => (inferInstance : Decidable (p23Rel i j))

/-- Fidelity check: `H` is the complement of `P₂ ∪ P₃`. -/
theorem H_eq_compl : H = P23ᶜ := by
  ext i j
  simp only [SimpleGraph.compl_adj]
  show hRel i j ↔ i ≠ j ∧ ¬ p23Rel i j
  revert i j; decide

/-! ### Containment and the local conditions -/

/-- `G` contains `T` as a (not necessarily induced) subgraph. -/
def Contains {V : Type*} {k : ℕ} (G : SimpleGraph V) (T : SimpleGraph (Fin k)) : Prop :=
  ∃ f : Fin k → V, Function.Injective f ∧ ∀ i j, T.Adj i j → G.Adj (f i) (f j)

/-- `G` has no `K₄`. -/
def NoK4 {V : Type*} (G : SimpleGraph V) : Prop :=
  ∀ a b c d, G.Adj a b → G.Adj a c → G.Adj a d → G.Adj b c → G.Adj b d → G.Adj c d → False

/-- Every 4-cycle `a b c d` of `G` has a chord. -/
def C4Chorded {V : Type*} (G : SimpleGraph V) : Prop :=
  ∀ a b c d, G.Adj a b → G.Adj b c → G.Adj c d → G.Adj d a → a ≠ c → b ≠ d →
    G.Adj a c ∨ G.Adj b d

/-- **Key lemma.** A `K₄`-free graph all of whose 4-cycles have a chord does not contain
`H = complement (P₂ ∪ P₃)`. -/
theorem not_contains_H_of {V : Type*} (G : SimpleGraph V) (h4 : NoK4 G) (hc : C4Chorded G) :
    ¬ Contains G H := by
  rintro ⟨f, hf, hadj⟩
  have e : ∀ i j : Fin 5, hRel i j → G.Adj (f i) (f j) := fun i j h => hadj i j h
  have ac := e 0 2 (by decide); have ad := e 0 3 (by decide); have ae := e 0 4 (by decide)
  have bc := e 1 2 (by decide); have bd := e 1 3 (by decide); have be := e 1 4 (by decide)
  have ce := e 2 4 (by decide)
  have nab : f 0 ≠ f 1 := fun h => absurd (hf h) (by decide)
  have ncd : f 2 ≠ f 3 := fun h => absurd (hf h) (by decide)
  have nde : f 3 ≠ f 4 := fun h => absurd (hf h) (by decide)
  -- 4-cycle a – c – b – d – a
  rcases hc (f 0) (f 2) (f 1) (f 3) ac bc.symm bd ad.symm nab ncd with hab | hcd
  · -- K₄ on a b c e
    exact h4 (f 0) (f 1) (f 2) (f 4) hab ac ae bc be ce
  · -- 4-cycle a – d – b – e – a
    rcases hc (f 0) (f 3) (f 1) (f 4) ad bd.symm be ae.symm nab nde with hab | hde
    · exact h4 (f 0) (f 1) (f 2) (f 4) hab ac ae bc be ce
    · -- K₄ on a c d e
      exact h4 (f 0) (f 2) (f 3) (f 4) ac ad ae hcd ce hde

/-! ### Forests of triangles (Reiher–Rödl, Definition 1.5 with `F = K₃`) -/

section Forest

variable {V : Type*} [DecidableEq V]

/-- Vertices covered by a list of triangles. -/
def Covered (L : List (Finset V)) (v : V) : Prop := ∃ S ∈ L, v ∈ S

/-- A forest of triangles, newest triangle first.  Each new triangle `T` (a 3-set) meets the
previously covered vertices in a set `z` that has at most one element or is contained in an
earlier triangle (RR require `z` to be an edge of an earlier copy; allowing `z ⊆ S` is weaker
and only enlarges the class). -/
def IsTriForest : List (Finset V) → Prop
  | [] => True
  | T :: L => IsTriForest L ∧ T.card = 3 ∧
      ((∀ x ∈ T, ∀ y ∈ T, Covered L x → Covered L y → x = y) ∨
       ∃ S ∈ L, ∀ x ∈ T, Covered L x → x ∈ S)

/-- The union graph of a list of triangles. -/
def unionGraph (L : List (Finset V)) : SimpleGraph V where
  Adj u w := u ≠ w ∧ ∃ S ∈ L, u ∈ S ∧ w ∈ S
  symm := ⟨by
    rintro u w ⟨h, S, hS, hu, hw⟩
    exact ⟨Ne.symm h, S, hS, hw, hu⟩⟩
  loopless := ⟨by
    intro u h
    exact h.1 rfl⟩

omit [DecidableEq V] in
lemma covered_of_adj {L : List (Finset V)} {u w : V} (h : (unionGraph L).Adj u w) :
    Covered L u := by
  obtain ⟨-, S, hS, hu, -⟩ := h
  exact ⟨S, hS, hu⟩

omit [DecidableEq V] in
/-- Edges of the new union between previously covered vertices are old edges. -/
lemma old_adj {T : Finset V} {L : List (Finset V)} (hF : IsTriForest (T :: L)) {u w : V}
    (hu : Covered L u) (hw : Covered L w) (h : (unionGraph (T :: L)).Adj u w) :
    (unionGraph L).Adj u w := by
  obtain ⟨hne, S, hS, huS, hwS⟩ := h
  rcases List.mem_cons.1 hS with rfl | hS'
  · rcases hF.2.2 with h1 | ⟨S', hS', hsub⟩
    · exact absurd (h1 u huS w hwS hu hw) hne
    · exact ⟨hne, S', hS', hsub u huS hu, hsub w hwS hw⟩
  · exact ⟨hne, S, hS', huS, hwS⟩

omit [DecidableEq V] in
/-- A vertex not covered before the newest triangle `T` has all its neighbours inside `T`. -/
lemma new_adj {T : Finset V} {L : List (Finset V)} {v w : V} (hv : ¬ Covered L v)
    (h : (unionGraph (T :: L)).Adj v w) : v ∈ T ∧ w ∈ T := by
  obtain ⟨-, S, hS, hvS, hwS⟩ := h
  rcases List.mem_cons.1 hS with rfl | hS'
  · exact ⟨hvS, hwS⟩
  · exact absurd ⟨S, hS', hvS⟩ hv

/-- In a 3-set, three elements distinct from a fourth element of the set cannot be pairwise
distinct. -/
lemma card3_pigeon {T : Finset V} (hT : T.card = 3) {v x y z : V} (hv : v ∈ T) (hx : x ∈ T)
    (hy : y ∈ T) (hz : z ∈ T) (hvx : v ≠ x) (hvy : v ≠ y) (hvz : v ≠ z) (hxy : x ≠ y)
    (hxz : x ≠ z) (hyz : y ≠ z) : False := by
  have hsub : ({v, x, y, z} : Finset V) ⊆ T := by
    intro t ht
    simp only [Finset.mem_insert, Finset.mem_singleton] at ht
    rcases ht with rfl | rfl | rfl | rfl <;> assumption
  have hc : ({v, x, y, z} : Finset V).card = 4 := by
    rw [Finset.card_insert_of_notMem (by simp [hvx, hvy, hvz]),
      Finset.card_insert_of_notMem (by simp [hxy, hxz]),
      Finset.card_insert_of_notMem (by simp [hyz]), Finset.card_singleton]
  have := Finset.card_le_card hsub
  omega

theorem TriForest.noK4 : ∀ (L : List (Finset V)), IsTriForest L → NoK4 (unionGraph L)
  | [], _ => by
      intro a b _ _ hab
      obtain ⟨-, S, hS, -⟩ := hab
      simp at hS
  | T :: L, hF => by
      have ih := TriForest.noK4 L hF.1
      intro a b c d hab hac had hbc hbd hcd
      by_cases ca : Covered L a
      · by_cases cb : Covered L b
        · by_cases cc : Covered L c
          · by_cases cd : Covered L d
            · exact ih a b c d (old_adj hF ca cb hab) (old_adj hF ca cc hac)
                (old_adj hF ca cd had) (old_adj hF cb cc hbc) (old_adj hF cb cd hbd)
                (old_adj hF cc cd hcd)
            · have h1 := new_adj cd had.symm; have h2 := new_adj cd hbd.symm
              have h3 := new_adj cd hcd.symm
              exact card3_pigeon hF.2.1 h1.1 h1.2 h2.2 h3.2 had.ne.symm hbd.ne.symm
                hcd.ne.symm hab.ne hac.ne hbc.ne
          · have h1 := new_adj cc hac.symm; have h2 := new_adj cc hbc.symm
            have h3 := new_adj cc hcd
            exact card3_pigeon hF.2.1 h1.1 h1.2 h2.2 h3.2 hac.ne.symm hbc.ne.symm hcd.ne hab.ne
              had.ne hbd.ne
        · have h1 := new_adj cb hab.symm; have h2 := new_adj cb hbc
          have h3 := new_adj cb hbd
          exact card3_pigeon hF.2.1 h1.1 h1.2 h2.2 h3.2 hab.ne.symm hbc.ne hbd.ne hac.ne had.ne
            hcd.ne
      · have h1 := new_adj ca hab; have h2 := new_adj ca hac; have h3 := new_adj ca had
        exact card3_pigeon hF.2.1 h1.1 h1.2 h2.2 h3.2 hab.ne hac.ne had.ne hbc.ne hbd.ne hcd.ne

omit [DecidableEq V] in
/-- A new vertex `v` on a 4-cycle: its two cycle-neighbours lie in the newest triangle and are
therefore adjacent. -/
lemma chord_at_new {T : Finset V} {L : List (Finset V)} {v x y : V} (hv : ¬ Covered L v)
    (hx : (unionGraph (T :: L)).Adj v x) (hy : (unionGraph (T :: L)).Adj v y) (hxy : x ≠ y) :
    (unionGraph (T :: L)).Adj x y :=
  ⟨hxy, T, List.mem_cons_self .., (new_adj hv hx).2, (new_adj hv hy).2⟩

omit [DecidableEq V] in
lemma unionGraph_mono {T : Finset V} {L : List (Finset V)} {u w : V}
    (h : (unionGraph L).Adj u w) : (unionGraph (T :: L)).Adj u w := by
  obtain ⟨hne, S, hS, hu, hw⟩ := h
  exact ⟨hne, S, List.mem_cons_of_mem _ hS, hu, hw⟩

omit [DecidableEq V] in
theorem TriForest.c4Chorded : ∀ (L : List (Finset V)), IsTriForest L →
    C4Chorded (unionGraph L)
  | [], _ => by
      intro a b _ _ hab
      obtain ⟨-, S, hS, -⟩ := hab
      simp at hS
  | T :: L, hF => by
      have ih := TriForest.c4Chorded L hF.1
      intro a b c d hab hbc hcd hda hac hbd
      by_cases ca : Covered L a
      · by_cases cb : Covered L b
        · by_cases cc : Covered L c
          · by_cases cd : Covered L d
            · rcases ih a b c d (old_adj hF ca cb hab) (old_adj hF cb cc hbc)
                (old_adj hF cc cd hcd) (old_adj hF cd ca hda) hac hbd with h | h
              · exact Or.inl (unionGraph_mono h)
              · exact Or.inr (unionGraph_mono h)
            · exact Or.inl (chord_at_new cd hda hcd.symm hac)
          · exact Or.inr (chord_at_new cc hbc.symm hcd hbd)
        · exact Or.inl (chord_at_new cb hab.symm hbc hac)
      · exact Or.inr (chord_at_new ca hab hda.symm hbd)

/-- The union of a forest of triangles is `H`-free. -/
theorem TriForest.not_contains_H (L : List (Finset V)) (hF : IsTriForest L) :
    ¬ Contains (unionGraph L) H :=
  not_contains_H_of _ (TriForest.noK4 L hF) (TriForest.c4Chorded L hF)

end Forest

/-! ### Conditional existence theorem -/

/-- `G → (3,3)^e`: every red/blue colouring of the edges has a monochromatic triangle. -/
def Arrows33 {V : Type*} (G : SimpleGraph V) : Prop :=
  ∀ col : Sym2 V → Bool, ∃ x y z, G.Adj x y ∧ G.Adj y z ∧ G.Adj x z ∧
    col s(x, y) = col s(y, z) ∧ col s(y, z) = col s(x, z)

/-- The 5-vertex configuration of `G` given by `f` is a *partial `K₃`-forest*: it is an
induced subgraph of the union of some forest of triangles (RR, Definition 1.5). -/
def PartialForest5 {V : Type*} (G : SimpleGraph V) (f : Fin 5 → V) : Prop :=
  ∃ (W : Type) (_ : DecidableEq W) (L : List (Finset W)) (g : Fin 5 → W),
    IsTriForest L ∧ Function.Injective g ∧
    ∀ i j, G.Adj (f i) (f j) ↔ (unionGraph L).Adj (g i) (g j)

/-- If every 5-vertex configuration of `G` is a partial `K₃`-forest, then `G` is `H`-free. -/
theorem not_contains_H_of_local {V : Type*} (G : SimpleGraph V)
    (hloc : ∀ f : Fin 5 → V, Function.Injective f → PartialForest5 G f) : ¬ Contains G H := by
  rintro ⟨f, hf, hadj⟩
  obtain ⟨W, _, L, g, hL, hg, hiff⟩ := hloc f hf
  exact TriForest.not_contains_H L hL ⟨g, hg, fun i j h => (hiff i j).1 (hadj i j h)⟩

/-- Reiher–Rödl, *The girth Ramsey theorem* (arXiv 2308.15589), Theorem 1.6, specialised to
`F = K₃`, `r = 2`, `n = 5`: there is a finite graph `G` with `G → (K₃)₂` such that every set of
at most 5 vertices induces a partial `K₃`-forest.  **Not proved here; used as a hypothesis.** -/
def GirthRamseyK3 : Prop :=
  ∃ (V : Type) (_ : Fintype V) (G : SimpleGraph V), Arrows33 G ∧
    ∀ f : Fin 5 → V, Function.Injective f → PartialForest5 G f

/-- **Main theorem (conditional on the girth Ramsey theorem).** There is a finite graph that
does not contain `complement (P₂ ∪ P₃)` and arrows `(3,3)^e`; i.e. `F_e(3,3; \bar{P₂ ∪ P₃})`
exists. -/
theorem exists_Hfree_arrowing_of_girthRamsey (hRR : GirthRamseyK3) :
    ∃ (V : Type) (_ : Fintype V) (G : SimpleGraph V), Arrows33 G ∧ ¬ Contains G P23ᶜ := by
  obtain ⟨V, hV, G, hA, hloc⟩ := hRR
  exact ⟨V, hV, G, hA, H_eq_compl ▸ not_contains_H_of_local G hloc⟩

end FolkmanCoP2P3

#print axioms FolkmanCoP2P3.H_eq_compl
#print axioms FolkmanCoP2P3.not_contains_H_of
#print axioms FolkmanCoP2P3.TriForest.not_contains_H
#print axioms FolkmanCoP2P3.exists_Hfree_arrowing_of_girthRamsey
