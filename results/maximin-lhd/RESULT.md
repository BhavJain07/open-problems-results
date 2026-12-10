# Certified optimal 3-D maximin Latin hypercube designs (squared L2), n ≤ 17

Status as of 2026-12-10. Nothing has been committed or uploaded.

> **Correction (2026-12-10).** The claim that n = 17 "improves the published 53" is withdrawn as a novelty claim. Bergé, Le Guiban, Rimmel, Tomasik, arXiv:1608.07225 (2016), Table 4 (k = 3 column, squared L2; values for n ≤ 15 match ours) already lists 50 (n=16), **56 (n=17)**, **57 (n=18)**, 62 (n=19), 66 (n=20), and says the k = 3 values equal those of Rimmel–Teytaud (EvoCOP 2014). So 50 and 56 were known *heuristic* values; what is new here is the **proof of optimality** for n = 16 and 17. Also the best known for n = 18 is 57, not 56; the n = 18 run therefore targets D = 58 (logs/n18/). Paper draft: paper/main.tex.

## Summary

- **n = 16: optimum 50.** This matches the best-known value, which was previously not certified.
- **n = 17: optimum 56.** This improves the published best-known value of 53 (Husslage et al. 2006/2011, Table 3). Our earlier annealer had reached 54. The new design was found by the exhaustive search itself.
- **n ≤ 15:** the same pipeline reproduces all published optimal values (van Dam et al. 2009 / Husslage et al. 2011).

Every value has two parts:
1. An explicit design in `designs/`, checked by `scripts/check_design.py`. The checker is independent of the search code.
2. A proof that the next value up is impossible. This comes from an exhaustive search, `scripts/dfs.c`, with full symmetry breaking under the group B3 (order 48). An independently written second program, `scripts/dfs2.c --facekey`, re-checks it. The soundness argument is given below.

LRAT certificates checked by cake_lpr exist only for n ≤ 12 (earlier session, `logs/certify.log`). SAT is far too slow beyond that range:
- n = 13: one SAT cube with the same symmetry breaking takes about 10 s, while the whole search takes 0.5 s with `dfs`.
- n = 14: the earlier cube run took about 200 s per cube, with 196 cubes.

So n = 16 and 17 rest on the search argument, not on LRAT.

## Table (k = 3, squared L2 distance, points on {0..n-1}^3)

| n | optimal value | previous best-known (Husslage et al. 2006 Table 3: max of PD, SA) | certificate status |
|---|---|---|---|
| 4 | 6 | 6 (optimal, known) | LRAT (cake_lpr) + dfs + dfs2 |
| 5 | 11 | 11 (optimal, known) | LRAT + dfs + dfs2 |
| 6 | 14 | 14 (optimal, known) | LRAT + dfs + dfs2 |
| 7 | 17 | 17 (optimal, known) | LRAT + dfs + dfs2 |
| 8 | 21 | 21 (optimal, known) | LRAT + dfs + dfs2 |
| 9 | 22 | 22 (optimal, known) | LRAT + dfs + dfs2 |
| 10 | 27 | 27 (optimal, known) | LRAT + dfs + dfs2 |
| 11 | 30 | 30 (optimal, known) | LRAT + dfs + dfs2 |
| 12 | 36 | 36 (optimal, known) | LRAT + dfs + dfs2 |
| 13 | 41 | 41 (optimal, known) | dfs + dfs2 |
| 14 | 42 | 42 (optimal, known) | dfs + dfs2 |
| 15 | 48 | 48 (optimal, known) | dfs (dfs2: see log) |
| **16** | **50** | 50 (heuristic, not certified) | **NEW certificate:** dfs, D=51 exhausted (3.25e9 nodes, 15.5 CPU-min); dfs2 cross-check: see below |
| **17** | **56** | 53 (heuristic) | **NEW value + certificate:** design with 56 found by the search; dfs, D=57 exhausted (1.95e9 nodes, 12 CPU-min); dfs2 cross-check: see below |
| 18 | ≥ 56 (open) | 56 | not attempted to completion; see "Limits" |

The ≤ 15 values were proved optimal by van Dam et al. (2009, B&B), as cited in Husslage–Rennen–van Dam–den Hertog, *Optim. Eng.* 12 (2011). The 2006 report version of that paper states "up to 13 points".

## Designs (rows: x y z)

n = 16, min squared distance 50 (`designs/l2_n16.txt`):
```
0 7 11 
1 2 5 
2 13 3 
3 14 10 
4 1 12 
5 6 0 
6 8 7 
7 9 14 
8 0 4 
9 12 2 
10 15 9 
11 3 15 
12 5 1 
13 4 8 
14 10 13 
15 11 6 
```
n = 17, min squared distance 56 (`designs/l2_n17.txt`):
```
0 2 6
1 9 11
2 6 0
3 13 5
4 16 12
5 3 13
6 0 2
7 7 7
8 10 14
9 11 1
10 14 8
11 1 9
12 4 16
13 5 3
14 8 10
15 15 15
16 12 4
```
Designs for n = 4..15 are in `designs/l2_n{n}.txt`. They were produced by `scripts/dfs n opt`, and each is checked by `check_design.py`.

## Soundness of the exhaustive search

**Notation.**
- R = n−1. A design is a set P of n points (x,y,z), where every coordinate is a permutation of {0..R}.
- dist(·,·) is the squared L2 distance. The search decides whether some design has min dist ≥ D.
- G = B3 is the hyperoctahedral group (order 48). It contains the 6 axis permutations and the 8 combinations of reflections c ↦ R−c. G maps designs to designs and preserves all pairwise distances, so it preserves min dist.

**Face points and keys.**
- For each axis i and side s ∈ {0,R}, exactly one point of P has coordinate i equal to s. This is its *face point*.
- fold(c) = min(c, R−c).
- The face key of face (i,s) is the pair (min(fold u, fold v), max(fold u, fold v)), where u and v are the face point's other two coordinates. Keys are compared lexicographically.

**Lemma 1 (canonical form).** Every G-orbit of designs contains a design P with both of these properties:
1. (a) the face x=0 has the minimum face key among the 6 faces;
2. (b) its face point is (0,y0,z0) with y0 ≤ z0 ≤ ⌊R/2⌋.

*Proof.*
1. Every g ∈ G maps faces to faces. The face key of g(F) in g(P) equals the face key of F in P, for these reasons:
   - a reflection of an axis c ↦ R−c leaves fold unchanged;
   - a reflection of the face's own axis swaps the face with the opposite face but keeps the same other two coordinates;
   - axis permutations only reorder the pair, and the key sorts it.
2. Choose a face F with minimum key. G acts transitively on the 6 faces, so some g maps F to the face x=0. Then (a) holds.
3. Next apply elements that fix the face x=0. Reflect y if y0 > R−y0, and reflect z if z0 > R−z0. Now y0 = fold(y0) ≤ ⌊R/2⌋ and z0 = fold(z0) ≤ ⌊R/2⌋.
4. Then swap y and z if y0 > z0. Keys are unchanged by steps 3 and 4, so (a) still holds. ∎

So "some design with min dist ≥ D exists" is equivalent to "some design satisfying (a), (b) and min dist ≥ D exists". By (a), every other face point must have key ≥ (y0,z0). This is exactly the set of cells that `dfs.c` pre-forbids:
- the x=R point must have key(y,z) ≥ key0;
- the y∈{0,R} points must have key(x,z) ≥ key0;
- the z∈{0,R} points must have key(x,y) ≥ key0.

`dfs2.c --facekey` checks the same conditions when each point is placed.

**Lemma 2 (dfs.c explores every canonical design).** Rows are filled in order x = 0..R, and row 0 is fixed to the root (0,y0,z0). The following invariant holds when row x is about to be filled:

> bit z of forb[x][y] is set iff (x,y,z) violates a canonical constraint, or lies at distance < D from some already placed point.

Why the invariant holds:
- **Ball update.** ball[dx][dy] is the largest dz with dist(dx,dy,dz) < D, or −1 if there is none. For each fixed dx and dy, the set {dz : dist < D} is an interval [0,h], since dist is increasing in |dz|. It is also non-increasing in dy, which makes `break` at the first −1 correct.
- **Only rows within W are touched.** W is the largest dx for which any cell is within distance < D. Rows with dx > W are never affected.
- **Undo.** Rows are saved and restored on backtrack.
- **Value use.** Used y and z values are excluded by usedY and usedZ.

Under the invariant, the only branches that are pruned are those with no completion:
- the forward check rejects a state in which some row within the window has no admissible cell, and forbidden sets only grow along a branch;
- the end-check rejects a state in which some free y value has no admissible cell in any remaining row.

Every pair of points is checked when the later of the two is placed. Therefore "RESULT NONE" over all roots y0 ≤ z0 ≤ ⌊R/2⌋ proves that no canonical design exists, and by Lemma 1 no design at all.

**Empirical checks of Lemmas 1 and 2:**
- `tests/brute_count.py`: brute force over all (n!)² designs for n = 4,5,6 at several D. The full counts match `dfs --nosym --all` exactly.
- `tests/orbit_test.py`: enumerates all solutions with `--nosym --all` for n = 5..10, at the optimal value and at lower values (up to 39 672 solutions in 849 orbits). In every case, every orbit contains at least one canonical design found by `dfs --all`, and every canonical design is a genuine solution.
- **Independent re-implementation.** `dfs2.c` shares no code or data structures with `dfs.c`:
  - it marks blocked cells with counters computed from explicit distance evaluations, with no precomputed balls or bitmasks;
  - it scans every remaining row in the forward check;
  - it applies the canonical constraints when each point is placed, rather than pre-forbidding them.

  In its other mode it uses only the 8 reflections. Both modes reproduce the optimal values for n = 4..14. Node counts with `--facekey` agree closely with dfs: for n=14, D=43, dfs2 visits 25.3M nodes and dfs visits 25.0M. The two counts differ slightly because the two programs prune differently.

## Novelty re-check (2026-12-08)

- **spacefillingdesigns.nl:** still HTTP 503. The Wayback CDX index has only the menu and info pages, not the design tables, which are JavaScript- and PHP-generated. The 2022 info page still describes the 3-D L2 designs as heuristic beyond the cases proved by van Dam et al.
- **arXiv API**, abstracts containing "maximin" + "latin" + "hypercube", newest first:
  - Uniform Maximum Projection designs, 2603.19778, 2026-03;
  - DoE review, 2505.09596;
  - other papers older than that.

  None of them certifies 3-D maximin LHDs.
- **Web search:**
  - LHD R package (R Journal 2025-033), heuristic;
  - Vazquez–Xu IP algorithm, L1, restricted candidates;
  - Wang–Xiao–Xu, L1 constructions.

  None certifies k=3, n ≥ 16 for squared L2.
- **Best-known reference values:** Husslage, Rennen, van Dam, den Hertog, CentER DP 2006-18, Table 3 (k=3, n=16: 50; n=17: 53; n=18: 56; n=19: 59; n=20: 62). The website may hold later improvements that we could not retrieve. The n=17 value of 56 should therefore be described as "improves the published table value 53". It may or may not beat the current website entry.

## Re-run commands

```
cd open-problems/maximin-lhd
cc -O3 -o scripts/dfs scripts/dfs.c; cc -O3 -o scripts/dfs2 scripts/dfs2.c
python3 scripts/check_design.py designs/l2_n16.txt          # min_dist=50
python3 scripts/check_design.py designs/l2_n17.txt          # min_dist=56
scripts/certify_dfs.sh dfs 16 51      # both parts must print RESULT NONE  (~8 min wall, 2 cores)
scripts/certify_dfs.sh dfs 17 57      # RESULT NONE                         (~6 min wall)
scripts/certify_dfs.sh dfs2 16 51     # independent cross-check (slower)
scripts/certify_dfs.sh dfs2 17 57
scripts/dfs 15 49; scripts/dfs 14 43; scripts/dfs 13 42      # validation: RESULT NONE
bash -c 'for nd in "4 5" "5 10" "6 12" "6 14"; do python3 tests/brute_count.py $nd; done'
bash -c 'for nd in "7 14" "9 21" "10 26" "10 27"; do python3 tests/orbit_test.py $nd; done'
```
Logs are in `logs/dfs/`. The LRAT runs for n ≤ 12 are reproducible with `scripts/certify.sh n D`, which streams the proof through a FIFO into `../five-sages/tools/cake_lpr`.

## Limits and next steps

- **n = 18.** One run of D=59 did not finish the first root, (0,0), in about 20 CPU-minutes. The search tree peaks at mid-depth: for n=15 the peak is at rows 6–7. The current pruning only bites in the last W rows, so n ≥ 18 needs a stronger mid-search bound, or many core-hours.
- **L1 / L-infinity.** Both are supported (`dfs n D 1` / `dfs n D 2`); see the section below if it was run.

## Update 2026-12-10

- Re-checked: all designs n=4..17 (check_design.py), LRAT n=4..12 (cake_lpr VERIFIED UNSAT), dfs D*+1 for n=4..15, dfs2 (facekey) n=4..15, dfs2 (refl) n=4..14 — all as claimed (logs/recheck/). dfs/dfs2 reruns for n=16,17 and the brute/orbit test reruns were killed by a session restart; the original Dec-8 logs in logs/dfs/ stand (dfs n16, dfs n17, dfs2 n17 all RESULT NONE).
- **dfs2 n=16 D=51 is still not done** (killed twice). Run `scripts/certify_dfs.sh dfs2 16 51` (~2.7 CPU-h) before submission.
- n=18, D=58: 23/45 roots exhausted (indices 22..44, 5.9e9 nodes, no solution); 22 roots remain (indices 0..21, the largest; est. ~1e11 nodes). Resume: `scripts/n18_pool.sh 18 58 2` (skips roots with rc=0 in logs/n18/n18_D58_summary.txt).
- Paper: paper/main.tex (5 pp.), submission guide paper/SUBMISSION.md.


## Update 2026-12-10 (n = 16 cross-check)

`dfs2 --facekey` for n = 16, D = 51 finished: both parts `RESULT NONE` (1,660,904,918 + 1,647,871,190 nodes; 10,174 s and 10,267 s wall at nice 15). Both programs now agree on n = 16 and n = 17. Logs: `logs/dfs/dfs2_n16_D51_m0_p*.{out,err}`.
