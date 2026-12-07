# Minimum circulant size N for fully connected QC-LDPC codes of girth 8 and 10

N_min(J,L,g) is the smallest circulant (lifting) size p for which some J x L exponent matrix over
the all-ones base matrix (single-edge, fully connected) has Tanner-graph girth >= g. Existence is not
monotone in p. Below, "exact" means that **every** p from the classical lower bound up to N_min - 1 was
excluded by exhaustive search, and the matrix given at N_min was checked by an independent program.

Prior art and novelty check: `STATUS_CHECK.md`.

## Main table

| (J,L) | g | Published before this work | This work | Status |
|---|---|---|---|---|
| (3,4) | 8 | 9 (exhaustive, Tasdighi–Banihashemi–Sadeghi 2016) | 9 | reproduced |
| (3,5) | 8 | 13 (same) | 13 | reproduced |
| (3,6) | 8 | 18 (same) | 18 | reproduced |
| (3,7) | 8 | 21 (same) | 21 | reproduced |
| (3,8) | 8 | 25 (same) | 25 | reproduced |
| (3,9) | 8 | 30 (same) | 30 | reproduced |
| **(3,10)** | 8 | no exhaustive value; lower bound 21 (Xiong et al. 2024) | **35** | **new exact value** |
| **(3,11)** | 8 | no exhaustive value; lower bound 23 | **40** | **new exact value** |
| (4,4) | 8 | (no exhaustive table found) | **15** | new exact value (not cross-checked against a published upper bound) |
| **(4,5)** | 8 | 21 (VS search, arXiv 2404.14962, "current smallest"); 23 (Tasdighi et al. 2017) | **20** | **improved; exact** |
| **(4,6)** | 8 | 24 (Tasdighi et al. 2017) | **21** | **improved; exact** |
| **(4,7)** | 8 | 29 (arXiv 2404.14962); 30 (2017) | **29** | **29 proved optimal** |
| **(4,8)** | 8 | 39 (Tasdighi et al. 2017); 53 (arXiv 2404.14962 structured) | **35** | **improved by 4; exact** |
| (3,4),(3,5),(3,6) | 10 | 37, 61, 91 | 37, 61, 91; isomorphism classes 1, 4, 2 | reproduced; class counts agree with Amirzade–Sadeghi (2017) and correct the 3 and 1 of the 2016 paper |
| **(4,9)** | 8 | 48 (Tasdighi et al. 2017) | ≥ 36 (every p in 25..35 excluded) | new lower bound; open window 36..48 |
| **(3,7)** | 10 | 133 (Tasdighi–Boutillon IRS, 2020, upper bound only); lower bound 127 | **133** (every p in 127..132 excluded) | **133 proved optimal (new exact value)** |

Lower bounds used for the scan start: (J-1)(L-1)+1 for girth 8 (Fossorier / Karimi–Banihashemi), and
3L(L-1)+1 for J=3, girth 10 (counting the 3L(L-1) distinct differences; Amirzade–Sadeghi).

## Exponent matrices at N_min (row 0 and column 0 normalised to 0)

All checked by `src/verify_girth.py`, which expands the matrix to the full binary Jp x Lp parity-check
matrix and computes the Tanner-graph girth by BFS from every vertex (no use of Fossorier's condition).
Output in `logs/verify_girth.txt`: girth = 8 for all of them. A negative control (the (3,10) matrix at
p = 34) gives girth 6.

```
(3,10) g8, p=35
0 0 0 0 0 0 0 0 0 0
0 1 3 12 16 25 27 28 30 33
0 2 6 32 14 5 9 11 22 24

(3,11) g8, p=40
0 0 0 0 0 0 0 0 0 0 0
0 1 3 5 8 12 16 19 21 23 24
0 2 7 18 33 15 38 39 10 31 35

(4,4) g8, p=15
0 0 0 0
0 1 4 5
0 2 7 9
0 3 11 14

(4,5) g8, p=20
0 0 0 0 0
0 1 6 11 13
0 2 4 8 5
0 3 10 19 18

(4,6) g8, p=21
0 0 0 0 0 0
0 1 2 4 12 17
0 3 8 20 5 9
0 6 10 16 19 18

(3,7) g10, p=133  (the published IRS matrix of Tasdighi-Boutillon, rows 0, g, 12g mod 133; re-verified here)
0 0 0 0 0 0 0
0 1 3 32 38 42 116
0 12 36 118 57 105 62

(4,7) g8, p=29
0 0 0 0 0 0 0
0 1 5 13 16 23 25
0 2 12 11 10 15 18
0 3 17 24 26 9 14

(4,8) g8, p=35
0 0 0 0 0 0 0 0
0 1 4 7 12 13 17 21
0 2 10 33 16 20 9 32
0 3 24 5 28 8 26 18
```

The (3,4)–(3,9) matrices are in `matrices.txt`.

## Method

### Model (J = 3)
Normalise row 0 and column 0 to 0. Column j becomes a point (x_j, y_j) in Z_p^2, with z_j = y_j - x_j.
- No 4-cycles: the x's are distinct, the y's are distinct, and the z's are distinct.
- No 6-cycles: for distinct columns i, j, k, x_i + z_k ≠ y_j. Geometrically, the vertical line through one
  point, the horizontal line through a second and the slope-1 line through a third are never concurrent.
- No 8-cycles: the 3L(L-1) ordered differences x_i - x_j, y_i - y_j, z_i - z_j (i ≠ j) are pairwise
  distinct. The three row pairs pairwise share a row, so a 3-row 8-cycle equates differences from two
  different projections, and a 2-row 8-cycle equates two differences in the same projection. For even p,
  p/2 is excluded because d = -d.

`src/g3.c` places the points one at a time with bitsets of forbidden x, y and z values. `src/gj.c` is a
separate generic implementation for J = 3..5 at girth 8. It handles 6-cycles via Fossorier's condition
(f_rt(new) ≠ e_s(j) - e_r(j) + e_t(k) - e_s(k) for every ordered row triple and pair of earlier columns).

### Symmetry reduction (soundness)
These operations preserve the Tanner graph up to isomorphism:
1. adding a constant to a row or to a column;
2. permuting rows or columns;
3. multiplying every exponent by a unit u of Z_p (the relabelling r -> u·r inside each circulant block).

Given any solution, the search covers it as follows:
- **Branch U.** Suppose some difference f_rt(b) - f_rt(a), between two columns a and b in some row pair
  (r,t), is a unit. Permute rows so that (r,t) becomes (0,1), translate column a to 0, and scale by the
  inverse of that difference. Column b then has e_1 = 1. After sorting columns 1..L-1 by e_1 (as integers
  in 1..p-1), column 1 has e_1 = 1.
  - Every such normal form comes from some triple (ordered column pair, row permutation). Among all
    normal forms of the same solution, the search keeps only one, the one whose column 1 is
    lexicographically smallest in (e_2, …, e_{J-1}).
  - A partial assignment is pruned when some pair of *already placed* columns, under some row
    permutation, yields a normal form with a strictly smaller column 1.
  - The kept representative is never pruned, because a smaller value from any of its own pairs would
    contradict its minimality.
- **Branch N** (composite p only). No difference is a unit. Then every entry of the normalised matrix is
  a non-unit, since each entry is a difference against column 0. The search runs again with all units
  forbidden, which is a relaxation and therefore sound.
  - At girth 10, branch N is empty by counting when #non-units < 3L(L-1). This holds for p = 128..132.
- **Pruning.** Columns are sorted by e_1. A node is cut when fewer admissible e_1 values remain above
  the current one than there are columns left to place; the forbidden sets only grow with depth.

### Cross-validation
- `logs/crosscheck_gj_g3_final.txt`: on 89 cells ((3,L) g8, L = 4..8, every p from 2L-1 to about L²/2+L),
  g3 (canonical), g3 with `NOCANON=1` (no orbit pruning) and gj all agree on SAT/UNSAT.
- `logs/crosscheck_brute.txt`, `logs/crosscheck_brute_J4.txt`: these compare against `src/brute.c`, a
  symmetry-free search that only normalises row 0 and column 0 and checks Fossorier's condition
  literally. They agree on all 44 cells that finished; 2 brute runs, (3,6) at p = 16 and 17, timed out.
- `logs/lrat_crosscheck.txt`: an independent CNF encoding (`src/sat3.py`, its own symmetry breaking for
  prime p) was solved with CaDiCaL, and the LRAT proofs were checked by cake_lpr. **VERIFIED UNSAT** for
  (3,4) p = 7, (3,5) p = 11, (3,6) p = 17, (3,7) p = 19 and (3,8) p = 23; the last proof is 1.3 GB and
  took 6 minutes, and the proofs were deleted after checking. The same encoding is SAT at (3,4) p = 11,
  (3,5) p = 13, (3,7) p = 23 and (3,8) p = 29. LRAT does not scale to the new cells: proof size grows
  about 20x per step in L. The new exact values therefore rest on the exhaustive C search together with
  the soundness argument above, not on LRAT.
- Girth 10: g3 reproduces 37, 61 and 91 for (3,4..6). Its first (3,6) solution at p = 91 is exactly the
  matrix printed by Amirzade–Sadeghi (arXiv 1709.00825, Table IV), and the full isomorphism-class
  counts (1, 4, 2; `src/isoclass.py`, `logs/isoclasses_g10.txt`) match theirs.

### Search logs
`logs/scan_*.txt` gives one line per p, with UNSAT/SAT, the node count and the wall time.
- The (3,11) log was produced with two earlier builds of g3 that use the same logic: p ≤ 35 with the
  build before the viable-x lookahead, and p ≥ 36 with the bitset version.
- All other (3,L) g8 logs use the final build.
- (4,8): p = 34 took 1756 s and 8.7·10⁸ nodes (gj).
- Largest single runs: (3,11) p = 39 took 867 s and 3.8·10⁹ nodes; (3,7) g10 p = 127 took 1218 s and
  2.0·10⁹ nodes.

## Runs in progress / open
- (3,7) girth 10: per-p runs in `logs/scan_L7_g10.txt`. p = 127 took 1218 s, 128 took 2684 s, 129 took
  1931 s, 130 took 2631 s, 131 took 1655 s and 132 took 5263 s, a total of about 4.1 core-hours and 2.5·10¹⁰
  nodes, all UNSAT. Branch N is empty by counting for p = 128..132. The search at p = 133 was stopped
  because the published matrix already settles that p.
- (4,9) girth 8: UNSAT for every p in 25..35 (35 took 2346 s). The scan was stopped at p = 36 for time.
  Open window: 36 ≤ N_min ≤ 48.
- (3,12) girth 8 is not attempted. The extrapolated cost (about 2x per unit of p) is tens of core-hours.
- (3,8) girth 10, window [169, 181], is not attempted. Its cost would be well beyond (3,7)'s.
- The isomorphism classes at the new exact cells were not enumerated.

## Reproduce
```
cd src && cc -O3 -march=native -o g3 g3.c && cc -O3 -march=native -o gj gj.c
./scan.sh 10 8 19 40        # (3,10) girth 8
./scanj.sh 4 6 16 30        # (4,6) girth 8
./scan.sh 7 10 127 133      # (3,7) girth 10
python3 collect.py && python3 verify_girth.py ../matrices.txt
```
