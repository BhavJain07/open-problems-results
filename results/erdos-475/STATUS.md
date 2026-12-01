# Erdős #475: STATUS = PARTIAL (independent re-verification of the p ≤ 41 frontier; not new)

- **Open?** Yes, in the finite sense. Every published proof (PhSa26 + BBKMM + BeKr/CoDe + MuPo; also the
  Kuang–Wang and Nguyen–Tran–Vu abelian-group papers from Oct 2026) needs p (or |S|) larger than an
  ineffective constant. The NTV abstract says "full generality", but its Theorem 1.5 is for |S| ≥ C. No
  source settles all primes.
- **Published small cases:** t ≤ 20 in every abelian group (arXiv:2603.20961); t ≥ p−3 (HOS19); cyclic groups
  of order ≤ 25 (CMPP18). So p ≤ 23 is done in the literature.
- **Prior unrefereed computation:** J. Wilder's GitHub (Sep 2026).
  - Full certificates for p = 29 and 31.
  - A claimed full computation for p = 37 and 41, with only 1,345 witnesses stored.
- **Our result:** every A ⊆ Z_p\{0} has a valid ordering, and in fact a strong one (proper partial sums
  nonzero), for all primes p ≤ 41.
  - Two independent programs, with orbit accounting checked against C(p−1, t) on every (p, t) line.
  - Explicit per-orbit certificates for p = 29 and 31, checked by an independent Python checker
    (COVER_OK).
  - For p = 37 and 41 there are hard-instance and sample certificates only, because full certificates do
    not fit on disk.
  - p = 41, t = 21..28 was fully enumerated by solve.c only. The second checker covered a 1/17 job-sample
    of those sizes.
- **Lean:** `formal/Formal/Erdos/E475.lean`, `graham_small` for primes p ≤ 11, via `decide +kernel`. Axioms:
  propext, Classical.choice, Quot.sound.
- **Novelty:** low. This independently confirms Wilder's claimed p ≤ 41, with more certificate coverage for
  p = 37 and 41 (the hardest instances). It does not extend the frontier. Next step: p = 43, t = 21..26
  (about 10 h at 3 threads).
- See WRITEUP.md.
