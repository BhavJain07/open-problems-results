# STATUS: PARTIAL, substantially extended (no counterexample; the general question is still open)

**Question:** distance-r Vizing for graphs, γ_r(G□H) ≥ γ_r(G)γ_r(H) with r ≥ 2. This is the graph case of arXiv 2611.15599 Conj. 1.1, whose general form lavidal/SolvedConjectures disproved.

**Certified (computer-assisted plus proofs; see WRITEUP.md, round 2, and paper/):**
- **r = 2:** all pairs with |G|,|H| ≤ 13 hold.
- **r = 3 and r = 4:** all pairs with |G|,|H| ≤ 16 hold. For r = 3 the 87 previously undecided pairs were resolved by HiGHS MIP.
- **One arbitrary factor (profile method):**
  - r=2: γ=3 factor with ≤ 13 vertices against any γ=2 partner; γ=4 factor with ≤ 14 vertices against any γ=2 partner; γ=2 factor with ≤ 10 vertices against any γ=3 partner.
  - r=3: γ=3 factor with ≤ 16 vertices against any γ=2 partner.
  - Cycles: several families (paper Prop. 4.2).
- **Size bound:** any counterexample needs a factor with γ_r ≥ 3 and at least 14 / 17 / 17 vertices for r = 2 / 3 / 4.

**Lean** (`formal/Formal/CoveringVizingGraph/`: Packing, Path, Averaging): standard axioms only, no sorry or native_decide.
- Proved: the fibre and packing bounds, monotonicity, DV_r for a path factor (all n, r), and the averaging bound.
- Not proved: `DistVizing r` itself, and none of the computer-assisted results.

**Paper:** `paper/paper.tex` (amsart, 6 pp., compiles cleanly with pdflatex+bibtex). It credits Cieliebak–Cieliebak and lavidal, gives the repo URL, and includes an AI-assistance statement.

**Open:**
- Whether γ_r(H)=2 implies DV_r in general for r ≥ 2.
- Cycles in general.
- Ranges beyond n = 13 / 16.

**Hygiene:** no processes left running; .venv deleted (it held highspy, used for the ILP runs); no git writes.

**2026-12-12 finalisation.** PRIOR WORK: the question (Vizing's generalized conjecture), the packing bound, the strongly chordal/tree case and the averaging bound are Blidia–Chellali, Opuscula Math. 27 (2007) 181–185 (Props. 4–6); restated as Shlomi, DMTCS 24:1 #14 (2023), Conj. 6. `paper/main.tex` + `paper/main.bib` (paper.tex untouched) credits them and claims only the edge-maximal reduction, the profile method, the computations and the Lean files as new → `paper/main.pdf`, 7 pp. Re-check in `recheck_2026-12-12/`: 10 sampled product instances re-decided by own CNF + CaDiCaL LRAT, all VERIFIED UNSAT by cake_lpr; Lean files re-checked, standard axioms.
