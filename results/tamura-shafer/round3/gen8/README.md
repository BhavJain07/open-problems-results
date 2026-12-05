# gen8: exhaustive generator of 3-nilpotent semigroups of order 8 (Tamura–Shafer, round 3)

Date: 2026-12-05. Everything is under `round3/gen8/`. Nothing was committed. All runs used `nice -n 10`, at most 2 cores, and each run took less than 30 minutes.

**Status.**
- The generator is written in C. It is an orderly generator with its own canonical form; nauty is not needed.
- It produces exactly one table per class of non-null 3-nilpotent semigroups, up to isomorphism and anti-isomorphism (default) or up to isomorphism only (`-iso`), stratum by stratum.
- It can output all classes or only those with a split support class.
- **Order 8 has been enumerated completely.** For every stratum, the counts match the exact Distler–Mitchell formula. Every emitted table was re-checked by an independent brute-force verifier.
- The split-class subset was enumerated and counted, but not written to disk: the disk has 6.6 GB free and the SAT job is running. Regenerating it costs about 30 CPU-minutes (see §8).
- **Headline counts.** There are exactly **99,210,645** order-8 classes with a split support class up to iso+anti, and **198,173,022** up to isomorphism (5.41 % of A383885(8)).
- **Corollary 5 coverage.** It covers exactly **94.588 %** at order 8.

## 1. Conventions (corrected)

The task statement said that A027851 and A383885 count up to isomorphism and anti-isomorphism. **That is not right.** The paper (`paper/main.tex`, §§3–4 and §6), OEIS, and Distler–Mitchell agree on the following:

| quantity | convention | n=7 | n=8 |
|---|---|---:|---:|
| A027851 (all semigroups) | up to **isomorphism** | 1,627,672 | 3,684,030,417 |
| A001423 / Smallsemi library (all) | up to iso **and anti-iso** | 836,021 | 1,843,120,128 |
| **A383885** (3-nilpotent = nilpotent of degree 3, **null excluded**) | up to **isomorphism** | 1,199,989 | **3,661,522,792** |
| **A383886** (same) | up to iso **and anti-iso** | 609,797 | **1,831,687,022** |
| self-dual 3-nilpotent (D–M Table 5) | up to isomorphism | 19,605 | 1,851,252 |

- The paper works with L_n, representatives up to iso + anti-iso (Smallsemi), and with R_n = L_n ∪ {S^op : S ∈ L_n not self-dual}.
- The 3-nilpotent count in the order-8 remark, 1,831,687,022, is A383886(8). The count A383885(8) = 3,661,522,792 used in §6 is up to isomorphism.
- round3/NOTES quotes 1,199,990 at n = 7. That figure **includes** the null semigroup; A383885(7) = 1,199,989.
- **gen8 therefore emits classes up to iso + anti-iso by default.** This is enough for the certificate:
  - P(S^op) = P(S)^op.
  - Hence if P(T) ≅ P(S^op), then P(T^op) ≅ P(S).
  - So S being globally determined implies S^op is globally determined.
  - Split-ness is invariant under transposition (§5).
- Iso counts are reported as 2·(iso+anti) − (self-dual), with self-duality detected exactly by the generator. The `-iso` mode also enumerates iso classes directly.

## 2. Structure lemma (the "automatically associative" claim, verified)

**Lemma.** Fix integers a ≥ 1, s ≥ 2 and n ≥ a + s. Take a "core table" c : [a]×[a] → {0, 1, …, s−1} such that:
- (i) every value 1..s−1 occurs;
- (ii) no x ∈ [a] has an all-zero row *and* column.

Define S on [a] ⊔ {z} ⊔ {v₁..v_{s−1}} ⊔ {n−a−s isolated points} by x·y = v_{c(x,y)} (with v₀ = z) for x, y ∈ [a], and every other product = z. Then:
1. S is a 3-nilpotent semigroup with Ann(S) = everything outside [a], A = S ∖ Ann(S) = [a], and S² = {z, v₁, …, v_{s−1}}.
2. Every non-null 3-nilpotent semigroup of order n arises this way for exactly one pair (a, s).
3. S ≅ S' (respectively S anti-isomorphic to S') iff the core tables lie in one orbit of G = Sym(a) × Sym({1..s−1}) acting by c ↦ τ∘c∘(σ⁻¹×σ⁻¹) (respectively that composed with transposition).

*Proof.*
1. Every product lies in B = {z, v_i}, and B has zero rows and columns. So (xy)w = z = x(yw), giving associativity and S³ = {z}.
   - Rows and columns are zero exactly off [a], by (ii).
   - S² = B by (i), together with z·z = z.
2. Conversely, let S be 3-nilpotent with zero z. Then S² ⊆ Ann(S), because (xy)w ∈ S³.
   - A product xy ≠ z forces x, y ∈ A.
   - So S is determined by A × A → S², which is surjective onto S² ∖ {z}.
   - Its non-isolated condition holds by the definition of A.
   - The other elements of Ann(S) ∖ S² are isolated.
3. An isomorphism φ fixes z and preserves Ann, A and S². It therefore restricts to σ on A and τ on S² ∖ {z} with c'(σx, σy) = τ c(x, y). The isolated points can be matched arbitrarily. Conversely, every such (σ, τ) extends. Anti-isomorphisms are the same with the transpose. ∎

**Consequences.**
- The number of classes in stratum (a, s) does not depend on n (n ≥ a + s). This is the auditor's "add an isolated annihilator" bijection.
- The NOTES stratum (|A|, |N|, |S²|) is (a, n−a, s).

**Machine check.** For every emitted order-8 record, `brute verify` expands the full 8×8 table and checks:
- associativity on all 512 triples;
- S³ = {z};
- S² = {z} ∪ values;
- Ann(S) = complement of A.

`bad-table=0` everywhere: 1,831,687,022 tables at order 8, plus all tables at n ≤ 7.

**Relation to Distler–Mitchell.**
- D–M parametrise by |S ∖ S²| = m, which includes the isolated annihilators, and by q = |S²|.
- Their N(p, q) is the number of orbits of *all* maps [p−q]² → [q] (value 0 fixed).
- Removing unused values and isolated points gives, exactly:

```
surj(m,k)  = all(m,k) − all(m,k−1)          (D–M: N(n,m) − N(n−1,m−1))
strat(a,s) = surj(a,s) − surj(a−1,s)        (no isolated element; surj(0,s) = [s = 1])
```

## 3. Generator design (`src/gen8.c`, `src/canon_dfs.h`)

**Canonical form.** Order the cells of an e × e table in blocks. Block j = (j,j), (0,j), (j,0), (1,j), (j,1), …, (j−1,j), (j,j−1); it is the cells of {0..j}² that are not in {0..j−1}², and it starts at code position j².
- A table is *canonical* if its code is lex-minimal, with 0 < 1 < …, in its G-orbit (with transposition in anti mode).

**Hereditary property.** If c is canonical, then its restriction to {0..j−1} is canonical.
- *Proof.* Take g = (σ', τ, ε) acting on the prefix, and extend σ' by the identity on the remaining points. This is an element of G.
- Transposition maps the cell set of every block to itself.
- So the first j² code positions of g·c are the code of g·(prefix).
- A smaller prefix image would therefore make g·c < c. ∎

**Orderly generation.** Elements are added one at a time.
- Level j fills block j in all s^{2j+1} ways, restricted to *first-occurrence-valid* values (explained below).
- A table is kept iff the canonicity test accepts it.
- At level a, leaves are kept iff (i) surjective and (ii) no isolated element. Both properties are G-invariant.

*First-occurrence validity.* A canonical table has its non-zero values appearing for the first time in the order 1, 2, … along the code. The relabelling of the identity image is otherwise strictly smaller. So this restriction is a necessary condition and loses nothing.

**Correctness: exactly one representative per orbit.**
- *Every orbit is represented.* Its canonical member has canonical prefixes (hereditary property), and each block is enumerated. So it is reached and accepted.
- *Every output is canonical*, so distinct outputs lie in distinct orbits.
- *No table is produced twice.* The path to a table (its sequence of prefixes and blocks) is determined by the table itself.

**Canonicity test (`canon_dfs.h`).** A depth-first search over sequences p₀, p₁, … (p_j = the old element placed at position j, i.e. σ⁻¹).
- It builds the image block by block, for ε = 0 and, in anti mode, ε = 1.
- For fixed (σ, ε), the lex-min over τ is the first-occurrence relabelling of the image. This relabelling is built incrementally and depends only on the image prefix.
- Hence:
  - an image prefix greater than c's prefix can be cut (every completion is greater);
  - a smaller prefix proves that c is not canonical.
- Full-depth equalities are counted. They give |Aut(c)| (counted over σ) and the anti-automorphisms; the latter are non-zero iff the table is self-dual, which is how self-duality is detected for free.

**Work splitting.**
- `-part r/M` extends only the parents (canonical tables on a−1 elements, enumerated in deterministic DFS order) whose index ≡ r mod M. The parts partition the leaves exactly.
- `-sample R SEED` keeps a pseudo-random fraction of the parents, used for timing and estimates.

## 4. Exact formula (`src/formula.c`, log `logs/formula.txt`)

- **Source formulas.** Distler & Mitchell, *The number of nilpotent semigroups of degree 3*, Electron. J. Combin. 19(2) (2012) #P51, arXiv:1201.3529: Theorem 2.2 (N(p,q), up to iso) and Theorem 2.3 (L(p,q), up to iso or anti-iso). The Smallsemi function `Nr3NilpotentSemigroups` implements these. They were implemented **as printed**, in exact 128-bit integer arithmetic, with every division checked to be exact.
  - In Theorem 2.3, p_{a,a} has a half-integer exponent when a is odd. The printed exponent k_a² − k_a is even, so exponents are combined before evaluation.
- **Independent second implementation.** Direct Burnside with explicit permutations: the orbits of (x,y) ↦ (σx, σy), or (σy, σx) in the anti case, are traced on [m]², and τ^L is applied explicitly. No gcd/lcm closed forms are used.
- **Agreement.** The two implementations agree for all m + k ≤ 10.
- **Reproduced totals, n = 3..10.** A383885(n) (iso), A383886(n) (iso + anti) and D–M Table 5 (self-dual) are all reproduced exactly, including 3,661,522,792 / 1,831,687,022 / 1,851,252 at n = 8.
- **Stratified counts, order 8.** These are exact, from strat(a, s):

| stratum (a, \|N\|, s) | iso | iso+anti | self-dual (iso) |
|---|---:|---:|---:|
| (1,7,2) | 1 | 1 | 1 |
| (2,6,2) | 8 | 7 | 6 |
| (3,5,2) | 94 | 65 | 36 |
| (4,4,2) | 2,940 | 1,666 | 392 |
| (5,3,2) | 288,924 | 147,832 | 6,740 |
| (6,2,2) | 96,637,024 | 48,426,108 | 215,192 |
| (2,6,3) | 15 | 11 | 7 |
| (3,5,3) | 1,607 | 905 | 203 |
| (4,4,3) | 900,575 | 456,209 | 11,843 |
| **(5,3,3)** | **3,534,704,355** | **1,768,123,367** | 1,542,379 |
| (2,6,4) | 6 | 5 | 4 |
| (3,5,4) | 5,818 | 3,095 | 372 |
| (4,4,4) | 28,974,201 | 14,523,941 | 73,681 |
| (2,6,5) | 1 | 1 | 1 |
| (3,5,5) | 7,223 | 3,809 | 395 |
| **total** | **3,661,522,792** | **1,831,687,022** | 1,851,252 |

These exact strata replace the round-3 estimates (3.53·10⁹, 9.5·10⁷, 2.89·10⁷, …). They also confirm the auditor's order-7-derived values for (4,4,3), (5,3,2), (4,4,2) and (3,5,·).

## 5. Split filter

- **Definition.** In core-table terms: for x ≠ y in A, x ≈ y iff c(x,t) = 0 ⇔ c(y,t) = 0 and c(t,x) = 0 ⇔ c(t,y) = 0 for all t. Entries outside A × A are z for every element, so they cannot distinguish elements.
- A class is **split** if it contains x ≈ y with a different row or column, i.e. c(x,t) ≠ c(y,t) or c(t,x) ≠ c(t,y) for some t.
- This is exactly NOTES §0 and the test in `lfc3.c`.

**G-invariance.**
- σ maps support classes to support classes and twins to twins.
- τ fixes 0, so it preserves zero patterns, and it is injective, so it preserves equality of entries.
- Transposition swaps the row and column conditions, which are imposed symmetrically.
- Hence filtering canonical representatives is the same as filtering classes, and iso-split = 2·split − split_selfdual.

**Two implementations.**
- `gen8.c has_split`: pairwise, with bitmasks.
- `brute.c split2`: groups by a combined row/column key and compares with the first member.

On every emitted record at n ≤ 8, the two split counts agree exactly. In split-only streams, `brute verify` also checks that every record is split (`not-split-in-split-file=0`).

**Cross-check with round 3 at n = 7.** The iso-split counts sum to 5 + 241 + 89,853 + 4 + 1,494 + 1 = 91,598 = 1,199,989 − 1,108,391. This matches NOTES' 1,108,392 no-split (which includes the null semigroup). Orders 6 and 5 also match: 250 = 4,672 − 4,422, and 5 = 119 − 114.

## 6. Validation results (all logs in `logs/`)

| check | result |
|---|---|
| D–M formula (as printed) = direct Burnside, all m+k ≤ 10 | OK (`formula.txt`) |
| Formula totals = A383885, A383886, D–M Table 5, n = 3..10 | all MATCH |
| n = 3..7: generator output **as sets** (brute-force canonical forms) = 3-nilpotent part of the Smallsemi-decoded library (`audit/work/au_n{n}.tables`), per stratum (a, s) | identical in every stratum, for every n (`lib_check.txt`); 609,797 classes at n = 7 |
| Library self-duality flags (`.sd`) = brute-force self-duality | 0 mismatches |
| `-iso` mode counts = formula iso strata (all strata with a+s ≤ 8, except (5,3) and (6,2)) | all equal (`iso_mode.txt`) |
| n ≤ 7: every generated record re-checked by `brute verify` (canonical, table axioms, no duplicates) | 0 failures (`verify_le7.txt`) |
| `canon_dfs` vs brute force (explicit enumeration of Sym(a) × Sym(s−1) × C₂) on 200k random structured tables per stratum, both modes: verdict, acceptance of the canonical form and all its prefixes, \|Aut\| and #anti-automorphisms | 0 mismatches in 15 strata (`dfstest.txt`) |
| **Order 8, every stratum except (5,3):** generated, streamed through `brute verify` (every record brute-canonical, table axioms, split recount, sorted duplicate check) | counts = formula exactly; 0 failures (`ord8_a*s*.txt`) |
| **Order 8, (5,3), 8 parts:** all 1.77·10⁹ records brute-verified (canonical, table axioms, independent split recount, self-duality) | see §7 (`ord8_a5s3_full_p*_8.txt`, `ord8_a5s3_summary.txt`) |

**Why this certifies completeness at order 8.**
- (1) Every output is canonical. This was checked by brute force on *every* record, independently of the DFS. So outputs are pairwise non-isomorphic, and not anti-isomorphic.
- (2) There are no duplicates. This holds by construction, and the sorted check confirms it on every stratum except (5,3).
- (3) The count equals the exact number of classes (D–M formula, two implementations) in every stratum.
- Together, (1)–(3) mean the output contains every class exactly once.
- The split subset is the output filtered by a G-invariant predicate. That predicate has two implementations, which agree on every record.

## 7. Order-8 results

**Stratum (5,3,3), complete run.** 8 parts, each 390 s wall / 574 s CPU, generator plus brute verifier (`logs/ord8_a5s3_summary.txt`):

```
generator: anti-classes=1768123367 selfdual=1542379 iso=3534704355 split(anti)=96102560 split(iso)=191981842 gen-cpu=1710s
verifier : records=1768123367 selfdual=1542379 split=96102560 split_selfdual=223278 failing parts=0
formula  : anti=1768123367 iso=3534704355 selfdual=1542379  ->  ALL MATCH
```

**All order-8 strata.** Iso+anti counts are the generator's. Iso counts are 2·anti − self-dual. Every row equals the formula.

| stratum (a,\|N\|,s) | classes iso+anti | **split** iso+anti | split iso | split share (iso) |
|---|---:|---:|---:|---:|
| (5,3,3) | 1,768,123,367 | **96,102,560** | 191,981,842 | 5.43 % |
| (4,4,4) | 14,523,941 | **3,059,636** | 6,096,908 | 21.04 % |
| (4,4,3) | 456,209 | 46,069 | 89,853 | 9.98 % |
| (3,5,5) | 3,809 | 1,422 | 2,674 | |
| (3,5,4) | 3,095 | 807 | 1,494 | |
| (3,5,3) | 905 | 143 | 241 | |
| (2,6,3), (2,6,4), (2,6,5) | 11, 5, 1 | 4, 3, 1 | 5, 4, 1 | |
| all s = 2 strata, incl. (6,2,2) | 48,575,679 | 0 | 0 | |
| **total** | **1,831,687,022** | **99,210,645** | **198,173,022** | **5.41 %** |

- **Exact coverage of Corollary 5 at order 8:** (3,661,522,792 − 198,173,022) / 3,661,522,792 = **94.588 %**, up to isomorphism.
  - This agrees with the round-3 estimate of ≈ 2.0·10⁸ split classes and with the auditor's corrected ≈ 94.5 %.
  - The split set the certificate must handle is **99,210,645 classes up to iso+anti**. That is about 794 MB as a gen8 stream.

**Round-3 `lfc3` on the generated split classes.** These are estimates. The code is the unmodified `round3/src/lfc3.c`, run via `lfc3_stream`; logs are `lfc3_small_strata_n8.txt` and `lfc3_sample_n8.txt`.

- **Small strata, exhaustive** (all split classes, iso+anti):

| stratum | split | Criterion C | LFC enumeration | **residual** (S_Σ ≇ S, axioms pass) |
|---|---:|---:|---:|---:|
| (4,4,3) | 46,069 | 44,344 | 1,725 | 0 |
| (3,5,5) | 1,422 | 868 | 546 | **8** |
| (3,5,4) | 807 | 530 | 272 | **5** |
| (3,5,3) | 143 | 106 | 37 | 0 |
| (2,6,3) / (2,6,4) / (2,6,5) | 4 / 3 / 1 | 2 / 0 / 0 | 2 / 2 / 1 | 0 / **1** / 0 |

  - The residual records are listed by gen8 code in `logs/lfc3_small_strata_n8.txt`.
  - (2,6,4) has code 181, which looks like the padded order-7 k = 203398 case.
  - (3,5,4) has 55312, 177472, 182529, 183553, 193877.
  - (3,5,5) has 763375, 763376, 763435, 763436, 763460, 763461, 1539031, 1554656.
  - All 14 classes need the fake-frame / P-invariant step (auditor's risk (b)).
  - Round 3 sampled only 1,000 labelled (3,5,5) tables and so missed the 8 residuals there.

- **(5,3,3), sampled.** Two independent 0.2 % parent samples, 374,242 split classes in total.
  - 799 need the LFC enumeration (2.1·10⁻³ of split classes) and 0 are residual.
  - Extrapolation: **≈ 2.0·10⁵ classes up to iso+anti (≈ 4·10⁵ iso)**, against round 3's ≈ 4·10⁵ and the auditor's 4.4·10⁵ (iso).
  - The uncertainty is large, about ±40 %: the two samples gave 1.46·10⁻³ and 2.74·10⁻³ because parent sampling is clustered.
  - The full run will give the exact number.
- **(4,4,4), every 20th split class.** 152,982 classes, of which 5,955 (3.9 %) need the LFC enumeration and 0 are residual. Extrapolation: ≈ 1.2·10⁵ classes up to iso+anti (≈ 2.4·10⁵ iso), against round 3's ≈ 2.3·10⁵.
- **Cost of `lfc3` per split class: measured 0.62 ms in (5,3,3) and 0.68 ms in (4,4,4).** That is about 6× the 0.05–0.1 ms assumed in NOTES §6, probably because P(S) (255×255) is rebuilt for every S. At this cost the full certificate pass over the 99.2 M split classes is **≈ 17 CPU-hours**: about 1.7 h of wall time on 10 cores, or about 8.5 h on 2 cores. It is trivially parallel via `-part`.


## 8. Output format and running the full job

`src/gen8fmt.h` defines the binary stream.
- **Header (32 bytes):** magic `TS3NIL1`, then n, a, s, anti, filter (1 = split only), part, nparts.
- **Records:** one little-endian uint64 per class, code = Σ c[x][y]·s^{x·a+y}.
  - At order 8 the largest code is 3²⁵ < 2⁴⁰, so every code fits.
  - Every record is the lex-min canonical representative.
- **`ts3_expand()`** gives the 8×8 Cayley table in `lfc3.c`'s numbering: 0..a−1 = A, a = zero, a+1.. = values, rest isolated.
- **`src/lfc3_stream.c`** shows how a checker consumes the stream. It `#include`s the unmodified `round3/src/lfc3.c` and runs its `certify()` on each record.

**Full split-class run** (iso + anti; S^op is covered, see §1):

```
for s in "2 3" "3 3" "4 3" "2 4" "3 4" "4 4" "2 5" "3 5"; do set -- $s   # (bash) strata with split classes
  bin/gen8 -n 8 -a $1 -s $2 -out split -o out/split_a$1s$2.bin; done
for r in 0 1 2 3 4 5 6 7; do bin/gen8 -n 8 -a 5 -s 3 -part $r/8 -out split -o out/split_a5s3_p$r.bin; done
# check each file:  bin/brute verify out/split_....bin     (sorted duplicate check; ~100 MB RAM per part)
# stream into a checker without touching disk:  bin/gen8 ... -out split | checker -
```

Strata with s = 2 have no split classes. Every such S is monochromatic (Theorem 6), and the generator confirms 0 split there.

**CPU estimates.** Measured on an M3 Pro core, niced, with a loaded machine.

| step | CPU |
|---|---|
| generate all order-8 classes (counting only) | (5,3): 28.5 min (8 × 214 s); (6,2): 83 s; (4,4): 10 s; rest < 1 s. **≈ 30 CPU-min total**, parallel to any core count via `-part` |
| brute-verify every record | (5,3): ≈ 50 min; (6,2): ≈ 4 min; (4,4): 17 s. **≈ 1 CPU-h** (done once already, §7) |
| write split subset | 99,210,645 records (iso+anti) = 794 MB; generation time as above (split filtering is free) |
| Criterion C + LFC on every split class (current `lfc3`) | ≈ 0.62–0.68 ms/class → **≈ 17 CPU-h** (≈ 9.6·10⁷ × 0.62 ms + 3.1·10⁶ × 0.68 ms) |
| **total full order-8 pipeline** | **≈ 18–19 CPU-h**, dominated by the certificate; generation plus verification is ≈ 1.5 CPU-h |

## 9. Files

- `src/gen8.c`: the generator.
- `src/canon_dfs.h`: the canonicity test.
- `src/gen8fmt.h`: the stream format.
- `src/brute.c`: the independent verifier. Modes: `lib`, `verify`, `dfstest`.
- `src/formula.c`: D–M Theorems 2.2/2.3 and direct Burnside, per stratum.
- `src/lfc3_stream.c`: runs round-3 `lfc3` `certify()` on a stream, for estimates.
- `scripts/run_ord8_stratum.sh`: gen + verify for one stratum.
- `scripts/run_ord8_a5s3_full.sh`: one part of (5,3), all records verified.
- `scripts/run_ord8_a5s3.sh`: one part of (5,3), split stream only, optional file.
- `scripts/sum_parts.py`: sums the parts and compares with the formula.
- `bin/`: build with `cc -O3 -march=native -o bin/X src/X.c` (formula: `-O2`).
- `logs/`: all outputs quoted above.
- `out/le7/`: all classes for strata with a+s ≤ 7, about 5 MB; used for the library comparison.
