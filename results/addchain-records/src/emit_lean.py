"""Emit a Lean certificate for a found chain.

usage: python3 emit_lean.py <target-name e.g. p384_n/inv> <ModuleName> <acc-file>
Writes lean/Formal/AddChain/<ModuleName>.lean
"""
import sys
from chainlib import acc_to_ops, run_ops, cost
from targets import exponents, PRIMES

OUT = "lean/Formal/AddChain"


def main():
    name, mod, accf = sys.argv[1], sys.argv[2], sys.argv[3]
    lines = open(accf).read().splitlines()
    if lines[0].startswith("BEST"):
        lines = lines[1:]
    text = "\n".join(lines) + "\n"
    ops, res = acc_to_ops(text)
    vals = run_ops(ops)
    pname, kind, e = exponents()[name]
    assert res == len(vals) - 1 and vals[-1] == e, "chain does not reach exponent"
    S, M = cost(ops)
    p = PRIMES[pname] if not isinstance(PRIMES[pname], tuple) else PRIMES[pname][0]
    body = ",\n  ".join(f".dbl {o[1]}" if o[0] == "dbl" else f".add {o[1]} {o[2]}" for o in ops)
    src = f"""/-
Addition chain for {name} ({kind}) of length {S + M} = {S} squarings + {M} multiplications.
Found by open-problems/addchain-records/src/dsa2 (simulated annealing over a shift-add dictionary
with an exact Horner DP). Checked here by kernel evaluation (`decide`).
-/
import Formal.AddChain.Basic

set_option maxRecDepth 100000

namespace AddChain.{mod}

/-- the prime -/
def p : Nat := {p}

/-- the exponent ({kind}) -/
def N : Nat := {e}

theorem N_eq : {kind_expr(kind)} := by decide

def chain : List Op := [
  {body}]

theorem chain_valid : valid chain = true := by decide

theorem chain_result : result chain = N := by decide

theorem chain_cost : squarings chain = {S} ∧ mults chain = {M} ∧ chain.length = {S + M} := by decide

/-- running the chain in any monoid computes `x ^ N` with {S} squarings and {M} multiplications -/
theorem pow_eq {{G : Type*}} [Monoid G] (x : G) : (valuesM x chain).getLastD x = x ^ N := by
  rw [pow_correct, chain_result]

end AddChain.{mod}
"""
    open(f"{OUT}/{mod}.lean", "w").write(src)
    print(mod, S, M, S + M)


def kind_expr(kind):
    import re
    k = kind.split(",")[0].strip()
    simple = {"p-2": "p - 2", "(p-1)/2": "(p - 1) / 2", "(p+1)/4": "(p + 1) / 4", "(p-3)/4": "(p - 3) / 4",
              "(p-5)/8": "(p - 5) / 8", "(p+3)/8": "(p + 3) / 8"}
    if k in simple:
        return "N = " + simple[k]
    s = int(re.search(r"2\^(\d+)", kind).group(1))
    if k == "t":
        return f"p - 1 = 2 ^ {s} * N ∧ N % 2 = 1"
    return f"p - 1 = 2 ^ {s} * (2 * N + 1)"


if __name__ == "__main__":
    main()
