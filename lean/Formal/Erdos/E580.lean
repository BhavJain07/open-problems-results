/-
Erdős Problem 580 (Erdős–Füredi–Loebl–Sós, the "(n/2–n/2–n/2) conjecture"), vertex form.

Statement (erdosproblems.com/580): let `G` be a graph on `n` vertices such that at least `n/2`
vertices have degree at least `n/2`.  Must `G` contain every tree on at most `n/2` vertices?

There is no formal-conjectures file for #580 (checked 2026-11-29), so the statement below is our
own.  "At least n/2 vertices of degree at least n/2" is read literally over the rationals:
`n ≤ 2 * #{v | n ≤ 2 * deg v}`; "tree on at most n/2 vertices" is `T : SimpleGraph (Fin k)` with
`T.IsTree` and `2 * k ≤ n`; "contains" means a (not necessarily induced) subgraph, i.e. an
injective adjacency-preserving map.

What is proved here (standard axioms, no `native_decide`):
* `statement_odd_of_even`: the case `n = 2m + 1` follows from the case `n = 2m`
  (delete the last vertex);
* `statement_le_three`: the cases `n ≤ 3`.

The computational result of `open-problems/erdos-580/` is not formalised here. It covers the even
cases `n = 2m` (odd `n` then follow from `statement_odd_of_even`):
* `m ≤ 11` (`n ≤ 23`): SAT certificates for every tree on `m` vertices (CaDiCaL LRAT checked by
  cake_lpr, kissat DRAT checked by drat-trim, avoidance clauses checked independently);
* `m = 12` (`n = 24, 25`): the same for all 550 trees except the path `P₁₂`, which is covered by
  Bazgan–Li–Woźniak (J. Graph Theory 34 (2000), Thm 4: at least `n/2` vertices of degree `≥ k`
  imply a path with `≥ k` edges);
* `m = 13` (`n = 26, 27`): attempted and stopped; only 71 of 1301 trees certified (listed in
  `open-problems/erdos-580/STATUS.md`), so `n = 26, 27` are **not** claimed. (`P₁₃` would again
  follow from Bazgan–Li–Woźniak with `n = 26`, `k = 13`.)
So the claimed range is `n ≤ 25` (`n ≤ 23` SAT-only).
The SAT side rests on pen-and-paper lemmas (edge-minimal reduction, leaf re-attachment, lex
symmetry breaking) written out in `WRITEUP.md`.
-/
import Mathlib

namespace Erdos580

open Finset

/-- `G` contains `T` as a (not necessarily induced) subgraph. -/
def Contains {V : Type*} {k : ℕ} (G : SimpleGraph V) (T : SimpleGraph (Fin k)) : Prop :=
  ∃ f : Fin k → V, Function.Injective f ∧ ∀ a b, T.Adj a b → G.Adj (f a) (f b)

/-- Erdős #580 for graphs on exactly `n` vertices. -/
def Statement (n : ℕ) : Prop :=
  ∀ (G : SimpleGraph (Fin n)) [DecidableRel G.Adj],
    n ≤ 2 * (univ.filter (fun v => n ≤ 2 * G.degree v)).card →
    ∀ (k : ℕ) (T : SimpleGraph (Fin k)), T.IsTree → 2 * k ≤ n → Contains G T

/-- Erdős #580 (open in general; true for all sufficiently large `n` by Zhao 2011). -/
def erdos_580 : Prop := ∀ n, Statement n

/-- Deleting the last vertex lowers every degree by at most one. -/
lemma degree_comap_castSucc {m : ℕ} (G : SimpleGraph (Fin (m + 1))) [DecidableRel G.Adj]
    [DecidableRel (G.comap Fin.castSucc).Adj] (v : Fin m) :
    G.degree v.castSucc ≤ (G.comap Fin.castSucc).degree v + 1 := by
  classical
  rw [← SimpleGraph.card_neighborFinset_eq_degree, ← SimpleGraph.card_neighborFinset_eq_degree]
  have hsub : G.neighborFinset v.castSucc ⊆
      ((G.comap Fin.castSucc).neighborFinset v).map Fin.castSuccEmb ∪ {Fin.last m} := by
    intro w hw
    rw [SimpleGraph.mem_neighborFinset] at hw
    rcases Fin.eq_castSucc_or_eq_last w with ⟨u, rfl⟩ | rfl
    · apply mem_union_left
      rw [mem_map]
      exact ⟨u, by simpa [SimpleGraph.mem_neighborFinset] using hw, rfl⟩
    · exact mem_union_right _ (mem_singleton_self _)
  calc (G.neighborFinset v.castSucc).card
      ≤ (((G.comap Fin.castSucc).neighborFinset v).map Fin.castSuccEmb ∪ {Fin.last m}).card :=
        card_le_card hsub
    _ ≤ (((G.comap Fin.castSucc).neighborFinset v).map Fin.castSuccEmb).card + 1 :=
        card_union_le _ _
    _ = ((G.comap Fin.castSucc).neighborFinset v).card + 1 := by rw [card_map]

/-- The odd case `2m+1` follows from the even case `2m`. -/
theorem statement_odd_of_even (m : ℕ) (h : Statement (2 * m)) : Statement (2 * m + 1) := by
  classical
  intro G _ hdeg k T hT hk
  let G' : SimpleGraph (Fin (2 * m)) := G.comap Fin.castSucc
  -- high-degree vertices of `G` other than the last one survive with degree ≥ m
  set H := univ.filter (fun v : Fin (2 * m + 1) => 2 * m + 1 ≤ 2 * G.degree v) with hH
  set H' := univ.filter (fun v : Fin (2 * m) => 2 * m ≤ 2 * G'.degree v) with hH'
  have hsub : H.erase (Fin.last (2 * m)) ⊆ H'.map Fin.castSuccEmb := by
    intro w hw
    rcases mem_erase.1 hw with ⟨hne, hwH⟩
    rcases Fin.eq_castSucc_or_eq_last w with ⟨u, rfl⟩ | rfl
    · rw [mem_map]
      refine ⟨u, ?_, rfl⟩
      rw [hH', mem_filter]
      refine ⟨mem_univ _, ?_⟩
      have h1 := (mem_filter.1 hwH).2
      have h2 : G.degree u.castSucc ≤ G'.degree u + 1 := by
        convert degree_comap_castSucc G u using 2
      omega
    · exact absurd rfl hne
  have hcard : H.card ≤ H'.card + 1 := by
    have := card_le_card hsub
    rw [card_map] at this
    have := pred_card_le_card_erase (s := H) (a := Fin.last (2 * m))
    omega
  have hG' : 2 * m ≤ 2 * H'.card := by omega
  obtain ⟨f, hfi, hfa⟩ := h G' hG' k T hT (by omega)
  refine ⟨fun a => (f a).castSucc, ?_, ?_⟩
  · intro a b hab
    exact hfi (Fin.castSucc_injective _ hab)
  · intro a b hab
    exact hfa a b hab

/-- Small cases: for `n ≤ 3` every tree on at most `n/2` vertices has at most one vertex. -/
theorem statement_le_three (n : ℕ) (hn : n ≤ 3) : Statement n := by
  intro G _ hdeg k T hT hk
  have hk1 : k ≤ 1 := by omega
  have hk0 : 0 < k := by
    obtain ⟨v⟩ := hT.1.nonempty
    exact Fin.pos v
  have hk : k = 1 := by omega
  subst hk
  have hn0 : 0 < n := by omega
  refine ⟨fun _ => ⟨0, hn0⟩, fun a b _ => Subsingleton.elim a b, ?_⟩
  intro a b hab
  exact absurd (Subsingleton.elim a b) hab.ne

end Erdos580
