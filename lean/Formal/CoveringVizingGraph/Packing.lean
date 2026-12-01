/-
Distance-r Vizing problem for graphs (follow-up to arXiv 2611.15599, Conjecture 1.1, restricted
to graph metrics with integer radius).

For a graph `G` and `r : ℕ`, a set `D` is distance-`r` dominating if every vertex is within
graph distance `r` of `D`; `γ_r(G)` is the least size of such a set.  The Cartesian product
`G □ H` carries the metric `d_G + d_H` (Mathlib's `SimpleGraph.edist_boxProd`).

Question (distance-`r` Vizing; `r = 1` is Vizing's conjecture):
  `γ_r(G) * γ_r(H) ≤ γ_r(G □ H)` for all finite connected `G`, `H`.

This file proves the fibre bound and the packing bound
  `ρ_{2r}(G) * γ_r(H) ≤ γ_r(G □ H)`,
where a `2r`-packing is a vertex set with pairwise distances `> 2r`; hence the inequality holds
whenever one factor has a `2r`-packing of size `γ_r` (e.g. trees, by Meir–Moon 1975).
-/
import Mathlib

namespace CoveringVizingGraph

open SimpleGraph Finset

attribute [local instance] Classical.propDecidable

variable {V W : Type*}

/-- `D` is a distance-`r` dominating set of `G`: every vertex is within distance `r` of `D`. -/
def IsDistDom (G : SimpleGraph V) (r : ℕ) (D : Finset V) : Prop :=
  ∀ v : V, ∃ d ∈ D, G.edist d v ≤ r

/-- The distance-`r` domination number `γ_r(G)`. -/
noncomputable def distDomNum (G : SimpleGraph V) (r : ℕ) : ℕ :=
  sInf {k | ∃ D : Finset V, IsDistDom G r D ∧ D.card = k}

/-- `P` is a `2r`-packing: distinct points of `P` are at distance `> 2r`. -/
def IsPacking (G : SimpleGraph V) (r : ℕ) (P : Finset V) : Prop :=
  ∀ p ∈ P, ∀ q ∈ P, p ≠ q → (((2 * r : ℕ)) : ℕ∞) < G.edist p q

/-- The distance-`r` Vizing statement for finite connected graphs. -/
def DistVizing (r : ℕ) : Prop :=
  ∀ (V W : Type) [Fintype V] [Fintype W] (G : SimpleGraph V) (H : SimpleGraph W),
    G.Connected → H.Connected → distDomNum G r * distDomNum H r ≤ distDomNum (G □ H) r

theorem distDomNum_le {G : SimpleGraph V} {r : ℕ} {D : Finset V} (hD : IsDistDom G r D) :
    distDomNum G r ≤ D.card :=
  Nat.sInf_le ⟨D, hD, rfl⟩

theorem exists_isDistDom_card [Fintype V] (G : SimpleGraph V) (r : ℕ) :
    ∃ D : Finset V, IsDistDom G r D ∧ D.card = distDomNum G r := by
  have hne : {k | ∃ D : Finset V, IsDistDom G r D ∧ D.card = k}.Nonempty :=
    ⟨_, Finset.univ, fun v => ⟨v, Finset.mem_univ v, by simp⟩, rfl⟩
  exact Nat.sInf_mem hne

/-- Fibre bound: the centres of a dominating set of `G □ H` whose `G`-coordinate is within `r`
of a fixed `g` project onto a distance-`r` dominating set of `H`. -/
theorem fibre_bound {G : SimpleGraph V} {H : SimpleGraph W} {r : ℕ} {D : Finset (V × W)}
    (hD : IsDistDom (G □ H) r D) (g : V) :
    distDomNum H r ≤ (D.filter (fun x => G.edist x.1 g ≤ r)).card := by
  refine le_trans (distDomNum_le (D := (D.filter (fun x => G.edist x.1 g ≤ r)).image Prod.snd) ?_)
    Finset.card_image_le
  intro h'
  obtain ⟨x, hxD, hx⟩ := hD (g, h')
  rw [edist_boxProd] at hx
  refine ⟨x.2, Finset.mem_image.2 ⟨x, Finset.mem_filter.2 ⟨hxD, ?_⟩, rfl⟩, ?_⟩
  · exact le_trans le_self_add hx
  · exact le_trans le_add_self hx

/-- Packing bound: for any `2r`-packing `P` of `G` and any distance-`r` dominating set `D` of
`G □ H`, `|P| * γ_r(H) ≤ |D|`. -/
theorem packing_mul_le_card {G : SimpleGraph V} {H : SimpleGraph W} {r : ℕ} {P : Finset V}
    (hP : IsPacking G r P) {D : Finset (V × W)} (hD : IsDistDom (G □ H) r D) :
    P.card * distDomNum H r ≤ D.card := by
  set F : V → Finset (V × W) := fun p => D.filter (fun x => G.edist x.1 p ≤ r) with hF
  have hdisj : (P : Set V).PairwiseDisjoint F := by
    intro p hp q hq hpq
    rw [Function.onFun, Finset.disjoint_left]
    intro x hxp hxq
    have h1 : G.edist x.1 p ≤ r := (Finset.mem_filter.1 hxp).2
    have h2 : G.edist x.1 q ≤ r := (Finset.mem_filter.1 hxq).2
    have htri : G.edist p q ≤ G.edist p x.1 + G.edist x.1 q := SimpleGraph.edist_triangle
    rw [SimpleGraph.edist_comm (u := p) (v := x.1)] at htri
    have hle : G.edist p q ≤ (((2 * r : ℕ)) : ℕ∞) := by
      calc G.edist p q ≤ G.edist x.1 p + G.edist x.1 q := htri
        _ ≤ (r : ℕ∞) + r := add_le_add h1 h2
        _ = (((2 * r : ℕ)) : ℕ∞) := by push_cast; ring
    exact absurd (hP p hp q hq hpq) (not_lt.2 hle)
  calc P.card * distDomNum H r = ∑ _p ∈ P, distDomNum H r := by rw [Finset.sum_const, smul_eq_mul]
    _ ≤ ∑ p ∈ P, (F p).card := Finset.sum_le_sum (fun p _ => fibre_bound hD p)
    _ = (P.biUnion F).card := (Finset.card_biUnion hdisj).symm
    _ ≤ D.card := Finset.card_le_card (Finset.biUnion_subset.2 (fun p _ => Finset.filter_subset _ _))

/-- `ρ_{2r}(G) * γ_r(H) ≤ γ_r(G □ H)` (stated for an arbitrary `2r`-packing `P`). -/
theorem packing_mul_le_distDomNum [Fintype V] [Fintype W] {G : SimpleGraph V}
    (H : SimpleGraph W) {r : ℕ} {P : Finset V} (hP : IsPacking G r P) :
    P.card * distDomNum H r ≤ distDomNum (G □ H) r := by
  obtain ⟨D, hD, hcard⟩ := exists_isDistDom_card (G □ H) r
  rw [← hcard]
  exact packing_mul_le_card hP hD

/-- Distance-`r` Vizing holds for `G □ H` whenever `G` has a `2r`-packing of size `γ_r(G)`. -/
theorem distVizing_of_packing [Fintype V] [Fintype W] {G : SimpleGraph V}
    (H : SimpleGraph W) {r : ℕ} {P : Finset V} (hP : IsPacking G r P)
    (hcard : P.card = distDomNum G r) :
    distDomNum G r * distDomNum H r ≤ distDomNum (G □ H) r := by
  rw [← hcard]; exact packing_mul_le_distDomNum H hP

/-- Monotonicity used by the computer search: adding edges to a factor can only lower `γ_r` of the
product.  Hence a counterexample `(G, H)` stays a counterexample after enlarging `G` to an
edge-maximal graph `G' ≥ G` with `γ_r(G') = γ_r(G)`. -/
theorem distDomNum_boxProd_anti [Fintype V] [Fintype W] {G G' : SimpleGraph V} (hGG' : G ≤ G')
    (H : SimpleGraph W) (r : ℕ) : distDomNum (G' □ H) r ≤ distDomNum (G □ H) r := by
  obtain ⟨D, hD, hcard⟩ := exists_isDistDom_card (G □ H) r
  rw [← hcard]
  refine distDomNum_le (fun v => ?_)
  obtain ⟨d, hd, hdv⟩ := hD v
  refine ⟨d, hd, le_trans ?_ hdv⟩
  rw [edist_boxProd, edist_boxProd]
  exact add_le_add (SimpleGraph.edist_anti hGG') le_rfl

end CoveringVizingGraph
