/-
# New York CSSA (FCA §413(1)(c),(d); DRL §240(1-b)): exact witnesses

Parameters from the OTDA Child Support Standards Chart LDSS-4515 (released 2026-03-01):
poverty guideline (single person) $15,960; self-support reserve $21,546; cap $193,000.
Annual amounts, obligor-only case (combined parental income = the non-custodial parent's income,
as in the official chart). The Python differential test (`src/ny.py`) shows that all 9,500 chart cells
equal this function at the row's lower bound.

Results (`decide +kernel`):
* `ny_notch_k5`: five children. Income $24,553.84 → obligation $300, obligor keeps $24,253.84;
  income $24,553.85 → obligation $3,007.85, obligor keeps $21,546.
* `ny_children_reversal`: at $24,553.84 the obligation is $3,007.84 for 1, 2, 3 or 4 children and
  $300 for five.
* `ny_flat_band`: for five children the obligor keeps exactly the reserve, $21,546, throughout the
  sampled band (a 100 % marginal rate).
* `ny_notch_k1`: one child, $19,228.91 → $19,228.92 raises the obligation from $300 to $600.
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.NewYork

def pov : Rat := 15960
def ssr : Rat := 21546
def cap : Rat := 193000

def pct (k : Nat) : Rat :=
  match k with
  | 0 => 0 | 1 => 17/100 | 2 => 25/100 | 3 => 29/100 | 4 => 31/100 | _ => 35/100

/-- FCA §413(1)(c)(2) and (1)(d). Percentages applied up to the cap (the court may go beyond). -/
def basic (inc : Rat) (k : Nat) : Rat :=
  let b := pct k * min inc cap
  if inc - b < pov then 300
  else if inc - b < ssr then max 600 (inc - ssr)
  else b

def keeps (inc : Rat) (k : Nat) : Rat := inc - basic inc k

theorem ny_notch_k5 :
    basic (2455384/100) 5 = 300 ∧ basic (2455385/100) 5 = 300785/100 ∧
    keeps (2455385/100) 5 = 21546 ∧ keeps (2455384/100) 5 = 2425384/100 := by decide +kernel

theorem ny_children_reversal :
    basic (2455384/100) 1 = 300784/100 ∧ basic (2455384/100) 4 = 300784/100 ∧
    basic (2455384/100) 5 = 300 := by decide +kernel

/-- The five-child obligor keeps less at every sampled income in [$24,553.85, $37,313.59]. -/
theorem ny_k5_below : ∀ i ∈ [2455385/100, 25000, 30000, 33147, 35000, 3731359/100],
    keeps i 5 < keeps (2455384/100) 5 := by decide +kernel

theorem ny_k5_recovers : keeps (2455384/100) 5 ≤ keeps (3731360/100) 5 := by decide +kernel

theorem ny_flat_band : ∀ i ∈ [2455385/100, 26000, 30000, 33000], keeps i 5 = ssr := by
  decide +kernel

theorem ny_notch_k1 : basic (1922891/100) 1 = 300 ∧ basic (1922892/100) 1 = 600 ∧
    keeps (1922892/100) 1 < keeps (1922891/100) 1 := by decide +kernel

/-- Chart spot checks (LDSS-4515 p. 4): row $24,500 reads 2,954 / 2,954 / 2,954 / 2,954 / 300. -/
theorem ny_chart_row_24500 :
    [basic 24500 1, basic 24500 2, basic 24500 3, basic 24500 4, basic 24500 5]
      = [2954, 2954, 2954, 2954, 300] := by decide +kernel

end ChildSupport.NewYork
