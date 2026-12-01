/-
Switching reconstruction of signed graphs (Cavaleri–Donno–Spessato, arXiv 2611.13901, §2;
question of Bondy–Mercier 2011, §6).

Definitions, following §2 of the paper verbatim:
* A signed graph on vertex set `V` is a simple graph `Γ` together with a signature
  `σ : E(Γ) → {+1, -1}`.  As in the paper we extend `σ` to all pairs of distinct vertices by
  `σ(v,w) = 0` when `v ≁ w`.  So a signed graph is the same as a symmetric function
  `V → V → ℤ` with values in `{-1, 0, 1}` and zero diagonal (`SignedGraph` below); the
  underlying graph is `{v,w}` adjacent iff `σ(v,w) ≠ 0`.
* Isomorphism: a bijection `φ` with `σ₁(u,v) = σ₂(φ u, φ v)` for all `u, v`.
* Switching at `v`: change the sign of every edge incident to `v`.
* Switching deck: the multiset of the `n` isomorphism classes of the switchings at single
  vertices.  Two signed graphs on the same vertex type have the same deck iff there is a
  bijection `π` of vertices with `σ₁` switched at `v` isomorphic to `σ₂` switched at `π v`
  for every `v` (equality of multisets of isomorphism classes).
* Reconstructible: every signed graph with the same deck is isomorphic to it.
-/
import Mathlib

namespace SignedRecon

/-- A signed graph on `V`: signs `σ v w ∈ {-1, 0, 1}` (0 = non-adjacent), symmetric,
no loops. -/
structure SignedGraph (V : Type*) where
  σ : V → V → ℤ
  symm : ∀ v w, σ v w = σ w v
  loopless : ∀ v, σ v v = 0
  range : ∀ v w, σ v w = -1 ∨ σ v w = 0 ∨ σ v w = 1

variable {V : Type*} [DecidableEq V]

/-- Isomorphism of signed graphs (preserves adjacency and signs). -/
def Iso {W : Type*} (G : SignedGraph V) (H : SignedGraph W) : Prop :=
  ∃ φ : V ≃ W, ∀ u v, G.σ u v = H.σ (φ u) (φ v)

/-- The signature switched at vertex `x`: negate the value on every pair with exactly one end
at `x` (so every edge incident to `x` changes sign; non-edges stay `0`, other edges are
unchanged). -/
def switchFun (s : V → V → ℤ) (x : V) : V → V → ℤ :=
  fun u v => if (u = x ∧ v ≠ x) ∨ (u ≠ x ∧ v = x) then -s u v else s u v

/-- Switching at a vertex. -/
def switch (G : SignedGraph V) (x : V) : SignedGraph V where
  σ := switchFun G.σ x
  symm u v := by
    unfold switchFun
    rw [G.symm u v]
    by_cases hu : u = x <;> by_cases hv : v = x <;> simp [hu, hv]
  loopless v := by simp [switchFun, G.loopless]
  range u v := by
    unfold switchFun
    rcases G.range u v with h | h | h <;> split_ifs <;> simp [h]

/-- Same switching deck: a bijection between the vertex sets matching each card of `G` with an
isomorphic card of `H` (equality of the multisets of isomorphism classes of cards). -/
def SameDeck {W : Type*} [DecidableEq W] (G : SignedGraph V) (H : SignedGraph W) : Prop :=
  ∃ π : V ≃ W, ∀ v, Iso (switch G v) (switch H (π v))

/-- Reconstructible from the switching deck (among signed graphs on finite vertex types). -/
def Reconstructible [Fintype V] (G : SignedGraph V) : Prop :=
  ∀ (W : Type) [Fintype W] [DecidableEq W] (H : SignedGraph W), SameDeck G H → Iso G H

/-- Number of ordered pairs `(u, v)` with `σ u v = -1` (twice the number of negative edges). -/
def negCount [Fintype V] (G : SignedGraph V) : ℕ :=
  Fintype.card {p : V × V // G.σ p.1 p.2 = -1}

/-- Twice the number of positive edges. -/
def posCount [Fintype V] (G : SignedGraph V) : ℕ :=
  Fintype.card {p : V × V // G.σ p.1 p.2 = 1}

omit [DecidableEq V] in
/-- The number of negative edges is an isomorphism invariant. -/
theorem negCount_eq_of_iso {W : Type*} [Fintype V] [Fintype W] [DecidableEq W]
    {G : SignedGraph V} {H : SignedGraph W} (h : Iso G H) : negCount G = negCount H := by
  obtain ⟨φ, hφ⟩ := h
  exact Fintype.card_congr ((φ.prodCongr φ).subtypeEquiv (fun p => by simp [hφ]))

/-- Weak isomorphism: an isomorphism up to a global exchange of the two signs
(not the notion of the paper; used only for the side result in `Examples.lean`). -/
def WeakIso {W : Type*} (G : SignedGraph V) (H : SignedGraph W) : Prop :=
  ∃ φ : V ≃ W, ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧ ∀ u v, G.σ u v = ε * H.σ (φ u) (φ v)

/-- Same switching deck up to weak isomorphism of the cards. -/
def WeakSameDeck {W : Type*} [DecidableEq W] (G : SignedGraph V) (H : SignedGraph W) : Prop :=
  ∃ π : V ≃ W, ∀ v, WeakIso (switch G v) (switch H (π v))

omit [DecidableEq V] in
/-- Under a weak isomorphism the negative-pair count goes to the negative or the positive count. -/
theorem negCount_of_weakIso {W : Type*} [Fintype V] [Fintype W] [DecidableEq W]
    {G : SignedGraph V} {H : SignedGraph W} (h : WeakIso G H) :
    negCount G = negCount H ∨ negCount G = posCount H := by
  obtain ⟨φ, ε, hε | hε, hφ⟩ := h
  · left
    exact Fintype.card_congr ((φ.prodCongr φ).subtypeEquiv (fun p => by simp [hφ, hε]))
  · right
    refine Fintype.card_congr ((φ.prodCongr φ).subtypeEquiv (fun p => ?_))
    simp only [hφ, hε, Equiv.prodCongr_apply, Prod.map_fst, Prod.map_snd]
    omega

end SignedRecon
