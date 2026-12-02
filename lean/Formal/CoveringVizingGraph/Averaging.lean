/-
Fibre averaging: if every closed `r`-ball of `G` has at most `β` vertices, then
`|V(G)| * γ_r(H) ≤ β * γ_r(G □ H)`.
For the cycle `C_n` (`β = 2r+1`) this gives `γ_r(C_n □ H) ≥ ⌈n γ_r(H) / (2r+1)⌉`.
-/
import Formal.CoveringVizingGraph.Packing

namespace CoveringVizingGraph

open SimpleGraph Finset

attribute [local instance] Classical.propDecidable

variable {V W : Type*}

theorem card_mul_le_ball_mul [Fintype V] [Fintype W] {G : SimpleGraph V} (H : SimpleGraph W)
    {r β : ℕ} (hβ : ∀ x : V, (Finset.univ.filter (fun g => G.edist x g ≤ r)).card ≤ β) :
    Fintype.card V * distDomNum H r ≤ β * distDomNum (G □ H) r := by
  obtain ⟨D, hD, hcard⟩ := exists_isDistDom_card (G □ H) r
  rw [← hcard]
  calc Fintype.card V * distDomNum H r = ∑ _g : V, distDomNum H r := by
        rw [Finset.sum_const, smul_eq_mul, Finset.card_univ]
    _ ≤ ∑ g : V, (D.filter (fun x => G.edist x.1 g ≤ r)).card :=
        Finset.sum_le_sum (fun g _ => fibre_bound hD g)
    _ = ∑ g : V, ∑ x ∈ D, if G.edist x.1 g ≤ r then 1 else 0 := by
        refine Finset.sum_congr rfl (fun g _ => ?_); rw [Finset.card_filter]
    _ = ∑ x ∈ D, ∑ g : V, if G.edist x.1 g ≤ r then 1 else 0 := Finset.sum_comm
    _ = ∑ x ∈ D, (Finset.univ.filter (fun g => G.edist x.1 g ≤ r)).card := by
        refine Finset.sum_congr rfl (fun x _ => ?_); rw [Finset.card_filter]
    _ ≤ ∑ _x ∈ D, β := Finset.sum_le_sum (fun x _ => hβ x.1)
    _ = β * D.card := by rw [Finset.sum_const, smul_eq_mul, mul_comm]

end CoveringVizingGraph
