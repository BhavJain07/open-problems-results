/-
Erdős Problem 475 (Graham's rearrangement conjecture), small primes.

Statement (erdosproblems.com/475): for a prime `p` and any finite `A ⊆ 𝔽_p \ {0}`, is there an
ordering `a₁, …, a_t` of `A` such that all partial sums `a₁ + ⋯ + a_m` (`1 ≤ m ≤ t`) are distinct?

There is no formal-conjectures file for #475 (checked at the pinned FC commit), so the statement
below is our own.  `ValidOrdering A l` says: `l` lists the elements of `A` without repetition, and
the list of partial sums `l₁, l₁+l₂, …` has no repetition.

What is proved here: the conjecture for every prime `p ≤ 11`, by kernel evaluation (`decide +kernel`)
of a small certified search: `good A` runs a depth-first search and then *re-checks* its output
with the decidable predicate `ValidOrdering`, so only the (trivial) soundness of `decide` is used.
No `native_decide`; standard axioms only.

The real computational result of `open-problems/erdos-475/` (all primes `p ≤ 41`, together with the
published theorems for `|A| ≤ 20` and `|A| ≥ p - 3`) is a certificate + independent checker result,
not formalised here (≈ 10¹⁰ orbit representatives is far beyond kernel evaluation).
-/
import Mathlib

namespace Erdos475

/-- Partial sums `a₁, a₁+a₂, …, a₁+⋯+a_t` of a list. -/
def partialSums {G : Type*} [AddMonoid G] (l : List G) : List G := (l.scanl (· + ·) 0).tail

/-- `l` is a valid ordering of `A`: it enumerates `A` exactly once and its partial sums are
pairwise distinct. -/
def ValidOrdering {G : Type*} [AddMonoid G] [DecidableEq G] (A : Finset G) (l : List G) : Prop :=
  l.Nodup ∧ l.toFinset = A ∧ (partialSums l).Nodup

instance {G : Type*} [AddMonoid G] [DecidableEq G] (A : Finset G) (l : List G) :
    Decidable (ValidOrdering A l) := by
  unfold ValidOrdering; infer_instance

/-- Depth-first search for an ordering of `rem` whose partial sums (continuing from the current
sum `s`) avoid `used` and each other.  `fuel` bounds the recursion depth. -/
def dfs {G : Type*} [AddMonoid G] [DecidableEq G] :
    ℕ → List G → G → List G → Option (List G)
  | 0, rem, _, _ => if rem = [] then some [] else none
  | fuel + 1, rem, s, used =>
    if rem = [] then some [] else
    rem.findSome? fun a =>
      if s + a ∈ used then none
      else (dfs fuel (rem.erase a) (s + a) ((s + a) :: used)).map (a :: ·)

/-- Search (over the candidate list `univ.filter (· ∈ A)`), then re-check the answer with the
decidable specification.  Nothing about `univ` needs to be proved: whatever the search returns is
re-checked against `ValidOrdering A`. -/
def good {G : Type*} [AddMonoid G] [DecidableEq G] (univ : List G) (A : Finset G) : Bool :=
  match dfs A.card (univ.filter (· ∈ A)) 0 [] with
  | some l => decide (ValidOrdering A l)
  | none => false

theorem exists_of_good {G : Type*} [AddMonoid G] [DecidableEq G] (univ : List G) (A : Finset G)
    (h : good univ A = true) : ∃ l, ValidOrdering A l := by
  unfold good at h
  split at h
  · exact ⟨_, of_decide_eq_true h⟩
  · exact absurd h Bool.false_ne_true

/-- The bounded statement for a fixed modulus. -/
def GrahamFor (p : ℕ) [NeZero p] : Prop :=
  ∀ A : Finset (ZMod p), (0 : ZMod p) ∉ A → ∃ l, ValidOrdering A l

/-- The residues `0, 1, …, p-1` as a list (used only as search candidates). -/
def residues (p : ℕ) : List (ZMod p) := (List.range p).map (fun n => (n : ZMod p))

theorem grahamFor_of_check (p : ℕ) [NeZero p]
    (h : ∀ A : Finset (ZMod p), (0 : ZMod p) ∉ A → good (residues p) A = true) : GrahamFor p :=
  fun A hA => exists_of_good _ A (h A hA)

theorem graham_2 : GrahamFor 2 := grahamFor_of_check 2 (by decide +kernel)
theorem graham_3 : GrahamFor 3 := grahamFor_of_check 3 (by decide +kernel)
theorem graham_5 : GrahamFor 5 := grahamFor_of_check 5 (by decide +kernel)
theorem graham_7 : GrahamFor 7 := grahamFor_of_check 7 (by decide +kernel)
theorem graham_11 : GrahamFor 11 := grahamFor_of_check 11 (by decide +kernel)

/-- Graham's rearrangement conjecture holds for every prime `p ≤ 11`. -/
theorem graham_small (p : ℕ) [NeZero p] (hp : p.Prime) (h : p ≤ 11) : GrahamFor p := by
  interval_cases p <;> first | exact graham_2 | exact graham_3 | exact graham_5 | exact graham_7 | exact graham_11 | (exfalso; norm_num at hp)

#print axioms graham_small

end Erdos475
