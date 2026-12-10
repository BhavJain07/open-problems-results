# Minimum-density RAID-6 codes: w = 8 (k = 9 and the census), 9, 14 and 15

All codes below were checked by `src/check.py`, which shares no code with the searches. It checks:
- the density (kw + k − 1 ones in the Q block);
- full GF(2) rank of every X_i and every X_i + X_j, by two separate elimination routines;
- the 2w × 2w decoding system for every pair of erased data disks.

Code format: `CODE w=.. k=.. : [p_0,…,p_{w−1};r,c] …`. Each bracket is X = P + e_{r,c}, where P has its one in row a at column p_a. X_1 = I is implicit. Rows and columns are 0-based.

## Headline results

| w | Before this work | Max k now | Evidence |
|---|---|---|---|
| 8 | Liber8tion (Plank 2008): k ≤ 8, "48 classes" | **9 = w + 1 (optimal)**; 3 classes at k = 9; **52 classes** at k = 8 | Exhaustive (v2 and v3 agree). At k = 8, 4 classes (2 up to transpose) are missing from UT-CS-08-611. |
| 9 | Open (Burke 2014 MS thesis: outcome not retrievable) | **8** | k = 8: 16 classes found. k = 9: exhaustive non-existence. k ≥ 10: theorem below. |
| 14 | Open | **15 = w + 1 (optimal)** | Explicit codes, 2 classes at k = 15 (so every k ≤ 15 works). |
| 15 | Open | **≥ 14** (≤ 15 by theorem) | Explicit codes, 20 classes at k = 14. k = 15 still open. |
| 20, 21 | Open | — | The orbit ansatz found nothing in 10⁹ (w = 20) and 3·10⁷ (w = 21) random samples. |

Small w, exhaustive (all agree with the known constructions; maximum k):

| w | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|
| max k | 3 | **5** | 5 | **7** | 7 | **9** | **8** |
| classes at max k (conjugation) | 1 | 1 | 1 | 3 | 5 | 3 | ≥ 16 |

For every even w we tested, k = w + 1 is attained: exhaustively at w = 4, 6 and 8, and by explicit codes at w = 10, 12 and 14 (`codes/w10_k11.txt`, `codes/w12_k13.txt`, `codes/w14_k15.txt`). The single-orbit ansatz found no code at w = 16 or 18 in 3·10⁷ samples. For odd w the maximum is at most w (Theorem A). **Conjecture:** for even w, a minimum-density code with k = w + 1 always exists. Jerasure and Plank use these codes only with k ≤ w; we did not check whether Blaum–Roth's original paper already allows k = p = w + 1.

Subsets of a code are codes, so a k-code gives codes for every smaller k.

## Structural lemmas (elementary; they drive the search)

Write X_i = P_i + e_{r_i c_i} (i ≥ 2).
- **L0 (normal form):** at most one X_i is a permutation matrix, because the sum of two permutation matrices has even row weights. An invertible matrix with w + 1 ones contains a permutation. Left-multiplying by X_1⁻¹ then gives X_1 = I.
- **L1:** X_i + I invertible ⇒ P_i is a single w-cycle. Proof: rank(P + I) = w − #cycles(P), and adding one bit raises the rank by at most 1. Conversely, for a w-cycle every extra bit works.
- **L2:** r_i ≠ r_j and c_i ≠ c_j. If two rows coincide, every row of X_i + X_j has even weight. Hence **k ≤ w + 1** for every w.
- **L3:** X_i + X_j invertible ⇒ τ_j⁻¹τ_i has ≤ 2 cycles (the rank argument with a rank-2 update).
- **L4 (parity):** w-cycles have sign (−1)^{w−1}, so τ_j⁻¹τ_i is even, and its cycle count c satisfies c ≡ w (mod 2).
  - **w odd:** every ratio is a single w-cycle.
  - **w even:** every ratio has exactly 2 cycles.
- **Theorem A (w odd ⇒ k ≤ w):** for odd w, ratios are fixed-point-free, so the τ_i(0) are pairwise distinct. A k = w code is exactly a *row-Hamiltonian Latin square* of order w (one row = I) plus extra bits. In particular k = w + 1 is impossible for odd w, and k = 15 at w = 15 needs a row-Hamiltonian Latin square (perfect 1-factorisation of K_{15,15}). Such squares exist (one comes from a P1F of K_16), but none of them has been shown to carry bits.
- **Criterion C (exact invertibility of X_i + X_j):** let Q = τ_j⁻¹τ_i act on rows.
  - **2 cycles:** invertible ⇔ r_i and r_j lie in different cycles, and τ_i⁻¹(c_i), τ_i⁻¹(c_j) lie in different cycles.
  - **1 cycle:** invertible ⇔ the positions of τ_i⁻¹(c_i) and τ_i⁻¹(c_j) fall on different arcs of the cycle cut at r_i and r_j.

  Checked against Gaussian elimination on 3.17M random cases (w = 3..16): 0 mismatches (`src/fastcompat_test.c`).
- **Symmetry:** simultaneous conjugation by permutations and transposition. The orbit label of a single X is d = pos(c) − pos(r) (mod w) along τ.

## w = 9: k = 9 does not exist (so max k = 8)
By L1, WLOG one member's permutation is σ = (0 1 … 8). By Theorem A the permutations {I, σ, τ_3..τ_9} form a row-Hamiltonian Latin square.
- **Stage 1 (`src/twostage.c`, exact cover on 63 cells).** There are 8064 nine-cycles compatible with both I and σ, and exactly **28,224** such permutation sets. This takes 11 s.
- **Stage 2.** None of the 28,224 sets admits extra bits (using criterion C; 1415 s total).
- **Independent re-check of stage 2.** `src/bitstage_rank.c` uses only GF(2) elimination and no criterion. It also reports **0 / 28,224** sets with a code.
- **Stage-1 cross-check.** A plain clique search over the 8064 permutations, without the Latin-square cover (`twostage 9 9 0 1 1`, 926 s), finds the same **28,224** sets.
- **Validation of the same pipeline.** It reproduces w = 5 (1 set, 1 with code) and w = 7 (50 sets, 8 with code, 5 classes). Those match the separate exhaustive searches v1, v2, v3 and v4.
- **Further evidence.** The orbit-union ansatz over all 29 nontrivial cycle types of φ in S_9 gives no k = 9 or k = 10 code. The earlier bit-level searches (v2 and v3, d0 = 8 complete) found none either.

w = 9, k = 8: 16 conjugation classes (8 up to transpose), all invariant under a 7-cycle fixing 2 points (`src/orbit 9 7`). Representative:
```
CODE w=9 k=8 : [1,3,7,2,0,8,4,5,6;0,4] [5,2,4,7,3,1,8,6,0;1,5] [8,6,3,5,7,4,2,0,1;2,6] [3,8,0,4,6,7,5,1,2;3,0] [6,4,8,1,5,0,7,2,3;4,1] [7,0,5,8,2,6,1,3,4;5,2] [2,7,1,6,8,3,0,4,5;6,3]
```

## w = 8: census correction to Liber8tion
The exhaustive enumeration (v2, 216 s) gives 181 normalised codes falling into **52 classes** under conjugation and reordering (31 if transposition is also allowed).
- **Agreement:** two separate implementations agree (v1 plain DFS: 181 codes / 52 classes; v3: same). A brute-force canonical form over all 8! conjugations, with no lemmas used, confirms 52.
- **Plank's list:** all 48 classes of UT-CS-08-611 are among them, and **4 are missing** (`codes/w8_k8_new_classes.txt`).
- **Automorphisms:** each of the 4 new classes has automorphism group C_7 (a 7-cycle fixing a point). In total 8 of the 52 classes have Aut = C_7; the rest are trivial.
- **k = 9 = w + 1 at w = 8 exists.** The exhaustive v2 (128 s) and v3 (67 s) runs both give 18 normalised codes in **3 classes** (brute-force canonical form over 8! agrees). Liber8tion as published stops at k = 8, so this is one more data disk at the minimum density. Two classes have trivial automorphism group; one has Aut of order 4 (generated by a (4,4) element). The codes are in `codes/w8_k9.txt`:
```
CODE w=8 k=9 : [1,2,3,4,5,6,7,0;0,5] [1,5,4,6,0,7,2,3;3,1] [2,4,7,5,6,0,3,1;6,7] [4,3,6,7,5,1,0,2;4,2] [3,0,5,2,7,4,1,6;1,4] [6,0,7,1,3,2,5,4;2,0] [7,6,1,0,2,4,3,5;5,3] [5,7,0,6,1,3,4,2;7,6]
CODE w=8 k=9 : [1,2,3,4,5,6,7,0;0,5] [2,0,5,6,7,3,4,1;3,0] [4,3,7,6,2,1,0,5;2,6] [1,7,0,2,3,4,5,6;5,1] [7,0,1,5,6,2,3,4;1,3] [6,4,7,1,5,0,2,3;4,7] [5,6,4,0,1,7,3,2;6,2] [3,5,6,7,0,4,1,2;7,4]
CODE w=8 k=9 : [1,2,3,4,5,6,7,0;0,5] [3,5,7,6,0,2,1,4;3,7] [7,0,1,2,3,4,5,6;1,4] [4,6,5,0,7,1,3,2;6,2] [2,4,7,5,6,0,3,1;2,3] [6,0,4,1,5,7,2,3;4,0] [1,3,6,7,2,4,0,5;5,1] [5,7,0,6,1,3,4,2;7,6]
```

## w = 14: k = 15 = w + 1 exists
These were found with the ansatz "the code is I plus one orbit of X under conjugation by φ". For k = 15, φ is a 14-cycle; for k = 14, φ is a 13-cycle fixing a point. The permutation τ was sampled at random (`src/orbit 14 14 … seed 11`). Class representatives are in `codes/w14_k15.txt` and `codes/w14_k14.txt`. First k = 15 code:
```
CODE w=14 k=15 : [2,8,10,9,5,0,3,12,4,7,13,1,11,6;1,6] [7,3,9,11,10,6,1,4,13,5,8,0,2,12;2,7] [13,8,4,10,12,11,7,2,5,0,6,9,1,3;3,8] [4,0,9,5,11,13,12,8,3,6,1,7,10,2;4,9] [3,5,1,10,6,12,0,13,9,4,7,2,8,11;5,10] [12,4,6,2,11,7,13,1,0,10,5,8,3,9;6,11] [10,13,5,7,3,12,8,0,2,1,11,6,9,4;7,12] [5,11,0,6,8,4,13,9,1,3,2,12,7,10;8,13] [11,6,12,1,7,9,5,0,10,2,4,3,13,8;9,0] [9,12,7,13,2,8,10,6,1,11,3,5,4,0;10,1] [1,10,13,8,0,3,9,11,7,2,12,4,6,5;11,2] [6,2,11,0,9,1,4,10,12,8,3,13,5,7;12,3] [8,7,3,12,1,10,2,5,11,13,9,4,0,6;13,4] [7,9,8,4,13,2,11,3,6,12,0,10,5,1;0,5]
```

## w = 15: k = 14 exists
Found with φ a 13-cycle fixing 2 points (`src/orbit 15 13 … seed 11`). There are 20 classes in `codes/w15_k14.txt`. First one:
```
CODE w=15 k=14 : [5,12,13,4,10,8,0,9,3,6,1,7,14,11,2;4,8] [14,6,0,13,5,11,9,1,10,4,7,2,8,12,3;5,9] [9,14,7,1,13,6,12,10,2,11,5,8,3,0,4;6,10] [4,10,14,8,2,13,7,0,11,3,12,6,9,1,5;7,11] [10,5,11,14,9,3,13,8,1,12,4,0,7,2,6;8,12] [8,11,6,12,14,10,4,13,9,2,0,5,1,3,7;9,0] [2,9,12,7,0,14,11,5,13,10,3,1,6,4,8;10,1] [7,3,10,0,8,1,14,12,6,13,11,4,2,5,9;11,2] [3,8,4,11,1,9,2,14,0,7,13,12,5,6,10;12,3] [6,4,9,5,12,2,10,3,14,1,8,13,0,7,11;0,4] [1,7,5,10,6,0,3,11,4,14,2,9,13,8,12;1,5] [13,2,8,6,11,7,1,4,12,5,14,3,10,9,0;2,6] [11,13,3,9,7,12,8,2,5,0,6,14,4,10,1;3,7]
```
 For k = 15:
- a single 14-orbit gave nothing in 1.3·10⁸ samples;
- the two-orbit (7,7,1) ansatz gave nothing in 2·10⁷ samples.

## Files
- `STATUS_CHECK.md`: literature and novelty check.
- `codes/`: verified codes, one per conjugation class.
- `src/`: all search and verification code. `rerun.sh` gives the commands and expected outputs.
- `runs/`: raw logs, the Plank list as parsed (`plank48.txt`), and the 28,224 w = 9 permutation sets (`w9_latin_cliques.txt`).

## Caveats
- Burke's 2014 thesis could not be read, so the w = 9 result may duplicate it. Our non-existence proof for k = 9 is an exhaustive computation, with two independent bit-stage implementations; it is not a DRAT-style certificate. The 28,224 sets are stored so the bit stage can be re-checked by anyone.
- The w = 14 and w = 15 codes are verified objects. No claim of completeness is made for them.
