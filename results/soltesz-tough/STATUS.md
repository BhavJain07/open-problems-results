# MO 210811 (Soltész): STATUS (2026-12-03)

**OPEN. Not settled by us.** There is no counterexample and no proof. See WRITEUP.md for details and STATUS_CHECK.md for the race check.

## What we have (all verified)

- **Exhaustive search:** there is no minimally t-tough graph with t ≤ 1/2 and δ ≥ 2 on n ≤ 12 vertices. So there is no counterexample to the ε = 1/2 instance, or to any ε ≤ 1/2, below 13 vertices.
  - **n ≤ 11 (two independent methods):**
    - (E1) `geng -c -d2` piped into the C filter `mt`: 902,884,343 graphs at n = 11, of which 2,140,249 have τ ≤ 1/2;
    - (E2) sandwich-lemma DFS with nauty deduplication (`dfs`). Its state counts equal E1's exactly: 74,942 at n = 10 and 2,140,249 at n = 11.
  - **n = 12:** E2 only. It visited 110,640,896 states, which is every connected graph with δ ≥ 2 and τ ≤ 1/2; none is minimally tough. Running geng at n = 12 (about 1.5·10¹¹ graphs) was infeasible.
  - **Controls:**
    - With δ ≥ 1, `mt` and `dfs` give identical lists of minimally t-tough graphs with t ≤ 1/2 for n ≤ 9 (89 graphs at n = 9, all with δ = 1).
    - The pure-Python brute-force checker agrees graph-for-graph for n ≤ 8.
- **Randomized descent search** for n = 11–20, every t = s/w ≤ 1/2 (312 configurations): no counterexample. Every dead end is caused by a pendant 2-connected block whose edges at the cut vertex are not critical.
- **Structured families:**
  - Circulants (n ≤ 26) and the Kneser graphs that fit (≤ 32 vertices, n ≤ 9) all have τ > 1/2, so they are irrelevant.
  - Line graphs and other claw-free graphs are already covered by Katona–Varga.
- **Lemmas, proved in WRITEUP §2:**
  - witness sets have ω(G−S) ≥ 2|S|, which justifies the |S| ≤ n/3 pruning;
  - witness vertices see more than 1/t components;
  - the sandwich lemma;
  - **leaf-block lemma:** a leafless minimally t-tough graph (t ≤ 1/2) with a cut vertex has every leaf block of size ≥ 7, hence n ≥ 13.
- **Lean:** `formal/Formal/Soltesz/Statement.lean`.
  - It contains the FC-faithful statement and the ε = 1/2 instance, and proves that the instance implies the question. No `sorry`, no `native_decide`, standard axioms only.
  - It is imported in `Formal.lean`.
  - There is no counterexample to certify.

## Not done / next steps

- **No paper:** the result is evidence plus elementary lemmas, not a resolution.
- **Proof route suggested by the data:**
  1. Show that in any graph with τ ≤ 1/2, a leaf block has a non-critical edge at its cut vertex; this reduces the question to 2-connected graphs.
  2. Then attack 2-connected G, where every witness has |S| ≥ 2 and every witness vertex sees more than 1/t components.
- **n = 13:** the estimated ~5·10⁹ states (n = 11 → 12 grew 52-fold) would exceed RAM with the current hash table. It would need a 2-connected-only variant plus a disk-backed dedup.

## Files

- `code/mt.c` — geng filter.
- `code/dfs.c` — exhaustive sandwich DFS; nauty source is in `tools/nauty2_8_9`.
- `code/reduce.c`, `code/run_reduce.sh` — randomized descent.
- `code/verify_bruteforce.py` — independent checker.
- `code/gen_families.py` — glue that generates the structured families.
- `results/`:
  - `n11_d2_part{0,1}.{txt,log}` — E1;
  - `dfs_n11_d2.*`, `dfs_n12_d2.*` — E2;
  - `reduce_{A,B}.log` — descent sweep. `reduce_{A,B}_old.log` are from a first run that hung on infeasible s = 1 configurations; that bug is fixed.
- `dl/` — downloaded arXiv PDFs and text (2512.01905, 1802.00055), treated as untrusted.
