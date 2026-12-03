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

## 7. Follow-up (2026-12-03, afternoon): 3-nilpotent theory. Partial; NOT audited

Full proofs are in `nil3/THEORY.md`; code is in `nil3/src/` and logs in `nil3/logs/`. **The full claim "3-nilpotent semigroups are globally determined" is NOT proved.**

What is proved (rigorous, human-readable proofs):
- **Detection (Lemma 1).** P(T) is 3-nilpotent ⟺ T is. So for 3-nilpotent S, any T with P(T) ≅ P(S) is 3-nilpotent, and the non-3-nilpotent semigroups of a given order form a self-contained case.
- **One-sided reduction (Theorem 4).** Let S, T be 3-nilpotent. If some isomorphism P(T) → P(S) sends every singleton {γ} (γ ∈ T²) to a singleton, then T ≅ S. The proof recovers S from the "functional" elements of P(S), via the Boolean ideals N_{β}(X) = P⁺(C_β(X)).
- **Parity (Lemma 5).** If a product P ∈ P(S)² contains the zero and has ≥ 2 elements, then some X has |{Y : XY = P}| even and > 0. For a singleton colour this count is always 2^c − 1. So no isomorphism maps a singleton colour onto such a P.
- **Theorem 6.** A 3-nilpotent S in which every row and every column of the Cayley table has at most one non-zero value is globally determined (against all T). This includes every 3-nilpotent S with |S²| ≤ 2. The class covers 106/119 (n = 5), 3,068/4,672 (n = 6) and 292,523/1,199,990 (n = 7, 24%) of the 3-nilpotent semigroups. The fraction falls with n.
- **Negative result (Proposition 7).** Isomorphisms of power semigroups need **not** map singletons to singletons, even for 3-nilpotent S.
  - Example (order 5): aa = ab = 1, ba = bb = 2. P(S) has an automorphism with {a} ↦ {a, b} and {1} ↦ {1, 2}.
  - There is also a commutative order-6 example.
  - Both are verified entry by entry (`nil3/scripts/exotic_check.py`).
  - Exact nauty census: 0, 0, 2, 11, 66 such S at orders 3–7 (at order 7, out of 1,199,990; exact orbits computed for the 155 candidates that have non-atomic frames, since an exotic automorphism α yields the frame α(𝒜_S)).
  - Consequence: singletons and singleton products have no intrinsic characterisation, and any proof for 3-nilpotent semigroups must be non-canonical.
- **Frame certificate (Theorem 8).** A finite, per-S test that proves global determinism of S against all T. It enumerates every candidate image F of the singleton products (sets of products satisfying axioms (F0)–(F5)), reconstructs S_F, and checks S_F ≅ S or P(S_F) ≇ P(S).
  - **All 1,199,990 3-nilpotent semigroups of order 7 pass**, as do all of order ≤ 6.
  - At order 7, 155 have non-atomic frames (286 frames), all benign; 8 fake frames were rejected by an exact invariant.
  - This is an independent re-proof of the 3-nilpotent part of the order-7 theorem. It works per S, against arbitrary T, without nauty and without comparing library entries.

All lemmas were machine-checked on every semigroup of order ≤ 7 with 0 failures (`nil3/src/lemmas.c`, `nil3/logs/lemmas_n*.log`).

## 8. Order 8, non-3-nilpotent part (computation; NOT audited)

**Claim.** If |S| = 8, S is not 3-nilpotent, and P(S) ≅ P(T), then S ≅ T. By Lemma 1, T is then also non-3-nilpotent of order 8. So the claim is equivalent to: the power semigroups of the 22,507,624 non-3-nilpotent semigroups of order 8 (up to isomorphism) are pairwise non-isomorphic.

Code is in `ord8/src/`, logs in `ord8/logs/`, and the reproduction script is `ord8/scripts/run_all.sh`.

**Data.**
- Smallsemi 0.7.4 `data/data8/8diag*.gl.gz`: 319 files, 11,433,106 tables, decoded following `RecoverMultiplicationTableNC` (size 8). `work/diag_index.txt` holds the diagonals and end positions from `data/info8.g.gz`.
- Every table is associative (all 11,433,106 checked). Exactly one is 3-nilpotent (the null semigroup), and it is skipped.
- The decoded monoid count, 858,977, equals OEIS A058133(8).
- Objects: S and S^op for all 11,433,105 entries, giving 22,866,210 objects. Self-duality is not assumed. Self-dual S show up as S-level-isomorphic pairs (S, S^op) inside collision groups.

**Expected count.** A027851(8) − A383885(8) − 1 = 3,684,030,417 − 3,661,522,792 − 1 = **22,507,624** classes up to isomorphism. Hence there should be 2·11,433,105 − 22,507,624 = **358,586** self-dual entries.

**Program A8.**
1. Streamed decoder. Builds P(S) (255 elements) and a 128-bit invariant made of element features (idempotent, index/period, fixer counts, commuting count, factorisation and square-root counts) plus one refinement round. Only multiset hash-sums are used, so the invariant is exactly isomorphism-invariant.
2. Result: 22,506,561 distinct invariants and 359,645 groups (719,294 objects, max size 4).
3. S-level isomorphism in groups: **358,586 self-dual pairs**, and 0 isomorphisms between different library entries. That gives **22,507,624 classes, exactly as expected.**
4. The remaining **1,063 P-level pairs** were decided exactly:
   - by exact joint colour refinement, or
   - by **nauty** canonical forms. These were seeded with the joint stable colouring as the initial ordered partition; this colouring is isomorphism-invariant and comparable between the pair, so the test stays exact.
   - **0 isomorphic.**

**Program B8 (independent).**
- Own zlib decoder (a literal transcription of GAP's `flatmat` indexing).
- A different P(S) construction, different invariants (|XQ|, |QX|, |XQX|, regularity counts, ...) and different hash families.
- Its own complete backtracking search: joint refinement seeded with exact element profiles, free-twin pruning (paper Lemma 3.1), and entry-by-entry verification of any isomorphism found. No nauty.
- Result: 22,507,525 distinct invariants and 358,681 groups. Again **358,586 self-dual pairs** and 22,507,624 classes. 99 P-level pairs, **all non-isomorphic** (max 21 search nodes).
- B8's search also re-decided **all 1,063 pairs of A8: 0 isomorphic**, max 21 nodes.

**Positive controls** (`ord8/scripts/gen_controls.py`, `run_controls.sh`).
- 300 control semigroups in data8 format: 100 random entries, a random relabelling of each, and 100 more random entries. They were built by a third decoder, in Python.
- 214 isomorphic pairs are expected, computed in Python.
- Both pipelines run end to end with S-level merging disabled, so they must find these pairs isomorphic at the P-level. Result: **both pipelines flag exactly the 214 expected pairs and nothing else**. Every invariant collides on isomorphic inputs, A8's colour-seeded nauty finds all 214 isomorphisms, and B8's search finds all 214 (max 218 nodes).

**Run history (for honesty).**
- A8 exact run 1 used unseeded nauty, was too slow, and was aborted.
- Run 2 was killed by a session time limit after the first 100,000 groups (296 pairs, 0 isomorphic; log `a8_exact_run2_groups0-100000.log`).
- Run 3 skipped only the P-level decisions for those groups and finished.
- B8 exact run 1 (search started from the uniform colouring) stalled in a deep search and was aborted. The profile-seeded run 2 finished.
- Raw record files (1.1 GB) were deleted after use. Their SHA-256 hashes are in `ord8/logs/sha256_work.txt`; the A8 groups are kept in `work/a8_groups.txt.gz`.

**Compute.** About 7 CPU-h in total, never more than 3 workers.

**Combined status at order 8.** Global determinism holds for:
- every non-3-nilpotent S (this section, computational);
- every row/column-monochromatic 3-nilpotent S (Theorem 6).

It is **open** for the remaining 3-nilpotent semigroups of order 8.

## 9. Not done
- Global determinism of all 3-nilpotent semigroups. The obstruction is products not containing the zero that mimic singletons (Proposition 7).
- Order 8 for 3-nilpotent semigroups outside Theorem 6. There are 3,661,522,792 3-nilpotent semigroups of order 8 up to isomorphism (OEIS A383885). The frame certificate would cost about 1–3 ms per semigroup at order 8, i.e. CPU-weeks. Not attempted.
- Lean: not extended. Formalisation was conditional on a full proof. `formal/Formal/TamuraShafer/Basic.lean` still covers order ≤ 2 only.
