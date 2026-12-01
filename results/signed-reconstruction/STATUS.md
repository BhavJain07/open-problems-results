SOLVED (case n = 8): every signed graph on 8 vertices is switching-reconstructible — answers Bondy–Mercier 2011; audited CONFIRMED 2026-11-30 (independent full recomputation). General question (n ≥ 12, 4|n) open.

**Date:** 2026-11-30.

**Question:** arXiv 2611.13901, Bondy–Mercier 2011. Are there non-reconstructible signed graphs (sign-preserving isomorphism, switching deck) on more than 4 vertices?

## What is new

1. **Every signed graph on 8 vertices is reconstructible** (exhaustive computer search).
   - This answers Bondy–Mercier's 8-vertex question in the negative.
   - It refutes Tan's (2023) unsupported claim of 8-vertex examples, for the paper's notion.
   - With Prop. 2.3 of the paper, every signed graph on 5 to 11 vertices is reconstructible. Any counterexample has n ≥ 12 with 4 | n.
2. **The weak-isomorphism variant fails on 8 vertices.** Here isomorphism may also swap all signs. There are 7,085 non-reconstructible weak classes on 8 vertices and none on 5 to 7. An explicit pair on 2C₄ is proved in Lean.
3. **Targeted n = 12 search: no examples** among 3,920 symmetric underlying graphs.
   - The families are circulants, Cayley graphs of order-12 groups, circulants plus extra vertices, unions and joins, and products.
   - 2,081 graphs were analysed completely, using Tan's Thm 5.17 as a filter.
   - 1,663 graphs were only sampled (time-capped), and 176 were skipped (|Aut| > 10⁵).
   - This is evidence only.

## Certification

- **n = 8 negative.**
  - Two independent C implementations (`src/search.c`, `src/verify.c`) agree.
  - Enumeration counts match OEIS A000088, A007127 and A004102 at every n ≤ 8.
  - n = 4 reproduces the paper's "exactly 5 reconstructible".
  - First-principles brute force (`src/bruteforce_small.py`) agrees for n = 4 and 5.
  - Not formalised in Lean: the search covers 5.9·10⁸ graphs, which is out of reach for `decide`.
- **Lean** (`formal/Formal/SignedRecon/`). `Defs.lean` gives faithful definitions. `Examples.lean` proves the paper's Fig. 1 pair non-reconstructible and proves the weak 8-vertex pair. Standard axioms only; `decide +kernel`; no `native_decide`; both files build.

## Not achieved

- No full solution of the open question. A YES answer needs n ≥ 12; a NO answer would include Stanley's conjecture.
- No Lean proof of the n = 8 theorem.

## Next steps (if continued)

1. At n = 12, enumerate switching classes with stabiliser of order ≥ 16 more cleverly: subgroup-by-subgroup, using GAP/nauty for the graphs with large automorphism groups.
2. Look for a group-theoretic construction. The AFTD group-level near-misses (C₈ on 8 points; a C₆-orbit plus 2 fixed points) suggest what is needed: affine actions with a nontrivial cocycle that kill the reflections.
3. Before any outreach, audit the n = 8 computation independently (for example with nauty-based canonical forms).
