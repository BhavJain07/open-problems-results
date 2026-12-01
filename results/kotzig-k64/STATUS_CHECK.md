# Status check: Kotzig's perfect 1-factorisation conjecture, smallest open orders

**Date:** 2026-11-29 (same day as the attempt).

## Sources read
- **Maciosowski, "Two Perfect One-Factorizations of K_92"** (arXiv 2610.20408, 14 Oct 2026).
  - Read in full.
  - Quote: "the orders up to 100 for which the conjecture is open are 64, 66, 70, 76, 78, 88, 92, 96 and 100." The paper then settles 92.
  - Its multiplier-symmetry method (starters in Z_{2t-1} invariant under an "admissible" unit subgroup U) explicitly "says nothing about K_64, since 3 divides 63 and every element of order 3 in Z*_63 is congruent to 1 modulo 3."
  - Its §3 says none of the other eight open orders up to 100 has an admissible U ≠ 1.
- **Pike, "A perfect one-factorisation of K_56"** (arXiv 1810.08734; JCD 2019). Read in full.
  - Method: Wolfe's merge of two Z_27 starters into an even starter of Z_54.
  - Effort: a 1024-core cluster running for about 40 days, about 1.03×10^10 starter pairs × 2^13 high/low choices. Earlier month-long runs failed.
  - Quote: "the smallest complete graph for which it is unknown whether a perfect 1-factorisation exists becomes K_64."
- **Ivanov–Tertitski** (arXiv 2611.01807, 6 Nov 2026). Exhaustive census of K_18 P1Fs with non-trivial automorphisms, plus catalogues for K_20, K_22 and K_24. Nothing near order 64.
  - It restates Ihrig's automorphism theorems (T1–T7), which we use below.
- **Cheng–Sgueglia** (arXiv 2607.09459, Jul 2026). Proves the conjecture holds asymptotically, with (1−o(1))n of the factors pairwise Hamiltonian. It does not settle 64.
- **Web searches (2026-11-29)** for "perfect 1-factorization K_64 / K_66 / K_70", "perfect starter 2026", etc.
  - No construction for any of 64, 66 or 70 was found.
- **Ian Wanless's P1F page** (users.monash.edu.au/~iwanless/data/P1F/newP1F.html). Old (2007) list. No 64.

## Verdict
**K_64 is OPEN** as of 2026-11-29. It is the smallest open order; 66 and 70 are next.

The literature strongly suggests 64 is hard rather than neglected:
- Pike's group (Memorial University) has had the case since 2019.
- Maciosowski, from the same department, settled 92 in Oct 2026 but explicitly could not apply his method to 64.

## Why K_64 is structurally hard (derived here from Ihrig's T1–T4; see WRITEUP.md §2)
- Every automorphism group of a P1F of K_64 has order dividing 63 or 62, or is a subgroup of one of a few groups of those orders.
- In particular |Aut| ≤ 63.
- So no symmetry can reduce the 1953 pair conditions below about 31 orbit conditions.
- By contrast, the K_92 solution used |Aut| = 273 to get down to 15 conditions.
