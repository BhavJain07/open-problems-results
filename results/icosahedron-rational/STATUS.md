# STATUS: ALREADY SOLVED ELSEWHERE

MO 452847: can a regular icosahedron have a rational point on each of its 20 closed faces?
**No.** M. Levit, arXiv:2611.11577 (2026-11-08), gives a full proof that is formalised in Lean 4
(kernel-checked certificates, standard axioms only). Repository:
github.com/MikhailLevit1987/icosahedron-rational-faces. Details are in STATUS_CHECK.md.

Before finding the paper, our own first idea was the same Galois-conjugation reduction as the
paper's Section 2, restricted to placements defined over Q(sqrt5):
- A rational point on a face plane P (defined over Q(sqrt5)) also lies on the conjugate plane P'.
- So it lies on the rational line P cap P'.
- Since Q(sqrt5) is dense in R^2 under (x, x'), the real and conjugate placements can be chosen
  independently, and a construction would need each conjugate plane P'_i to cut face F_i.

The separation theorem (Thm 2.4 of the paper) shows that this, and the general case, can never
happen. So the reduction is not new, and we did not search for a construction.

No code, certificates or Lean files were produced. formal/Formal/Icosahedron/ was not created.
Possible follow-up (not done, needs the user's OK): an adversarial audit of the Levit Lean
statement's fidelity (Defs.lean, 58 lines). The paper and MathWorld report it as checked.
