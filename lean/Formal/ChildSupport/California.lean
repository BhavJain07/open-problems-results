/-
# California Fam. Code §4055 (operative 2024-09-01): band gaps, non-monotonicity, LIA

CS = K[HN − (H%)(TN)], K = (1 + H%) or (2 − H%) times the §4055(b)(3) fraction, times the
§4055(b)(4) multiplier. LIA (§4055(b)(7)): the lowest presumptive amount is CS·N/M, where
M = full-time minimum wage gross = $16.90 × 2080 / 12 = $2,929.33… (2026).

Results (`decide +kernel`):
* `ca_gaps`: the fraction is undefined for TN in (2,900, 2,901), (5,000, 5,001), (10,000, 10,001),
  e.g. TN = $2,900.50 or $10,000.50.
* `ca_nonmono_10000`: sole earner, H% = 0, one child: CS($10,001) < CS($10,000) by $0.90.
* `ca_nonmono_2900`: CS($2,901) < CS($2,900).
* `ca_lia_k4`: four children, H% = 0: an obligor with net $2,929 keeps less after the presumptive
  LIA amount than with net $2,901.
-/
import Mathlib.Data.Rat.Defs

namespace ChildSupport.California

def frac (TN : Rat) : Option Rat :=
  if 0 ≤ TN ∧ TN ≤ 2900 then some (165/1000 + TN/82857)
  else if 2901 ≤ TN ∧ TN ≤ 5000 then some (131/1000 + TN/42149)
  else if 5001 ≤ TN ∧ TN ≤ 10000 then some (1/4)
  else if 10001 ≤ TN ∧ TN ≤ 15000 then some (1/10 + 1499/TN)
  else if TN > 15000 then some (12/100 + 1200/TN)
  else none

def mult (k : Nat) : Rat :=
  match k with
  | 0 => 0 | 1 => 1 | 2 => 16/10 | 3 => 2 | 4 => 23/10 | 5 => 25/10 | 6 => 2625/1000
  | 7 => 275/100 | 8 => 2813/1000 | 9 => 2844/1000 | _ => 286/100

/-- Sole earner (other parent's income 0), high earner's time share `h`. -/
def cs (N h : Rat) (k : Nat) : Option Rat :=
  (frac N).map fun f => (if h ≤ 1/2 then 1 + h else 2 - h) * f * (N - h * N) * mult k

theorem ca_gaps : frac (290050/100) = none ∧ frac (500050/100) = none ∧
    frac (1000050/100) = none ∧ (frac 2900).isSome ∧ (frac 2901).isSome := by decide +kernel

theorem ca_nonmono_10000 : cs 10000 0 1 = some 2500 ∧ cs 10001 0 1 = some (249910/100) := by
  decide +kernel

theorem ca_nonmono_2900 : ∃ a b, cs 2900 0 1 = some a ∧ cs 2901 0 1 = some b ∧ b < a :=
  ⟨_, _, rfl, rfl, by decide +kernel⟩

def M : Rat := 1690/100 * 40 * 52 / 12

/-- Obligor's remaining net income after the presumptive (lowest) LIA amount. -/
def keepsLIA (N : Rat) (k : Nat) : Option Rat :=
  (cs N 0 k).map fun c => N - (if N < M then c * N / M else c)

theorem ca_lia_k4 : ∃ a b, keepsLIA 2901 4 = some a ∧ keepsLIA 2929 4 = some b ∧ b < a :=
  ⟨_, _, rfl, rfl, by decide +kernel⟩

end ChildSupport.California
