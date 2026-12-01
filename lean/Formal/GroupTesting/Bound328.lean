import Formal.GroupTesting.S328

/-!
# `A(11) ≥ 328`, checked in the kernel

The explicit strategy `S328.root` (33,503 tests in total, generated from Karpelevitch's
`K_{192,136}` tree and his frontier witnesses, arXiv:2609.38489 Prop. 3.4) identifies every
defective pair among 328 items with at most 11 adaptive counting tests.  Both facts are
checked by kernel evaluation (`decide +kernel`; no `native_decide`).
-/

namespace GroupTesting

theorem S328_depth : depthLe S328.root 11 = true := by decide +kernel

theorem S328_check : chkAll S328.root 328 = true := by decide +kernel

/-- 328 items, two defectives, 11 adaptive counting tests suffice. -/
theorem solvable_328_11 : Solvable 328 11 :=
  ⟨S328.root, identifies_of_check _ S328_depth S328_check⟩

end GroupTesting
