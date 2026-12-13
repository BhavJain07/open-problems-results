# Erdős #902: STATUS = PARTIAL (restricted-family exhaustive result; f(4) still open in [52, 67])

- Theorem A, certified: no Cayley tournament on any group of odd order 47..65 has S_4. This covers all 16 groups: the 10 cyclic groups plus Z_7^2, Z_11⋊Z_5, Z_19⋊Z_3, Z_3×Z_21, Z_7⋊Z_9 and Z_3×(Z_7⋊Z_3). So QR_67 is a smallest Cayley S_4 tournament.
- Theorem B: QR_67 is the unique S_4 circulant on 67 vertices up to isomorphism (exactly 2 of the 2^33 connection sets work: ±QR).
- Novelty:
  - The cyclic part confirms an unpublished 1996 claim by Fisher (cited in Reid et al. 2004) with certificates. Wilder (2026) had certified n ≤ 45 and n = 49.
  - **Correction (2026-12-12):** the non-cyclic groups and the uniqueness statement are NOT new. ORBSEER deposited both theorems on Zenodo on 2026-10-09 (doi:10.5281/zenodo.23269760), before our run. Our contribution is an independent verification by a different method, with compact certificates (25,139 four-sets) and a separate checker. The draft verification note is in paper/ and has not been submitted.
  - There is no new bound on f(4).
- Failed: multicirculant CEGAR (does not scale, fails the positive control) and simulated annealing (fails the positive control).
- No Lean file: nothing was constructed, and the 2^32-case enumeration is not kernel-checkable.
- An adversarial audit is needed before any outward use.
