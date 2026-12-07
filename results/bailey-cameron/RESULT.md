# Bailey–Cameron Questions 5.1–5.3 (block size 2): results

Source: Bailey & Cameron, "Combinatorics of optimal designs", *Surveys in Combinatorics 2009*, §5.2.
STATUS_CHECK.md covers novelty.

| Question | Answer | Status before this work |
|---|---|---|
| Q5.1: max R_ij at a diameter pair? | **No** | already refuted by B–C (arXiv 1111.3768, cube + 2 leaves, v = 10); we add minimal cases and an unbounded family |
| Q5.2 (a): optimal design ⇒ variance strictly decreasing in concurrence? | **No**, already at v = 7, b = 10, where the design is both the unique A- and the unique D-optimal design | apparently open |
| Q5.2 (b): optimal regular-graph design ⇒ variance increasing in distance? | **No counterexample** in the searched range | apparently open |
| Q5.3: earliest Paterson walk sequence ⇒ A-optimal among equireplicate designs? | **No**: v = 14, r = 5, b = 35 | apparently open |

The certificates are exact rational computations (src/exact.py, Fractions only). Each one is listed
with the script that reproduces it.

---

## Q5.1: maximum resistance is not always attained at maximum distance

The original authors already answered this in the negative (arXiv 1111.3768, §6.6, Example 2). The
new results are below; src/cert_q51.py checks all of them exactly.

### Minimal counterexamples (exhaustive, nauty geng/multig)

- **Simple graphs:**
  - None exist on ≤ 6 vertices.
  - The smallest is v = 7, b = 8: K_{2,3} with two leaves hung on one hub (graph6 `F?Bfo`). Here
    R(leaf, leaf) = 2 at distance 2, while the diameter-3 pairs have R ≤ 5/3.
  - Counts of simple counterexamples: 30 on 7 vertices, 824 on 8, and 29,841 on 9.
- **Multigraphs (fewest vertices):** v = 4, b = 8. Take the 4-cycle with edge multiplicities
  3, 2, 1, 2 in cyclic order. The single edge has R = 4/7, but both diagonal (diameter) pairs have
  R = 15/28.
- **Fewest blocks:** b = 7 (v = 5 or v = 6). No counterexample exists with b ≤ 6, for any v ≤ 8.

### The failure can be arbitrarily bad

Take 5 layers of m vertices each, with consecutive layers joined by complete bipartite graphs, and
hang two leaves on one vertex of the middle layer.

- The diameter is 4, attained only between the outer layers. Those pairs have
  R = 2/m + 2/m² exactly (the uniform-flow bound is tight by symmetry).
- The leaf pair, at distance 2, has R = 2.
- So maxR / max_{diameter pairs} R = m²/(m+1) → ∞. We checked this exactly for m = 2, 3, 4, 6.

**Mechanism:** a pendant pair costs R = 2 regardless of the rest of the graph. Meanwhile, a long
distance through a "thick" region costs only O(1/m) in resistance.

---

## Q5.2 (a): optimal designs can have a larger variance on a pair with larger concurrence

### Smallest certificate: D(7,10,2)

We enumerated all 4,457 connected loopless multigraphs with 7 vertices and 10 edges and
recomputed every one exactly (src/cert_q52.py on data/D7_10_multi.txt).

- **The design:** K_{3,3} with one edge subdivided. Its sides are {0,1,2} and {4,5,6}, and the edge
  0–5 is subdivided by vertex 3.
- **It is the unique A-optimal design:** Σ R = 584/39. The runner-up is 170/11.
- **It is the unique D-optimal design:** τ = 117. The runner-up has 110.
- **The violation:**
  - The block (edge) {3,5}, with λ = 1, has V ∝ R = **9/13**.
  - The non-adjacent pair {1,2}, with λ = 0, has R = **2/3**. Since 2/3 < 9/13, Q5.2 fails strictly.
- **Effective-resistance values:** edges take 22/39, 23/39 and 9/13. Non-edges take 2/3, 29/39,
  10/13 and 38/39.

### More strict failures where one design is both the unique A- and the unique D-optimum

Each case was confirmed exactly by src/cert_q52b.py; output is in data/cert_q52b_multi.txt and below.

- **Over all multigraphs:**
  - D(8,13,2): edge R = 3/5 vs non-edge R = 1/2.
  - D(8,14,2): the A-optimal design has edge R = 30/53 vs 1/2, and the D-optimal design has 11/20 vs 1/2.
- **Over binary designs (simple graphs):**
  - D(9,b,2) for b = 15, 16, 17, 19, 24.
  - D(10,b,2) for b = 16, 17, 18, 19, 22, 23, 28, 29, 31, 32, 37, 38, 39. These were found by the
    floating-point screen and not re-checked exactly; reproduce with src/cert_q52b.py.
- **E-optimal designs** fail even more often (data/q52_summary.txt).
- **Ties** (some λ = 1 pair has exactly the variance of some λ = 0 pair) occur in 13 further
  classes. One example: the 4-cycle with v − 4 leaves, which is A-optimal in D(v,v,2) for
  9 ≤ v ≤ 11 by B–C's Theorem 4.3. There, a leaf edge and the antipodal pair of the 4-cycle both
  have R = 1.
- **Pattern:** every strict A/D failure found has 2b/v non-integral (the design cannot be
  equireplicate).

**Search range for (a):**
- all multigraphs with v ≤ 7 (b ≤ 22), and with v = 8, b ≤ 17;
- all simple graphs with v ≤ 10, every b.

Optima were screened in long double, and the optima and close runners-up were then re-verified in
exact arithmetic.

### General mechanism (two elementary lemmas)

1. **Twin lemma.** Suppose i and j are twins: same neighbours with the same multiplicities, common
   valency d, and λ_ij = μ. Then e_i − e_j is a Laplacian eigenvector with eigenvalue d + μ, so
   R_ij = 2/(d+μ) exactly. For non-adjacent twins this gives R_ij = 2/d.
2. **Shorting lemma (Rayleigh).** Short together every vertex other than u and v. This shows that a
   simple edge uv has R_uv ≥ (d_u + d_v − 2)/(d_u d_v − 1).

**Corollary.** Q5.2(a) fails in any design containing both
- a pair of non-adjacent twins of valency d, and
- an edge uv with (d_u + d_v − 2)/(d_u d_v − 1) > 2/d.

For example, a vertex of valency 2 together with non-adjacent twins of valency ≥ 4 always suffices.

**Why this bites optimal designs.** When v does not divide 2b, the optimal designs we found are
"nearly complete-bipartite". They contain twin pairs, with R = 2/3, 1/2 or 2/5 in the examples,
next to edges at low-valency vertices. Those edges lie on cuts and so carry a larger resistance.
In 7 of the 9 exactly-verified optima the minimum non-edge resistance comes from such a twin pair;
the exceptions are D(9,15,2) and D(9,24,2). The corollary does not cover every case. For example, D(9,17) needs the
actual value 4/7 > 1/2, whereas the shorting bound only gives 1/2.

## Q5.2 (b): no counterexample found

The test was: for an optimal regular-graph design, does a smaller distance imply a smaller variance?
- **Unrestricted D(v,b,2) (ranges as above):** 61 A/D/E-optimal designs were RGDs. All have
  variance strictly increasing with distance.
- **Equireplicate subclass:** every A-optimal design in every Q5.3 class below also satisfies it.

---

## Q5.3: the earliest Paterson sequence need not be A-optimal

### Certificate: v = 14, r = 5 (b = 35)

All 3,459,383 connected 5-regular graphs on 14 vertices were enumerated (geng). Walk counts are
exact 64-bit integers, and the final comparison is exact (src/cert_q53.py, data/cert_q53.txt).

| | G = unique earliest sequence | H = unique A-optimal 5-regular graph |
|---|---|---|
| graph6 | `M??E@c}NeYXg}?|??` | `M?AEFBo}BwFoFoBw?` = circulant C₁₄(1,4,7) ≅ C₁₄(2,3,7) |
| \|Aut\| | 128 | 28 |
| W₂, W₃, W₄, W₅ | 70, 0, 1190, **960** | 70, 0, 1190, **980** |
| Σ R_ij | 60308/1615 ≈ 37.342415 | 263599/7059 ≈ 37.342258 |
| spanning trees | 116,280,000 | 116,268,789 |
| λ₂ (E) | 3 | 5 − 1.8019… ≈ 3.198 |

- **Lex order:** both graphs are triangle-free with the same number of 4-cycles. G has 96
  pentagons and H has 98, so G comes earlier.
- **A-criterion:** H is better. Σ R(G) − Σ R(H) = 1787/11400285 > 0. Since every multigraph has a
  larger W₂ than a simple graph, G is also earliest among all equireplicate designs in D(14,35,2).
- **Other criteria:** H is also E-better, while G is D-better. So in this class the A, D and E
  rankings disagree.

**Spectra (adjacency):**
- G: 5, 2, 1², 0⁴, −1, −2, the roots of x²+3x−2, and the roots of x²+3x−6. One of the latter is
  **≈ −4.372**.
- H: 5, −1, and the roots of (x³−x²−2x+1)² and (x³+3x²−4x+1)².

**Why the heuristic fails.** Paterson's heuristic uses tr L⁺ = Σ_m (W_m − r^m)/r^{m+1}. This series
converges like (θ_min/r)^m. G's eigenvalue −4.372 is close to −r = −5, so the ratio is 0.874.
The tail beyond W₅ therefore outweighs the one-pentagon-pair advantage at W₅. Lexicographic order is
only a safe proxy when the adjacency spectrum stays well away from −r.

### Verified range where Q5.3 does hold

In each class below the earliest sequence is unique and is the unique A-optimum.

- **Simple r-regular, all graphs:**
  - r = 3, n ≤ 20;
  - r = 4, n ≤ 16;
  - r = 5, n ≤ 12;
  - r = 6, n ≤ 13;
  - all complements of 2- and 3-regular graphs, n ≤ 16.
- **Regular multigraphs:** v ≤ 7 and every r ≤ 2v (33 classes), checked against the full
  equireplicate class.
- **Partial (high girth):** cubic graphs of girth ≥ 5 with n = 20; triangle-free quartic graphs with
  n = 16–18.
- **Local search (src/regsearch.c, switch annealing):** found nothing better than
  - Clebsch, the lex-earliest design at (16,5): Σ R = 50;
  - Higman–Sims at (100,22): best found was 460.41 vs 458.33.

So these strongly regular "earliest" designs look A-optimal, and the failure seems to need
non-extremal spectra like G's.

---

## Candidate #8 (Martello–Monaci rectangle packing): not attempted

A literature check found no post-2021 closure of the 15-item RND R15 instances. The only relevant
tool on this machine is pysat (with CaDiCaL); there is no CP-SAT. With the remaining budget, an
honest attempt was not possible. It remains as briefed.

## Files

- **Scripts (src/):**
  - lap.c: long-double screen (q51 / opt / q53 / dump modes).
  - exact.py: Fraction Laplacian tools.
  - cert_q51.py, cert_q52.py, cert_q52b.py, cert_q53.py: the exact certificates.
  - regsearch.c: annealing search over regular graphs.
  - Batch scripts: batch*.sh, multiopt.sh, certrun.sh, queue.sh, rs.sh.
- **Data (data/):**
  - q51_simple_n{7,8,9}.txt
  - q52_table.txt and q52_summary.txt
  - cert_q52b_multi.txt
  - q53_*.txt
  - cert_q53.txt
  - D7_10_multi.txt
- **tools/:** a private nauty copy (geng, multig, complg, countg, labelg).
