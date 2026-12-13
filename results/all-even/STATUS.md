# STATUS: ALREADY SOLVED ELSEWHERE (target); PARTIAL (neighbouring questions)

## Audit 2026-12-12 (see AUDIT.md)
- **All four claims verified** by fresh checkers. In addition:
  - the Lean file was recompiled and generalised to arbitrary half-turns;
  - the SAT encoding was unit-tested and positive-controlled.
- **One gap fixed.** The face-restricted 6×5×5 run needed 6×5×4, which has now been run: UNSAT.
- **Novelty changed.** KN posted arXiv:2612.11566 (7 Dec 2026) with a **40-point** spanning LAE set.
  - The 164-point set is therefore no longer the smallest known counterexample to Conj. 2.1; it remains a distinct T-invariant, chiral example.
  - The minimum size is now known to lie in [12, 40]: Bronder; Omega Institute, Lean.
- **Still not found elsewhere:** the half-turn/symmetry-group obstruction, the box SAT results and the bounded Problem 9.2 search.
- **Draft paper:** `paper/main.tex`. Not uploaded.


- **Target.** KN Conj. 2.1, equivalently "every planar all-even set is height-rigid".
  - It was refuted on 2026-11-27 by a 316-point T_d-invariant set (GitHub `byigitt/line-all-even`, unrefereed).
  - We verified it independently and reproduced it from scratch by SAT. Up to mirror image, it is the unique T_d-invariant example in [-4,4]^3.
  - We extracted an explicit 316-point planar non-height-rigid all-even set (exact check).
- **KN Conj. 9.1** (property M) was also refuted elsewhere (Levinstein, Zenodo, 2026-11-25).
- **New, ours (unaudited):**
  1. A **164-point** T-invariant (chiral, not T_d) spanning line-all-even set in [-4,4]^3. It gives a 164-point planar all-even set in Z^2 that is not height-rigid. Its admissible-height space has dimension exactly 4. Minimality is unproven.
  2. **Half-turn obstruction (Lean-verified):** no all-even set in R^3 has a half-turn symmetry. Hence all-even sets can only have symmetry groups C_n, C_nv, C_nh with n odd. Lean file: `formal/Formal/AllEven/HalfTurn.lean`; standard axioms, no sorry, no native_decide.
  3. Projection reformulation of the weak conjecture. Exhaustive SAT: no all-even set in integer boxes up to 6×5×5, nor C3-invariant in [-2,2]^3.
  4. Problem 9.2 (8 lines): no spanning line-all-even prism over any of 56 grid 8-point bases (heights ≤ 6) or KN's S_8 (heights ≤ 5).
- **Still open:** the weak conjecture (Seoane-Sepúlveda's question) and Problem 9.2.
- See WRITEUP.md and STATUS_CHECK.md.
