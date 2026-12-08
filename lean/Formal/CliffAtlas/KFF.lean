/-
  Milestone 1: reproduce KFF's 2026 example, and the 400%-FPL earnings cliff behind it.

  KFF, "How will the loss of enhanced premium tax credits affect older adults?"
  (https://www.kff.org/affordable-care-act/how-will-the-loss-of-enhanced-premium-tax-credits-affect-older-adults/):
  a 60-year-old earning $65,000 ("415% FPL"), US-average 2026 benchmark silver premium
  $15,914/yr, "pays $10,389 more annually ($865 per month) toward their premium now that
  enhanced premium tax credits have expired."

  All proofs here are `decide +kernel`: checked by the Lean kernel, no `native_decide`.
-/
import Formal.CliffAtlas.Model

namespace CliffAtlas

/-- KFF's US-average 2026 benchmark silver premium for a 60-year-old ($/yr). -/
def kffBench60 : Rat := 15914

/-- $65,000 is 415.3% of the 2025 poverty line for one person ($15,650), as KFF says. -/
theorem kff_fpl : (415 : Rat)/100 < 65000 / fpl25 1 ∧ 65000 / fpl25 1 < 416/100 := by
  decide +kernel

/-- Under 2026 law (§36B(c)(1)(A), 400% cap restored) the credit at $65,000 is zero. -/
theorem kff_ptc2026 : ptc 1 65000 kffBench60 = 0 := by decide +kernel

/-- Under the expired 2021–2025 rules: 8.5% cap, credit = 15,914 − 0.085·65,000 = 10,389. -/
theorem kff_ptcEnhanced : ptcEnhanced 1 65000 kffBench60 = 10389 := by decide +kernel

/-- **KFF reproduced**: net premium paid rises by exactly $10,389/yr. -/
theorem kff_10389 :
    (kffBench60 - ptc 1 65000 kffBench60) - (kffBench60 - ptcEnhanced 1 65000 kffBench60)
      = 10389 := by decide +kernel

/-- The same household's *earnings* cliff under 2026 law: at $62,600 (exactly 400% FPL)
the credit is 15,914 − 9.96%·62,600 = $9,679.04; one dollar more and it is $0. -/
theorem kff_cliff400 :
    ptc 1 62600 kffBench60 = 967904/100 ∧ ptc 1 62601 kffBench60 = 0 := by decide +kernel

/-- Net-premium cliff at 400% FPL, US-average 60-year-old: $9,679.04 lost for $1 earned. -/
theorem kff_cliff400_size :
    (kffBench60 - ptc 1 62601 kffBench60) - (kffBench60 - ptc 1 62600 kffBench60)
      = 967904/100 := by decide +kernel

/-- Full-model versions (tax + FICA + SNAP + Medicaid + PTC), state benchmark premiums:
a 60-year-old single adult in Texas loses $10,608.87, in Pennsylvania $8,340.87, by
earning $62,601 instead of $62,600. -/
theorem single60_TX_400 : net .TX single60 62600 - net .TX single60 62601 = 4519380749/426000 := by
  decide +kernel
theorem single60_PA_400 : net .PA single60 62600 - net .PA single60 62601 = 1110378071/133125 := by
  decide +kernel

end CliffAtlas
