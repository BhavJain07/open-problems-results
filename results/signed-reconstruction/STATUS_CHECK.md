# Status check: non-reconstructible signed graphs on more than 4 vertices

**Problem.** Cavaleri, Donno and Spessato, "Switching reconstruction of signed graphs: net-degree and balance", arXiv 2611.13901 (v1, 10 Nov 2026), §2.2 and the end of §1. The question goes back to Bondy and Mercier (J. Graph Theory 67, 2011, §6), who asked it for 8 vertices.

**Checked:** 2026-11-30, by the attempt agent. Every source below was checked on that date.

## Exact notion (from the paper's LaTeX source, §2)

- **Signed graph.** A pair (Γ, σ): Γ is a simple graph and σ : E → {±1}. σ is extended to non-adjacent pairs by 0.
- **Isomorphism.** A vertex bijection φ with σ₁(u,v) = σ₂(φu, φv) for all distinct u, v. This is sign-preserving. "Weak" isomorphism, which also allows a global sign swap, appears in the paper only for the balanced and 2-vertex-coloured sub-case.
- **Switching at v.** Negate every edge at v.
- **Switching deck.** The multiset of the n isomorphism classes of (Γ, σ_v). Vertex deletion plays no part.
- **Reconstructible.** Every signed graph with the same deck is isomorphic to it.
- **Open question (text after Example 2.3, and §1).** Do non-reconstructible signed graphs exist on more than four vertices?
- **Prop. 2.4 of the paper.** n ≢ 0 (mod 4) implies reconstructible (Stanley's argument, as in Bondy–Mercier). So the first open case is n = 8.
- The paper says that Tan's thesis [Tan] claims 8-vertex examples, "but no construction or proof is provided".

## Sources checked

| Source | Result |
|---|---|
| AFTD `rainwangphy/aftd-platform`, `web/data/kb.json.gz` (generated 2026-11-30T12:47Z; head commit 8b33ddf7, 2026-11-30T16:23Z) | Literature item **1526** "Existence of Non-Reconstructible Signed Graphs on More Than Four Vertices": status **open**, `links: []`. AFTD is actively working on the companion item 1525 (balanced, near-equal parts) and has about 20 Lean declarations (definitions plus group-action lemmas). These include `signed_graph_cyclic_eight_switch_deck_obstruction`, which is about subsets of Z₈ under rotations, not an actual signed graph, and `op1525_two_fixed_points_counterexample`, an abstract group-action counterexample, not a graph. No signed-graph pair, and no n = 8 enumeration. |
| lefttosolve2/open-math-agents (head 3b5916ba, 2026-11-30T18:20Z; full tree of 71,157 paths) | Nothing for 2611.13901 or signed graphs. It has only `proofs/opg-switching-reconstruction-of-digraphs.lean`, a 12-vertex non-reconstructible *digraph* (tournament) pair, which is a different problem. |
| arXiv API ("switching reconstruction", "switching deck", "vertex-switching", signed graph + reconstruct*; newest first) | Only the source paper. No follow-ups. |
| Semantic Scholar citations of arXiv:2611.13901 | 0 citations. |
| GitHub `gh search code 2611.13901` / `gh search repos` | Only AFTD files (above), plus `vibemathing` repos on the digraph and Stanley switching-reconstruction problems (not signed graphs). |
| Zenodo ("switching deck", "switching reconstruction" signed) | No relevant records. |
| Tan, *Graph reconstruction and structure*, DPhil thesis, Oxford 2023 (ORA uuid:5b6d514c-…), p. 34 | Quote: "On the other hand, there are examples of non-reconstructible two-edge-coloured graphs on 8 vertices. In fact, this is a special case of Stanley's problem since …". No example is given. Stanley's problem on 8 vertices has no non-reconstructible graphs (Stanley 1985 for n ≢ 0 mod 4; Niesink 2010 for n < 16), so the remark seems to conflate this with the 8-vertex digraph examples of Bondy–Mercier and McKay–Schweitzer. Thms 5.16–5.18 of the thesis (the general Stanley-type counting) are used as a filter in our n = 12 search. |
| OEIS A004102 (signed graphs on n nodes) and A007127 (switching classes) | Used to validate our enumeration counts. |
| erdosproblems / formal-conjectures | Not applicable: this is not an Erdős problem and has no formal-conjectures entry. |

**Verdict.** The question is OPEN and unraced: no construction, no exhaustive search, and no paper resolves it. The n = 8 question had a published but unsupported claim (Tan).
