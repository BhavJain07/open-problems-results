PARTIAL

Erdős #85: f(49) is still open, and so is the eventual-monotonicity question.

Status check: open (STATUS_CHECK.md). f(49)=7 ⇔ R(C4,K_{1,42}) = 49, which is open in Boza arXiv:2409.12770v2 and in DS1.18.
New observation: f(46), f(49), f(51) and f(53) are each 7 or 8, and resolving any one of them in the "wrong" direction would make f non-monotone at small n. For example, f(46)=8 would give f(46) > f(47) = 7.

Proved (DRAT-checked, relative to the human-proved LEMMA.md):
- **n = 49.** Any C4-free graph with δ ≥ 7 has exactly one vertex of degree 8, and all other vertices have degree 7. It falls into the "core" (every block spans 2 edges) or one of 3 unresolved s1b cubes.
  - s ≥ 3: 26/26 cubes UNSAT, all verified.
  - s = 1 residual: 67/67 cubes UNSAT, verified.
  - s1b: cubes 0–3 UNSAT, verified.
  - Cube coverage verified in all three cases.
- **n = 46.** Any such graph is 7-regular, and every vertex lies in exactly 3 triangles (the t=2 case is UNSAT, verified). So it is a (46_3) configuration of Levi girth ≥ 10 plus a perfect matching.

Unresolved:
- n=49: the core (17 orbit cubes) and s1b cubes 4–6. Each ran for 0.5–2 h of kissat without finishing.
- n=46: the t=3 case (ran 90 min without finishing).

No Lean file. No witness was found, and the formal statement (eventual monotonicity) is not affected by small cases.
