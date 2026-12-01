# Status check: existence of F_e(3,3; complement of P2 ∪ P3)

**Date:** 2026-11-29 (same day as the attack).

## The problem as posed
- **Source:** Z. R. Hassan, S. Radziszowski, S. Van Overberghe, *On Small Folkman Graphs Arrowing K2 or K3*, arXiv 2605.16542v1 (15 May 2026). We read the full text.
- **Problem 1 of the paper:** "Does F_e(3,3; \overline{P_2 ∪ P_3}) exist?"
- **Definition:** F_e(3,3;H) is the least order of an H-free graph G with G → (3,3)^e, meaning every red/blue colouring of E(G) has a monochromatic triangle. "H-free" means that G has no subgraph isomorphic to H; the copy need not be induced. This is the reading used in the proofs of their Theorem 3 and in Xu–Liang–Radziszowski.
- **The graph H:** H = \overline{P_2 ∪ P_3} = K_5 − {ab, cd, de}. Its edges are ac, ad, ae, bc, bd, be, ce, so it is K_{2,3} plus one edge inside the 3-side.
- **Typo in the abstract:** the abstract says "aid in uncovering the existence of F_v(3,3;…)". The body (Sections 1.3, 5 and 6) is about F_e. The vertex version exists trivially, because H ⊇ J_4 and F_v(3,3;J_4) exists [HJN+23].
- **History:** the question was first posed as Problem 4.1(a) in Xu–Liang–Radziszowski, *On the nonexistence of some generalized Folkman numbers*, arXiv 1705.06268 (2017/18). We read that too. Their Problem 4.1(b), the W5 case, was settled YES in 2605.16542 (F_e(3,3;W5) ≤ 64).

## Searches (29 Nov 2026)
- **arXiv and web search** for "P2 ∪ P3 Folkman", "F_e(3,3; ...) 2026", "Folkman girth Ramsey forbidden subgraph" and citations of 2605.16542:
  - no resolution and no follow-up found;
  - the Pith review page of 2605.16542 shows no comments and no citing works.
- **Related recent work we read:**
  - Reiher–Rödl, *The girth Ramsey theorem*, arXiv 2308.15589 (2023). It is in press in *Annals of Mathematics Studies* (Princeton UP, 2026), as cited in the 2025 Ramsey-classes survey, arXiv 2501.17293.
  - Reiher–Rödl–Schacht, *Unavoidable subgraphs in Ramsey graphs*, arXiv 2502.09830 (v2, 11 Nov 2026).
  - Mulrenin–Van Overberghe, arXiv 2506.14942 (v4, June 2026), on Fe(3,3;4) and a 63-vertex unital graph.
  - None of these mentions \overline{P_2 ∪ P_3}, Folkman numbers with forbidden non-complete graphs, or the consequence derived in WRITEUP.md.
- **Code repository:** the authors' repository (github.com/Steven-VO/vertexFolkman) is referenced for code only. Nothing in the paper suggests a pending resolution.

## Verdict
**Open as posed** as of 2026-11-29; no resolution found. We proceed.

**Caveat (important for novelty):** the answer turns out to follow in a few lines from Theorem 1.6 of Reiher–Rödl (2023), which predates the problem's 2026 restatement. So the result is "open, but implied by an existing theorem nobody had connected to it". It is not a new deep theorem. An audit should search once more for anyone (for example Rödl, Reiher, Schacht or Nešetřil) who has remarked on this consequence.
