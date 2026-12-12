/-
# FuelEU Maritime (Reg. (EU) 2023/1805), Annex I and Annex IV with typed units

`Dim` records integer exponents over seven base "units" used by the Regulation:

  energy (MJ), fuel mass (g fuel), CO2-equivalent mass (g CO2eq), CO2 mass (g CO2),
  CH4 mass (g CH4), N2O mass (g N2O), money (EUR).

The gases are kept as separate dimensions on purpose. A GWP is then a quantity of dimension
gCO2eq / g gas, and a formula that adds g CH4 to g CO2eq without a GWP does not type-check.

`Qty d` is a rational number tagged with `d`. Addition is only defined within one dimension.
Multiplication and division act on the exponents, so each formula below is accepted only if
its dimensions match. Where two dimension expressions have to be identified, a `cast` with a
proof by `decide` is required. That proof is the dimensional-analysis certificate.

Everything typed here is from the Official Journal text (L 234, 22.9.2023):
Equation (1), Equation (2), the slip term, the compliance balance, both penalties, the RFNBO
subtarget balance, and the Annex V ice-energy formulas.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

namespace FuelEU

/-- Exponents over (energy, fuel, CO2eq, CO2, CH4, N2O, money). -/
structure Dim where
  en : Int
  fu : Int
  eq : Int
  co2 : Int
  ch4 : Int
  n2o : Int
  eur : Int
  deriving DecidableEq, Repr

namespace Dim
def one : Dim := ⟨0, 0, 0, 0, 0, 0, 0⟩
def mul (a b : Dim) : Dim :=
  ⟨a.en + b.en, a.fu + b.fu, a.eq + b.eq, a.co2 + b.co2, a.ch4 + b.ch4, a.n2o + b.n2o,
   a.eur + b.eur⟩
def div (a b : Dim) : Dim :=
  ⟨a.en - b.en, a.fu - b.fu, a.eq - b.eq, a.co2 - b.co2, a.ch4 - b.ch4, a.n2o - b.n2o,
   a.eur - b.eur⟩
def MJ : Dim := ⟨1, 0, 0, 0, 0, 0, 0⟩
def gFuel : Dim := ⟨0, 1, 0, 0, 0, 0, 0⟩
def gCO2eq : Dim := ⟨0, 0, 1, 0, 0, 0, 0⟩
def gCO2 : Dim := ⟨0, 0, 0, 1, 0, 0, 0⟩
def gCH4 : Dim := ⟨0, 0, 0, 0, 1, 0, 0⟩
def gN2O : Dim := ⟨0, 0, 0, 0, 0, 1, 0⟩
def EUR : Dim := ⟨0, 0, 0, 0, 0, 0, 1⟩
end Dim

/-- A quantity of dimension `d` (value in the Regulation's own units). -/
structure Qty (d : Dim) where
  val : ℚ

namespace Qty
def add {a : Dim} (x y : Qty a) : Qty a := ⟨x.val + y.val⟩
def sub {a : Dim} (x y : Qty a) : Qty a := ⟨x.val - y.val⟩
def mul {a b : Dim} (x : Qty a) (y : Qty b) : Qty (Dim.mul a b) := ⟨x.val * y.val⟩
def div {a b : Dim} (x : Qty a) (y : Qty b) : Qty (Dim.div a b) := ⟨x.val / y.val⟩
def smul {a : Dim} (c : ℚ) (x : Qty a) : Qty a := ⟨c * x.val⟩
def abs {a : Dim} (x : Qty a) : Qty a := ⟨|x.val|⟩
/-- Re-index along a *proved* equality of dimensions. -/
def cast {a b : Dim} (h : a = b) (x : Qty a) : Qty b := h ▸ x
def sum {a : Dim} {ι : Type} (s : Finset ι) (f : ι → Qty a) : Qty a := ⟨∑ i ∈ s, (f i).val⟩
@[simp] theorem cast_val {a b : Dim} (h : a = b) (x : Qty a) : (cast h x).val = x.val := by
  subst h; rfl
end Qty

open Qty

/-! ### Dimensions of the Annex I/II symbols, as stated in the Regulation -/
abbrev dLCV : Dim := Dim.div Dim.MJ Dim.gFuel                 -- LCV  [MJ/gFuel]
abbrev dWtT : Dim := Dim.div Dim.gCO2eq Dim.MJ                -- CO2eq WtT [gCO2eq/MJ]
abbrev dCfCO2 : Dim := Dim.div Dim.gCO2 Dim.gFuel             -- Cf CO2 [gCO2/gFuel]
abbrev dCfCH4 : Dim := Dim.div Dim.gCH4 Dim.gFuel
abbrev dCfN2O : Dim := Dim.div Dim.gN2O Dim.gFuel
abbrev dGWPCO2 : Dim := Dim.div Dim.gCO2eq Dim.gCO2
abbrev dGWPCH4 : Dim := Dim.div Dim.gCO2eq Dim.gCH4
abbrev dGWPN2O : Dim := Dim.div Dim.gCO2eq Dim.gN2O
abbrev dTtW : Dim := Dim.div Dim.gCO2eq Dim.gFuel             -- CO2eq TtW [gCO2eq/gFuel]
abbrev dEURperMJ : Dim := Dim.div Dim.EUR Dim.MJ

/-- Equation (2): CO2eq,TtW = Cf_CO2·GWP_CO2 + Cf_CH4·GWP_CH4 + Cf_N2O·GWP_N2O. Each product
is cast to gCO2eq/gFuel; the three `decide` proofs are the unit check. -/
def eq2 (cfCO2 : Qty dCfCO2) (cfCH4 : Qty dCfCH4) (cfN2O : Qty dCfN2O)
    (gCO2 : Qty dGWPCO2) (gCH4 : Qty dGWPCH4) (gN2O : Qty dGWPN2O) : Qty dTtW :=
  add (add (cast (by decide) (mul cfCO2 gCO2)) (cast (by decide) (mul cfCH4 gCH4)))
      (cast (by decide) (mul cfN2O gN2O))

/-- Slipped-fuel factor: Csf_CH4 = 1 gCH4/gFuel (Annex I), so slip is always methane. -/
def eq2slip (gCH4 : Qty dGWPCH4) : Qty dTtW :=
  cast (by decide) (mul (⟨1⟩ : Qty dCfCH4) gCH4)

/-- One fuel stream `i` burnt in consumer `j`. -/
structure Stream where
  M : Qty Dim.gFuel          -- M_i,j [gFuel]
  lcv : Qty dLCV             -- LCV_i [MJ/gFuel]
  wtt : Qty dWtT             -- CO2eq WtT,i [gCO2eq/MJ]
  ttw : Qty dTtW             -- CO2eq TtW,i,j [gCO2eq/gFuel]
  ttwSlip : Qty dTtW         -- CO2eq TtW,slip,i,j [gCO2eq/gFuel]
  cslip : ℚ                  -- Cslip_j [%] (dimensionless percentage)
  rwd : ℚ                    -- RWD_i (dimensionless)

/-- Energy of one stream, M·LCV [MJ]. -/
def Stream.energy (s : Stream) : Qty Dim.MJ := cast (by decide) (mul s.M s.lcv)
/-- Reward-weighted energy M·LCV·RWD [MJ] (denominator of Eq. (1)). -/
def Stream.energyRWD (s : Stream) : Qty Dim.MJ := smul s.rwd s.energy
/-- WtT numerator term M·CO2eqWtT·LCV [gCO2eq]. -/
def Stream.wttMass (s : Stream) : Qty Dim.gCO2eq :=
  cast (by decide) (mul (mul s.M s.wtt) s.lcv)
/-- TtW numerator term M·[(1-Cslip/100)·CO2eq,TtW + (Cslip/100)·CO2eq,TtW,slip] [gCO2eq]. -/
def Stream.ttwMass (s : Stream) : Qty Dim.gCO2eq :=
  cast (by decide) (mul s.M (add (smul (1 - s.cslip / 100) s.ttw) (smul (s.cslip / 100) s.ttwSlip)))

/-- Equation (1), with OPS electricity `E` [MJ] whose WtT term is set to zero (Annex I),
and wind reward factor `fwind` (dimensionless). Result in gCO2eq/MJ. -/
def ghgie {ι : Type} (S : Finset ι) (str : ι → Stream) (E : Qty Dim.MJ) (fwind : ℚ) :
    Qty dWtT :=
  let den : Qty Dim.MJ := add (sum S (fun i => (str i).energyRWD)) E
  smul fwind (cast (by decide)
    (div (add (sum S (fun i => (str i).wttMass)) (sum S (fun i => (str i).ttwMass))) den))

/-- Annex IV.A: compliance balance [gCO2eq] = (target - actual) × (Σ M·LCV + Σ E_k). -/
def complianceBalance {ι : Type} (S : Finset ι) (str : ι → Stream) (E : Qty Dim.MJ)
    (target actual : Qty dWtT) : Qty Dim.gCO2eq :=
  cast (by decide) (mul (sub target actual) (add (sum S (fun i => (str i).energy)) E))

/-- 41 000 MJ per tonne of VLSFO, and 2 400 EUR per tonne of VLSFO-equivalent (Annex IV.B).
"Tonne of VLSFO" is not a dimension of its own; it cancels between the two constants, which
is why they are typed as MJ and EUR respectively (per one "t VLSFO" count). -/
def vlsfoMJ : Qty Dim.MJ := ⟨41000⟩
def penaltyRate : Qty Dim.EUR := ⟨2400⟩

/-- Annex IV.B: penalty = |CB| / (GHGIE_actual × 41 000) × 2 400 [EUR]. -/
def penalty (cb : Qty Dim.gCO2eq) (actual : Qty dWtT) : Qty Dim.EUR :=
  cast (by decide) (mul (div (abs cb) (mul actual vlsfoMJ)) penaltyRate)

/-- Annex IV.A: RFNBO subtarget balance CB_RFNBO = 0.02·Σ M·LCV − Σ_RFNBO M·LCV [MJ]
(positive = deficit; note the sign convention is opposite to the GHG compliance balance). -/
def cbRFNBO {ι : Type} (S R : Finset ι) (str : ι → Stream) : Qty Dim.MJ :=
  sub (smul (2 / 100) (sum S (fun i => (str i).energy))) (sum R (fun i => (str i).energy))

/-- Annex IV.B: RFNBO penalty = CB_RFNBO / 41 000 × Pd. Dimensionally consistent only if
Pd is read as EUR per tonne of VLSFO-equivalent; the Regulation does not state Pd's unit. -/
def penaltyRFNBO (cb : Qty Dim.MJ) (Pd : Qty Dim.EUR) : Qty Dim.EUR :=
  cast (by decide) (mul (div cb vlsfoMJ) Pd)

/-- Annex V: additional energy due to ice class = 0.05 × (E_total − E_add,ice-conditions). -/
def eIceClass (Etot EaddCond : Qty Dim.MJ) : Qty Dim.MJ := smul (5 / 100) (sub Etot EaddCond)
/-- Annex V: (E/D)_open water = (E_total − E_ice)/(D_total − D_ice); D in nautical miles is
outside our seven dimensions, so it is modelled as a dimensionless count here. -/
def ePerDistOpen (Etot Eice : Qty Dim.MJ) (Dtot Dice : ℚ) : Qty Dim.MJ :=
  ⟨(Etot.val - Eice.val) / (Dtot - Dice)⟩
/-- Annex V: adjusted mass M_i,A = M_i − E_i,additional ice / LCV_i [gFuel]. -/
def massAdjusted (M : Qty Dim.gFuel) (Eadd : Qty Dim.MJ) (lcv : Qty dLCV) : Qty Dim.gFuel :=
  sub M (cast (by decide) (div Eadd lcv))

/-! ### Negative checks: these would-be formulas are rejected by the type checker. -/

/-- Adding the RFNBO energy balance [MJ] to the GHG compliance balance [gCO2eq] is ill-typed. -/
example : Dim.MJ ≠ Dim.gCO2eq := by decide

/-- Without a GWP, a CH4 emission factor is not a CO2eq factor. -/
example : dCfCH4 ≠ dTtW := by decide
/-- Dividing |CB| by 41 000 MJ alone (forgetting GHGIE_actual) does not give "tonnes VLSFO":
the result has dimension gCO2eq/MJ, not dimensionless. -/
example : Dim.div Dim.gCO2eq Dim.MJ ≠ Dim.one := by decide
/-- The RFNBO penalty with Pd read as EUR per *tonne of RFNBO* (mass) would need an extra
LCV: MJ / MJ × EUR/gFuel is EUR/gFuel, not EUR. -/
example : Dim.mul (Dim.div Dim.MJ Dim.MJ) (Dim.div Dim.EUR Dim.gFuel) ≠ Dim.EUR := by decide

/-! ### Value-level facts: the typed formulas compute the scalar formulas. -/

theorem penalty_val (cb : Qty Dim.gCO2eq) (a : Qty dWtT) :
    (penalty cb a).val = |cb.val| / (a.val * 41000) * 2400 := by
  simp [penalty, Qty.mul, Qty.div, Qty.abs, vlsfoMJ, penaltyRate]

/-- COM(2026) 620 would redefine 'energy used on board' in GJ (Art. 3(17)) while Annex I/IV
keep MJ (LCV in MJ/g, intensity per MJ, 41 000 MJ). If an energy reported in GJ (numeric
value `v`) is inserted where Annex IV expects MJ, the compliance balance, and with it the
penalty, is understated by a factor of 1 000. -/
theorem gj_mj_slip (T A v : ℚ) : (T - A) * v = ((T - A) * (1000 * v)) / 1000 := by
  ring

end FuelEU
