# Status check: MathOverflow 452847 (rational point on each face of a regular icosahedron)

Date of check: 2026-11-30.

## Exact statement (MO 452847, I. Bogdanov, Aug 2023, score 53)
"Is there a (regular) icosahedron containing a rational point on each of its faces?"
Faces mean closed triangles: points on edges and vertices count.
For the other Platonic solids the answer is yes. The tetrahedron, cube and octahedron can have
all vertices rational, and for the dodecahedron 8 of its vertices form a cube whose edges are
diagonals of the faces.

## MO thread (via the StackExchange API)
- 0 answers.
- Comments: J. Rouse gives an icosahedron with vertices (+-(phi-2), +-(phi-1), 0) and
  cyclic permutations, together with six points (+-1,+-1,+-1) (not all equal sign) that lie on
  all 20 face *planes*. For 12 of the faces, though, every rational point of the face plane is at
  distance >= sqrt 2 from the centre, while the circumradius is sqrt(7-4phi) < sqrt 2. So the
  plane version is YES, and any NO proof has to use the face boundaries.
- Linked question: MO 459110 (a regular pentagon with a rational point on each edge). That one
  is answered NO, with an algebraic proof that works even for the edge lines; M. Bolan
  generalised it to all n-gons (only n = 3, 4, 8 work).

## Literature: SETTLED
**M. Levit, "No regular icosahedron has a rational point on every face: a proof checked in Lean",
arXiv:2611.11577 [math.MG], v1 posted 2026-11-08.**
- Theorem 1.1: for every regular icosahedron in R^3 (any position, size and orientation,
  reflections included), at least one closed face contains no point of Q^3. **The answer is NO.**
- Method:
  1. Opposite faces give a centring lemma.
  2. A field automorphism tau of C with tau(sqrt5) = -sqrt5 turns a solution into some
     T in SO(3,C) such that no real combination a Re T + b Im T "separates" ten intervals.
  3. A separation theorem is then proved by exact Z[phi] cell bounds over quaternion chart
     frames: 48 certificates checked with `decide +kernel`, no native_decide.
- Formalised in Lean 4 + Mathlib (v4.34.0-rc2). The main theorem
  `Icosahedron.no_rational_point_on_every_face` depends only on propext, Classical.choice and
  Quot.sound. The trusted base is the 58-line Defs.lean.
- Code: github.com/MikhailLevit1987/icosahedron-rational-faces (created 2026-11-08; contains
  lean/, paper/, tools/, verification/), Zenodo doi:10.5281/zenodo.24059256.
- MathWorld's "Regular Icosahedron" entry already cites the result (Levit 2026).
- The paper says the argument was produced by OpenAI Codex and the formalisation by Anthropic
  Claude, under the author's direction.

## Decision
ALREADY SOLVED ELSEWHERE, three weeks before this check, with a kernel-checked Lean proof.
Per PIPELINE.md, the attempt stops at Step 1. Steps 2-4 (construction search, certificate, our own Lean
formalisation) were not carried out, because the paper proves that no construction exists.
