# Status check: residual entropy of the J1–J2 honeycomb Ising model at J2 = −1/4

Checked 2026-12-06.

## Source
- Gessert, Weigel and Janke, *Meandering stripes in the frustrated J1–J2 Ising model on the honeycomb lattice*, arXiv:2608.21261 (submitted 21 Aug 2026).
- The paper's own text (Sec. on J2 = −1/4) says: "Although thermodynamically trivial, no exact solution is known for J2 = −1/4 … and even the ground-state entropy per spin is unknown."
- Their only rigorous statement is a crude lower bound of ln(2)/8 ≈ 0.0866, from flipping independent hexagons.
- Their estimate S(T=0)/N = 0.230 960 93(14) comes from population annealing and the estimator in their Eq. (13), with finite-size extrapolation in L. There are no transfer matrices and no exact treatment.

## Searches
- Web and arXiv search for "J1-J2 Ising honeycomb J2=-1/4 ground state entropy exact transfer matrix" found:
  - the source paper;
  - arXiv:2509.03414 (the same group, Monte Carlo for −1/4 < J2 ≤ 0);
  - arXiv:2509.21512 (a correlated-cluster mean-field approach, giving the poor value 0.499);
  - an older line of work on the frustrated honeycomb Ising model that is numerical or approximate.
- None of these gives an exact value, a transfer-matrix value, rigorous bounds beyond ln2/8, or a closed form.
- The brief's own scouting found no 2025–26 follow-up and nothing on Physics Commons.

## Conclusion
The problem is open as stated:
- no certified digits exist;
- no closed form is known;
- the best published rigorous lower bound is 0.0866.

Anything in RESULT.md beyond that bound, including the characterisation proof, the rigorous bracket, the tensor-network value and the negative findings, is new as far as these searches show.

## Re-check 2026-12-12 (paper drafting)
- arXiv API (honeycomb+Ising+frustrated / ground-state or residual entropy, sorted by date), web search, GitHub code/repo search, Zenodo API: nothing new since 2026-12-06. 2608.21261 is still v1; no citing work found. CCMF (2509.21512, Physica A 685, 131305) gives S_res = 0.499, above the elementary bound ln(golden ratio) = 0.4812.
- Re-verified: strips.py P=4..12 reproduces the table; new `code/certify_exact.py` gives exact-integer Collatz-Wielandt certificates (all P<=12 both sides; P=14 lower bound 0.208311359911); `code/verify_small.py` brute-force checks (4x6 torus: E_min=-3N/4, 382 GS = local rule = Tr M^3; strip transfers vs brute force). Logs in `logs/` (rerun_2026-12-12_P10_12.log, certify_exact_*.log).
- Paper: `paper/main.tex` (+ refs.bib, main.pdf).
