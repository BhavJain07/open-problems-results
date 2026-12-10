/-
Addition chains as explicit programs, with a generic correctness theorem.

A chain is a list of operations over a growing list of values that starts at `[1]`:
`dbl i` appends `2 * v[i]`, `add i j` appends `v[i] + v[j]`. Its result is the last value.
`squarings` / `mults` count the two operation kinds (the cost is their sum).

`pow_correct`: running the same program in any monoid, starting at `[x]`, with `dbl i`
appending `y[i] * y[i]` and `add i j` appending `y[i] * y[j]`, yields `x ^ result`.
So a verified chain is a verified exponentiation routine with `squarings` squarings and
`mults` multiplications.
-/
import Mathlib.Algebra.Group.Defs

namespace AddChain

inductive Op where
  | dbl (i : Nat)
  | add (i j : Nat)

/-- operation refers only to already computed values -/
def Op.okAt (n : Nat) : Op → Bool
  | .dbl i => decide (i < n)
  | .add i j => decide (i < n) && decide (j < n)

def Op.isDbl : Op → Bool
  | .dbl _ => true
  | .add _ _ => false

def step (vs : List Nat) : Op → List Nat
  | .dbl i => vs ++ [vs.getD i 0 + vs.getD i 0]
  | .add i j => vs ++ [vs.getD i 0 + vs.getD j 0]

def values (ops : List Op) : List Nat := ops.foldl step [1]

def result (ops : List Op) : Nat := (values ops).getLastD 1

/-- every operation only reads earlier values (so this is a genuine addition chain) -/
def valid (ops : List Op) : Bool :=
  (ops.foldl (fun (p : Nat × Bool) op => (p.1 + 1, p.2 && op.okAt p.1)) (1, true)).2

def squarings (ops : List Op) : Nat := ops.countP Op.isDbl

def mults (ops : List Op) : Nat := ops.countP (fun o => !o.isDbl)

section Monoid
variable {M : Type*} [Monoid M]

def stepM (ys : List M) : Op → List M
  | .dbl i => ys ++ [ys.getD i 1 * ys.getD i 1]
  | .add i j => ys ++ [ys.getD i 1 * ys.getD j 1]

def valuesM (x : M) (ops : List Op) : List M := ops.foldl stepM [x]

theorem getD_map_pow (x : M) (vs : List Nat) (i : Nat) :
    (vs.map (x ^ ·)).getD i 1 = x ^ vs.getD i 0 := by
  rw [List.getD_eq_getElem?_getD, List.getD_eq_getElem?_getD, List.getElem?_map]
  cases vs[i]? <;> simp

theorem stepM_map (x : M) (vs : List Nat) (op : Op) :
    stepM (vs.map (x ^ ·)) op = (step vs op).map (x ^ ·) := by
  cases op <;> simp only [stepM, step, List.map_append, List.map_cons, List.map_nil, getD_map_pow, pow_add]

theorem foldl_map (x : M) (ops : List Op) (vs : List Nat) :
    ops.foldl stepM (vs.map (x ^ ·)) = (ops.foldl step vs).map (x ^ ·) := by
  induction ops generalizing vs with
  | nil => rfl
  | cons op ops ih => simp only [List.foldl_cons, stepM_map, ih]

theorem valuesM_eq (x : M) (ops : List Op) : valuesM x ops = (values ops).map (x ^ ·) := by
  have := foldl_map x ops [1]
  simpa [valuesM, values] using this

/-- the monoid program computes `x ^ result ops` -/
theorem pow_correct (x : M) (ops : List Op) :
    (valuesM x ops).getLastD x = x ^ result ops := by
  rw [valuesM_eq, result]
  have hne : values ops ≠ [] := by
    unfold values
    generalize hl : ([1] : List Nat) = l
    have : l ≠ [] := by rw [← hl]; simp
    clear hl
    induction ops generalizing l with
    | nil => simpa using this
    | cons op ops ih =>
      apply ih
      cases op <;> simp [step]
  rw [List.getLastD_eq_getLast?, List.getLastD_eq_getLast?, List.getLast?_map]
  obtain ⟨a, l, h⟩ := List.exists_cons_of_ne_nil hne
  cases h' : (values ops).getLast? with
  | none => simp [List.getLast?_eq_none_iff] at h'; exact absurd h' hne
  | some v => simp

end Monoid

end AddChain
