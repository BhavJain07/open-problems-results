import Mathlib.Data.Nat.Bitwise

/-!
# Adaptive quantitative group testing with two defectives

Items are `0, …, n-1`; exactly two of them, `x < y`, are defective.  A test chooses a set of
items (encoded as the bitmask `mask`: item `i` is tested iff `mask.testBit i`) and reports how
many defectives it contains (0, 1 or 2).  Tests may depend on earlier answers, so a strategy
is a ternary decision tree; a leaf announces a pair.  `Solvable n t` says that some strategy
with at most `t` tests in every branch announces the true pair `(x, y)` for every `x < y < n`.

Karpelevitch (arXiv:2609.38489) writes `A(t)` for the largest such `n`; he proves
`A(10) = 192` and `A(11) ≥ 328` and asks whether `A(11) = 328`, i.e. whether
`Solvable 329 11` fails.
-/

namespace GroupTesting

/-- An adaptive strategy: `node mask t0 t1 t2` tests the items in `mask` and continues with
`t0`, `t1` or `t2` according to the number of defectives found; `leaf a b` announces the
defective pair `(a, b)`. -/
inductive Strat where
  | leaf (a b : ℕ)
  | node (mask : ℕ) (t0 t1 t2 : Strat)

/-- Number of defectives among `x, y` that lie in the tested set `mask`. -/
def resp (mask x y : ℕ) : ℕ :=
  (if mask.testBit x then 1 else 0) + (if mask.testBit y then 1 else 0)

/-- The pair announced when the defectives are `x` and `y`. -/
def Strat.run : Strat → ℕ → ℕ → ℕ × ℕ
  | .leaf a b, _, _ => (a, b)
  | .node m t0 t1 t2, x, y =>
    match resp m x y with
    | 0 => t0.run x y
    | 1 => t1.run x y
    | _ => t2.run x y

/-- Worst-case number of tests. -/
def Strat.depth : Strat → ℕ
  | .leaf _ _ => 0
  | .node _ t0 t1 t2 => max (max t0.depth t1.depth) t2.depth + 1

/-- `s` uses at most `t` tests and identifies every defective pair among `n` items. -/
def Identifies (n t : ℕ) (s : Strat) : Prop :=
  s.depth ≤ t ∧ ∀ x y, x < y → y < n → s.run x y = (x, y)

/-- `n` items with exactly two defectives can be resolved by `t` adaptive counting tests. -/
def Solvable (n t : ℕ) : Prop := ∃ s, Identifies n t s

/-- Fewer items are never harder (restrict the same strategy). -/
theorem Solvable.mono {n n' t : ℕ} (h : Solvable n t) (hn : n' ≤ n) : Solvable n' t := by
  obtain ⟨s, hd, hs⟩ := h
  exact ⟨s, hd, fun x y hxy hy => hs x y hxy (lt_of_lt_of_le hy hn)⟩

/-! ### A Boolean checker, evaluated by the kernel -/

/-- checks `s.run x y = (x, y)` for all `x < k`. -/
def chkX (s : Strat) (y : ℕ) : ℕ → Bool
  | 0 => true
  | x + 1 => (s.run x y == (x, y)) && chkX s y x

/-- checks all pairs `x < y < k`. -/
def chkAll (s : Strat) : ℕ → Bool
  | 0 => true
  | y + 1 => chkX s y y && chkAll s y

theorem chkX_spec (s : Strat) (y : ℕ) :
    ∀ k, chkX s y k = true → ∀ x, x < k → s.run x y = (x, y) := by
  intro k
  induction k with
  | zero => intro _ x hx; omega
  | succ k ih =>
    intro h x hx
    simp only [chkX, Bool.and_eq_true, beq_iff_eq] at h
    rcases Nat.lt_succ_iff_lt_or_eq.mp hx with hx | hx
    · exact ih h.2 x hx
    · subst hx; exact h.1

theorem chkAll_spec (s : Strat) :
    ∀ n, chkAll s n = true → ∀ x y, x < y → y < n → s.run x y = (x, y) := by
  intro n
  induction n with
  | zero => intro _ x y _ hy; omega
  | succ n ih =>
    intro h x y hxy hy
    simp only [chkAll, Bool.and_eq_true] at h
    rcases Nat.lt_succ_iff_lt_or_eq.mp hy with hy | hy
    · exact ih h.2 x y hxy hy
    · subst hy; exact chkX_spec s y y h.1 x hxy

/-- `depthLe s t` checks `s.depth ≤ t` in linear time (each subtree is visited once). -/
def depthLe : Strat → ℕ → Bool
  | .leaf _ _, _ => true
  | .node _ _ _ _, 0 => false
  | .node _ t0 t1 t2, t + 1 => depthLe t0 t && depthLe t1 t && depthLe t2 t

theorem depth_le_of_depthLe : ∀ (s : Strat) (t : ℕ), depthLe s t = true → s.depth ≤ t
  | .leaf _ _, _, _ => by simp [Strat.depth]
  | .node _ _ _ _, 0, h => by simp [depthLe] at h
  | .node _ t0 t1 t2, t + 1, h => by
    simp only [depthLe, Bool.and_eq_true] at h
    have h0 := depth_le_of_depthLe t0 t h.1.1
    have h1 := depth_le_of_depthLe t1 t h.1.2
    have h2 := depth_le_of_depthLe t2 t h.2
    simp only [Strat.depth]
    omega

theorem identifies_of_check {n t : ℕ} (s : Strat) (hd : depthLe s t = true)
    (hc : chkAll s n = true) : Identifies n t s :=
  ⟨depth_le_of_depthLe s t hd, chkAll_spec s n hc⟩

end GroupTesting
