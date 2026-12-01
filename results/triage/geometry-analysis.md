# Triage: geometry / distances / analysis / polynomials / misc (first pass)

Slice: 124 "open" candidates not tagged number theory / graph theory / ramsey / chromatic / hypergraphs / turan / cycles / combinatorics / intersecting family. About 60 are geometry/distances, about 25 analysis/polynomials/irrationality, and about 35 additive-combinatorics/Sidon/AP/group-theory (only skimmed; other batches probably cover these).
Method: read all formal-conjectures docstrings and `category` flags, then fetched erdosproblems.com page + forum thread for every shortlisted problem (fetched 2026-11-29).

## Warning: many of these are already closed or being finished (do not attempt)
The intake snapshot (problems.yaml, 2025-08-31) is stale. The formal-conjectures files and the site show these have moved:
- Solved/disproved: 655 (regular n-gon), 654 (Aletheia counterexample), 1084, 1085 (mostly), 1207, 1133, 1150 (OpenAI disproof), 521, 260, 670 (high-dim counterexample), 668(ii), 510 (site says answer is NO, Chowla N^{1/2} fails), 1070(ii) (Duicz-Varga, <1/4), 827 k=4 (n_4=7, two independent proofs incl. Lean), 604 (weak pinned version, OpenAI), 89 (AI-touched).
- Heavy recent activity: 1038 (142 posts), 1045 (48), 521, 514, 953, 503, 352 (17 posts, discrete reformulation in progress), 657 (new bounds Aug 2026), 217 and 100 (AI-assisted computations posted Aug-Sep 2026; see below).

## Ranked shortlist

### 1. Erdos 103 and 99: minimum-diameter separated point sets (pair; treat as one project)
- Statement: n points in R^2 with all distances >= 1 and minimal diameter. #103: do the number of incongruent minimisers h(n) -> infinity? (site: "not even known whether h(n) >= 2 for all large n"). #99 ($100 prize for a counterexample, $50 for proof): for large n, must a minimiser contain a unit equilateral triangle?
- Why attackable: pure finite optimisation. Thue: asymptotically the optimum is a triangular-lattice disk. Bezdek-Fodor (1999) studied small n. Almost no activity: #99 has 0 forum posts, #103 has two (a definition clarification). I found no computation beyond small n.
- Approach: (a) for n up to ~150 run an exact search over triangular-lattice subsets: max number of lattice points of diameter <= D is a max-clique / ILP problem, and the lattice optimiser per n is the candidate answer. Enumerate ALL optimal lattice subsets up to congruence. If some n has two or more, that is partial evidence for h(n)>=2. (b) Non-lattice optimisers: for each n, run many random starts of SLSQP/penalty minimisation of the diameter subject to d>=1 (this is nonconvex, so use basin hopping), and compare with the lattice value. Any non-lattice optimum that strictly beats every lattice subset is a new data point. For #99, any non-lattice optimiser with no unit triangle at moderately large n would be a notable counterexample candidate, since Sendov and Simonovits doubted the conjecture. (c) Certificates for small n: interval-arithmetic or algebraic proof that a configuration is optimal (hard beyond n~10).
- Status check: open on the site; 99 flagged "open" and unformalised in a Lean-solved sense; comments suspended, no proof claims.
- Risk: low of already being solved. Medium of "no result" (Erdos's n is "sufficiently large", so small-n failures are not counterexamples). A real counterexample is unlikely but the h(n) >= 2 data and a catalogue of optimisers are real partial results.

### 2. Erdos 100: exact minimal diameters delta(10), delta(11), delta(12) for separated-distance sets
- Statement: n points, all distances >= 1, distinct distances differ by >= 1. Is diam >= C n (maybe n-1)?
- Why attackable: a forum post (sallerk, Sep 2026, AI-assisted) settled delta(n) exactly for n<=9 (Piepmeyer's 9-point set, 4.6639, is optimal; delta(3..6) by Groebner bases) and left open: delta(10) in [6, 8.29] (nonagon plus centre), delta(11), delta(12) <= 6+3sqrt3 with unproved sharpness. Key reduction: diam >= number of distinct distances k, so only sets with few distinct distances matter; those are classified (k-distance sets).
- Approach: use the k-distance classification (Wei 2012 for 5-distance sets in the plane, Shinohara for 3- and 4-distance) to enumerate all candidates for n=10..12 and evaluate d_k/g exactly (algebraic numbers, verify with sympy or interval arithmetic). Needs care: the poster flags one configuration (pentagon plus diagonal intersections) read from a figure; re-derive it independently by the same colour-class Groebner approach. Also extend to the strong conjecture diam >= n-1: for which n does the best known value fall below n-1, and does it ever stay below for large n? (Brass 1996 proved a half-strip version.)
- Status check: open; partial computations posted Aug-Sep 2026 with code at github.com/sallerk/erdos-notes/p100. Kanold's linear bound already holds when smallest distance <= smallest gap, so the hard regime is isolated.
- Risk: medium-high of duplication (same poster may continue). Value is only exact small cases, not the asymptotic question.

### 3. Erdos 1088: small-case values of f_d(n), Erdos-Straus "distinct distance subset" function
- Statement: f_d(n) = least m such that any m points in R^d contain n points with all C(n,2) distances distinct. Is f_d(n) = 2^{o(d)} for fixed n>=3?
- Why attackable: 0 posts, no comments. n=3 is #503 (f_2(3)=7, f_3(3)=9, f_d(3)=d^2/2+O(d)); nobody seems to have computed f_d(4). f_d(4) - 1 is the max size of a point set in R^d in which every 4-subset has a repeated distance (equivalently every 4-subset is "degenerate", cf. #1087).
- Approach: compute the max size of a "no 4 all-distinct" set in R^2 and R^3: lattice ILP/clique search on grids (square, triangular, cubic, fcc/hcp) plus continuous local search (SAT/Groebner exactness for the final configurations), giving lower bounds for f_2(4), f_3(4); upper bounds by exhaustive combinatorial argument (distance-class colourings of K_m realisable in R^d, Groebner/SDP rank checks) for small m. For the 2^{o(d)} question: look for exponential-in-d constructions (e.g. hypercube-like sets, Johnson-scheme sets where all 4-subsets repeat a distance) and test growth rate numerically in d=2..8.
- Status check: open; zero forum comments. Known: f_1(n) ~ n^2.
- Risk: low of being solved; the asymptotic question is hard, so expect only exact small values and construction data (still new).

### 4. Erdos 661 ($50): cross distances between two n-sets vs distinct distances of 2n points
- Statement: can x_1..x_n, y_1..y_n in R^2 have only o(n/sqrt(log n)) distinct distances d(x_i,y_j)? (F(n) <= f(2n) trivially; grid gives O(n/sqrt log n).)
- Why attackable: only two comments (a typo fix). Small-n exploration is easy and apparently never done. Question of whether F(n) < f(2n) strictly for some small n is concrete, and ties to the 1-line "is F = o(f)?" remark.
- Approach: for n up to ~60, ILP/local search over lattice subsets A, B of a box in Z^2, Z[omega] (triangular lattice) and Z[i][sqrt-type] lattices, minimising |{|a-b|^2}|; compare with the best known f(2n) data (grid/triangular values) and with random continuous configurations. Look for structured families beating the square grid by more than a constant factor: concentric circles / A on a circle and B on a rotated or scaled one; sums-of-two-squares-rich radii; sets A, B in different sublattices. Plot F(n)*sqrt(log n)/n.
- Status check: open; no activity. Note R^4 (Lenz) gives F=1 and R^3 is trivial (grid), so only R^2 is meaningful.
- Risk: low; near-certain outcome is "matches grid", but any systematic improvement would be a real surprise ($50 prize).

### 5. Erdos 653 and 959: extremal distance-multiplicity / R(x_i) value counts (pair)
- #653: R(x_i) = number of distinct distances from x_i; g(n) = max number of distinct values among R(x_1..x_n). Known: 7n/10 < g(n) < n - c n^{2/3} (Csizmadia; Erdos-Fishburn 3n/8). Is g(n) >= (1-o(1))n?
- #959: max over n-point sets of f(d_1) - f(d_2) (gap between the top two distance multiplicities). Known: >> n log n (Clemen-Dumitrescu-Liu 2025), conjectured n^{1+c/loglog n}.
- Why attackable: both have zero forum posts. Both are concrete extremal problems solvable for small n by search, and good constructions are what is missing. #653: lower bound 7/10 comes from constructions on arithmetic progressions on a line/circle; the right answer requires better constructions or a proof of the c n^{2/3} gap.
- Approach (653): exact g(n) for n <= ~14 by search over lattice subsets (Z, Z^2, Eisenstein) maximising the number of distinct R-values; also try 1-D sets and sets on two parallel lines. Fit g(n)/n and see whether it approaches 1 or a constant below 1. (959): exhaustive search on grids for n<=~25 to tabulate extremalGap(n) and identify the extremal structure (likely unit-distance-rich lattice pieces with one dominant distance); verify whether n log n or n^{1+c/loglog n} fits.
- Status check: open, quiet (as of the fetch).
- Risk: low; value is data plus conjectured patterns, not a proof.

### 6. Erdos 217 ("crescent configurations"): n=9 off the triangular lattice
- Statement: n points in general position (no 3 collinear, no 4 concyclic) with n-1 distinct distances occurring 1,2,...,n-1 times. Known n=4..8 (Palasti n=7,8). n=9?
- State: forum shows a 2.7-second reproduction and extension of the Burt et al. lattice search to squared diameter <= 400 on the triangular lattice (about 1,459 points, 12 hours on 5 cores): no 9-point example. A separate poster relaxed the constraints and found a 9-point example with one collinear triple and two concyclic quadruples on the triangular lattice.
- Remaining attackable gap: other lattices and algebraic number rings (Z[i], Z[sqrt2], Z[sqrt3], Z[phi]), or the square lattice with the same exact-integer-determinant approach; also constraint programming over distance-multiplicity patterns (assign the multiset 1..8 to distance classes and solve via Groebner/real algebraic geometry, realisability of each "colouring"). The Palasti n=8 lives on the triangular lattice, so other lattices are less likely, but nobody posted them.
- Status check: ACTIVE (Aug-Sep 2026, AI-assisted); source code at github.com/sallerk/erdos-notes/p217.
- Risk: high duplication. Only worth doing if we can run the colouring/realisability method (an approach not yet used in the thread); otherwise skip.

### 7. Erdos 352: unit-area triangle in positive-measure planar sets (discrete reformulation)
- Statement: is there c such that every measurable A in R^2 with measure >= c contains a triangle of area exactly 1? Conjecture c = 4pi/sqrt27 ~ 2.418. Proved for compact convex A (Freiling-Mauldin) and for unions of n<=3 convex sets.
- Why attackable: forum gives a reduction to finite unions of congruent dyadic squares, i.e. a discrete problem: find omega(4^n) points in an n-grid with no triangle of area near alpha*4^n (a counterexample to any c would be a large such set). A SAT/ILP search on moderate grids (e.g. 30x30 to 100x100) for maximum triangle-area-avoiding sets, looking at the density as a function of grid size relative to the 2.418 threshold, is cheap and decisive evidence. n=4 convex pieces is the natural next case after Freiling-Mauldin.
- Status check: 17 forum posts (Dec 2025), still marked open; reformulations posted, apparently no solution yet.
- Risk: medium-high (active, and a disproof would need a genuinely non-obvious construction). Might still pay off as numeric evidence.

### 8. Erdos 1221 (de Bruijn-Erdos): r-span constants for r=2, 3
- Statement: for points a_k mod 1, M_r = max span of r consecutive points, etc. Is r(Lambda_r - 1), r(1 - lambda_r), r(mu_r - 1) -> infinity? Known r=1: Lambda_1 = 1/log 2, lambda_1 = 1/log 4, mu_1 = 2 with a_k = log_2(2k-1).
- Why attackable: pure optimisation over insertion rules; bounds Lambda_r >= 1/log(1+1/r) etc. are known. Computing the numeric optimum for r=2,3,4 (greedy "insert at largest r-span" processes and their continuous limits, or LP over self-similar sequences) would show whether the lower bounds are attained and how r(Lambda_r-1) behaves.
- Status check: no forum posts; metadata lists 2 proof claims on the site (not seen on page), so check before starting.
- Risk: medium (the claims). Exploratory only.

### 9. Erdos 1086 / 1087: small-n extremal values (equal-area triangles; degenerate quadruples)
- Statement (1086): max number of triangles of equal area among n points. Known n^2 loglog n << g(n) << n^{20/9}. (1087): max number of 4-subsets with a repeated distance; n^3 log n << f(n) << n^{7/2}.
- Why: no activity; but only the small-n table (n<=~15) is within reach, giving no asymptotic progress. Lattice search plus local search for exact maxima for n<=12 would be new tabulated values.
- Risk: low duplication but low significance. Do only as a warm-up.

### 10. Erdos 155 / 156 (Sidon, additive): quick finite checks
- 155: F(N)=largest Sidon subset of [1,N]. Is F(N+k) <= F(N)+1 for large N? Table-check via optimal Golomb rulers (known to 28 marks): F jumps by 2 within a window of k iff G(m+2)-G(m) <= k; check for which (m,k) it ever happens. Evidence only; the asymptotic statement is not decided by tables.
- 156: smallest maximal Sidon set in [1,N]: O((N log N)^{1/3}) known (Ruzsa), O(N^{1/3}) open. Compute exact minima for N<=~120 by SAT/ILP and compare with N^{1/3}.
- Status: 155 and 156 have little forum activity (1 post each). Not geometry; included because the slice filter admitted them.

## Interesting but too deep (skip for now)
- 89 (n/sqrt(log n) distinct distances; Guth-Katz lower bound, $500), 91, 98 (h(n) in general position; Erdos asked n^{1+c}?), 604, 1083 (f_d(n)=n^{2/d-o(1)}), 1085 / 1084 (unit distances in R^d, mostly solved), 99/104/101/588/669/102 (rich-line and unit-circle counts: o(n^2) statements need Solymosi-Stojakovic-type constructions and are hard; 101 and 104 carry prizes), 212 (dense rational-distance set in R^2; Ulam; deep), 213 (integer distances, 8 points in general position; Kreisel-Kurz gave 7, and Greenfeld-Iliopoulou-Peluse show any such set is very sparse; a brute-force n=8 search seems infeasible; a Sep 2026 comment only found relaxed degenerate solutions), 507 (Heilbronn exponent, CPZ 7/6 upper bound), 838 (convex subsets, log f/(log n)^2 limit; ES-based improvements in thread), 831 (circles of distinct radii), 827 (n_k for k>=5; n_4=7 now double-proved), 657 (no-isosceles distinct distances; equals 3AP-free difference sets; Raghavan bound 2^{c (log n)^{1/6}/loglog n} Aug 2026), 906 (entire function; trivial for polynomials, intended transcendental; Erdos says solved but no reference; claims noted), 1152/1132/1131 (Lagrange interpolation/Vertesi), 1038 and 1045 (huge activity), 1002, 995, 996 (discrepancy/metric Diophantine; analytic).
- Irrationality block (257, 263, 264, 265, 267, 269, 1049): number-theoretic, not attackable by laptop search.

## Notes for whoever attempts
- 103/99 and 1088/661/653/959 together form a natural "finite-geometry search" toolkit: one shared module with exact distance-class enumeration over lattices (Z[i], Z[omega]) plus continuous refinement and Groebner/interval certificates would serve all of them.
- None of these have an obviously fast route to a prize; the realistic wins are new exact small values, catalogues (h(n) in #103), and constructions data. Before posting anything, re-run the status check since #217 and #100 changed during Aug-Sep 2026.
