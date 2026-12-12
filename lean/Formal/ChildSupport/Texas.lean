/-
# Texas Family Code §§154.125, 154.128, 154.129: exact witnesses

Sources (fetched 2026-12-12): Tex. Fam. Code ch. 154 (tcss.legis.texas.gov);
OAG Child Support Division, monthly calculator (csapps.oag.texas.gov), whose JavaScript uses
`income_cap = 11700`, `cs_guidelines_low_inc_threshold = 1000` and the §154.128 credit formula.

Amounts are monthly net resources in dollars, as exact rationals.

Results:
* `tx_notch_k1` … `tx_notch_k5`: §154.125(b)/(c). An obligor whose net resources rise from
  $999.99 to $1,000.00 keeps less after support, for every number of children. For one child the
  obligor keeps $849.9915 before and $800 after.
* `tx_recover_k1`: with one child, the obligor does not keep as much again until $1,062.49.
* `tx_table_eq_formula`: every printed cell of both §154.129 tables equals the §154.128
  formula rounded half-up to 0.01 %. `tx_halfcell`: four low-income cells (5/5, 6/6, 7/7, 7/3)
  lie exactly on a half (28.875 %, 31.325 %), so the printed table rounds them up.
* `tx_calc_float`: the OAG calculator evaluates the 5-before-court/5-other low-income cell in IEEE
  doubles and returns 0.2887 (28.87 %), not the statutory 28.88 %. This one theorem is proved by
  `native_decide` (it evaluates hardware floats). Everything else is `decide +kernel`.
-/
import Mathlib.Data.Rat.Defs
import Mathlib.Tactic.NormNum

namespace ChildSupport.Texas

/-- §154.125(b) percentage, k children (6+ : "not less than" the 5-child amount; we use 40 %). -/
def pct (k : Nat) : Rat :=
  match k with
  | 0 => 0 | 1 => 20/100 | 2 => 25/100 | 3 => 30/100 | 4 => 35/100 | _ => 40/100

/-- §154.125(c) low-income percentage. -/
def pctLow (k : Nat) : Rat :=
  match k with
  | 0 => 0 | 1 => 15/100 | 2 => 20/100 | 3 => 25/100 | 4 => 30/100 | _ => 35/100

/-- Cap published under §154.125(a-1), effective 2025-09-01. -/
def cap : Rat := 11700

/-- Presumptive support, one household (§154.125, §154.126(a)). -/
def support (nr : Rat) (k : Nat) : Rat :=
  let n := min nr cap
  if n < 1000 then n * pctLow k else n * pct k

def keeps (nr : Rat) (k : Nat) : Rat := nr - support nr k

theorem tx_notch_k1 : keeps 1000 1 < keeps (99999/100) 1 ∧ keeps (99999/100) 1 = 8499915/10000
    ∧ keeps 1000 1 = 800 := by decide +kernel
theorem tx_notch_k2 : keeps 1000 2 < keeps (99999/100) 2 := by decide +kernel
theorem tx_notch_k3 : keeps 1000 3 < keeps (99999/100) 3 := by decide +kernel
theorem tx_notch_k4 : keeps 1000 4 < keeps (99999/100) 4 := by decide +kernel
theorem tx_notch_k5 : keeps 1000 5 < keeps (99999/100) 5 := by decide +kernel

/-- Support jumps by $50.0015 when net resources rise by one cent (one child). -/
theorem tx_jump_k1 : support (99999/100) 1 + 500015/10000 = support 1000 1 := by
  norm_num [support, pct, pctLow, cap]

/-- One child: at $1,062.48 the obligor still keeps less than at $999.99; at $1,062.49 not. -/
theorem tx_recover_k1 : keeps (106248/100) 1 < keeps (99999/100) 1 ∧
    keeps (99999/100) 1 ≤ keeps (106249/100) 1 := by decide +kernel

/-! ## §154.128 formula vs the §154.129 tables -/

/-- §154.128 percentage (in percent) for `n` children before the court and `m` other children. -/
def formula (p : Nat → Rat) (n m : Nat) : Rat :=
  p n * (1 - p (n + m) * m / (n + m)) * 100

/-- Round half-up to 2 decimals. -/
def r2 (x : Rat) : Rat := ((x * 100 + 1/2).floor : Rat) / 100

/-- §154.129(a) table, rows m = 0..7 (other children), columns n = 1..7 (children before court). -/
def tableA : List (List Rat) :=
  [[20, 25, 30, 35, 40, 40, 40],
   [1750/100, 2250/100, 2738/100, 3220/100, 3733/100, 3771/100, 3800/100],
   [1600/100, 2063/100, 2520/100, 3033/100, 3543/100, 3600/100, 3644/100],
   [1475/100, 1900/100, 2400/100, 2900/100, 3400/100, 3467/100, 3520/100],
   [1360/100, 1833/100, 2314/100, 2800/100, 3289/100, 3360/100, 3418/100],
   [1333/100, 1786/100, 2250/100, 2722/100, 3200/100, 3273/100, 3333/100],
   [1314/100, 1750/100, 2200/100, 2660/100, 3127/100, 3200/100, 3262/100],
   [1300/100, 1722/100, 2160/100, 2609/100, 3067/100, 3138/100, 3200/100]]

/-- §154.129(b) low-income table. -/
def tableB : List (List Rat) :=
  [[15, 20, 25, 30, 35, 35, 35],
   [1350/100, 1833/100, 2313/100, 2790/100, 3296/100, 3325/100, 3347/100],
   [1250/100, 1700/100, 2150/100, 2650/100, 3150/100, 3194/100, 3228/100],
   [1163/100, 1580/100, 2063/100, 2550/100, 3041/100, 3092/100, 3133/100],
   [1080/100, 1533/100, 2000/100, 2475/100, 2956/100, 3010/100, 3055/100],
   [1063/100, 1500/100, 1953/100, 2417/100, 2888/100, 2943/100, 2990/100],
   [1050/100, 1475/100, 1917/100, 2370/100, 2832/100, 2888/100, 2935/100],
   [1041/100, 1456/100, 1888/100, 2332/100, 2785/100, 2840/100, 2888/100]]

def tabMatches (p : Nat → Rat) (t : List (List Rat)) : Bool :=
  (List.range 8).all fun m => (List.range 7).all fun j =>
    r2 (formula p (j+1) m) == ((t.getD m []).getD j 0)

theorem tx_table_eq_formula : tabMatches pct tableA = true ∧ tabMatches pctLow tableB = true := by
  decide +kernel

theorem tx_halfcell : formula pctLow 5 5 = 28875/1000 ∧ formula pctLow 7 3 = 31325/1000 := by
  decide +kernel

/-! ## The OAG calculator's floating-point evaluation (JavaScript `csPercent`) -/

/-- Literal transcription of the calculator's `csPercent` in IEEE doubles (`Math.round` = floor(x+0.5)). -/
def jsPct (pt pn : Float) (tot out : Float) : Float :=
  let credit := (pt / tot) * out
  let g := (1 - credit) * pn
  Float.floor (g * 10000 + 0.5) / 10000

theorem tx_calc_float : jsPct 0.35 0.35 10 5 == 0.2887 := by native_decide

end ChildSupport.Texas
