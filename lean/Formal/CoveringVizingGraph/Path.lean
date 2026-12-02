/-
Distance-`r` Vizing holds when one factor is a path `P_n` (any `n`, any `r`, any finite `H`):
`γ_r(P_n) * γ_r(H) ≤ γ_r(P_n □ H)`.

Proof: the multiples of `2r+1` form a `2r`-packing `P` of `P_n`, and shifting each of them by `r`
(capped at `n-1`) gives a distance-`r` dominating set of size `≤ |P|`; then apply the packing bound.
-/
import Formal.CoveringVizingGraph.Packing

namespace CoveringVizingGraph

open SimpleGraph Finset

attribute [local instance] Classical.propDecidable

variable {W : Type*}

/-- Along a walk in `P_n` the index changes by at most the length. -/
theorem pathGraph_walk_bound {n : ℕ} {u v : Fin n} (p : (pathGraph n).Walk u v) :
    (v.val : ℤ) - u.val ≤ p.length ∧ (u.val : ℤ) - v.val ≤ p.length := by
  induction p with
  | nil => simp
  | cons h p ih =>
    rw [pathGraph_adj] at h
    simp only [Walk.length_cons, Nat.cast_add, Nat.cast_one]
    omega

theorem pathGraph_le_edist {n : ℕ} (u v : Fin n) :
    (((v.val - u.val : ℕ)) : ℕ∞) ≤ (pathGraph n).edist u v := by
  by_cases h : (pathGraph n).edist u v = ⊤
  · rw [h]; exact le_top
  · obtain ⟨p, hp⟩ := exists_walk_of_edist_ne_top h
    rw [← hp]
    have := (pathGraph_walk_bound p).1
    exact_mod_cast (by omega : v.val - u.val ≤ p.length)

theorem pathGraph_edist_le {n : ℕ} : ∀ (k : ℕ) (u v : Fin n), u.val + k = v.val →
    (pathGraph n).edist u v ≤ k := by
  intro k
  induction k with
  | zero =>
    intro u v h
    have : u = v := Fin.ext (by omega)
    subst this; simp
  | succ k ih =>
    intro u v h
    have hw : u.val + 1 < n := by omega
    let w : Fin n := ⟨u.val + 1, hw⟩
    have hadj : (pathGraph n).Adj u w := by rw [pathGraph_adj]; left; rfl
    calc (pathGraph n).edist u v ≤ (pathGraph n).edist u w + (pathGraph n).edist w v :=
          SimpleGraph.edist_triangle
      _ ≤ 1 + k := by
          gcongr
          · exact (SimpleGraph.edist_eq_one_iff_adj.2 hadj).le
          · exact ih w v (by simp [w]; omega)
      _ = ((k + 1 : ℕ) : ℕ∞) := by push_cast; ring

theorem pathGraph_edist_le_of_le {n r : ℕ} (u v : Fin n) (h1 : u.val ≤ v.val + r)
    (h2 : v.val ≤ u.val + r) : (pathGraph n).edist u v ≤ r := by
  rcases le_total u.val v.val with h | h
  · exact le_trans (pathGraph_edist_le (v.val - u.val) u v (by omega)) (by exact_mod_cast (by omega))
  · rw [SimpleGraph.edist_comm]
    exact le_trans (pathGraph_edist_le (u.val - v.val) v u (by omega)) (by exact_mod_cast (by omega))

/-- Multiples of `2r+1` form a `2r`-packing of `P_n`. -/
theorem isPacking_path (n r : ℕ) :
    IsPacking (pathGraph n) r (Finset.univ.filter (fun v : Fin n => v.val % (2 * r + 1) = 0)) := by
  intro p hp q hq hpq
  simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp hq
  have hne : p.val ≠ q.val := fun h => hpq (Fin.ext h)
  rcases lt_or_gt_of_ne hne with h | h
  · have hd : 2 * r + 1 ≤ q.val - p.val := by
      have h3 : (2 * r + 1) ∣ q.val - p.val := Nat.dvd_sub (Nat.dvd_of_mod_eq_zero hq) (Nat.dvd_of_mod_eq_zero hp)
      exact Nat.le_of_dvd (by omega) h3
    exact lt_of_lt_of_le (by exact_mod_cast (by omega : 2 * r < q.val - p.val)) (pathGraph_le_edist p q)
  · have hd : 2 * r + 1 ≤ p.val - q.val := by
      have h3 : (2 * r + 1) ∣ p.val - q.val := Nat.dvd_sub (Nat.dvd_of_mod_eq_zero hp) (Nat.dvd_of_mod_eq_zero hq)
      exact Nat.le_of_dvd (by omega) h3
    rw [SimpleGraph.edist_comm]
    exact lt_of_lt_of_le (by exact_mod_cast (by omega : 2 * r < p.val - q.val)) (pathGraph_le_edist q p)

/-- `γ_r(P_n)` is at most the size of that packing. -/
theorem distDomNum_path_le (n r : ℕ) :
    distDomNum (pathGraph n) r ≤
      (Finset.univ.filter (fun v : Fin n => v.val % (2 * r + 1) = 0)).card := by
  set P := Finset.univ.filter (fun v : Fin n => v.val % (2 * r + 1) = 0)
  let f : Fin n → Fin n := fun v => ⟨min (v.val + r) (n - 1), by have := v.isLt; omega⟩
  refine le_trans (distDomNum_le (D := P.image f) ?_) Finset.card_image_le
  intro u
  let v : Fin n := ⟨u.val - u.val % (2 * r + 1), by have := u.isLt; omega⟩
  have hvP : v ∈ P := by
    simp only [P, Finset.mem_filter, Finset.mem_univ, true_and, v]
    exact Nat.sub_mod_eq_zero_of_mod_eq (Nat.mod_mod _ _).symm
  refine ⟨f v, Finset.mem_image.2 ⟨v, hvP, rfl⟩, ?_⟩
  have hmod : u.val % (2 * r + 1) < 2 * r + 1 := Nat.mod_lt _ (by omega)
  have hle : u.val % (2 * r + 1) ≤ u.val := Nat.mod_le _ _
  have hu := u.isLt
  apply pathGraph_edist_le_of_le <;> simp only [f, v] <;> omega

/-- **Distance-`r` Vizing for a path factor.** -/
theorem distVizing_path [Fintype W] (n r : ℕ) (H : SimpleGraph W) :
    distDomNum (pathGraph n) r * distDomNum H r ≤ distDomNum (pathGraph n □ H) r :=
  le_trans (Nat.mul_le_mul_right _ (distDomNum_path_le n r))
    (packing_mul_le_distDomNum H (isPacking_path n r))

end CoveringVizingGraph
