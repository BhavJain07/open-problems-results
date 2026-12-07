# VERIFY2: an independent second verification of "no n-cube with n <= 9 has an incomparable tiling"

Date: 2026-12-07. Everything is in `verify2/`. No code from `src/inc3.c` or
`src/xc3.c` was reused or consulted for logic. The only shared tool is the
certificate checker `src/verify.py`, which re-checks printed tilings from the
definitions. It plays no part in any NO answer.

**Claim checked.** For 1 <= n <= 9, the n×n×n cube has no tiling by k >= 2
pairwise incomparable integer boxes.

**Verdict.** Confirmed for every n <= 9 by a separately designed two-stage method:
type-set enumeration followed by exact cover with our own dancing links (DLX).
For n = 8, every candidate set was also refuted by SAT, with LRAT proofs checked
by the verified checker `cake_lpr`. For n = 9 the SAT/LRAT pass covers 4007 of the
4329 candidate sets (every set with k <= 8). The 322 sets with k = 9..11 rest
on DLX alone. The method reproduces the known
positive cases: 8 tilings of 3×5×9, 16 of 7×7×8 and 16 of 7×8×8.

---

## 1. Method

The method is different from `inc3`, which fills corners one cell at a time with
incomparability masks, volume pruning and symmetry breaking. It is also different
from `xc3`, which is one global exact-cover problem with secondary "comparable
pair" items. Here we first fix *which* boxes are used, then decide whether they
fit together.

### Stage 1: candidate type sets (`antixc.c`, independently `enum2.py`)

A *type* is a sorted triple a <= b <= c. Container: W×H×D. A **candidate set**
is a set S of types with these four properties:

- (i) each type has a placement in the container, meaning some permutation of
  its sides is <= (W,H,D) coordinatewise (all 6 permutations are tested);
- (ii) no type equals the container's type;
- (iii) the types are pairwise incomparable: neither fits in the other, tested
  over all 6 permutations straight from the definition. A type is comparable
  with itself, so the types in S are distinct;
- (iv) the volumes sum to exactly W·H·D.

`antixc.c` orders types by decreasing volume and does a depth-first search over
increasing indices. `enum2.py` is a separate Python program with a different
order (lexicographic increasing). Both cut a branch in two ways:

- **(cut A)** skip type j when vol(j) > R, where R is the remaining volume;
- **(cut B)** stop when the total volume of all still-allowed types (later
  index, and incomparable with every chosen type) is < R.

`enum2.py --nocut` disables cut B.

### Stage 2a: exact cover per set (`antixc.c`, own DLX)

The exact-cover instance for a set S has:

- **Items** (all primary): the W·H·D unit cells, plus one item per type of S.
- **Options:** every placement of every type of S. A placement is a distinct
  orientation (a permutation of the sides, with duplicate permutations removed)
  together with a position. It covers its type item and its cells.

The solver is Knuth's Algorithm X with dancing links, branching on the item with
the fewest options (MRV). It counts **all** solutions and uses no symmetry
breaking. Every set is solved. The three counting filters of §2.4 are computed
but are **not** used to skip sets in the cube runs. They serve as statistics and
as a consistency check: no set that has a solution may fail a filter.

### Stage 2b: SAT with LRAT proofs (`sat2.py`, independent of stage 2a)

For each set S, `sat2.py` builds a CNF:

- one variable x_p per placement p;
- (T) for each type of S, the OR of its placements;
- (C) for each cell, the OR of the placements that cover it;
- (A) for each cell, at most one of the placements that cover it. This uses the
  Sinz sequential counter, or pairwise clauses when there are at most 4
  placements.

CaDiCaL 3.1.0 streams a binary LRAT proof through a FIFO into `cake_lpr`, and
each UNSAT is accepted only if `cake_lpr` prints `s VERIFIED UNSAT`. Proofs are
never stored on disk: a single 8-cube instance produced a 1 GB proof. A SAT
answer is decoded and re-checked from the definitions. For the 9-cube, `--sym`
adds the reflection symmetry breaking of §2.6.

---

## 2. Soundness, in writing

### 2.1 Every tiling yields a candidate set (completeness of the definition)

Let T be a tiling of the container by k >= 2 pairwise incomparable boxes, and
let S(T) be the set of their sorted types.

- **(i)** Each piece lies inside the container, so its type has a placement.
- **(ii)** If a piece had the container's type, its volume would be W·H·D and it
  would be the only piece, which contradicts k >= 2.
- **(iii)** Whether one box fits in another depends only on the multisets of side
  lengths. So the types of two incomparable pieces are incomparable. A box fits
  in itself, so distinct pieces have distinct types. Hence |S(T)| = k, and the
  map from pieces to types is a bijection.
- **(iv)** The pieces partition the container, so their volumes sum to W·H·D.

### 2.2 The enumeration lists every candidate set

Without cuts, the DFS chooses indices in increasing order. A type j is allowed
only if it is incomparable with every chosen type: the allowed mask is ANDed with
"not comparable with j", and since j is comparable with itself it also removes j.
The DFS records a set exactly when R reaches 0. So it visits every antichain once,
in increasing index order.

- **Cut A** is sound because every volume is positive. If vol(j) > R, every set
  that contains the current choice and j has volume > W·H·D.
- **Cut B** is sound because every completion adds distinct types. Each added
  type has a larger index and is incomparable with all chosen types, so it is in
  the "allowed, index >= start" pool. The added volume is therefore at most the
  total volume of that pool. If the pool total is < R, no completion reaches R.

**Empirical check.** The C enumerator (volume order, cuts A and B), the Python
enumerator (lexicographic order, cuts A and B) and the Python enumerator without
cut B give byte-identical canonical set lists for n = 6, 7, 8 and 9, with 4, 26,
311 and 4329 sets.

### 2.3 Exact cover is equivalent to tilings with type set S

Given a tiling with S(T) = S, choose for each piece the option given by its own
orientation and position. Its cells are covered exactly once because the pieces
partition the container. Each type item is covered exactly once because of the
bijection in 2.1(iii).

Conversely, an exact cover selects exactly one placement of each type of S, and
these placements partition the cells. That is a tiling by |S| >= 2 boxes with
pairwise incomparable types.

The correspondence is a bijection because duplicate orientations are removed, so
each geometric placement is a single option. Therefore the number of tilings of
the container equals the sum, over candidate sets S, of the number of exact
covers of S. Algorithm X with any choice of branching item enumerates all exact
covers; MRV only affects speed. No symmetry breaking is used, so counts are exact.

### 2.4 Counting filters (sound, used only as a check and for the optional 10-cube search)

Define the extreme set of axis i as E_i = {0, L_i − 1}, so |E_i| = e_i, which is
2 if L_i > 1 and 1 otherwise. For a placed piece with extent [x_i, x_i + d_i) in
axis i, let s_i = |E_i ∩ [x_i, x_i + d_i)|. If d_i < L_i the extent cannot
contain both extremes, so s_i <= 1. If d_i = L_i, then s_i = e_i.

The piece contains three kinds of boundary cells:

- **Corner cells:** prod_i s_i.
- **Edge cells along axis i** (cells whose other two coordinates are extreme):
  d_i · prod_{j≠i} s_j.
- **Face cells on the faces perpendicular to axis i:** s_i · prod_{j≠i} d_j.

The pieces partition the cells, so these counts sum over the pieces to exactly
prod e_i, to sum_i L_i·prod_{j≠i} e_j, and to sum_i e_i·prod_{j≠i} L_j.

Each piece's count is at most the maximum over the orientations of its type.
So a candidate set whose summed maxima fall below a target has no tiling. In
every run, `filter_inconsistent = 0`: no tileable set failed a filter.

### 2.5 SAT encoding

If a tiling with set S exists, set x_p = 1 exactly for its pieces. Set each
cell's counter variables to their standard values: s_i is true iff one of the
first i covering placements is true. This assignment satisfies (T), (C) and (A).
So UNSAT implies that no tiling uses exactly S. Every UNSAT is certified by an
LRAT proof that `cake_lpr` verified.

Negative controls:

- `cake_lpr` rejects a valid proof for one set when it is checked against the
  CNF of the satisfiable set (3×5×9, set 459).
- `cake_lpr` rejects a proof with one hint removed.

### 2.6 Reflection symmetry breaking in SAT (`--sym`, 9-cube only)

Let t0 be the type of S with the largest volume (ties broken by the
lexicographically largest type). Only placements of t0 with 2x+dx <= W,
2y+dy <= H and 2z+dz <= D are generated.

This is sound. Given any tiling with set S, apply the reflection x -> W − x − dx
in each axis where t0's piece violates its inequality. Then 2x' + dx = 2W − 2x
− dx < W. Reflections map tilings to tilings with the same piece types, and
reflections in different axes commute and do not affect the other coordinates.

---

## 3. Results

All runs used at most 2 cores (`nice -n 10`). Logs are in `verify2/logs/`.

### 3.1 Positive controls (the method must find the known tilings)

| container | candidate sets | sets with a tiling | tilings (DLX, all counted) | `verify.py` | SAT/LRAT |
|---|---|---|---|---|---|
| 3×5×9 | 502 | 1 | 8 | 8 tilings checked | 501 UNSAT verified + 1 SAT (set 459, tiling re-checked) |
| 7×7×8 | 503 | 1 | 16 | 16 tilings checked | not run |
| 7×8×8 | 450 | 1 | 16 | 16 tilings checked | not run |

On 3×5×9 the SAT pass found exactly the same unique tileable set as the DLX
pass, including with `--sym` (sets 455..462 cross-checked).

### 3.2 Cubes

| n | types | candidate sets (C = Py = Py-nocut) | DLX: sets solved | DLX: tilings | DLX nodes | DLX time | SAT/LRAT (`cake_lpr` verified UNSAT) |
|---|---|---|---|---|---|---|---|
| 2 | 3 | 0 | – | 0 | 0 | 0 s | nothing to check |
| 3 | 9 | 0 | – | 0 | 0 | 0 s | nothing to check |
| 4 | 19 | 0 | – | 0 | 0 | 0 s | nothing to check |
| 5 | 34 | 0 | – | 0 | 0 | 0 s | nothing to check |
| 6 | 55 | 4 | 4 / 4 | 0 | 306 | 0.01 s | – |
| 7 | 83 | 26 | 26 / 26 | 0 | 4 377 | 0.31 s | – |
| 8 | 119 | 311 | 311 / 311 | 0 | 110 096 | 16.3 s | **311 / 311** |
| 9 | 164 | 4329 | 4329 / 4329 | 0 | 4 706 593 | 1185 s | **4007 / 4329** (every set with k <= 8; the 322 sets with k = 9..11 are not covered) |

(n = 1 is trivial: a single cell admits no tiling by k >= 2 boxes.)

- `filter_inconsistent = 0` in every run.
- Candidate-set sizes k for n = 9: k=2: 2, k=3: 13, k=4: 87, k=5: 419,
  k=6: 1057, k=7: 1438, k=8: 991, k=9: 282, k=10: 35, k=11: 5.
- **n = 8 SAT/LRAT.** CaDiCaL found all 311 sets UNSAT, and `cake_lpr` verified
  every LRAT proof. No reflection symmetry breaking was used, and no instance hit
  the 3600 s limit. The slowest instance (set 309) took 1142 s, and about 1.0 h of
  solver time was used in total. The run was interrupted after set 302 by a
  machine restart and resumed for sets 303..310 (`sat_cube8.log`, `sat_cube8_b.log`).
- **n = 9 SAT/LRAT.** Run with `--sym` and a 120 s per-instance limit, on the
  sets ordered by k (`logs/enum2_cube9_byk.txt`).
  - Indices 0..4006 of that list, which are exactly the 4007 sets with k <= 8,
    are all `UNSAT_VERIFIED` by `cake_lpr`. There were no timeouts, no SAT
    results and no failures. The largest single solve took 107 s, and the total
    solver time was about 5.5 h.
  - The logs are `sat_cube9.log` (indices 0..3085), `sat_cube9_c.log`
    (3086..3463), `sat_cube9_e.log` (3450..3545) and `sat_cube9_d.log`
    (3546..4006). Runs that hit the 2 h job limit were resumed from the next
    index, and indices 3450..3463 were checked twice.
  - **Not LRAT-certified:** the 322 sets with k = 9 (282), k = 10 (35) and
    k = 11 (5), which are indices 4007..4328. These instances are much harder.
    For example, the first k = 10 set (291k variables, 860k clauses) did not
    finish within 600 s (`sat_cube9_set0_timeout.log`). For these 322 sets the
    NO answer rests on the DLX pass alone.

### 3.3 Verdict per n

- n <= 5: there are no candidate sets, so there is no tiling. This was decided by
  enumeration alone, with three enumerators in agreement.
- n = 6, 7, 8: DLX finds 0 tilings over all candidate sets. For n = 8, the SAT
  pass with formally verified LRAT proofs agrees on all 311 sets.
- n = 9: DLX finds 0 tilings over all 4329 candidate sets. Independently,
  4007 of these sets (all those with k <= 8) are refuted by `cake_lpr`-verified
  LRAT proofs. The remaining 322 sets (k = 9..11) are refuted by DLX only.

---

## 4. What this does and does not establish

- The 8-cube and 9-cube NO results now rest on a second program with a different
  method from `inc3`. Stage 1 was implemented twice, in C and in Python, and the
  two agree.
- For n = 8, stage 2 was implemented twice: our own DLX, and SAT with formally
  checked LRAT proofs. The two agree on all 311 sets.
- For n = 9, stage 2 is the DLX for all 4329 sets, plus SAT/LRAT for the 4007
  sets with k <= 8. The 322 sets with k = 9..11 have only the DLX refutation.
- The *stage-1 enumeration* is not proof-certified. It is cross-checked by two
  implementations, by a cut/no-cut comparison and by the positive controls.
- As before, all code was written with AI assistance (Claude), in a session
  separate from the one that wrote `inc3`/`xc3`. It is separate code, not the
  work of separate people.
