# Tamura–Shafer (finite case): STATUS (2026-12-03)

**PARTIAL: settled for all semigroups of order ≤ 7. The general finite problem stays open.**

**Theorem.** If |S| ≤ 7 and P(S) ≅ P(T), then S ≅ T. (Here P is the power semigroup of nonempty subsets under setwise product.)
- **Method.** Take Smallsemi's representatives up to isomorphism and anti-isomorphism, and add the opposites of the non-self-dual ones. This gives 5, 24, 188, 1,915, 28,634 and 1,627,672 semigroups up to isomorphism for n = 2..7, matching OEIS A027851. Then show that all their power semigroups (127 elements at n = 7) are pairwise non-isomorphic. Since P(S^op) = P(S)^op, anti-isomorphic pairs are covered.
- **Program A.** WL colour refinement, then one level of individualisation-refinement, then nauty canonical forms on the 43,727 remaining objects (19,658 groups). Result: 0 isomorphic pairs.
- **Program B** (independent C, no nauty). Exact profile invariants (|XP|, index/period, ...) plus refinement leave only 12 pairs, all of the form (P(S), P(S)^op). The exact backtracking search finds them non-isomorphic. It also re-decided all 34,792 pairs that A sent to nauty: 0 isomorphic.
- **Controls.** Self-dual S gives P(S) ≅ P(S^op): 12/12 at order 6 and 22/22 at order 7, found by both exact methods.
- **Coverage.** 97.1% of order-7 semigroups are outside every class previously known to be globally determined (monoids, completely regular, inverse). 73.7% are 3-nilpotent.
- **No counterexample.**

**Novelty.** No small-order computation is published anywhere (see STATUS_CHECK.md). **Race:** TRBF/kogaion lists this exact problem as a CANDIDATE that has not been attacked. Speed matters if it is to be published.

**Files.**
- `WRITEUP.md`, `STATUS_CHECK.md`.
- `paper/main.tex` and `paper/main.pdf` (amsart, builds clean).
- `scripts/` (C sources plus `run_all.sh`).
- `results/` (collision groups, summary with SHA-256 hashes).
- `logs/`.
- Lean: `formal/Formal/TamuraShafer/Basic.lean`. It contains the statement and a kernel-checked order ≤ 2 table check (`decide +kernel`; axioms: propext only). The order ≤ 7 result is not formalised.

**Not done.** Order 8 (1.84·10⁹ semigroups, 99.4% 3-nilpotent). A theorem that 3-nilpotent semigroups are globally determined would be the natural next step.

**Not public. No git writes were made.**
