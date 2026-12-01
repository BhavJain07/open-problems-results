SOLVED (as a direct application of a known consequence of Reiher–Rödl; audit CONFIRMED the proof, novelty = bridging observation)

**Date:** 2026-11-29.

**Problem:** does F_e(3,3; \overline{P_2 ∪ P_3}) exist? This is Problem 1 of Hassan–Radziszowski–Van Overberghe, arXiv 2605.16542. It was first posed as Xu–Liang–Radziszowski 2017, Problem 4.1(a).

**Answer:** YES.

**How:** the Reiher–Rödl girth Ramsey theorem (Thm 1.6) gives a K_3-Ramsey graph in which every vertex set of size ≤ 5 induces a partial triangle-forest. Such sets induce graphs that are K_4-free with every 4-cycle chorded, and those cannot contain \overline{P_2 ∪ P_3}.

**Generalisations:**
- F_e(3,…,3; H) exists for all r ⇔ H has a K_4 minor.
- On 5 vertices, for r = 2, F_e(3,3;H) exists ⇔ K_4 ⊆ H or \overline{P_2∪P_3} ⊆ H. This completes the 5-vertex classification.

**Not achieved:**
- No explicit witness and no explicit upper bound. The known lower bound is ≥ 21.
- G_127, L(785,53), G_786 and G_941 all contain H.
- The H-free locally Petersen graphs Conway–Smith (63) and Doro (65) do not arrow (verified good colourings).

**Lean:** `formal/Formal/Folkman/CoP2P3.lean` uses standard axioms only. It proves the combinatorial core and states the main theorem conditional on RR Thm 1.6.

**Trust base:** Reiher–Rödl Theorem 1.6 (arXiv 2308.15589; Annals of Math. Studies, in press). It is not formalised.

See WRITEUP.md.
