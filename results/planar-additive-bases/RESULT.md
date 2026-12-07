# Minimum planar additive bases: new exact values and a boundary lemma

Run date: 2026-12-06. Novelty check: `STATUS_CHECK.md`. Everything here is reproducible from `src/`. Witnesses are in `witnesses/`. Solver and certificate logs are `logs/sweep.jsonl`, `logs/hexsweep.jsonl` and `logs/certificates.jsonl`.

## Definitions

- **k(sx,sy)** is the minimum |A| with A ⊂ Z²≥0 and A+A ⊇ [0,sx]×[0,sy], as in KKR 2018.
- **Hexagonal grid.** This is the triangular lattice. Sums are coordinatewise, so A+A is computed exactly as in Z². Two variants:
  - **Centred, restricted, k_hex(m).** A ⊆ H_m and A+A ⊇ H_2m, where H_m is the regular hexagon of side m, so |H_m| = 3m²+3m+1. This is the direct analogue of KKR's "restricted" bases: the physical aperture is half the virtual aperture.
  - **Anchored, k_anc(n).** The target T_n is a regular hexagon of side n with one vertex at 0. A must lie in the 120° cone at that vertex, the analogue of KKR's A ⊂ Z²≥0. In (1,ω) coordinates T_n = {0≤u,v≤2n, |u−v|≤n}. Because T_n is a down-set in the cone order, A ⊆ [0,2n]² without loss of generality, exactly as with KKR's admissibility.

## Method and soundness

- **Encoding** (`src/pab.py`):
  - one variable per candidate point, and one auxiliary AND variable per unordered pair;
  - one coverage clause per target point;
  - a sequential counter with full equivalence for |A| ≤ k.
- **Forced points.** Rectangles: (0,0), (1,0), (0,1), each with a unique decomposition in Z²≥0. Centred hexagons: the 6 vertices of H_m, since a vertex 2u of H_2m forces a = b = u.
- **Symmetry breaking** is by lex-leader constraints x ≤lex x∘g.
  - **Rectangles: the brief's dihedral group is unsound here.** The reflection x ↦ s−x sends A+A ⊇ R to sums covering [s,2s]. Only the transposition is a symmetry, and only for squares. KKR's own counts agree, e.g. m_u(9) = (3531+53)/2. The rows computed below are non-square, so no symmetry breaking was used for them.
  - **Centred hexagons:** the full D6 (11 non-identity elements). It is sound because D6 acts linearly, fixes 0 and preserves H_m and H_2m.
  - **Anchored hexagons:** the reflection (u,v) ↦ (v,u).
- **Upper bounds.** Each comes with an explicit witness, re-checked by the brute-force `src/verify_witnesses.py`, which uses no SAT code: 94 witnesses, 0 failures.
- **Lower bounds.**
  - The value is "UNSAT at k−1" with an LRAT proof from CaDiCaL 3.1 (binary LRAT), checked by `cake_lpr` ("s VERIFIED UNSAT"). Each proof was deleted after checking to respect the disk budget. CNFs are generated deterministically; their sha256 values are in `logs/certificates.jsonl`. Regenerate with `src/certify.py`.
  - Or the value follows by monotonicity ("mono"): k(sx,sy) ≥ k(i,j) for i ≤ sx, j ≤ sy, because A ∩ [0,i]×[0,j] is a basis of the sub-rectangle (all coordinates are non-negative). Similarly k_anc(n) ≥ k_anc(n−1), since T_{n−1} ⊂ T_n.
- **Not covered by the checker.** cake_lpr certifies the CNF only. The soundness of the symmetry-breaking and forced-point clauses rests on the short arguments above. As a sanity check, the centred hexagon instances for m = 4, 5 were also solved without lex constraints: both are UNSAT.
- **Validation.** The encoder reproduces KKR Table 2 for every rectangle tried (sx = 4..8 with sy = 1..3; sx = 9..11 with sy = 1, 2) and k(7,7) = 14. My transcription of KKR Table 2 matches OEIS A306608 term by term.

## Result 1. A boundary lemma (gives the hexagonal upper bounds; a new, short proof)

**Theorem.** Let L be the triangular lattice, or Z² with the three directions (1,0), (0,1), (1,1). Let P be a lattice polygon with non-empty interior whose edges are all parallel to these lattice directions. Then the lattice points on the boundary of P form an additive basis for 2P ∩ L, i.e. (∂P∩L) + (∂P∩L) ⊇ 2P ∩ L.

**Proof.**
1. Take t ∈ 2P ∩ L. Then t/2 ∈ P ∩ (t−P), so the convex polygons P and Q = t−P intersect.
2. Suppose ∂P ∩ ∂Q = ∅. Then one of them lies in the interior of the other, which is impossible because they have equal area. So ∂P ∩ ∂Q ≠ ∅.
3. Every connected component of ∂P ∩ ∂Q contains a lattice point:
   - a vertex of P or Q;
   - an endpoint of an overlap of two parallel edges, which is an endpoint of one of those edges and hence a lattice vertex;
   - or a transversal crossing of two lines {u=c₁}, {v=c₂}, {u−v=c₃} with integer cᵢ, which is always a lattice point.
4. If a is such a lattice point, then a ∈ ∂P and t−a ∈ ∂P. ∎

**Corollaries.**
- **KKR's boundary basis** for even-sided rectangles is the case of two directions only.
- **Centred hexagons:** k_hex(m) ≤ 6m. Since |H_2m| = 12m²+6m+1, the efficiency N/k² tends to **1/3**. For rectangles the best known efficiency is about 1/4, and KKR ask whether 1/4 can be beaten.
- **Anchored hexagons:** k_anc(n) ≤ 3n + (n mod 2). Take P = {0 ≤ u,v ≤ n, |u−v| ≤ ⌈n/2⌉}. Then 2P ⊇ T_n and |∂P| = 3n + (n mod 2).
- **Machine checks** (`src/boundary_lemma.py`):
  - the lemma, on all 1936 hexagons with p,q ≤ 8;
  - the anchored family, for n ≤ 40;
  - the centred family, for m ≤ 30.

## Result 2. Centred hexagonal additive bases (first table): k_hex(m) = 6m for 1 ≤ m ≤ 9

| m | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| \|H_2m\| | 19 | 61 | 127 | 217 | 331 | 469 | 631 | 817 | 1027 |
| k_hex(m) | 6 | 12 | 18 | 24 | 30 | 36 | 42 | 48 | 54 |

- Every lower bound has a checked LRAT certificate for "≤ 6m−1 is UNSAT". m = 9 needed 674 s and a 613 MB proof.
- The hexagon boundary is optimal throughout. This mirrors KKR's restricted squares, where k*(s,s) = 2s up to s = 46.
- m = 10 was not finished. The ≤ 59 run was stopped after about 3.4 h of CPU without a verdict.

## Result 3. Anchored hexagonal bases (first table)

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| \|T_n\| | 7 | 19 | 37 | 61 | 91 | 127 | 169 | 217 |
| k_anc(n) | 4 | 6 | 10 | 12 | 16 | 18 | **21 or 22** | ≤ 24 |

- For n ≤ 6 the value is 3n + (n mod 2), so the Corollary construction is optimal. Each lower bound has a checked LRAT proof.
- n = 7:
  - ≤ 20 is UNSAT, but solver-only: 2364 s, not certified.
  - ≤ 21 timed out at 3600 s.
- n = 8: ≤ 22 timed out at 3600 s.

## Result 4. New rectangle values k(sx,sy) for sx = 12..40, sy = 1, 2

KKR's table stops at sx = 11. Here L = UNSAT(k−1) with an LRAT-certified lower bound, m = monotone from a neighbouring cell, and **s** = the solver says UNSAT but the LRAT proof was not obtained.

**sy = 1.** All entries are certified, through the chain 15, 17, 21, 25, 29, 33, 37 (L) and the rest by m.

| sx | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| k | 9 | 9 | 9 | 10 | 10 | 11 | 11 | 11 | 11 | 12 | 12 | 12 | 12 | 13 | 13 |

| sx | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| k | 13 | 13 | 14 | 14 | 14 | 14 | 15 | 15 | 15 | 15 | 16 | 16 | 16 | 16 |

- **Closed form.** For 15 ≤ sx ≤ 40, k(sx,1) = ⌊(sx−1)/4⌋ + 7.
- **Explicit family behind it.** For sx = 4j: A = ({0,1,3,5,…,2j−1,2j} × {0}) ∪ ({0,1,2j+2,2j+3} × {1}), with j+6 points. The bottom row covers [0,4j], and the bottom row plus the top row covers [0,4j+3].
- **This family must stop being optimal.** It is linear in sx, but KKR's Theorem 1 forces k to grow like √sx.

**sy = 2.**

| sx | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| k | 10 | 12 L | 12 | 12 | 12 | 13 L | 14 L | 14 | 14 | 15 L | 15 | 16 L | 16 | 16 | 16 |

| sx | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| k | 17 L | 17 | 18 L | 18 | 18 | 18 | 19 L | 19 | 19 | 19 | 20 **s** | 20 s | 20 s | 20 s |

- **Certified range.** sx ≤ 36 is fully certified. For sx = 37..40 the lower bound 20 rests on a solver-only UNSAT for k(37,2) ≤ 19. Its LRAT proof exceeded 1.4 GB, which hit the disk guard.
- **First attempt on rect_33_2_18 failed.** cake_lpr reported "clause index unavailable". A rerun on the identical CNF (same sha256) verified. I did not find the cause of the first failure; treat it as a flaky proof write.

## What was not achieved

- **Squares s ≥ 14 (KKR's frontier is 13, not 11).** Plain SAT is too weak here: k(9,9) ≤ 18 did not refute in over 10 minutes, even with sub-rectangle lemmas. KKR needed 1058 CPU-hours just to enumerate the 11-square. On a machine with load average 50–130 and 2 cores, no square value beyond 13 was attempted. The upper bounds 2s (even s, boundary basis) and 2s+1 (L-shape) still stand.
- **Rectangles with 3 ≤ sy and sx ≥ 12** were not computed.
- **Offset 1-D MRAs** (brief, part c) were not attempted.

## Files

- `src/pab.py`: encoder (coverage, counter, lex-leader).
- `src/rectsat.py`: rectangle instances.
- `src/hexsat.py`: hexagon instances.
- `src/sweep.py`, `src/row.py`, `src/hexsweep.py`: search drivers.
- `src/certify.py`, `src/certq.sh`: LRAT pipeline.
- `src/table.py`: rectangle table and lower-bound provenance.
- `src/verify_witnesses.py`: independent witness check.
- `src/boundary_lemma.py`: checks for the lemma and its corollaries.
- `src/known_kkr.py`: KKR Table 2 data.
- `witnesses/*.json`: 94 explicit bases.
- `logs/certificates.jsonl`: every certificate attempt, with CNF sha256, solve time, proof size and the cake_lpr verdict.
- `dl/`: KKR paper and OEIS entries.
