/-
# COLREGs Annex I §8–§9: intensity, range, and an overtaking pattern that triggers no doubt

Annex I §8(a) (International; 33 CFR 84.14(a) identical): `I = 3.43·10⁶ · T · D² · K^(−D)` with
`T = 2·10⁻⁷` lux and `K = 0.8`. So the intensity needed for visibility at `D` nautical miles is
`Ireq D = 0.686 · D² · (5/4)^D` candela. We use the Annex's own model: a light is visible at `D`
iff its intensity is at least `Ireq D`.

Annex I §9(a)(ii): "the minimum required intensities shall be maintained … up to 5° within the
limits of the sectors … From 5° within the prescribed sectors the intensity may decrease by 50%
up to the prescribed limits; it shall decrease steadily to reach practical cut-off at not more
than 5° outside the prescribed sectors." No maximum intensity is prescribed (§8, Note: glare).

Results:
* `table_vs_formula`: the §8(b) table entries for 3, 5 and 6 nm are below the formula value.
* `sideP_compliant`, `sternP_compliant`, `mastP_compliant`: explicit piecewise-linear lanterns
  meet §9(a)(ii) for every minimum intensity `I0 > 0`.
* `witness_50m`: a vessel ≥ 50 m (side and stern minimum 12 cd, masthead 94 cd), observed at
  3 nm from 112.6° (overtaking), shows masthead + green sidelight and **no sternlight**. This is
  the same pattern as from 60° (crossing). No light pattern signals doubt, so Rule 13(c) is not
  engaged.
* `witness_12_50m`: the same with **table-minimum** 4.3 cd side and stern lights of a 12–50 m
  vessel, observed at exactly its Rule 22 range of 2 nm from 112.51°.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Algebra.Order.Field.Rat

namespace COLREGs.Intensity

def H : ℚ := 225 / 2

/-- Required intensity (cd) for visibility at an integer range `D` (nm), Annex I §8(a). -/
def Ireq (D : ℕ) : ℚ := 686 / 1000 * (D : ℚ) ^ 2 * (5 / 4 : ℚ) ^ D

theorem Ireq_values :
    Ireq 1 = 343 / 400 ∧ Ireq 2 = 343 / 80 ∧ Ireq 3 = 3087 / 256 ∧ Ireq 4 = 1715 / 64 ∧
    Ireq 5 = 214375 / 4096 ∧ Ireq 6 = 385875 / 4096 := by
  norm_num [Ireq]

/-- The §8(b) table rounds 3, 5 and 6 nm *down* (12, 52, 94 cd): a light of exactly the
tabulated intensity does not reach the tabulated range under the §8(a) formula. -/
theorem table_vs_formula :
    (12 : ℚ) < Ireq 3 ∧ (52 : ℚ) < Ireq 5 ∧ (94 : ℚ) < Ireq 6 ∧
    Ireq 1 < 9 / 10 ∧ Ireq 2 < 43 / 10 ∧ Ireq 4 < 27 := by
  norm_num [Ireq]

/-! ### Compliance predicates (starboard half, aft edges) -/

/-- Sidelight (aft edge) or masthead light, sector limit `H`, minimum `I0`. -/
def ForeLightCompliant (I : ℚ → ℚ) (I0 : ℚ) : Prop :=
  (∀ θ, 0 ≤ θ → θ ≤ H - 5 → I0 ≤ I θ) ∧
  (∀ θ, H - 5 ≤ θ → θ ≤ H → I0 / 2 ≤ I θ) ∧
  (∀ θ₁ θ₂, H ≤ θ₁ → θ₁ ≤ θ₂ → I θ₂ ≤ I θ₁) ∧
  (∀ θ, H + 5 ≤ θ → I θ = 0) ∧
  (∀ θ, 0 ≤ I θ)

/-- Sternlight, forward limit `H` on the starboard half, minimum `I0`. -/
def SternCompliant (I : ℚ → ℚ) (I0 : ℚ) : Prop :=
  (∀ θ, H + 5 ≤ θ → θ ≤ 180 → I0 ≤ I θ) ∧
  (∀ θ, H ≤ θ → θ ≤ H + 5 → I0 / 2 ≤ I θ) ∧
  (∀ θ₁ θ₂, θ₁ ≤ θ₂ → θ₂ ≤ H → I θ₁ ≤ I θ₂) ∧
  (∀ θ, θ ≤ H - 5 → I θ = 0) ∧
  (∀ θ, 0 ≤ I θ)

/-- Flat at `I0` inside the sector, linear spill to zero at `H + 5`. -/
def sideP (I0 : ℚ) (θ : ℚ) : ℚ :=
  if θ ≤ H then I0 else if θ ≤ H + 5 then I0 * (H + 5 - θ) / 5 else 0

/-- Linear spill from zero at `H - 5` to `I0/2` at `H`, then linear 50 % ramp to `I0` at `H + 5`. -/
def sternP (I0 : ℚ) (θ : ℚ) : ℚ :=
  if θ ≤ H - 5 then 0
  else if θ ≤ H then I0 / 2 * (θ - (H - 5)) / 5
  else if θ ≤ H + 5 then I0 / 2 * (1 + (θ - H) / 5)
  else I0

theorem sideP_compliant (I0 : ℚ) (h : 0 < I0) : ForeLightCompliant (sideP I0) I0 := by
  unfold ForeLightCompliant sideP
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro θ _ h2
    have : θ ≤ H := by linarith
    simp [this]
  · intro θ _ h2
    simp [h2]; linarith
  · intro θ₁ θ₂ h1 h12
    split_ifs <;> nlinarith
  · intro θ hθ
    split_ifs with h1 h2
    · linarith
    · have e : θ = H + 5 := le_antisymm h2 hθ
      rw [e]; ring
    · rfl
  · intro θ
    split_ifs with h1 h2
    · exact h.le
    · apply div_nonneg _ (by norm_num); nlinarith
    · exact le_refl 0

theorem sternP_compliant (I0 : ℚ) (h : 0 < I0) : SternCompliant (sternP I0) I0 := by
  unfold SternCompliant sternP
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro θ h1 _
    split_ifs with a b c
    · linarith
    · linarith
    · have e : θ = H + 5 := le_antisymm c h1
      rw [e]; apply le_of_eq; ring
    · exact le_refl _
  · intro θ h1 h2
    split_ifs <;> nlinarith
  · intro θ₁ θ₂ h12 h2
    split_ifs <;> nlinarith
  · intro θ hθ
    simp [hθ]
  · intro θ
    split_ifs <;> nlinarith

/-! ### The witnesses -/

def visible (I : ℚ) (D : ℕ) : Prop := Ireq D ≤ I

/-- Vessel ≥ 50 m: side/stern 13 cd (≥ the 12 cd minimum), masthead 100 cd (≥ 94 cd). -/
theorem witness_50m :
    ForeLightCompliant (sideP 13) 12 ∧ SternCompliant (sternP 13) 12 ∧
    ForeLightCompliant (sideP 100) 94 ∧
    -- overtaking bearing 112.6° (more than 22.5° abaft the beam), range 3 nm
    H < 563 / 5 ∧
    visible (sideP 100 (563 / 5)) 3 ∧ visible (sideP 13 (563 / 5)) 3 ∧
      ¬ visible (sternP 13 (563 / 5)) 3 ∧
    -- crossing bearing 60°, same range: the same pattern
    visible (sideP 100 60) 3 ∧ visible (sideP 13 60) 3 ∧ ¬ visible (sternP 13 60) 3 := by
  have hs := sideP_compliant 13 (by norm_num)
  have ht := sternP_compliant 13 (by norm_num)
  have hm := sideP_compliant 100 (by norm_num)
  refine ⟨?_, ?_, ?_, ?_⟩
  · obtain ⟨a, b, c, d, e⟩ := hs
    exact ⟨fun θ h1 h2 => le_trans (by norm_num) (a θ h1 h2),
      fun θ h1 h2 => le_trans (by norm_num) (b θ h1 h2), c, d, e⟩
  · obtain ⟨a, b, c, d, e⟩ := ht
    exact ⟨fun θ h1 h2 => le_trans (by norm_num) (a θ h1 h2),
      fun θ h1 h2 => le_trans (by norm_num) (b θ h1 h2), c, d, e⟩
  · obtain ⟨a, b, c, d, e⟩ := hm
    exact ⟨fun θ h1 h2 => le_trans (by norm_num) (a θ h1 h2),
      fun θ h1 h2 => le_trans (by norm_num) (b θ h1 h2), c, d, e⟩
  · norm_num [H, visible, Ireq, sideP, sternP]

/-- Vessel 12–50 m with **table-minimum** 4.3 cd sidelight and sternlight, at exactly its
Rule 22 sidelight/sternlight range of 2 nm, from 112.51°. -/
theorem witness_12_50m :
    ForeLightCompliant (sideP (43 / 10)) (43 / 10) ∧ SternCompliant (sternP (43 / 10)) (43 / 10) ∧
    ForeLightCompliant (sideP 100) 52 ∧
    H < 11251 / 100 ∧
    visible (sideP 100 (11251 / 100)) 2 ∧ visible (sideP (43 / 10) (11251 / 100)) 2 ∧
      ¬ visible (sternP (43 / 10) (11251 / 100)) 2 ∧
    visible (sideP 100 60) 2 ∧ visible (sideP (43 / 10) 60) 2 ∧
      ¬ visible (sternP (43 / 10) 60) 2 := by
  have hm := sideP_compliant 100 (by norm_num)
  refine ⟨sideP_compliant _ (by norm_num), sternP_compliant _ (by norm_num), ?_, ?_⟩
  · obtain ⟨a, b, c, d, e⟩ := hm
    exact ⟨fun θ h1 h2 => le_trans (by norm_num) (a θ h1 h2),
      fun θ h1 h2 => le_trans (by norm_num) (b θ h1 h2), c, d, e⟩
  · norm_num [H, visible, Ireq, sideP, sternP]

/-- Without the 50 % edge allowance the doubt would be signalled: if the sternlight kept its
minimum `I0` up to the limit and `I0` reaches `D`, an overtaking observer sees it. -/
theorem full_edge_restores_doubt (I : ℚ → ℚ) (I0 : ℚ) (D : ℕ) (θ : ℚ)
    (hfull : ∀ θ, H ≤ θ → θ ≤ 180 → I0 ≤ I θ) (hD : Ireq D ≤ I0) (h1 : H < θ) (h2 : θ ≤ 180) :
    visible (I θ) D :=
  le_trans hD (hfull θ (le_of_lt h1) h2)

end COLREGs.Intensity
