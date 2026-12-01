# Status check: best constant for the union-closed sets conjecture (Tao's constant 6a)

Date of check: 2026-11-29. Sources: arXiv listings and PDFs, Tao's optimization-constants page,
formal-conjectures (pinned commit in `sources/FC_COMMIT`), GitHub, ProblemHive.

## Lean statements (formal-conjectures)
- `FormalConjectures/OptimizationConstants/6a.lean`: `C6a := sSup {c | ∀ A union-closed ≠ {∅}, ∃ i, c·#A ≤ #{x ∈ A | i ∈ x}}`.
  - `c6a_lower_bound : 0.38271 ≤ C6a` is tagged "research solved" (Liu 2023).
  - `c6a_lower_bound_improved : 0.38272 < C6a` is tagged "research open".
- `FormalConjectures/Wikipedia/UnionClosed.lean`: `union_closed.variants.yu` with constant 0.38234.
- Both files are out of date. The 2026 preprints below prove `0.38272 < C6a` (with computer assistance), if they are correct.

## Chronology of lower bounds
| Constant | Source | Rigour |
|---|---|---|
| 0.01 | Gilmer, arXiv:2211.09055 (Nov 2022) | proof |
| (3−√5)/2 = 0.381966 | Alweiss–Huang–Sellke, Chase–Lovett, Sawin, Pebody (Nov 2022) | proof |
| > (3−√5)/2 (not explicit) | Sawin 2211.11504 | proof |
| 0.38234 (0.3823455…) | Yu 2212.00658; Cambie 2212.12500 (v2 2025: exact 0.382345533366702…) | computer-checked; Cambie calls it "slightly less rigorous" |
| ≈ 0.38271 (c_L = 0.382709087918735…) | Liu 2306.08824 (Jun 2023; CISS 2024) | **conditional on numerically verified hypotheses**. Liu rigorously proves only "some c > 0.3823455" |
| **c_L, rigorous** | Costa–Sadhu, arXiv:2610.02295 (1 Oct 2026; Zenodo 7 Sep 2026), Thm 1.1 | analytic, plus outward-rounded interval arithmetic (MPFR) and exact Bernstein certificates |
| **0.3828852549667978** | Costa–Sadhu 2610.02295, Thm 1.2 | same as the row above |
| **0.38288525** (= 1531541/4000000) | Y. Jiang, arXiv:2609.08291 (8 Sep 2026; "AI research assistance: GPT-6") | analytic, plus a decimal-based outward-rounded interval program (Appendix B) |
| 0.38284 (conditional) | Moffat, GitHub `moffatstudio/union-closed-constant` (Sep 2026; "produced by Claude agents"; not on arXiv) | conditional on two hypotheses |
| 0.38305 (two-point family only; not a theorem) | `wustep/maths` research notebook (Aug 2026) | checks only 2-point laws, so it is not a valid bound |

Upper bound: 1/2, from the power set. Wang (arXiv:2609.25101) shows that a weighted version of the conjecture is false. This does not affect the constant.

## Ceilings that have been identified
- **Product (pointwise) method.** This is Liu's criterion with the i.i.d. protocol and conditionally i.i.d. protocols, where each dependent term is bounded by `ψ(x)ψ(y)`. Its ceiling is
  `C* = 1/2 − max_q [q H(q) − H(q²)/2]/log 2 = 0.38288525996678…`,
  and the maximiser solves `(1−q)log(1−q) + q log(1+q) = 0`. This was proved independently by Costa–Sadhu (Thm 7.1) and by Jiang (Prop. 4.1). Both 2026 constants are within 5.1e-9 of C*.
- **Whole single-letter method.** Moffat's "refined ceiling" (Lean-checked in a finite model) states that every mixture of the i.i.d. protocol with protocols whose coupling classes "admit component hiding" (Sawin/C2, Liu/C3, Yu's maximal-correlation classes) is capped at the same `c** = 0.382885260`. He also gives a cruder universal cap of `1 − h(1/√2)/√2 = 0.383099` (bits) for every class containing product laws.
- Costa–Sadhu Prop. 7.2 gives a weaker cap of 0.40036 for product estimates with a factor γ.

## Verdict for this attempt
- Making Liu's bound rigorous: **already done** (Costa–Sadhu Thm 1.1, Oct 2026).
- Improving past 0.38272: **already done twice** (Costa–Sadhu; Jiang), to within 5e-9 of the method's ceiling.
- Our step 2(b) target ("richer couplings / more variables") is therefore exhausted within the single-letter framework, by published ceilings. We checked this independently (WRITEUP §5).
- What remained for us:
  - an independent re-certification with independent code;
  - an independent check of the ceiling phenomenon for richer relaxations;
  - Lean formalisation of the certificate-checking layer.
- Classification: **ALREADY SOLVED ELSEWHERE**, with our independent verification as a modest add-on.

## Sources
- arXiv:2610.02295 (Costa–Sadhu), arXiv:2609.08291 (Jiang), arXiv:2306.08824 (Liu), arXiv:2212.12500 (Cambie), arXiv:2212.00658 (Yu).
- https://teorth.github.io/optimizationproblems/constants/6a.html. It still lists 0.38271 as the best lower bound, with no rigour note.
- https://github.com/moffatstudio/union-closed-constant (README, CEILING_THEOREM.md).
- https://github.com/wustep/maths/blob/main/problems/union-closed/RESEARCH.md
- https://problemhive.org/s/combinatorics/p/68189
- Local copies of the two 2026 PDFs and their text extractions are in `refs/`.
