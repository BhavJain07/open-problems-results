/-
Positive control: the paper's 5R4E protocol (arXiv 2610.33032, Appendix A; supplement file
`data/5R4E_strategy.csv`, symbols shifted from 1..4 to 0..3) succeeds.  This checks that the
formal statement in `Defs.lean` is not vacuous and matches the paper's notion of success.
-/
import Formal.FiveSages.Check

namespace FiveSages

/-- Protocol table: entry `x*36 + optCode L * 6 + optCode R` is the symbol for view `(x,L,R)`
(unused codes hold `0`). Generated from p54_0based.csv (100 views). -/
def proto4Codes : List (Fin 4) :=
  [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 3, 1, 2, 0, 2, 0, 3, 2, 0, 0, 0, 3, 0, 2, 1, 0, 2, 2, 3, 0,
   0, 2, 0, 1, 0, 1, 0, 0, 0, 3, 2, 2, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 1, 1, 1, 2, 0, 1, 0, 1, 2, 0, 0, 2, 3, 0,
   0, 2, 1, 0, 3, 0, 2, 0, 3, 0, 0, 2, 1, 0, 0, 0, 3, 3, 0, 0, 0, 0, 0, 0, 2, 3, 0, 0, 0, 2, 2, 3, 0, 0, 0, 0,
   0, 2, 2, 1, 0, 0, 3, 0, 0, 2, 0, 0, 2, 1, 0, 3, 0, 1, 0, 0, 1, 0, 0, 3, 0, 0, 0, 0, 0, 0, 1, 1, 0, 3, 0, 0,
   0, 3, 2, 2, 0, 0, 2, 0, 3, 2, 0, 0, 0, 1, 0, 2, 0, 0, 2, 1, 3, 0, 1, 0, 3, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]

/-- The protocol. -/
def proto4 (v : View) : Fin 4 := proto4Codes.getD (v.1.val * 36 + optCode v.2.1 * 6 + optCode v.2.2) 0

theorem proto4_succeeds : Succeeds proto4 := succeeds_of_check _ (by decide +kernel)

/-- `5R4E` is solvable (Proposition 11(1) of the paper). -/
theorem solvable_four : Solvable 4 := ⟨proto4, proto4_succeeds⟩

end FiveSages
