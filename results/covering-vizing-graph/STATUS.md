# STATUS: PARTIAL (no counterexample; open question not settled)

**Question:** is γ_r(G □ H) ≥ γ_r(G)·γ_r(H) for connected graphs and integer r ≥ 2? This is the distance-r Vizing problem, the graph case of arXiv 2611.15599 Conj. 1.1.
- **Status check:** no prior work found (STATUS_CHECK.md). lavidal's disproof uses non-graph metrics.
- **Counterexample search:** exhaustive over edge-maximal graphs, which is a valid reduction by monotonicity plus the packing bound. Nothing found.
  - r=2: all pairs with |G| ≤ 11 and |H| ≤ 13 hold, except one sampled sub-case. All pairs with both γ_2 ≥ 3 and |G|,|H| ≤ 13 hold.
  - r=3: all pairs with |G| ≤ 12 and |H| ≤ 16 hold. With |G|,|H| ≤ 16, all hold except 87 undecided pairs.
  - r=4: all pairs with |G|,|H| ≤ 16 hold.
  - Also checked: tori C_m □ C_n (r ≤ 8, mn ≤ 1024), about 3.3M sampled larger r=2 pairs, and random pairs.
- **One-sided results:** if H has ≤ 10 vertices (r=2), ≤ 14 (r=3) or ≤ 16 (r=4) and γ_r(H) ≥ 3, the inequality holds for that H with every G.
- **Lean** (`formal/Formal/CoveringVizingGraph/Packing.lean`; standard axioms; no sorry or native_decide):
  - a faithful definition of γ_r and of the DV_r statement;
  - the fibre bound;
  - the packing bound γ_r(G □ H) ≥ ρ_{2r}(G)·γ_r(H), and its corollary DV_r when ρ_{2r}(G) = γ_r(G) (e.g. trees);
  - monotonicity of γ_r(G □ H) under adding edges.
- **Not done:**
  - the 87 r=3 pairs (both factors with 15–16 vertices) remain undecided;
  - exhaustive r=2 coverage beyond the sizes above;
  - any general proof.
- **Hygiene:** no processes left running and no .venv. nauty was not used (a download was blocked), so an in-house generator was written and validated against known counts.
