# STATUS: NO PROGRESS on the open question (A(11) = 328?) — side result: Lean-checked A(11) ≥ 328

Date: 2026-12-01.

- **Open question (arXiv 2609.38489, Karpelevitch):** is 328 the largest population for which
  two defectives can be found with 11 adaptive counting tests? Equivalently: is some
  K_{a,329−a} (165 ≤ a ≤ 192) solvable in 10 tests (K_{192,137} is the natural candidate)?
- **Result: not settled.** About 3 h of heuristic search on ≤3 threads found no 10-test
  strategy for K_{192,137}, nor for its crux sub-state K_{80,80} ⊔ K_{112,57} at 9 tests.
  No refutation was attempted at scale: the author's own refutations needed hundreds of
  CPU-hours one level lower.
- **Side result (not new mathematics, new formal artefact):** a complete Lean 4 proof that
  328 items are solvable with 11 tests, `GroupTesting.solvable_328_11`
  (formal/Formal/GroupTesting/Bound328.lean). It uses only the standard axioms and no
  `native_decide`; the kernel `decide` takes about 45 min. As far as we know this is the
  first machine-checked proof of A(11) ≥ 328.
- **Status check:** STATUS_CHECK.md (open and unraced as of 2026-11-30).
