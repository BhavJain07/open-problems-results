/-
Income Tax Act, s. 133(9), definition "allowable refundable tax on hand" / « montant admissible
de l'impôt en main remboursable » (non-resident-owned investment corporations), description of
D. Justice Laws consolidated XML, 2026 (FormulaText elements).

  EN: D ... determined by the formula   0.25 × [L - (M + N)]
  FR: D ... calculé selon la formule    0,25 × [L - (M - N)]
  where (identical in both versions)
    L = taxable capital gains for the year from dispositions after 1971 of property in 133(1)(c),
    M = allowable capital losses for the year from such dispositions,
    N = the amount deductible from the corporation's income for the year under 133(2)(c).

All three are non-negative amounts. Every other symbol of the definition is aligned.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace CanadaBilingual.ITA_133_9

def D_EN (L M N : ℚ) : ℚ := (1 / 4) * (L - (M + N))
def D_FR (L M N : ℚ) : ℚ := (1 / 4) * (L - (M - N))

/-- Concrete year: L = 100,000, M = 20,000, N = 10,000. -/
theorem D_EN_example : D_EN 100000 20000 10000 = 17500 := by norm_num [D_EN]
theorem D_FR_example : D_FR 100000 20000 10000 = 22500 := by norm_num [D_FR]

theorem versions_disagree : D_EN 100000 20000 10000 ≠ D_FR 100000 20000 10000 := by
  norm_num [D_EN, D_FR]

/-- Exact size of the divergence: the French D exceeds the English D by N/2. -/
theorem gap (L M N : ℚ) : D_FR L M N - D_EN L M N = N / 2 := by
  unfold D_FR D_EN; ring

/-- Hence the versions agree iff N = 0. -/
theorem agree_iff (L M N : ℚ) : D_EN L M N = D_FR L M N ↔ N = 0 := by
  constructor
  · intro h; have := gap L M N; rw [h] at this; linarith
  · intro h; subst h; unfold D_EN D_FR; ring

/-- Allowable refundable tax on hand = (A + B + C) - (D + E + F): with the other elements fixed,
the French ARTOH is smaller by N/2. -/
def ARTOH (A B C D E F : ℚ) : ℚ := (A + B + C) - (D + E + F)

theorem artoh_gap (A B C E F L M N : ℚ) :
    ARTOH A B C (D_EN L M N) E F - ARTOH A B C (D_FR L M N) E F = N / 2 := by
  unfold ARTOH D_EN D_FR; ring

end CanadaBilingual.ITA_133_9
