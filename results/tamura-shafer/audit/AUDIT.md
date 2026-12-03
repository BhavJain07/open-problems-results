# Adversarial audit: Tamura–Shafer for |S| ≤ 7

Date: 2026-12-03. Auditor: independent re-implementation. No code in `audit/src/` is shared with `scripts/`, except where noted (harnesses that `#include` the originals, so their own functions can be tested).

## Verdict: **CONFIRMED** (with minor, non-mathematical issues)

**Claim.** For finite semigroups S, T with |S| ≤ 7, P(S) ≅ P(T) implies S ≅ T.

I reproduced the result from scratch at every order n ≤ 7, using my own decoder, my own self-duality and reduction code, my own P(S) builder, my own exact (hash-free) refinement certificate and my own exact search. I found no isomorphic pair. Every invariant in the original pipeline passed random-relabelling soundness tests, and the full original pipeline passed end-to-end positive controls.

## 1. Reduction

**Logic.** It holds.
- |P(S)| = 2^|S| − 1 is injective in |S|. A finite P(T) forces T finite (and if the empty set is included, it is an adjoined zero, which changes nothing).
- So "theorem at order n" ⇔ "P(R), R ∈ R_n, pairwise non-isomorphic", where R_n is any full set of isomorphism-class representatives.
- R_n = L_n ∪ {S^op : S ∈ L_n not self-dual} is such a set, provided L_n is complete up to iso and anti-iso, and the self-duality flags are correct.

**Upstream data.** The smallsemi-0.7.4 tarball, downloaded fresh from the gap-packages GitHub release, has SHA-256 `b08fdd33…8b5d`. This is identical to the copy used in the project.

**OEIS.** I fetched the b-files with curl.
- A027851 gives 5, 24, 188, 1915, 28634, 1627672 for n = 2..7. All match.
- A001423 (semigroups up to iso and anti-iso) gives 4, 18, 126, 1160, 15973, 836021. These match the library sizes |L_n|.

**My decoder** (`audit/src/au_reduce.c`, C, reading the uncompressed upstream `.gl` files).
- It was written from GAP's `RecoverMultiplicationTableNC`.
- All tables are in range and associative, checked for **all** n ≤ 7, including all 836,021 tables at n = 7.
- The decoded tables are byte-identical to the project's `tables_n{2..7}.bin`.

**Self-duality and irredundancy.** I checked these with brute force for **all** n ≤ 7, not only a sample.
- For every library table I computed the lexicographically minimal relabelled table over all n! permutations, for both S and S^op.
- Self-dual counts are 3, 12, 64, 405, 3312, 44370.
- The flags are byte-identical to `main_n{n}_selfdual.bin`.
- All |R_n| canonical forms are pairwise distinct (0 duplicates).
- Consequences: library entries are pairwise non-isomorphic and non-anti-isomorphic, R_n is irredundant, and |R_n| = A027851.
- Soundness argument for the flags: a flagged self-dual is provably self-dual (equal canonical tables are relabellings). The flagged count is forced to equal 2|L_n| − A027851. So no self-dual S can be missing and no opposite can be silently dropped.

## 2. Independent power-semigroup check (`audit/src/au_power.c`)

**Method.**
- My own P(S) builder. A separate builder written straight from the definition (in `harness_common.h`) agrees byte-for-byte with `ts_main`'s bitmask-DP `build_P` on 9,000 samples (n = 5, 6, 7).
- **Exact** colour refinement. Colours are ranks of exact signatures (an initial 15-feature profile, then sorted triples (c(y), c(xy), c(yx))). The certificate is a hash of the exact sorted signature lists, so hashing can only merge buckets, never separate them.
- Every pair in every bucket goes to an exact individualisation-refinement search. The search uses joint, comparable colourings and has no pruning other than colour-count mismatch, plus a free-twin quotient that is iso-equivalent (proved in the source comment). Any isomorphism found is verified entry by entry.

**Results.**

| n | objects | distinct certificates | pairs tested exactly | isomorphic |
|---|---|---|---|---|
| 2–5 | 5 / 24 / 188 / 1,915 | all distinct | 0 | 0 |
| 6 | 28,634 | 28,634 | 0 | 0 |
| 7 | 1,627,672 | 1,627,660 | 12 | **0** (max 11 nodes) |

- At n = 7, my 12 residual pairs are **exactly** Program B's 12 pairs, all of the form (P(S), P(S)^op). That is independent corroboration that these are the only refinement-hard cases.
- Runtime: about 24 CPU-min at n = 7 (`logs/au_full_n7.log`).

**Second, structurally different exact method.** I used nauty with a new encoding (`au_nauty2.c`): element vertices plus a path a–b–c per pair, instead of the original E/L/R/O/Q gadget.
- All n ≤ 5 (2,132 objects): canonical graphs pairwise distinct.
- All 12 (P(S), P(S)^op) pairs at n = 7: non-isomorphic.
- 150 random pairs from their order-7 nauty groups: non-isomorphic.

**Re-deciding their collision groups with my search.**
- All 19,658 stage-2 groups (34,792 pairs): 0 isomorphic.
- All 54,718 stage-1 (f1) groups (133,715 pairs): 0 isomorphic, at most 11 nodes per pair.

## 3. Soundness of their invariants

The key risk is an invariant that is not isomorphism-invariant. I tested each one under (a) a uniformly random permutation of all 2^n − 1 elements of P(S), and (b) P(σS) for a random relabelling σ of S. Harnesses are in `audit/src/harn*.c`, which `#include` the original sources.

| routine | n=5 | n=6 | n=7 | failures |
|---|---|---|---|---|
| `ts_main` `wl_invariant` (f1) | 3000 | 3000 | 3000 | 0 |
| `ts_stage2` `inv2` (f2) | 1000 | 1000 | 1000 | 0 |
| `ts_check` `J` (g) and `iso_test` must find the iso | 1000 | 1000 | 300 | 0 (max 293,040 nodes) |
| `ts_exact` nauty canon must be equal | 300 | 300 | 200 | 0 |

**Code review.**
- Every step is equivariant. No step depends on element indices except through equality tests.
- Tie-breaks use colour values, which are invariant.
- The twin-pruning lemma and its use in `ts_check.c` are correct: the transposition fixes the branch, and the colouring is computed equivariantly.
- Buffer sizes are adequate. The longest collision line is 775 chars, against 64 KB and 1 MB buffers.
- The nauty input to `ts_exact` was split into `s2part_aa` and `s2part_ab`; their concatenation equals `results/stage2_n7_collisions.txt` byte for byte.

**End-to-end positive controls on their actual binaries.** These were rebuilt from `scripts/`; `ts_main`, `ts_stage2` and `ts_exact` are byte-identical to `tools/bin`.
- **Order 6.** Full library plus 40 relabelled copies: `ts_main` → `ts_stage2` → `ts_exact` flagged exactly the 75 expected isomorphic pairs, and `ts_check` flagged exactly the same 75.
- **Order 7.** 6,000 random entries plus 40 copies: all three pipelines (theirs A, theirs B, mine) flagged exactly the 78 expected pairs and nothing else.
- My nauty encoding found 75/75 (n = 6) and 20/20 (n = 7) control pairs isomorphic.
- **My own checker.**
  - **Certificate.** I ran 2,000 relabelling controls at each of n = 5, 6, 7, each covering both a random P-relabelling and P(σS). There were 0 certificate mismatches in 6,000 tests (`logs/au_control_n*.log`).
  - **Search.** The exact search never declared a control pair non-isomorphic. With a 20,000-node cap it failed to *find* the isomorphism in time on 26/4,000 (n = 6) and 33/4,000 (n = 7) highly symmetric positive inputs. This is a speed limit of the unpruned search, not a soundness issue: a capped search reports "unresolved", never "non-isomorphic".
  - **Unresolved cases.** The real runs (the full run at n = 7 and the re-decision of their groups) had **0** unresolved pairs; every non-isomorphism verdict came from a complete search.
  - **End-to-end.** My full pipeline found 75/75 (n = 6) and 78/78 (n = 7) planted isomorphic pairs.
- **Reproducing their result files.** `scripts/ts_check.c`, rebuilt, reproduces `results/progB_n7_pairs_decided.txt` exactly, including node counts.

## 4. Novelty (checked 2026-12-03)

No exhaustive small-order verification exists anywhere I could find.
- **arXiv 2025–26.** Searches for "power semigroup(s)", "global determinism", "globally determined", "Tamura–Shafer" and "Lyapin notebook" (export API, by date) turned up nothing of the kind.
  - The 2025–26 papers all still call the finite case open: 2610.29525, 2611.27457, 2611.40845, 2604.04763, 2602.15754, 2510.00772 and 2502.05746. 2611.27457, 2610.29525 and 2604.04763 are still at v1.
  - The only computation is Damele–Loi, Remark 9.4: the kernel K(M) for monoids of order ≤ 5, which is a different question.
- **MathOverflow 508548** (Feb 2026): the problem is open; no computation.
- **TRBF/kogaion** (last push 2026-12-02): `lyapin-5-1-power-semigroups-finite-tamura` is still **CANDIDATE**, not attacked. Only the main branch was checked.
- **lefttosolve2/open-math-agents** (HEAD 2026-12-03): nothing on Lyapin 5.1.
- **Zenodo.** Nothing on 5.1. However, the account "He, Zixuan" posted Lyapin 5.3 (24767517) and 5.4 (24768033) **today** and is working through the notebook section by section. **Race risk is real and immediate.**

## 5. Issues found (none affects the theorem)

1. **Coverage remark overstates novelty slightly.** The "97.1% not monoid / completely regular / inverse" figure does not exclude completely 0-simple semigroups (Tamura 1986), which are also globally determined. The effect is negligible, but the wording should say "not in any of the classes monoid, CR, inverse" or also subtract completely 0-simple ones.
2. **Data-availability statement in `paper/main.tex`.** It points to `results/tamura-shafer` in `BhavJain07/open-problems-results` and to DOI 10.5281/zenodo.24763264. That DOI currently resolves to the v1.2 concept record, and the GitHub repo has no `tamura-shafer` folder yet. Fix this before submission.
3. **Binary provenance.** `tools/bin/ts_check_v2` is not byte-reproducible from `scripts/ts_check.c`; `ts_main`, `ts_stage2` and `ts_exact` are. However, the source build reproduces the 12-pair decisions exactly, so this is cosmetic.
4. **Search cost.** Program B's exact search has no general automorphism pruning, so it can take hundreds of thousands of nodes on isomorphic inputs (293k in one n = 7 control). This is only a performance remark: on the actual non-isomorphic pairs it needed at most 11 nodes.

## 6. Trust base after this audit

- Smallsemi completeness for n ≤ 7. The counts are cross-checked with A001423 and A027851, and the tarball matches upstream.
- The C compiler.
- nauty, used only as a third, optional method.
- The result now rests on three independently written exact pipelines (A, B and this audit), which agree on every count and on the residual 12 pairs.

## Files
- `audit/src/`:
  - `au_reduce.c`: decoder, associativity, canonical forms, self-duality.
  - `au_power.c`: certificate, exact search, controls.
  - `au_nauty2.c`: second nauty encoding.
  - `harn*.c` and `harness_common.h`: soundness tests of the original routines.
  - `mk_posctl.py`: builds the positive-control tables.
- `audit/logs/`: all run logs.
- `audit/work/`: decoded tables, self-duality flags, certificate groups, and the end-to-end control runs (`e2e/`).
