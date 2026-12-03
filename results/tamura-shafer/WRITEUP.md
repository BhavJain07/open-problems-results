# Tamura–Shafer problem for finite semigroups: a certified check up to order 7

Date: 2026-12-03. Status: **PARTIAL**. The problem stays open in general; it is now settled for |S| ≤ 7. See `STATUS.md` for the summary and `STATUS_CHECK.md` for novelty and race.

## 1. Problem
P(S) is the power (global) semigroup of S: its elements are the nonempty subsets of S, multiplied setwise.
- **Question** (Tamura–Shafer 1967; Schein; Lyapin notebook Problem 5.1): for finite S and T, does P(S) ≅ P(T) imply S ≅ T?
- Infinite counterexamples are known (Mogiljanskaja 1973).
- Tamura announced in 1987 that the finite case holds, but published no proof. Liu–Tringali and Damele–Loi (Oct–Nov 2026) call the finite case open.
- Classes already settled: groups, semilattices, completely (0-)simple, Clifford, completely regular, inverse, monoids (Damele–Loi 2026, even against all semigroups). See STATUS_CHECK.md.

## 2. Result
**Theorem.** If |S| ≤ 7 and P(S) ≅ P(T) for some semigroup T, then S ≅ T.

The proof is a computer proof, carried out by two independent programs, and it uses the Smallsemi library for completeness. At order 7, 1,580,086 of the 1,627,672 semigroups (97.1%) are neither monoids, completely regular nor inverse, so no earlier theorem covers them. Of the 1,627,672, 1,199,990 (73.7%) are 3-nilpotent.

## 3. Reduction
- |P(S)| = 2^|S| − 1, so P(S) ≅ P(T) forces |S| = |T|.
- P(S^op) = P(S)^op, and an isomorphism S ≅ T induces P(S) ≅ P(T).
- Let L_n be the Smallsemi representatives up to isomorphism *and* anti-isomorphism. Let R_n = L_n ∪ {S^op : S ∈ L_n not self-dual}; this is a full set of representatives up to isomorphism.
- The theorem at order n is equivalent to: **the P(R), R ∈ R_n, are pairwise non-isomorphic.** Anti-isomorphic pairs are included, since P(S) ≅ P(T^op) = P(T)^op is one of the tested cases.
- Data: `smallsemi-0.7.4/data/data2to7/data{n}.gl.gz`, decoded by `scripts/load_smallsemi.py`, which follows `RecoverMultiplicationTableNC` in `gap/small.gi`. No GAP was needed.

| n | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|
| \|L_n\| (Smallsemi) | 4 | 18 | 126 | 1,160 | 15,973 | 836,021 |
| self-dual | 3 | 12 | 64 | 405 | 3,312 | 44,370 |
| \|R_n\| (= OEIS A027851) | 5 | 24 | 188 | 1,915 | 28,634 | 1,627,672 |

Both programs recompute self-duality independently and hit the OEIS counts. Class counts from `ts_stats`, such as monoids, bands, commutative and inverse semigroups, also match the OEIS for n ≤ 6.

## 4. Programs
**Program A** (`scripts/ts_main.c`, `ts_stage2.c`, `ts_exact.c`):
1. Build P(S) with the bitmask dynamic program.
2. 1-WL colour refinement on the Cayley table, giving a 64-bit invariant f1.
3. On f1 collisions, one level of individualisation-refinement, giving f2.
4. Decide the remaining pairs exactly with **nauty 2.8.9** canonical forms (sparse). The magma is encoded as a graph with E/L/R/O element copies plus one vertex Q_{x,y} per pair, wired to L_x, R_y and O_{xy}.

**Program B** (`scripts/ts_check.c`), written independently: no shared code and no nauty.
1. Self-duality by brute force over all n! bijections (Heap's algorithm).
2. P(S) built from the definition.
3. Exact per-element profiles: idempotent, index, period, |XP|, |PX|, |XPX|, left and right fixer counts, square roots, factorisation count, commuting count. These are followed by 3 rounds of refinement, giving a 128-bit invariant g.
4. Equal-g pairs go to an exact backtracking isomorphism search with joint refinement. Its only pruning is free-twin pruning (twins never occurring as table values give a transposition automorphism; this is applied only to elements not individualised on the branch). Every isomorphism found is verified entry by entry.

**Controls.** For self-dual S, P(S) ≅ P(S^op) must hold. nauty found it in 12/12 order-6 controls. The search of Program B found it in 12/12 order-6 and 22/22 order-7 controls (15 of them 3-nilpotent).

## 5. Results
| n | \|R_n\| | A: f1 groups (objects) | A: after f2 (objects) | A: nauty-isomorphic pairs | B: pairs with equal g | B: isomorphic |
|---|---|---|---|---|---|---|
| 2–4 | 217 | 0 | 0 | – | 0 | – |
| 5 | 1,915 | 5 (12) | 0 | – | 0 | – |
| 6 | 28,634 | 321 (770) | 92 groups (206) | 0 | 0 | – |
| 7 | 1,627,672 | 54,718 (122,958) | 19,658 groups (43,727) | **0** (nauty, 2 × ~80 CPU-min) | 12 | **0** |

**Details for order 7.**
- The 12 pairs left by Program B's invariant g are all of the form (P(S), P(S)^op) with S not self-dual. Program B's search (patched build `ts_check_v2`) and nauty (`logs/exact_n7_on_Bpairs.log`) both decide them as non-isomorphic.
- As a cross-check, Program B's exact search re-decided all 34,792 pairs inside Program A's 19,658 nauty groups. It found 0 isomorphic pairs, with at most 11 nodes per pair (`logs/B_on_Apairs_*.log`).
- Inputs and outputs are in `results/summary_n7.txt`, which records SHA-256 hashes of the Smallsemi tarball, the data files and the decoded tables, plus all logs. The collision groups are in `results/*collisions*`.
- Compute: about 4 CPU-hours in total on an M3 Pro, never more than 3 threads. nauty took about 2.6 CPU-h, Program B about 1.1 CPU-h, and the rest of Program A about 10 CPU-min.
- To reproduce, run `scripts/run_all.sh`.

**Note on the twin-pruning fix.** The first full Program B run used a build whose twin pruning did not exclude individualised elements. That gap could only make the search incomplete in theory. All 12 of its pairs were re-decided with the corrected build `ts_check_v2`: same answer, 0 isomorphic. The corrected source is `scripts/ts_check.c`.

## 6. Trust base
- Completeness of Smallsemi for n ≤ 7. This is Distler–Mitchell; the n = 7 enumeration is classical (Jürgens–Wick 1977), and the counts are cross-checked against the OEIS.
- nauty, for Program A only.
- The C compiler.
- Program B is entirely self-contained.

## 7. Not done
- Order 8: 1.84·10⁹ semigroups. 11.4M are stored explicitly; the remaining 1.83·10⁹ are 3-nilpotent. Proving that 3-nilpotent semigroups are globally determined would be the natural next step.
- Lean: `formal/Formal/TamuraShafer/Basic.lean` states the problem and kernel-checks the table-level statement for order ≤ 2 only.
