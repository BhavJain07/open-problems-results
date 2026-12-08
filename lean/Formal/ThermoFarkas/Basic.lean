import Mathlib
import Formal.ThermoFarkas.Log10

/-!
# Exact interval semantics for printed thermochemical tables

`Rnd x v u` says the true quantity `x` is consistent with the printed decimal `v`
whose half-unit in the last place is `u`:  `v - u ≤ x ≤ v + u`.

Each audit theorem has the form
  `¬ ∃ (true values), (each value rounds to its printed string) ∧ (defining identity)`,
i.e. *no* choice of true values inside the printed rounding intervals satisfies the
identity that defines the table's columns.  Proofs are `linarith` (Farkas certificate
found by the simplex oracle, re-checked by the kernel) or, for the bilinear `log Kf`
identity, `nlinarith` with explicit McCormick products.
-/

namespace ThermoFarkas

def Rnd (x v u : ℝ) : Prop := v - u ≤ x ∧ x ≤ v + u

/-- Conservative range for the gas constant used anywhere in the tables
(JANAF's effective value is 8.31430; CODATA 1973/1986/2018 values all lie inside). -/
def RRange (R : ℝ) : Prop := 8.3142 ≤ R ∧ R ≤ 8.3146

/-- Enclosure of `R * ln 10` used by the `log Kf` checks. -/
theorem RL_bounds {R : ℝ} (h : RRange R) :
    (8.3142 : ℝ) * 2.302585092 ≤ R * Real.log 10 ∧ R * Real.log 10 ≤ (8.3146 : ℝ) * 2.302585094 := by
  obtain ⟨h1, h2⟩ := h
  have l1 := log_ten_gt
  have l2 := log_ten_lt
  constructor <;> nlinarith

end ThermoFarkas
