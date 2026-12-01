/-
Five sages in a row with anonymous slips (Khovanova–Knop, "Sages and Their Anonymous Slips",
arXiv 2610.33032, Section 2 and Question 12 = "5R3E").

Rules (Section 2 of the paper):
* the sages `0,…,4` are seated in an unknown row order; a seating is a permutation `σ`,
  `σ i` being the sage in seat `i` (seat `0` is the left end, seat `4` the right end);
* every sage distinguishes left from right; an interior sage sees the ordered pair (left
  neighbour, right neighbour); an end sage sees its single neighbour and knows which end it
  occupies.  The *local view* is (own name, left neighbour or `none`, right neighbour or `none`);
* there are no seat labels (the `E` version), so the protocol is a function of the local view only;
* every sage writes one of `n` symbols; only the multiset of the five symbols is announced;
* the protocol succeeds iff every sage can reconstruct the whole seating from its local view and
  the multiset, i.e. two different seatings giving some sage the same local view never produce
  the same multiset.
-/
import Mathlib

namespace FiveSages

/-- A seating of the five sages: `σ i` is the sage in seat `i`, seat `0` being the left end. -/
abbrev Seating := Equiv.Perm (Fin 5)

/-- A local view: own name, left neighbour (`none` at the left end), right neighbour
(`none` at the right end). -/
abbrev View := Fin 5 × Option (Fin 5) × Option (Fin 5)

/-- Left neighbour of seat `i`. -/
def leftNbr (σ : Seating) (i : Fin 5) : Option (Fin 5) :=
  if h : i.val = 0 then none else some (σ ⟨i.val - 1, by omega⟩)

/-- Right neighbour of seat `i`. -/
def rightNbr (σ : Seating) (i : Fin 5) : Option (Fin 5) :=
  if h : i.val = 4 then none else some (σ ⟨i.val + 1, by omega⟩)

/-- The local view of whoever sits in seat `i`. -/
def viewAt (σ : Seating) (i : Fin 5) : View := (σ i, leftNbr σ i, rightNbr σ i)

/-- The local view of sage `x`. -/
def viewOf (σ : Seating) (x : Fin 5) : View := viewAt σ (σ.symm x)

/-- The public announcement: the multiset of the five symbols written. -/
def slips {n : ℕ} (p : View → Fin n) (σ : Seating) : Multiset (Fin n) :=
  (Finset.univ : Finset (Fin 5)).val.map fun i => p (viewAt σ i)

/-- A protocol succeeds if every sage can recover the seating from its view and the multiset. -/
def Succeeds {n : ℕ} (p : View → Fin n) : Prop :=
  ∀ (x : Fin 5) (σ τ : Seating), viewOf σ x = viewOf τ x → slips p σ = slips p τ → σ = τ

/-- `5RnE` is solvable: some protocol with `n` symbols succeeds. -/
def Solvable (n : ℕ) : Prop := ∃ p : View → Fin n, Succeeds p

/-- Question 12 of arXiv 2610.33032 ("is 5R3E solvable?").  OPEN: not settled in this repository. -/
def Question12 : Prop := Solvable 3

end FiveSages
