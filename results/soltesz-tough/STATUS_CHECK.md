# MO 210811 (Soltész): status check (2026-12-03, about 08:35 EST)

**Verdict: OPEN.** We found no solution and no claimed solution anywhere. The question has stood since 2015.

## Sources checked (directly, this session)

### MathOverflow 210811 (StackExchange API)
- **Thread:** "Small degree vertices in an epsilon-tough graph" (D. Soltész). Asked 2015-07-04; last activity 2015-09-14; score 3.
- **Answers:** 0.
- **Comments:** 2, both from 2015-07:
  - one proposes the "m-petalled flower" (m cycles glued at one point);
  - the asker replies that it is not minimal, since deleting an edge at the identified point keeps the toughness, and that its minimally tough subgraph is a spider (which has leaves).

### google-deepmind/formal-conjectures
- PR 8738 (korbonits, merged 2026-11-30) adds `Mathoverflow/210811.lean`.
  - `mathoverflow_210811` and `kriesell_conjecture` are tagged `research open`.
  - The two variants are tagged `research solved` but have `sorry` proofs.
- PR searches for "210811", "tough" and "Kriesell" find no other related PR.

### lefttosolve2/open-math-agents (full git tree, 69,670 paths)
- Only `statements/mo-210811.lean` exists, a statement with `sorry`.
- There is nothing under proofs/ or reductions/.

### TRBF/kogaion (full tree, 7,544 paths; last commit 2026-12-02 17:51Z)
- No file mentions 210811, toughness or Kriesell.

### AFTD (rainwangphy/aftd-platform `web/data/kb.json.gz`, fetched today)
- 0 hits for "mathoverflow.com/questions/210811", "minimally tough", "minimally t-tough" and "Kriesell". The single "toughness" hit is unrelated.

### GitHub search
- `raidwaleed/kriesell-minimally-tough-lean` (created 2026-12-02) proves only the two *solved* FC variants:
  - KSV18 Thm 1.7 (degree ≤ n/3 + 1);
  - the generalised-Kriesell disproof, via Circ(10,{1,4}).
- Its README says explicitly that `mathoverflow_210811` "remain[s] open and [is] not claimed".
- **Note:** code search also indexes `BhavJain07/sci-fi open-problems/soltesz-tough/...`. This work-in-progress folder is visible publicly through whatever sync mirrors this repo. We did not push it.

### arXiv API ("minimally tough", "minimally t-tough", Kriesell+tough)
The complete list of relevant papers:
- 1604.02746 (KSV);
- 1705.10570 (KKV, DP-completeness; its t ≤ 1/2 gadget has a degree-1 vertex);
- 1802.00055 (Katona–Varga);
- 2207.13025 and 2311.08634 (Hu–Ma–Yang, claw-free and girth bounds, t ≥ 1);
- 2209.00376 (Katona–Khan);
- 2210.00383 (Dallard–Fernández–Katona–Milanič);
- 2412.12659 (Cheng–Li–Liu, regular constructions, t > 1);
- 2505.08131 (Hasanvand);
- 2512.01905 (Katona–Khan, series–parallel);
- 2603.05100 (Gollin–Milanič–Ogrin, weakly chordal subclasses);
- 2607.07239 (Cao–Chen–Zheng, (K₁∪P₄)-free, t = 1).

## What is known for t ≤ 1/2 (the only range that matters)

The degree-⌈2t⌉ statement, i.e. a degree-1 vertex, is proved in the following classes:
- **chordal graphs:** Katona–Varga 1802.00055, Thm 3.3 (every simplicial vertex has degree 1). Katona–Khan 2209.00376 characterise the minimally t-tough chordal graphs with t ≤ 1/2; they are obtained from trees.
- **split graphs:** Katona–Varga, Thm 4.5.
- **claw-free graphs:** Katona–Varga. Here τ ∈ ½ℤ, so the only case is t = 1/2.
- **series–parallel graphs, t = 1/2:** Katona–Khan 2512.01905, Thm 24. Minimally ½-tough sp-graphs are series chains of "pearls" that start and end with an edge.

Katona–Khan 2512.01905 (Dec 2025), §5, say: *"The most immediate open problem is whether the Generalized Kriesell conjecture holds for minimally t-tough graphs when t < 1/2."* This is consistent with the question being open.

No paper or repository claims a counterexample, or a general proof for any fixed ε.
