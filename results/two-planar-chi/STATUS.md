PARTIAL (audited 2026-11-30: Thm A CONFIRMED w/ caveats (generation stage not re-run), Thm B CONFIRMED f≤28, Thm C + P13 CONFIRMED; P13 Plummer–Toft tightness not found in literature)

**PARTIAL. The question stays open (7 ≤ χ₂ ≤ 9).** Details are in `WRITEUP.md`.

**Theorem A.** No 8-chromatic 2-planar graph has ≤ **14** vertices.
- Method: Gallai's join structure plus edge counting reduces this to 8 cases. Each case is enumerated with nauty, filtered for criticality and K₈ − e, and the survivors are tested exactly for 2-planarity.
- 38 graphs were tested; none is 2-planar.
- The hardest case (n = 14, K₁ ∨ H) used a pruned geng run of 60 slices. Every slice was re-counted and matched.

**Theorem B.** All optimal 2-planar graphs (5n − 10 edges) with ≤ 30 faces (n ≤ 47) have χ ≤ 6.

**Theorem C and Corollary.** Among all 3-connected plane graphs with maximum face size ≤ 5 on ≤ 13 vertices:
- the cyclic chromatic number is ≤ 6 for n ≤ 12;
- at n = 13 it is ≤ 7, with equality for exactly one graph P₁₃ (out of 80,495,824).

Consequences of P₁₃:
- Its face-clique graph G(P₁₃) is a 2-planar graph with 13 vertices, 50 edges, α = 2, **ω = 5** and χ = 7: a K₆-free 7-chromatic 2-planar graph.
- P₁₃ attains the Plummer–Toft bound Δ* + 2 = 7 for Δ* = 5. Dvořák–Hebdige–Hlásek–Kráľ–Noel say they know no such tight example for Δ* > 4. **Novelty is unchecked beyond that remark.**

**Lemma.** K₈ − e is not 2-planar. K₈ − P₃ and K₈ − 2K₂ are 2-planar.

**Certificates.** `certs/` holds the 2-planar drawings of K₇ (both), K₈ − P₃, K₈ − 2K₂ and G(P₁₃), plus a 7-colouring of G(P₁₃) and the rotation system of P₁₃. All drawings pass the independent checker `scripts/check_drawing.py`.

**Trust base.**
- Cited theorems: Gallai, Kostochka–Yancey, Pach–Tóth, Pach–Radoičić–Tardos–Tóth (simple drawings suffice), Bekos–Kaufmann–Raftopoulou.
- The exhaustive drawing enumerator `scripts/draw_enum.py`, validated on 10 published facts. Every non-2-planarity claim rests on it alone: an attempted SAT cross-check did not finish.
- nauty and plantri.
- `kcol.c` and `pentcolor.py` (these agree).
- The geng PRUNE hook, soundness-tested on n = 11: the hook's output equals the brute-force predicate set on n = 10 and n = 11.

**Still running:** the f = 32 pentangulations (n = 50; about 16 CPU-hours, ~70% done at 13:20 on 2026-11-30). The result lands in `logs/pent_kcol.log`; `results/pent_f32_chi7plus.txt` is non-empty iff some map has χ ≥ 7.

**Not public. Needs an adversarial audit** of `draw_enum.py` before any outward step.
