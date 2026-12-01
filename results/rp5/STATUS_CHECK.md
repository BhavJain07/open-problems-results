# Status check: vertex-minimal triangulations of RP^5 and RP^6 (triage/less-raced.md, entry #6)

Checked 2026-11-29 (same day as attempt). Sources were read on arXiv, VibeMathed and MathWorld.

## Source problem
- Guyer–Steinerberger–Yang (GSY), "An Efficient Triangulation of RP^5", arXiv:2603.07808 (v1 2026-03-08, v2 2026-09-20).
  - A 48-vertex centrally symmetric simplicial 6-polytope P_{6,48}, built with AlphaEvolve-style optimisation, has a 24-vertex RP^5 as its antipodal quotient. The quotient has f = (24, 276, 1216, 2388, 2136, 712) and automorphism group of order 192.
  - **Conjecture 3.1:** every triangulation of RP^5 has at least 24 vertices.
  - **Question 3.2:** does RP^6 have a triangulation with fewer than 45 vertices? Their RP^6 examples have 45 vertices (P_{7,90}) and 49 vertices (cylinder plus cone over P_{6,48}). The previous record was 53 (Venturello–Zheng).
  - Data: https://github.com/yirongyang-co/rp_triangulations

## Findings: both questions are already answered
1. **RP^6 below 45: answered yes.** A. M. Kolosov (with ChatGPT assistance) gave a **44-vertex RP^6**.
   - It is the antipodal quotient of a centrally symmetric simplicial 7-polytope with 88 integer vertices. f = (44, 938, 7024, 22555, 34936, 25914, 7404).
   - VibeMathed entry "a-44-vertex-triangulation-of-mathbb-rp-6", dated 2026-09-06, status "Site-confirmed". Two exact verifiers were replayed. Data: GitHub cheptil/44-vertex-triangulation.
   - GSY v2 acknowledges it in Remark 3.1 ("Kolosov has answered Question 3.2 in the affirmative"). MathWorld lists it too.
   - No claim that 44 is minimal. No 43-vertex RP^6 found anywhere.
2. **The RP^5 conjecture is claimed proved.** X. Chang (Fudan), "The minimum number of vertices of a triangulation of RP^5", arXiv:2610.25171 (v1 2026-10-18).
   - Claimed theorem: every finite simplicial complex homeomorphic to RP^5 has at least 24 vertices, so the minimum is 24. Combinatoriality is not assumed.
   - Method: computer-assisted F_2 cup-product and double-cover covering arguments.
     - 22 vertices are excluded by a 16-vertex signature-E capacity bound (6·48 = 288 < 300).
     - 23 vertices are excluded by reducing to 115 critical signatures. 104 fall to a weight inequality; the other 11 fall to an exhaustive exact branching search (1,012 nodes).
   - Ancillary certificates are included, plus partial Lean (not end-to-end). The author says the classification runs were "recorded", not freshly re-run. Codex-assisted. Not yet refereed.
3. Lower bounds for context:
   - Arnoux–Marin gives ν(RP^d) ≥ C(d+2,2)+1, i.e. 22 for d=5 and **29 for d=6**.
   - Frick–Hosseini–Myzelev–Narnapatti–Vasileuski, arXiv:2609.10402, give exp(Ω(√d)) asymptotically, with no explicit small-d improvement in the abstract.
   - The RP^6 window is therefore 29..44.

## Decision
**ABORT.** Per PIPELINE.md, abort if the problem is already solved or being actively finished elsewhere.
- Both stated targets are taken: a 23-vertex RP^5 is (claimed) impossible, and RP^6 < 45 was done by Kolosov.
- The remaining question, RP^6 with ≤ 43 vertices, is being actively raced. Two AI-assisted groups (GSY with AlphaEvolve, Kolosov with ChatGPT) posted records within six months.

## Possible follow-ups (not started; would need a new go-ahead)
- (a) **Independent audit of Chang's computer-assisted proof.** Re-run or re-implement the 16/17-vertex signature classification and the 11-signature branching search from the ancillary files. The recorded runs were not freshly re-executed, and the Lean is partial, so an independent check has real value.
- (b) **RP^6 with ≤ 43 vertices.** Start from Kolosov's 44-vertex and GSY's 45-vertex complexes. Run cs-bistellar / antipodal-equivariant flip annealing on the 88- and 90-vertex cs 6-spheres, and search cs 7-polytopes with symmetry. This would be a new record, but the race is real.
