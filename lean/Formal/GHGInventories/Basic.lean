import Mathlib

/-!
# National GHG inventories: sum identities and GWP aggregation

General facts used by the exact audit of the UNFCCC common reporting tables (CRT).

* `gwp_total_comm`: aggregating by category first or by gas first gives the same CO2e total.
  If every category row satisfies `Total_c = Σ_g w_g m_{c,g}` and every gas column satisfies
  `M_g = Σ_c m_{c,g}`, then `Σ_c Total_c = Σ_g w_g M_g`. So the identities checked in the
  audit are mutually consistent, and a table that satisfies all of them gives one national
  total, whichever way it is summed.
* `defect_bound` / `certified_discrepancy`: soundness of the tolerance rule. If each printed
  value lies within `r_i` of a true value, and the true values satisfy the identity
  `T = Σ c_i x_i`, then the printed defect is at most `r_T + Σ |c_i| r_i`. Contrapositive: if
  the printed defect exceeds that bound, **no** choice of true values within the rounding
  intervals satisfies the identity. That is, the discrepancy is not a rounding artefact.
* `gwp_set_determined`: the CO2e value of a nonzero mass determines the GWP multiplier, so
  AR4 (CH4 = 25) and AR5 (CH4 = 28) cannot both explain the same pair of cells.
* `defect_additive`: the defect of a parent identity equals the parent's own defect plus the
  defects of its children, which lets a discrepancy be located in the hierarchy.
-/

open Finset BigOperators

namespace GHGInventories

variable {C G : Type*} [Fintype C] [Fintype G]

/-- CO2e of a category under weights `w` (GWP per gas). -/
def co2e (w : G → ℚ) (m : C → G → ℚ) (c : C) : ℚ := ∑ g, w g * m c g

/-- Gas column total. -/
def colTotal (m : C → G → ℚ) (g : G) : ℚ := ∑ c, m c g

/-- **GWP aggregation lemma.** Summing CO2e over categories equals weighting the
gas column totals: `Σ_c Σ_g w_g m_{c,g} = Σ_g w_g Σ_c m_{c,g}`. -/
theorem gwp_total_comm (w : G → ℚ) (m : C → G → ℚ) :
    ∑ c, co2e w m c = ∑ g, w g * colTotal m g := by
  simp only [co2e, colTotal, Finset.mul_sum]
  exact Finset.sum_comm

/-- Consistency of the reported table: if the reported row totals `R c` and the reported
column totals `M g` satisfy their identities, then the grand totals agree. -/
theorem grand_total_consistent (w : G → ℚ) (m : C → G → ℚ) (R : C → ℚ) (M : G → ℚ)
    (hR : ∀ c, R c = co2e w m c) (hM : ∀ g, M g = colTotal m g) :
    ∑ c, R c = ∑ g, w g * M g := by
  simp only [hR, hM]
  exact gwp_total_comm w m

omit [Fintype C] in
/-- The GWP aggregation map is linear in the masses (so a defect in one gas column
propagates to CO2e exactly scaled by that gas's GWP). -/
theorem co2e_add (w : G → ℚ) (m m' : C → G → ℚ) (c : C) :
    co2e w (m + m') c = co2e w m c + co2e w m' c := by
  simp only [co2e, Pi.add_apply, mul_add, Finset.sum_add_distrib]

omit [Fintype C] in
/-- A defect `d` in a single gas cell changes the row's CO2e by exactly `w g * d`. -/
theorem co2e_single [DecidableEq G] (w : G → ℚ) (c : C) (g : G) (d : ℚ) :
    co2e w (fun _ g' => if g' = g then d else 0) c = w g * d := by
  simp [co2e]

/-! ## Soundness of the tolerance rule -/

/-- If printed values are within `r i` of true values satisfying `T = Σ c_i x_i`, the printed
defect is bounded by `rT + Σ |c_i| r_i`. -/
theorem defect_bound {ι : Type*} (s : Finset ι) (c x xh r : ι → ℚ) (T Th rT : ℚ)
    (hT : |Th - T| ≤ rT) (hx : ∀ i ∈ s, |xh i - x i| ≤ r i)
    (hid : T = ∑ i ∈ s, c i * x i) :
    |Th - ∑ i ∈ s, c i * xh i| ≤ rT + ∑ i ∈ s, |c i| * r i := by
  have key : Th - ∑ i ∈ s, c i * xh i = (Th - T) - ∑ i ∈ s, c i * (xh i - x i) := by
    rw [hid]; simp only [mul_sub, Finset.sum_sub_distrib]; ring
  rw [key]
  calc |(Th - T) - ∑ i ∈ s, c i * (xh i - x i)|
      ≤ |Th - T| + |∑ i ∈ s, c i * (xh i - x i)| := abs_sub _ _
    _ ≤ rT + ∑ i ∈ s, |c i * (xh i - x i)| := add_le_add hT (Finset.abs_sum_le_sum_abs _ _)
    _ ≤ rT + ∑ i ∈ s, |c i| * r i := by
        gcongr with i hi
        rw [abs_mul]
        exact mul_le_mul_of_nonneg_left (hx i hi) (abs_nonneg _)

/-- **Certified discrepancy.** If the printed defect exceeds the rounding budget, no true
values within the rounding intervals satisfy the identity. -/
theorem certified_discrepancy {ι : Type*} (s : Finset ι) (c xh r : ι → ℚ) (Th rT : ℚ)
    (hbig : rT + ∑ i ∈ s, |c i| * r i < |Th - ∑ i ∈ s, c i * xh i|) :
    ¬ ∃ (T : ℚ) (x : ι → ℚ), |Th - T| ≤ rT ∧ (∀ i ∈ s, |xh i - x i| ≤ r i) ∧
        T = ∑ i ∈ s, c i * x i := by
  rintro ⟨T, x, hT, hx, hid⟩
  exact absurd (defect_bound s c x xh r T Th rT hT hx hid) (not_le.mpr hbig)

/-! ## GWP set identification -/

theorem gwp_set_determined (m e w₁ w₂ : ℚ) (hm : m ≠ 0) (h₁ : e = w₁ * m) (h₂ : e = w₂ * m) :
    w₁ = w₂ := by
  have : w₁ * m = w₂ * m := h₁.symm.trans h₂
  exact mul_right_cancel₀ hm this

/-- AR4 and AR5 CH4 multipliers cannot explain the same nonzero CH4 mass. -/
theorem ar4_ar5_ch4_distinct (m e : ℚ) (hm : m ≠ 0) (h5 : e = 28 * m) : e ≠ 25 * m := by
  intro h4
  have := gwp_set_determined m e 28 25 hm h5 h4
  norm_num at this

/-! ## Additivity of defects in the hierarchy -/

/-- Defect of a reported parent `P` against reported children `y i`. -/
def defect {ι : Type*} (s : Finset ι) (P : ℚ) (y : ι → ℚ) : ℚ := P - ∑ i ∈ s, y i

/-- If each child `i` is itself an aggregate of grandchildren `z i j` with defect `δ i`, the
parent's defect against the grandchildren is its own defect plus the children's defects. -/
theorem defect_additive {ι κ : Type*} (s : Finset ι) (t : ι → Finset κ) (P : ℚ) (y : ι → ℚ)
    (z : ι → κ → ℚ) :
    P - ∑ i ∈ s, ∑ j ∈ t i, z i j = defect s P y + ∑ i ∈ s, defect (t i) (y i) (z i) := by
  simp only [defect, Finset.sum_sub_distrib]; ring

end GHGInventories
