# 8-chromatic 2-planar graph? STATUS (updated 2026-12-02, round 2)

**PARTIAL. The question stays open (7 ≤ χ₂ ≤ 9).** Details are in `WRITEUP.md`; the paper draft is `paper/paper.pdf`.

**Theorem A.** No 8-chromatic 2-planar graph has ≤ 14 vertices.
- Gallai join structure plus edge counting reduces this to 8 cases (plus G = K₈).
- 38 graphs K_a ∨ H were tested; none is 2-planar.
- The 38 were decided by **both** enumerators (`scripts/draw_enum.py`, and `audit/kp_edgeins.py`, written independently).

**Theorem A′ (new).** No 2-planar graph on ≥ 15 vertices has independence number ≤ 2. So every 2-planar graph with α ≤ 2 is 7-colourable.
- n ≥ 17 is excluded by counting.
- n = 16: 42 candidates, all killed by non-2-planar 9-vertex subgraphs (both enumerators agree).
- n = 15: 35,714 candidates; 9-vertex obstructions leave 1,818; learning resolves all of them (174 direct tests, 1,644 eliminated by learned obstructions). None is 2-planar.
- n = 15 is confirmed by both enumerators: all 156 distinct learned obstructions and all 22 bad 9-vertex classes were re-decided by draw_enum (155 in Python, 1 by the C port `scripts/draw_enum.c`, which agrees with Python on all 182 shared graphs). See `results/obstructions/`.

**n = 15, general (new, partial).**
- Disconnected-complement configurations: a = 3 is impossible (5n − 11 bound); a = 2 is done (2 candidates, neither 2-planar).
- Open: a = 1 and connected complement. The estimated cost (~7·10² and ~10⁵ CPU-hours) is out of reach, so a new idea is needed.

**Theorem B.** All optimal 2-planar graphs with ≤ 32 faces (n ≤ 50) have χ ≤ 6.
- f = 32: 240,430 maps.
- f = 34 was not attempted: ~10⁶ CPU-seconds, far over the 3-thread / 6 h budget.

**Theorem C and Corollary.** P₁₃ is the unique 3-connected plane graph with Δ* ≤ 5 and ≤ 13 vertices having χ_c = 7.
- Its face-clique graph is 2-planar, K₆-free, with α = 2 and χ = 7.
- It attains Plummer–Toft at Δ* = 5.
- Literature re-searched 2026-12-02 (DHHKN, Hebdige–Kráľ, Czap–Horňák–Jendrol' survey, Jendrol'–Soták, MathWorld): no such example found. Ask an expert before claiming novelty.

**Lemma.** K₈ − e is not 2-planar (both enumerators).

**Lemma (new).** For 3 ≤ n ≤ 19, a 2-planar graph has ≤ 5n − 11 edges.
- Proof: BKR + FKR (3-connected pentangulation skeleton), and a 5-regular planar dual needs ≥ 12 faces.

**Audit fixes done.**
- FKR is cited for 3-connectivity.
- The K₈ row is added to the case table.
- The PRTT simple-drawing assumption is stated as a shared trust item.
- The 14 dead subgraphs are recorded in `results/obstructions/`. The draw_enum re-run of them was dropped, because both tools already decide the 38 full graphs.

**Trust base.**
- Cited theorems: Gallai; Kostochka–Yancey; Pach–Tóth; PRTT; BKR; FKR.
- Two exhaustive drawing enumerators from one paradigm, sharing PRTT and the disc-face routing principle.
- nauty and plantri; `kcol` (plus the audit's `cyc_chi`).
- geng PRUNE hooks, soundness-tested against brute force.

**Paper:** `paper/` (amsart, pdflatex + bibtex, builds with no undefined references). **Not public. No git writes were made.**

**2026-12-12 finalisation.** `paper/main.tex` + `paper/main.bib` (paper.tex untouched) → `paper/main.pdf`, 8 pp., clean standalone build. Novelty re-check (arXiv, OpenAlex citers, MathOverflow 346655, Zenodo, GitHub, AFTD kb): no overlap. Re-verification in `recheck_2026-12-12/` (generation stages a ≥ 2 re-run with the audit colourer, criticality filters re-run, f = 30 recoloured with cyc_chi, P13 and drawing certificates re-checked): all agree. Not re-run: a = 1 generation, f = 32.
