# Tamura–Shafer (finite case): STATUS (updated 2026-12-03, evening)

**PARTIAL.**
- Settled for all semigroups of order ≤ 7. This is the published result, audited.
- New today, **independently audited, all 7 claims CONFIRMED (audit/AUDIT2.md)**: order 8 for all non-3-nilpotent semigroups (computational); a theorem for a large class of 3-nilpotent semigroups; and an independent per-semigroup certificate for all 3-nilpotent semigroups of order ≤ 7.
- **The 3-nilpotent case in general is NOT proved.** The general finite problem stays open.

## Paper v2 (2026-12-03, evening): written, NOT published
- Title: *The Tamura–Shafer problem for small semigroups: order at most seven, non-3-nilpotent semigroups of order eight, and a class of 3-nilpotent semigroups* (8 pages, amsart).
- Contents: the order ≤ 7 theorem; order 8 for non-3-nilpotent S (Programs A8/B8, controls, run history); Lemmas 5.1–5.5 and Theorems 5.4 and 5.6 with full proofs; the singletons-not-intrinsic example and the census 0, 0, 2, 11, 66; the frame certificate (independent of nauty and of pairwise comparison, but sharing the Smallsemi data and decoding); a trust base section.
- Build: clean (no overfull or underfull boxes, no undefined references or warnings).
- Copies: `paper/main.pdf` = `publish/tamura-shafer.pdf` = `~/Downloads/open-problems-papers/tamura-shafer.pdf` (md5 3baba39d…). `publish/arxiv-tamura-shafer.tar.gz` (main.tex, refs.bib, main.bbl) compiles standalone.
- v1 sources are kept as `paper/main_v1.tex.bak` and `paper/main_v1.pdf.bak`.
- The data-availability line is unchanged from v1. It still points to Zenodo 10.5281/zenodo.24763264 and to `results/tamura-shafer` in the GitHub repo; that folder does not yet contain `nil3/` and `ord8/`. Update both before upload.
- **Not uploaded to Zenodo or arXiv. No git writes.**

## Published (v1.3, Zenodo 10.5281/zenodo.24787885)

**Theorem.** If |S| ≤ 7 and P(S) ≅ P(T), then S ≅ T.

This is proved by two independent programs plus an independent audit. See WRITEUP.md §§1–6 and audit/AUDIT.md.

## New (2026-12-03, afternoon), not audited

**Theory** (`nil3/THEORY.md`, rigorous proofs; every lemma machine-checked on all semigroups of order ≤ 7, 0 failures):

1. **Detection.** P(T) is 3-nilpotent ⟺ T is 3-nilpotent.
2. **One-sided reduction.** For 3-nilpotent S and T: if some isomorphism P(T) → P(S) maps singleton products to singletons, then T ≅ S.
3. **Parity lemma.** A product in P(S) that contains the zero and has ≥ 2 elements can never be the image of a singleton product.
4. **Theorem.** A 3-nilpotent S in which every row and every column of the table has at most one non-zero value (e.g. any S with |S²| ≤ 2) is globally determined, against all T, at every order.
5. **Negative result.** Isomorphisms P(S) → P(T) need not map singletons to singletons, even for 3-nilpotent S.
   - Explicit order-5 and commutative order-6 examples.
   - nauty census: 2 at order 5 and 11 at order 6; 66 at order 7, out of 1,199,990.
   - So no canonical recovery of S from P(S) exists, and the obvious proof strategy is dead.
6. **Frame certificate.** A finite test, run separately for each S, that proves "P(T) ≅ P(S) ⇒ T ≅ S" for all T. All 1,199,990 3-nilpotent semigroups of order 7 (and all of smaller order) pass. This is an independent re-proof of the 3-nilpotent part of the order-7 theorem: no nauty, no pairwise comparison.

**Order 8, non-3-nilpotent** (WRITEUP §8, `ord8/`). If |S| = 8, S is not 3-nilpotent and P(S) ≅ P(T), then S ≅ T.
- The 11,433,105 stored tables plus their opposites give 22,866,210 objects. The 358,586 self-dual pairs are found, leaving exactly 22,507,624 classes, which equals A027851(8) − A383885(8) − 1.
- Program A8 (invariants, exact refinement, colour-seeded nauty) decided its 1,063 residual pairs: 0 isomorphic.
- Program B8 (independent decoder, invariants and exact search, no nauty) decided its 99 residual pairs and also all 1,063 of A8's pairs: 0 isomorphic.
- Positive controls: 300 planted semigroups with 214 expected isomorphic pairs. Both pipelines find exactly those 214.
- Together with Theorem 6, **order 8 is open only for 3-nilpotent semigroups that are not row/column-monochromatic.**

**Correction to the task premise.** Smallsemi 0.7.4 *does* ship order-8 data:
- `data/data8/`: all 11,433,105 non-3-nilpotent semigroups of order 8 up to isomorphism and anti-isomorphism, plus the null semigroup, stored explicitly. The decoded monoid count, 858,977, matches OEIS A058133(8).
- `data/data8-3nil/`: the 3-nilpotent ones, in compressed form.

## Not done
- 3-nilpotent semigroups in general. This is equivalent to showing that every "frame" reconstructs S, and no proof is known.
- Order 8 for 3-nilpotent semigroups outside the row/column-monochromatic class. That is up to 3.66·10⁹ semigroups; the per-S certificate would cost CPU-weeks.
- Lean (only the order ≤ 2 statement exists).
- Paper v2 or addendum: **not written**, because the 3-nilpotent theorem (A) was not proved, as the task specified. Nothing posted, and no git writes.
