/-
ETP finite implication 677 ⇒ 255 (Equational Theories Project, Problem 8.1 of arXiv 2512.07087).

  Eq677 : x = y ◇ (x ◇ ((y ◇ x) ◇ y))
  Eq255 : x = ((x ◇ x) ◇ x) ◇ x

The finite implication is OPEN; this file does not settle it.  We prove (sorry-free, standard axioms):

* `leftMul_bijective` : in a finite 677 magma every left multiplication is bijective
  (blueprint Lemma 13.1(i)).
* `fixer_eq` : if y ◇ x = x then y = (x ◇ x) ◇ x (blueprint Lemma 13.1(ii)), hence
  `eq255_at_iff` : 255 holds at x ↔ ∃ y, y ◇ x = x.
* `fixer_mem_fibre` (fibre reduction; used to prune the fibred searches in
  open-problems/etp-677-255): if f : M → Q is a magma homomorphism between finite 677 magmas
  and f x is idempotent in Q, then every y with y ◇ x = x satisfies f y = f x.
  Consequently (`eq255_at_iff_fibre`) 255 fails at x in M iff no element of the fibre of x fixes x.
  So a counterexample fibred over an idempotent class reduces to the (smaller) fibre submagma.
* `model5_eq677`, `model7_eq677`, `model7_eq255` : sanity checks by `decide`.
-/
import Mathlib

namespace ETP677

/-- A magma operation on a type. -/
def Eq677 {M : Type*} (op : M → M → M) : Prop :=
  ∀ x y : M, x = op y (op x (op (op y x) y))

def Eq255At {M : Type*} (op : M → M → M) (x : M) : Prop :=
  x = op (op (op x x) x) x

def Eq255 {M : Type*} (op : M → M → M) : Prop := ∀ x, Eq255At op x

variable {M : Type*} [Finite M] {op : M → M → M}

omit [Finite M] in
theorem leftMul_surjective (h : Eq677 op) (y : M) : Function.Surjective (op y) :=
  fun x => ⟨_, (h x y).symm⟩

theorem leftMul_bijective (h : Eq677 op) (y : M) : Function.Bijective (op y) :=
  (Finite.injective_iff_surjective.mpr (leftMul_surjective h y)) |> fun hi =>
    ⟨hi, leftMul_surjective h y⟩

theorem leftMul_injective (h : Eq677 op) (y : M) : Function.Injective (op y) :=
  (leftMul_bijective h y).1

/-- Blueprint Lemma 13.1(ii): a fixer of x is unique and equals (x ◇ x) ◇ x. -/
theorem fixer_eq (h : Eq677 op) {x y : M} (hy : op y x = x) : y = op (op x x) x := by
  -- 677 at (x, y): x = y ◇ (x ◇ ((y ◇ x) ◇ y)) = y ◇ (x ◇ (x ◇ y))
  have h1 : op y (op x (op x y)) = op y x := by
    have := h x y
    rw [hy] at this
    rw [hy]; exact this.symm
  have h2 : op x (op x y) = x := leftMul_injective h y h1
  -- 677 at (x, x): x = x ◇ (x ◇ ((x ◇ x) ◇ x))
  have h3 : op x (op x (op (op x x) x)) = x := (h x x).symm
  exact leftMul_injective h x (leftMul_injective h x (h2.trans h3.symm))

theorem eq255_at_iff (h : Eq677 op) (x : M) : Eq255At op x ↔ ∃ y, op y x = x := by
  constructor
  · intro hx; exact ⟨_, hx.symm⟩
  · rintro ⟨y, hy⟩
    have := fixer_eq h hy
    unfold Eq255At; rw [← this, hy]

omit [Finite M] in
/-- Fibre reduction: fixers of x lie in the fibre of x whenever f x is idempotent in Q. -/
theorem fixer_mem_fibre {Q : Type*} [Finite Q] {opQ : Q → Q → Q} (hQ : Eq677 opQ)
    (f : M → Q) (hf : ∀ a b, f (op a b) = opQ (f a) (f b)) {x y : M}
    (hidem : opQ (f x) (f x) = f x) (hy : op y x = x) : f y = f x := by
  have h1 : opQ (f y) (f x) = f x := by rw [← hf, hy]
  have := fixer_eq hQ h1
  rw [this, hidem, hidem]

theorem eq255_at_iff_fibre (h : Eq677 op) {Q : Type*} [Finite Q] {opQ : Q → Q → Q}
    (hQ : Eq677 opQ) (f : M → Q) (hf : ∀ a b, f (op a b) = opQ (f a) (f b)) (x : M)
    (hidem : opQ (f x) (f x) = f x) :
    Eq255At op x ↔ ∃ y, f y = f x ∧ op y x = x := by
  rw [eq255_at_iff h]
  constructor
  · rintro ⟨y, hy⟩; exact ⟨y, fixer_mem_fibre hQ f hf hidem hy, hy⟩
  · rintro ⟨y, -, hy⟩; exact ⟨y, hy⟩

/-! Sanity checks: the unique 5-element model 2x+4y and the 7-element model 4x+3y. -/

def op5 (x y : ZMod 5) : ZMod 5 := 2 * x + 4 * y
def op7 (x y : ZMod 7) : ZMod 7 := 4 * x + 3 * y

theorem model5_eq677 : Eq677 op5 := by unfold Eq677 op5; decide
theorem model7_eq677 : Eq677 op7 := by unfold Eq677 op7; decide
theorem model7_eq255 : Eq255 op7 := by unfold Eq255 Eq255At op7; decide

#print axioms eq255_at_iff_fibre
#print axioms model7_eq255

end ETP677
