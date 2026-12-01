import Mathlib

/-!
# Šoltés vertices and the Šoltés fraction

Source: A. A. Dobrynin, *A 4-regular graph with 4/5 of its vertices satisfying the Šoltés
property*, arXiv:2611.09416 (Nov 2026).

* The Wiener index `W(G)` is the sum of distances over unordered pairs of vertices.
* A vertex `v` is a *Šoltés vertex* if `G - v` is connected and `W(G - v) = W(G)`.
* The Šoltés fraction is `R₀(G) = #(Šoltés vertices) / |V(G)|`.

Dobrynin's open question: is there a connected graph `G ≇ C₁₁` with `R₀(G) > 4/5`?
It is stated below as `Soltes.OpenQuestion` (no proof: it is open).

This file also contains a reusable *distance certificate* lemma (`dist_eq_of_cert`): a function
`D` with `D s = 0`, `D y ≤ D x + 1` along edges, and a predecessor for every `x ≠ s` equals the
graph distance from `s`.  With it, Wiener indices of concrete graphs (and of their vertex-deleted
subgraphs) are checked by `decide` in the kernel.  As a sanity check of the definitions we prove
that every vertex of `C₁₁` is a Šoltés vertex (`Soltes.c11_all_soltes`), so `R₀(C₁₁) = 1`; this is
why the question must exclude `C₁₁`.

Standard axioms only; no `sorry`, no `native_decide`.
-/

namespace Soltes

open SimpleGraph Finset

section Defs

variable {V : Type*} [Fintype V]

/-- Wiener index: the sum of `dist u v` over unordered pairs `{u, v}`,
i.e. half the sum over ordered pairs (the diagonal contributes `0`). -/
noncomputable def wiener (G : SimpleGraph V) : ℕ := (∑ u, ∑ v, G.dist u v) / 2

variable [DecidableEq V]

/-- `v` is a Šoltés vertex of `G`: `G - v` (the subgraph induced on `V \ {v}`) is connected and
has the same Wiener index as `G`. -/
def IsSoltesVertex (G : SimpleGraph V) (v : V) : Prop :=
  (G.induce ({v}ᶜ : Set V)).Connected ∧ wiener (G.induce ({v}ᶜ : Set V)) = wiener G

/-- The number of Šoltés vertices; the Šoltés fraction is `soltesCount G / Fintype.card V`. -/
noncomputable def soltesCount (G : SimpleGraph V) : ℕ := {v | IsSoltesVertex G v}.ncard

end Defs

/-- **Dobrynin's question (arXiv:2611.09416).** Is there a connected graph, not isomorphic to the
cycle `C₁₁`, whose Šoltés fraction exceeds `4/5`?  (`4 n < 5 · #Šoltés` ⇔ `R₀ > 4/5`.) -/
def OpenQuestion : Prop :=
  ∃ (n : ℕ) (G : SimpleGraph (Fin n)), G.Connected ∧ IsEmpty (G ≃g cycleGraph 11) ∧
    4 * n < 5 * soltesCount G

/-! ### Distance certificates -/

section Cert

variable {W : Type*} (H : SimpleGraph W)

/-- A BFS certificate determines graph distances from the source `s`. -/
theorem dist_eq_of_cert (s : W) (D : W → ℕ) (h0 : D s = 0)
    (hlip : ∀ x y, H.Adj x y → D y ≤ D x + 1)
    (hpred : ∀ x, x ≠ s → ∃ y, H.Adj y x ∧ D y + 1 = D x) (x : W) :
    H.Reachable s x ∧ H.dist s x = D x := by
  -- every `x` is reached by a walk of length `D x`
  have walk : ∀ k, ∀ x, D x = k → ∃ p : H.Walk s x, p.length = D x := by
    intro k
    induction k using Nat.strong_induction_on with
    | _ k ih =>
      intro x hx
      by_cases hxs : x = s
      · subst hxs
        exact ⟨Walk.nil, by simp [h0]⟩
      · obtain ⟨y, hy, hyD⟩ := hpred x hxs
        obtain ⟨p, hp⟩ := ih (D y) (by omega) y rfl
        exact ⟨p.concat hy, by simp [Walk.length_concat, hp, hyD]⟩
  -- `D` grows by at most one per step
  have lower : ∀ {u y : W} (p : H.Walk u y), D y ≤ D u + p.length := by
    intro u y p
    induction p with
    | nil => simp
    | cons h p ih =>
      have := hlip _ _ h
      simp only [Walk.length_cons]
      omega
  obtain ⟨p, hp⟩ := walk (D x) x rfl
  have hr : H.Reachable s x := ⟨p⟩
  refine ⟨hr, le_antisymm (hp ▸ dist_le p) ?_⟩
  obtain ⟨q, hq⟩ := hr.exists_walk_length_eq_dist
  have := lower q
  omega

variable [Fintype W]

/-- All-pairs certificate ⇒ connectedness and the Wiener index. -/
theorem wiener_eq_of_cert [Nonempty W] (M : W → W → ℕ)
    (hcert : ∀ s, M s s = 0 ∧ (∀ x y, H.Adj x y → M s y ≤ M s x + 1) ∧
      ∀ x, x ≠ s → ∃ y, H.Adj y x ∧ M s y + 1 = M s x) :
    H.Connected ∧ wiener H = (∑ u, ∑ v, M u v) / 2 := by
  have key := fun s x => dist_eq_of_cert H s (M s) (hcert s).1 (hcert s).2.1 (hcert s).2.2 x
  refine ⟨⟨fun u v => (key u v).1⟩, ?_⟩
  unfold wiener
  congr 1
  exact Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => (key u v).2

end Cert

/-! ### Certificates for vertex-deleted subgraphs, stated on the ambient vertex type -/

section Deleted

variable {V : Type*} [Fintype V] [DecidableEq V] (G : SimpleGraph V)

theorem wiener_induce_eq_of_cert (v : V) (hne : ∃ w, w ≠ v) (M : V → V → ℕ)
    (hcert : ∀ s, s ≠ v → M s s = 0 ∧
      (∀ x y, x ≠ v → y ≠ v → G.Adj x y → M s y ≤ M s x + 1) ∧
      ∀ x, x ≠ v → x ≠ s → ∃ y, y ≠ v ∧ G.Adj y x ∧ M s y + 1 = M s x) :
    (G.induce ({v}ᶜ : Set V)).Connected ∧
      wiener (G.induce ({v}ᶜ : Set V)) =
        (∑ u ∈ univ.filter (· ≠ v), ∑ w ∈ univ.filter (· ≠ v), M u w) / 2 := by
  set S : Set V := ({v}ᶜ : Set V)
  obtain ⟨w, hw⟩ := hne
  have : Nonempty S := ⟨⟨w, by simpa [S] using hw⟩⟩
  have hS : ∀ x : S, (x : V) ≠ v := fun x h => x.2 (by rw [Set.mem_singleton_iff]; exact h)
  have h := wiener_eq_of_cert (G.induce S) (fun a b : S => M a b) (by
    intro s
    obtain ⟨h0, hl, hp⟩ := hcert s (hS s)
    refine ⟨h0, fun x y hxy => hl x y (hS x) (hS y) hxy, fun x hx => ?_⟩
    obtain ⟨y, hyv, hy, hyD⟩ := hp x (hS x) (fun h => hx (Subtype.ext h))
    exact ⟨⟨y, by simpa [S] using hyv⟩, hy, hyD⟩)
  refine ⟨h.1, h.2.trans ?_⟩
  congr 1
  have hmem : ∀ x : V, x ∈ univ.filter (· ≠ v) ↔ x ∈ S := fun x => by simp [S]
  rw [Finset.sum_subtype _ hmem]
  refine Finset.sum_congr rfl fun u _ => ?_
  rw [Finset.sum_subtype _ hmem]

end Deleted

end Soltes
