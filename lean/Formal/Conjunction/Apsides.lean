/-
Apogee/perigee (Hoots–Crawford–Roehrich 1984) filter: exact soundness condition
under bounded radial perturbations, and sharpness of the pad.

Setting: any real normed space `V` (positions), trajectories `r₁ r₂ : ℝ → V`.
Object `k` is assigned a nominal radius band `[qₖ, Qₖ]` (perigee and apogee
radius of the filter's orbit model) and its true radius is assumed to stay in
the padded band `[qₖ - δₖ, Qₖ + δₖ]` on the screening window `T`.
-/
import Mathlib

namespace Conjunction

variable {V : Type*} [NormedAddCommGroup V]

/-- The geometric lemma behind the filter: radial separation never exceeds distance. -/
theorem radial_le_dist (x y : V) : |‖x‖ - ‖y‖| ≤ ‖x - y‖ :=
  abs_norm_sub_norm_le x y

/-- One-sided padded apogee/perigee filter.  If the perigee radius of object 2
exceeds the apogee radius of object 1 by more than `D + δ₁ + δ₂`, the two
objects stay more than `D` apart at every time of the window. -/
theorem apsides_sound_one {r₁ r₂ : ℝ → V} {T : Set ℝ} {Q₁ q₂ δ₁ δ₂ D : ℝ}
    (h₁ : ∀ t ∈ T, ‖r₁ t‖ ≤ Q₁ + δ₁) (h₂ : ∀ t ∈ T, q₂ - δ₂ ≤ ‖r₂ t‖)
    (hgap : D + δ₁ + δ₂ < q₂ - Q₁) : ∀ t ∈ T, D < ‖r₁ t - r₂ t‖ := by
  intro t ht
  have a := h₁ t ht
  have b := h₂ t ht
  have c := radial_le_dist (r₂ t) (r₁ t)
  have d : ‖r₂ t - r₁ t‖ = ‖r₁ t - r₂ t‖ := norm_sub_rev _ _
  have e : ‖r₂ t‖ - ‖r₁ t‖ ≤ |‖r₂ t‖ - ‖r₁ t‖| := le_abs_self _
  linarith

/-- The filter in its usual symmetric form: `q = max q₁ q₂`, `Q = min Q₁ Q₂`,
reject when `q - Q > D + pad`.  With `pad = δ₁ + δ₂` it is sound. -/
theorem apsides_sound {r₁ r₂ : ℝ → V} {T : Set ℝ} {q₁ Q₁ q₂ Q₂ δ₁ δ₂ D : ℝ}
    (hq₁ : q₁ ≤ Q₁) (hq₂ : q₂ ≤ Q₂) (hD : 0 ≤ D) (hδ₁ : 0 ≤ δ₁) (hδ₂ : 0 ≤ δ₂)
    (h₁ : ∀ t ∈ T, q₁ - δ₁ ≤ ‖r₁ t‖ ∧ ‖r₁ t‖ ≤ Q₁ + δ₁)
    (h₂ : ∀ t ∈ T, q₂ - δ₂ ≤ ‖r₂ t‖ ∧ ‖r₂ t‖ ≤ Q₂ + δ₂)
    (hgap : D + (δ₁ + δ₂) < max q₁ q₂ - min Q₁ Q₂) :
    ∀ t ∈ T, D < ‖r₁ t - r₂ t‖ := by
  rcases le_total q₁ q₂ with hq | hq <;> rcases le_total Q₁ Q₂ with hQ | hQ
  · -- max = q₂, min = Q₁
    rw [max_eq_right hq, min_eq_left hQ] at hgap
    exact apsides_sound_one (fun t ht => (h₁ t ht).2) (fun t ht => (h₂ t ht).1) (by linarith)
  · rw [max_eq_right hq, min_eq_right hQ] at hgap; linarith
  · rw [max_eq_left hq, min_eq_left hQ] at hgap; linarith
  · rw [max_eq_left hq, min_eq_right hQ] at hgap
    intro t ht
    have := apsides_sound_one (r₁ := r₂) (r₂ := r₁) (T := T) (Q₁ := Q₂) (q₂ := q₁)
      (δ₁ := δ₂) (δ₂ := δ₁) (D := D) (fun t ht => (h₂ t ht).2) (fun t ht => (h₁ t ht).1)
      (by linarith) t ht
    rwa [norm_sub_rev] at this

/-- Sharpness: no pad smaller than `δ₁ + δ₂` is sound.  For nominal bands with
`Q₁ < q₂` (object 2 above object 1) and any filter that would reject (gap
`q₂ - Q₁ ≤ D + δ₁ + δ₂`), there are positions obeying the padded radius bounds
at distance at most `D`.  (`u` is any unit vector.) -/
theorem apsides_pad_sharp [NormedSpace ℝ V] {u : V} (hu : ‖u‖ = 1)
    {q₁ Q₁ q₂ Q₂ δ₁ δ₂ D : ℝ} (hq₁ : q₁ ≤ Q₁) (hQ : Q₁ < q₂) (hq₂ : q₂ ≤ Q₂)
    (h0 : 0 ≤ q₁ - δ₁) (hδ₁ : 0 ≤ δ₁) (hδ₂ : 0 ≤ δ₂) (hD : 0 ≤ D)
    (hgap : q₂ - Q₁ ≤ D + (δ₁ + δ₂)) :
    ∃ x y : V, (q₁ - δ₁ ≤ ‖x‖ ∧ ‖x‖ ≤ Q₁ + δ₁) ∧ (q₂ - δ₂ ≤ ‖y‖ ∧ ‖y‖ ≤ Q₂ + δ₂) ∧
      ‖x - y‖ ≤ D := by
  by_cases hov : q₂ - δ₂ ≤ Q₁ + δ₁
  · -- the padded bands overlap: put both objects at the same point
    set c := max (q₁ - δ₁) (q₂ - δ₂)
    have hc0 : 0 ≤ c := le_trans h0 (le_max_left _ _)
    have hcn : ‖c • u‖ = c := by rw [norm_smul, hu, mul_one, Real.norm_of_nonneg hc0]
    refine ⟨c • u, c • u, ?_, ?_, ?_⟩
    · rw [hcn]; exact ⟨le_max_left _ _, max_le (by linarith) hov⟩
    · rw [hcn]; exact ⟨le_max_right _ _, max_le (by linarith) (by linarith)⟩
    · simpa using hD
  · -- disjoint padded bands: nearest radii, along the same direction
    replace hov := not_le.mp hov
    have hx0 : 0 ≤ Q₁ + δ₁ := by linarith
    have hy0 : 0 ≤ q₂ - δ₂ := by linarith
    refine ⟨(Q₁ + δ₁) • u, (q₂ - δ₂) • u, ?_, ?_, ?_⟩
    · rw [norm_smul, hu, mul_one, Real.norm_of_nonneg hx0]; constructor <;> linarith
    · rw [norm_smul, hu, mul_one, Real.norm_of_nonneg hy0]; constructor <;> linarith
    · rw [← sub_smul, norm_smul, hu, mul_one, Real.norm_eq_abs, abs_le]
      constructor <;> linarith

end Conjunction
