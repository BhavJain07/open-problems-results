# Supplement to "Every semigroup of order at most eight is determined by its power semigroup"

This file holds the run histories, timings, review reports and version history that were moved out of the paper. None of it is needed for the proof. Paths are relative to `results/tamura-shafer/` in the public repository (`open-problems/tamura-shafer/` in the working repository).

## 1. Non-3-nilpotent semigroups of order 8 (paper, Section 7): run history of Program A8

- The first run of A8's exact stage used `nauty` without the seeded partition. It was too slow and was aborted.
- The second run was stopped by a time limit after 100,000 of the 359,645 groups (296 pairs decided, none isomorphic).
- The third run decided the remaining groups and took the first 296 decisions from the logged second run. Those 296 pairs are also covered by Program B8.
- The total computation took about 7 CPU-hours. Logs: `ord8/logs`.

## 2. 3-nilpotent semigroups of order 8 (paper, Section 8): run times

All runs used a single laptop shared with unrelated jobs, at low priority.

- Generating all 1,831,687,022 classes took about 30 CPU-minutes. Brute-force verification of every record took about one CPU-hour (`round3/gen8/logs`).
- The certification run started at 02:06 and ended at 08:11 on 5 December 2026, with four jobs at a time (`round3/run8/run_all8.sh`, logs in `round3/run8/logs`). Each job generated its stratum or part twice, once for each certifier. The small strata had been run separately just before, in seconds. Generating one (5,3,3) part took about 155 CPU-seconds.
- `tscert` used 4,344 CPU-seconds in total, about 41 µs per class in (5,3,3) and 73 µs per class in (4,4,4), by its own timer.
- `lfc3` rebuilds the full table of P(S) for each class and was much slower. Its jobs took about 2 h 40 min of wall-clock time per (5,3,3) part and 48 minutes for (4,4,4). Its CPU time was not recorded separately; a sample-based estimate is about 17 CPU-hours in total.
- Duplicate check of the 96,102,560 split codes of (5,3,3): `round3/dupcheck/dup_a5s3.txt` (total = distinct = 96,102,560). Sanity-mode runs of `tscert`: `round3/dupcheck/sanity_a4s4.txt`, `round3/dupcheck/sanity_a5s3_p0.txt` (0 failures).
- Commutative residual (code 767590464): `round3/open8` (`mk.c` decodes the record, `check_comm.c` checks commutativity, `nauty_log.txt` has the corroborating canonical-form check).

## 3. Review reports (AI-assisted, separate sessions; not human refereeing)

- Order ≤ 7 computation, second decoder and power-semigroup check: `audit/AUDIT.md`.
- 3-nilpotent theory, frame certificate and the non-3-nilpotent order-8 computation: `audit/AUDIT2.md`.
- Line-by-line check of the proofs of Section 6 (localisation and the support-twin theorem), the instrumented run of `lfc3` at orders 5–7, and the re-implementation of Criterion C: `round3/AUDIT_R3.md` (scripts in `round3/audit_r3`).
- Check of all proofs of the current version, own decoder/certifier/I₀, sample agreement with `tscert` (about 26,000 classes): `paper/AUDIT_V3.md` (scripts in `round3/audit_v3_scripts`).
- Recheck of the 18 classes settled by I₀: `paper/v3_support/pinv0.py`.

## 4. Changes from earlier versions (Zenodo, all versions: concept doi:10.5281/zenodo.24787883)

Versions 1 (doi:10.5281/zenodo.24787885) and 2 (doi:10.5281/zenodo.24801639) covered orders ≤ 7, and version 2 also the non-3-nilpotent semigroups of order 8. Version 3 (doi:10.5281/zenodo.24867228, 5 December 2026) added order 8 in full. Changes in version 3 relative to version 2:

- New main result: every semigroup of order at most 8 is globally determined. Title, abstract and introduction updated; the statements that order 8 remains open were removed.
- New section valid at every order: z-free colours are intrinsic; the support shadow and localisation; the support-twin theorem (strictly contains the monomial theorem); Criterion C and the localised frame certificate.
- New section on the 3-nilpotent semigroups of order 8: the generator and its validation, the two certifiers, the counts by stratum, the 19 residual classes.
- Lemma 2.1(4) is new. It justifies using one representative per class up to isomorphism and anti-isomorphism.
- Counting conventions made explicit: counts of 3-nilpotent semigroups include the null semigroup; OEIS A383885 and A383886 exclude it. The order-8 totals are reconciled in a remark.
- **Correction.** The abstract of version 2 said the 22,507,624 non-3-nilpotent semigroups of order 8 (up to isomorphism) were "stored explicitly". In fact Smallsemi stores 11,433,105 of them, one per class up to isomorphism and anti-isomorphism; the others are their opposites.
- The order ≤ 7 theorem, the order-8 non-3-nilpotent theorem, the monomial and frame theorems, the example showing singletons are not intrinsic, and the order ≤ 7 computations are unchanged.
- After the review `paper/AUDIT_V3.md` of the first draft: the role of AI assistance in the second implementations and the reviews is stated plainly; the guards against wrong rejection and the duplicate check of the (5,3,3) split codes were added; several statements were made more precise.

Changes in the arXiv version (December 2026) relative to Zenodo version 3, following an outside reader's comments; no mathematical content changed:

- run histories, timings, file names of review reports and this change list were moved here from the paper; the data-availability statement now points to the repository snapshot that contains the order-8 computation.

Changes in the version of 18 December 2026; no mathematical content changed:

- Abstract and introduction: the finite problem has been answered in the negative by Li, Tringali and Wang (preprint hexagon:2612.03696v1), with two 3-nilpotent semigroups of order 93. The main theorem is now stated as: every semigroup of order at most 8 is globally determined, so a smallest counterexample has order between 9 and 93.
- Kleitman–Rothschild–Spencer (1976): the paper now says that their argument has a gap and is regarded as incomplete (Dolinka–FitzGerald–Mitchell, Semigroup Forum 112 (2026)). It was cited only as motivation; no part of the proof uses it.
- References updated: Tringali (Springer Proc. Math. Stat. 477, 2025) and Yu–Zhao (Comm. Algebra, 2026) are now cited in their published form; the Tamura (1987) entry now has the editors and DOI; Liu–Tringali (arXiv:2610.29525) has its new title.
