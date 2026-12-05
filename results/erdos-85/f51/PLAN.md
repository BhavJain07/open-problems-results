# f(51) and f(53): structural reduction, calibration, and plan

Written 2026-12-05. These are research notes. Nothing here is certified, and nothing was committed.
Scripts are in this folder. Every computation used at most one core, each solver run was capped at
2 minutes or less, and nothing touched `results/cert49/` or the running job.

## 0. Bottom line

* **Reduction.** As at n = 49, the counting forces Δ = 8 and an odd number s ≥ 1 of degree-8
  vertices. We may also assume the graph is edge-minimal, so the degree-8 vertices form an independent
  set. Then every degree-8 vertex v has a nearly rigid neighbourhood: N(v) has t matched pairs, the
  blocks A_u have sizes 5 and 6, and exactly σ_v = n − 57 + 2t_v vertices lie at distance ≥ 3 from v.
  * n = 51: t_v ∈ {3,4}. Type **T3** (t = 3) is *tight*: blocks of sizes 5^6 6^2 partition V∖N[v].
    Type **T4** (t = 4) has eight blocks of size 5 and a leftover set D of 2 vertices.
  * n = 53: t_v ∈ {2,3,4}. t = 2 is tight (5^4 6^4). t = 3 gives 5^6 6^2 plus |D| = 2, and t = 4 gives
    5^8 plus |D| = 4.
  * At n = 49 the count forced a single rigid shape. Here there are 2 (n = 51) or 3 (n = 53) anchor
    types. Two things are new compared with n = 49: blocks of size 6, which have 8 slots instead of 7,
    and up to 2 or 4 completely free vertices D.
* **Case counts** (block-matching vectors up to the anchor's block-pair group):

  | case | count |
  |---|---|
  | n = 49 (done) | 126 |
  | n = 51, T3 | 560 |
  | n = 51, T4 | 126 (with \|D\| = 2) |
  | n = 53, t = 2 | 735 |
  | n = 53, t = 3 | 560 (\|D\| = 2) |
  | n = 53, t = 4 | 126 (\|D\| = 4) |

* **Calibration** (same encoding, same solver, same machine; §4). For matched cases, the n = 51 T3
  formulas are **20× to ≥100× harder** than the n = 49 ones (for example 41 s vs 2 s, and ≥ 6 min vs
  3 s). T4 and n = 53 are harder still: for n = 53 even the trivial vector 10000000 takes > 60 s,
  against 2 s at n = 49.
* **Estimate.** n = 49 took about 245 CPU-h for its 126 cases. Extrapolating, the T3 family alone
  needs about 245 h × (560/126) × (20…100) ≈ **2·10^4 – 10^5 CPU-h**. The most optimistic bound
  measured (×6) still gives ≈ 6.5·10^3 CPU-h. The T4 family comes on top. n = 53 is worse by a
  further large factor.
* **Verdict.** A certified f(51) or f(53) is **not plausible within one CPU-week on 11 cores**
  (≈ 1,850 core-h, and less on this shared machine) using the n = 49 method. It needs a new idea
  worth at least 10–50× (candidates in §6). The cheap construction searches (§5) found no
  C4-free graph with δ ≥ 7 on 51 or 53 vertices. Recommendation: finish and publish f(49). Then spend
  a short *theory* push on §6(a)–(c) before committing any compute. If compute is wanted anyway, run
  the ~40 core-h pilot of §7 first and keep the go/no-go gate.

## 1. Setting and literature

f(n) = 7 iff no C4-free graph on n vertices has δ ≥ 7, iff R(C4, K_{1,n−7}) ≤ n. So:
* f(51) = 7 ⇔ R(C4, K_{1,44}) = 51, and f(51) = 8 ⇔ R(C4, K_{1,44}) = 52;
* f(53) = 7 ⇔ R(C4, K_{1,46}) = 53, and f(53) = 8 ⇔ R(C4, K_{1,46}) = 54.

**Boza, arXiv:2409.12770 v2 (12 Jun 2026)**, re-read for this note. The PDF table lists the cells
n = 42, 44, 46 as "/50", "/52", "/54". Read against the bounds the paper uses, these mean
R(C4,K_{1,42}) ∈ {49,50}, **R(C4,K_{1,44}) ∈ {51,52}** and **R(C4,K_{1,46}) ∈ {53,54}**:
* the lower bounds n + ⌈√n⌉ come from Remark 12, which holds for all n ≤ 82;
* the upper bounds n + ⌈√(n−1)⌉ + 1 come from Corollary 3 (Parsons).

The cell for n = 39 reads "/46", which does not fit this reading; the true pair there is {46,47}. The
known neighbouring values f(45) = 53 and f(48) = 56 are due to Zhang–Chen–Cheng, *Discrete Math.*
340 (2017) [polarity graphs], and f(47) = 55 is due to Wu–Sun–Radziszowski.

Boza's Theorem 4 says f(m²+3) ≤ m²+m+4 for m ≡ 2 (mod 6). Its proof uses the same "tight count,
then an odd block must be perfectly matched" mechanism as our n = 46 Lemma t2, together with
integrality of the triangle count. That mechanism does not apply at 51 or 53, because there is no
odd block whose vertices are forced to have their in-block slot filled (see §2, L5).

I found no 2026 paper (arXiv or web search) with new values for K_{1,44} or K_{1,46}. Radziszowski's
DS1.18 could not be fetched in this session. The paper states that DS1.18 agrees with Boza at
K_{1,39}; I assume it also agrees at 44 and 46, **but did not re-verify this**.

**ex(n, C4)** (OEIS A006855, re-read). Exact values are known only up to n = 40 (a(40) = 127, McKay
2023). For n = 41..49 there are lower bounds (McKay) and upper bounds (Alekseyev; e.g.
a(49) ≤ 182). Applying the recursion a(n) ≤ ⌊a(n−1)·n/(n−2)⌋ gives a(51) ≤ 196 and a(53) ≤ 210.
Since e = (7n + s)/2, this gives only s ≤ 35 (n = 51) and s ≤ 49 (n = 53). The bound
e ≤ (n/4)(1 + √(4n−3)) gives s ≤ 29 and s ≤ 37. **Edge counts do not pin down the degree
distribution here.** On the other side, many degree-8 vertices are realistic: the polarity graph
ER_7 minus 6 vertices has most degrees equal to 8.

## 2. Lemmas (G is C4-free, |V| = n, δ ≥ 7; t_v = e(G[N(v)]) is the number of triangles at v)

**L0** (paper, Lemma fact0). G[N(v)] is a matching. A vertex outside N[v] has at most one neighbour
in N(v). No edge lies in two triangles.

**L1 (local identity).** Let N_2(v) be the set of vertices at distance exactly 2 from v, and let
σ_v = n − 1 − d_v − |N_2(v)| be the number of vertices at distance ≥ 3. Then
Σ_{u∈N(v)} (d_u − 1) = 2t_v + |N_2(v)|.
With a_v := Σ_{u∈N(v)} (d_u − 7) ≥ 0 this becomes

  (★)  a_v + σ_v = n − 1 − 7 d_v + 2 t_v.

*Proof.* Count walks v–u–w with w ≠ v. If w ∈ N(v), then uw is an edge of G[N(v)], and every such
edge gives 2 walks. If w ∉ N[v], then w ∈ N_2(v), and w has exactly one neighbour in N(v) by L0. ∎
(`check_identity.py` confirms (★) at every vertex of the known witnesses on 48, 50, 52, 56 and 60
vertices.)

**L2 (degrees).** By L0, 2t_v ≤ d_v. So (★) gives 0 ≤ n − 1 − 6d_v, i.e. Δ ≤ ⌊(n−1)/6⌋ = 8 for
n ∈ {49,…,54}. Hence d_v ∈ {7,8}. Since 7n is odd for n = 51, 53, the number s of degree-8 vertices
is odd and at least 1.

**L3 (edge-minimal normalisation).** Deleting an edge between two degree-8 vertices keeps G C4-free
with δ ≥ 7, and lowers s by 2. So **we may assume the set S of degree-8 vertices is independent**,
and then a_v = 0 for every v ∈ S. (We first choose G edge-minimal; all later case choices are made
inside this G.) Then (★) gives:

| n | degree 8 (a = 0) | degree 7 |
|---|---|---|
| 51 | σ_v = 2t_v − 6, so t_v ∈ {3,4} and σ_v ∈ {0,2} | a_v + σ_v = 2t_v + 1 ≥ 1 |
| 53 | σ_v = 2t_v − 4, so t_v ∈ {2,3,4} and σ_v ∈ {0,2,4} | a_v + σ_v = 2t_v + 3 ≥ 3 |

Without L3, a degree-8 vertex at n = 51 with t = 4 could have (a,σ) = (2,0), (1,1) or (0,2). L3
removes two of these three sub-cases.

**L4 (anchor structure).** Let v ∈ S have t matched pairs in N(v). Every u ∈ N(v) has degree 7, so
the block A_u = N(u) ∖ N[v] has 5 vertices if u is matched and 6 if not. By L0 the blocks are
pairwise disjoint. The leftover set D = V ∖ (N[v] ∪ ⋃A_u) is exactly the set of vertices at
distance ≥ 3 from v, so |D| = σ_v. The adjacency of every vertex of N[v] is then fixed up to
relabelling, and D has no neighbours in N[v].

| case | t | block sizes | \|D\| |
|---|---|---|---|
| n = 51, T3 | 3 | 5,5,5,5,5,5,6,6 (= 42) | 0 (tight) |
| n = 51, T4 | 4 | 5×8 (= 40) | 2 |
| n = 53, t = 2 | 2 | 5×4, 6×4 (= 44) | 0 (tight) |
| n = 53, t = 3 | 3 | 5×6, 6×2 | 2 |
| n = 53, t = 4 | 4 | 5×8 | 4 |

**L5 (slots).** Take w in block A_u.
* w has exactly one neighbour in N[v], namely u.
* w has no neighbour in the partner block A_{p(u)} when u is matched; otherwise w, u, p(u) and that
  neighbour would form a C4.
* w has at most one neighbour in each other block, including its own block.
* w may have any neighbours in D.

So in a tight case, a vertex of a 5-block has 7 slots and degree ≤ 8; a degree-8 vertex fills every
slot, and an internally unmatched vertex fills all 6 cross slots and has degree exactly 7. A vertex
of a 6-block has 8 slots. A vertex of D has at most one neighbour in each block, plus possibly
neighbours in D.

**L6 (global identity).** Let T be the number of triangles and P3 the number of unordered pairs at
distance ≥ 3. Summing (★) over all vertices, with Σ_v a_v = 8s, gives

  n = 51: 6T = 15s − 51 + 2·P3;  n = 53: 6T = 15s − 159 + 2·P3.

Consequences:
* P3 ≡ 0 (mod 3).
* P3 ≥ (51 − 15s)/2 at n = 51, and P3 ≥ (159 − 15s)/2 at n = 53. So the diameter is at least 3
  when s ≤ 3 (n = 51) or s ≤ 9 (n = 53).
* At n = 51 with s = 1, P3 = 3T + 18. Every vertex outside N[v] then has σ = 2t + 1 ≥ 1, and every
  u ∈ N(v) has σ_u = 2t_u.

These facts are true but produced no contradiction.

**L7 (deletion, using f(46) = f(47) = 7 and f(49) = 7).** Let X be a set of 2, 4 or 5 vertices.
Suppose every vertex outside X that has a neighbour in X has degree 8 and exactly one neighbour in X.
Then G − X contradicts the known value at n = 49, 47 or 46. This is *not forced*. For example, a
single vertex all of whose neighbours have degree 8 is impossible by L3 and (★): it would need
t = 3 with S independent. I found no forced configuration of this kind, so L7 is unused.

**What does *not* carry over from n = 49.** At n = 49 every degree-8 vertex is tight. At n = 51,
type T4 (with |D| = 2) is consistent with all the counting, and I could not rule it out by hand.
I also found no odd-block parity argument in the style of Lemma t2.

## 3. Proposed reduction (case tree)

**n = 51.** Take G edge-minimal (L3).
* **Case A: some degree-8 vertex has type T3.** Anchor at it. This is a tight rigid structure with
  blocks 5^6 6^2. Split by the block-matching vector m ∈ {0,1,2}^6 × {0..3}^2, up to the group
  (S_3 ≀ pair flips) × S_2 of order 96. **560 cases.** Each case splits further:
  * **A1: s = 1.** All other vertices have degree 7. This is the hard core, the analogue of n = 49
    with s = 1.
  * **A3: another degree-8 vertex w exists.** By L3, w lies in a block. If w is in a 5-block it fills
    all 7 slots; if it is in a 6-block it fills 7 of its 8 slots. This allows the diagonal
    normalisation S1–S5 of LEMMA.md. These sub-cases were 2–4× faster in the tests (§4), as at n = 49,
    where the s ≥ 3 case was the cheap one.
* **Case B: every degree-8 vertex has type T4.** Anchor at any degree-8 vertex. Blocks are 5^8, and
  D = {d1, d2} are free vertices with no neighbour in N[v]. Global constraints:
  * every edge at a degree-8 vertex lies in a triangle (`gen51.py --alltri8`);
  * every degree-8 vertex has exactly 2 vertices at distance ≥ 3.

  **126 cases**, plus the transposition (d1 d2) in the lex list. The tests show these are harder than
  the Case A cases with the same m-vector.

**n = 53.** Anchor at a degree-8 vertex with the *smallest* t. The global constraint is then
"every degree-8 vertex has t ≥ t_anchor", which can be encoded as "at least 2·t_anchor of its edges
lie in triangles".
* t = 2: tight, blocks 5^4 6^4, **735 cases**.
* t = 3: |D| = 2, **560 cases**.
* t = 4: |D| = 4, **126 cases**.

**Symmetry breaking** uses lex-leader constraints with one fixed variable order, proved sound by
the descent argument of the paper (Proposition sound). The list consists of:
* pair moves (permute the matched pairs, flip inside pairs);
* permutations of the unmatched u's together with their equal-size blocks;
* in-block permutations that preserve the canonical internal matching;
* transpositions of D.

Each of these fixes the fixed rows and preserves the degree, edge-minimality and C4 conditions, so
the descent argument applies unchanged. `gen51.py` implements all of this, but it is an
**unaudited prototype**. It does not yet encode the n = 53 "t ≥ t_anchor" constraint or the Case B
"σ = 2" constraint; leaving them out is sound, because it only relaxes the formula.

## 4. Calibration experiments (kissat 4.0.4, one core, `nice`, load ≈ 11 from the f(49) job)

All formulas come from `gen51.py` with `--sym`. With n = 49, t = 4 and `--s1`, it builds the gen49
family; the case 00000000 behaves the same as with gen49.py (≈ 1 s). Times are wall-clock for single
runs; ">" means the cap was hit.

| m-vector | n = 49 (s = 1) | n = 51 T3, s = 1 | n = 51 T3, any s | n = 51 T3 + 2nd degree-8 vertex in B_0 | n = 51 T4, s = 1 | n = 53 t = 2, any s |
|---|---|---|---|---|---|---|
| 00000000 | 1 s | 2 s | 3 s | – | 2 s | 1 s |
| 10000000 | 2 s | 3 s | 2 s | – | – | **> 60 s** |
| 11000000 | 2 s | **41 s** | 41 s | 10 s | **> 110 s** | > 100 s |
| 11100000 | 3 s | **> 100 s**; ≈ 6 min + 4 unsolved cubes (see below) | – | – | – | – |
| 11110000 | 3 s | > 60 s | – | 27 s | – | – |
| 11111111 | > 115 s; ≈ 0.4 CPU-h (cube estimate) | ≥ 2.1 CPU-h (cube estimate, 4/12 cubes > 40 s) | – | – | – | – |

Other runs:
* n = 51 T3 s = 1, vector 00000011: 5 s; any s: 2 s.
* n = 53 t = 3, vector 00000000: 9 s.

Cube estimates come from lookahead cubing with `scripts/lacube.py` (depth 10), then timing sampled
leaves with `runcubes.py` and multiplying the mean by the number of cubes.
* n = 51, 11100000: 49 leaves; 45 solved in about 6 min in total, and 4 exceeded 45 s.
* n = 51, 11111111: 490 leaves; 12 sampled, 4 exceeded 40 s.
* n = 49, 11111111: 383 leaves; 12 sampled, all under 30 s.

A *negative* side result: the diagonal-style normalisation without lex constraints
(`wcubes.py`: w = B_0[4] has its neighbour in each cross block at canonical position 0 or 2, giving
64 cubes) timed out on 8 of 8 sampled cubes at 60 s. The lex constraints therefore matter here, as
they did at n = 46.

Interpretation:
* On low-m vectors, which are near-trivial at n = 49, n = 51 T3 is 20× to over 100× harder.
* At 11111111 the gap is at least 6×, and that is censored (likely 20–50×).
* Allowing degree-8 vertices (edge-minimal) costs nothing measurable (41 s vs 41 s).
* Fixing a second degree-8 vertex makes cases cheaper.
* The free set D (Case B, and n = 53 with t ≥ 3) and the 6-blocks are what make things hard.

**Estimate.** n = 49 at 121/126 used 176.7 h logged plus at least 67 h unlogged, so ≈ 245 CPU-h,
concentrated in the high-m cases.
* n = 51 Case A1 ≈ 245 × (560/126) × r, with r ∈ [20, 100], so **≈ 2·10^4 – 10^5 CPU-h**. Even
  r = 6 gives 6.5·10^3 CPU-h.
* Case B adds a comparable or larger amount; Case A3 is smaller.
* n = 53: more cases (735 + 560 + 126), larger D, and r ≥ 30 even on trivial vectors. Not feasible.

The budget is 1 CPU-week on 11 cores, about 1,850 core-h, and in practice 1,000–1,500 because the
machine is shared. The gap is ≥ 4× even in the most optimistic reading and most likely 10–60×.

## 5. Construction searches (none found; these exclude special graphs only)

The paper already reports that deleting vertices from ER_7 (with or without adding edges, n = 53)
finds nothing, and that SAT with automorphisms of types 17:0 and 5:1 is UNSAT for n = 51. I did not
repeat those. New searches:

1. **Induced subgraphs of ER_8** (73 vertices, degrees 8 and 9). This is an exhaustive SAT search
   (`polar_delete.py`, `runpd.sh`). It found **no** induced subgraph with δ ≥ 7 on 53, 51, 50 or 48
   vertices; all four runs are UNSAT, in 2–9 s. So ER_8 cannot even reproduce the known 48 and 50
   cases. (Checking polar_delete.py: ER_7 on 52 vertices is SAT and ER_7 on 51 is UNSAT, matching
   the earlier results.)
2. **Induced subgraphs of ER_9**, both the orthogonal and the unitary polarity graph (91 vertices,
   degrees 9 and 10).
   * Exhaustive SAT times out at 110 s for n = 51, 53 and 55, but finds n = 60 (orthogonal and
     unitary) and n = 56 in seconds. The unitary 56-vertex graph is **7-regular**.
   * A tabu local search (`indsub_ls.c`) finds 52 vertices from ER_7 and 56 vertices from ER_9
     instantly. It does **not** find 55 (best deficit 1), which is known to exist. Best deficits:
     53 orthogonal: 3; 53 unitary: 15; 51 orthogonal: 7.
   * The method saturates near 55–56, so it is not informative at 51 and 53.
3. **Completion SAT from near-solutions** (`complete.py`). Starting from the best ER_9 deletion
   states on 53 and 51 vertices, keeping all edges and adding any new ones (Δ ≤ 8): UNSAT in 0 s for
   both. Allowing up to 8 edge deletions at n = 53: timed out at 100 s.
4. **Generic edge-flip tabu search** (`c4ls.c`): too weak. It fails its own sanity checks
   (deficit 24–26 at n = 48 and 50, where graphs exist), so I did not use it at 51 or 53.
5. Side check, out of scope: ER_9 deletion with δ ≥ 8 at n = 60 and 62 (the open f = 8/9 range) is
   far from feasible (deficits 20–44).

## 6. Ideas that could buy the missing 10–50×

a. **Rule out Case B (T4) by hand**, or reduce it to Case A. Possible levers:
   * D vertices have no neighbour in N[v];
   * every degree-8 vertex is T4, so its edges all lie in triangles and it has exactly 2 "antipodes";
   * the identity P3 = (6T − 15s + 51)/2.

   One route: show that some degree-8 vertex near D must have t = 3. This would remove the hardest
   family.
b. **Rule out s = 1 at n = 51 by hand.** With s = 1, all 42 vertices outside N[v] have eccentricity
   ≥ 3 and P3 = 3T + 18. A double count of antipodal pairs against the triangle structure of the
   blocks might contradict this. Then only A3-type cases would remain, and those were the cheap ones
   (s ≥ 3 at n = 49 took 1.6 h in total).
c. **Isomorph-free cross structure instead of m-vectors.** At n = 49 the s ≥ 3 case collapsed to
   26 cubes because a full vertex allowed the diagonal normalisation. In Case A every 5-block with
   m_b ≤ 2 contains a full vertex (L5). Enumerating its cross pattern up to the stabiliser, with the
   lex list restricted to permutations that fix the pattern (so the descent argument stays sound),
   could cut the 560 cases a lot. This is untested; the quick test without lex (§4) was negative.
d. **Better cubing.** march_cu instead of `lacube.py`, which the n = 49 notes already list as a 2–5×
   gain.
e. **Exploit L7 as a SAT side constraint.** Forbid any 2-set that, if deleted, would leave
   δ ≥ 7. This is sound only once f(49) = 7 is certified, and it is probably weak.

## 7. Concrete plan, if pursued

1. (Theory, 0 CPU) Attempt 6(a) and 6(b). Stop if neither works within a few days.
2. (Audit) Turn `gen51.py` into an audited generator, as was done for gen49:
   * add the n = 53 "t ≥ t_anchor" constraint and the Case B "σ = 2" constraint;
   * check the group mechanically (as check_group49.py does);
   * run positive controls on satisfiable relaxations (`--weaken`-style), plus the n = 49 regression,
     which should reproduce gen49 behaviour.
3. (Pilot, about 40 core-h) Use adapt2-style LRAT cube-and-conquer with a 300 s node limit on
   8 Case A1 vectors (stratified by Σm, including 22222233 and 22222222-like vectors), 4 Case B
   vectors and 4 Case A3 sub-cases. Extrapolate per stratum.
4. **Gate:** continue only if the projected total is ≤ 1,500 core-h. Otherwise stop and report the
   reduction as partial progress, as was done for n = 49 at first.
5. Leave n = 53 until n = 51 is done. The 735-case tight family alone already exceeds the budget at
   the measured rates.

**Risks:**
* The extrapolation rests on single runs on a loaded machine; the uncertainty is about ×3.
* Hard cases may be far heavier than the medians.
* An unaudited generator or lex list is a soundness risk; mitigate as in step 2.
* If f(51) = 8, the work goes into finding a witness (a SAT answer); none of the searches here
  hinted at one.
* Proof storage: LRAT streaming as for n = 49.

**Worth doing?** Not as a brute-force run now. f(49) = 7 alone already gives the non-monotonicity
f(49) < f(48). f(51) or f(53) would add a second example and settle no new question about problem
#85. The only good reason to push on is if 6(a)/(b) succeeds; then the remaining work may well fit
in a CPU-week.

## Files

All files are in `f51/`. Throwaway CNFs were deleted.
* `gen51.py` (prototype generator: anchor type, m-vector, `--s1`, `--sym`, `--alltri8`, `--h8`)
* `runcubes.py`, `wcubes.py` (cube timing)
* `polar.py`, `dump_polar.py`, `polar_delete.py`, `runpd.sh` (polarity graphs q = 7, 8, 9, 11, and
  the deletion SAT)
* `indsub_ls.c` (induced-subgraph tabu search)
* `complete.py` (completion SAT)
* `c4ls.c` (edge tabu search; weak)
* `check_identity.py` (verifies (★) and counts m-orbits)
