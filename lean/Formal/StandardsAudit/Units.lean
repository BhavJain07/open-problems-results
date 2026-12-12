/-
# A small typed-units model for auditing conversion tables

`Dim` is a vector of integer exponents over the SI base quantities
(length, mass, time, electric current, thermodynamic temperature).
`Qty d` is a quantity of dimension `d`, stored as an exact rational multiple of the
coherent SI unit of that dimension. Multiplication and division act on the dimension
index, so an ill-dimensioned conversion (from one dimension to another) does not
type-check: `factor` only accepts two quantities of the *same* dimension.

Every unit used in the audits is defined from the exact defining constants in force
(international foot and pound of 1959, standard gravity, the IT and thermochemical
calories, the U.S. gallon of 231 in³, the imperial gallon of 4.546 09 L, ...).
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Data.Rat.Defs

namespace StandardsAudit

/-- Exponents over (length, mass, time, current, temperature). -/
structure Dim where
  L : Int
  M : Int
  T : Int
  I : Int
  Θ : Int
  deriving DecidableEq, Repr

namespace Dim
def one : Dim := ⟨0, 0, 0, 0, 0⟩
def mul (a b : Dim) : Dim := ⟨a.L + b.L, a.M + b.M, a.T + b.T, a.I + b.I, a.Θ + b.Θ⟩
def div (a b : Dim) : Dim := ⟨a.L - b.L, a.M - b.M, a.T - b.T, a.I - b.I, a.Θ - b.Θ⟩
def length : Dim := ⟨1, 0, 0, 0, 0⟩
def mass : Dim := ⟨0, 1, 0, 0, 0⟩
def time : Dim := ⟨0, 0, 1, 0, 0⟩
def temp : Dim := ⟨0, 0, 0, 0, 1⟩
end Dim

/-- A quantity of dimension `d`, as an exact rational multiple of the coherent SI unit. -/
structure Qty (d : Dim) where
  val : ℚ

namespace Qty
def mul {a b : Dim} (x : Qty a) (y : Qty b) : Qty (Dim.mul a b) := ⟨x.val * y.val⟩
def div {a b : Dim} (x : Qty a) (y : Qty b) : Qty (Dim.div a b) := ⟨x.val / y.val⟩
def smul {a : Dim} (c : ℚ) (x : Qty a) : Qty a := ⟨c * x.val⟩
/-- Re-index a quantity along a *proved* equality of dimensions (this is where a
dimensional error would be caught: the equality has to be proved, by `decide`). -/
def cast {a b : Dim} (h : a = b) (x : Qty a) : Qty b := h ▸ x
end Qty

infixl:70 " ⬝ " => Qty.mul
infixl:70 " ⧸ " => Qty.div

/-- Conversion factor between two units of the same dimension. -/
def factor {d : Dim} (x y : Qty d) : ℚ := x.val / y.val

/-! ### Base and SI units -/
def meter : Qty Dim.length := ⟨1⟩
def kilogram : Qty Dim.mass := ⟨1⟩
def second : Qty Dim.time := ⟨1⟩
def kelvin : Qty Dim.temp := ⟨1⟩
def joule : Qty ⟨2, 1, -2, 0, 0⟩ := ⟨1⟩
def watt : Qty ⟨2, 1, -3, 0, 0⟩ := ⟨1⟩
def pascal : Qty ⟨-1, 1, -2, 0, 0⟩ := ⟨1⟩
def newton : Qty ⟨1, 1, -2, 0, 0⟩ := ⟨1⟩

/-! ### Exact customary units (1959 international yard and pound) -/
def inch : Qty Dim.length := ⟨254 / 10000⟩
def foot : Qty Dim.length := ⟨3048 / 10000⟩
def hour : Qty Dim.time := ⟨3600⟩
def pound : Qty Dim.mass := ⟨45359237 / 100000000⟩
def gram : Qty Dim.mass := ⟨1 / 1000⟩
/-- standard acceleration of gravity, 9.806 65 m/s² (exact) -/
def gn : Qty ⟨1, 0, -2, 0, 0⟩ := ⟨980665 / 100000⟩
def poundForce : Qty ⟨1, 1, -2, 0, 0⟩ := ⟨(45359237 / 100000000) * (980665 / 100000)⟩
/-- degree Fahrenheit (or Rankine) as a temperature *interval*: 5/9 K -/
def degF : Qty Dim.temp := ⟨5 / 9⟩
/-- thermochemical calorie 4.184 J; Btu_th = cal_th/(g·K) × lb × °F -/
def BtuTh : Qty ⟨2, 1, -2, 0, 0⟩ := ⟨(4184 / 1000) * 1000 * (45359237 / 100000000) * (5 / 9)⟩
/-- International Table calorie 4.1868 J; Btu_IT = cal_IT/(g·K) × lb × °F -/
def BtuIT : Qty ⟨2, 1, -2, 0, 0⟩ := ⟨(41868 / 10000) * 1000 * (45359237 / 100000000) * (5 / 9)⟩

/-- The defining relation Btu_th = 1054.350 264 488 ... J, Btu_IT = 1055.055 852 62 J (exact). -/
theorem BtuIT_val : BtuIT.val = 105505585262 / 100000000 := by
  unfold BtuIT; norm_num

theorem BtuTh_val : BtuTh.val = 4184 * 45359237 * 5 / (9 * 100000000) := by
  unfold BtuTh; norm_num

end StandardsAudit
