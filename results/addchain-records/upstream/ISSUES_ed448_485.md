# Draft upstream issues: Ed448 scalar inversion, 485-operation chain (NOT POSTED)

Drafted 2026-12-12. Nothing has been posted. Both are optional and low-key. Credit goes to VerifyHash, who found the chain; our own 498 chain is not mentioned because it is longer and no longer useful.

Facts checked on 2026-12-12:
- Chain: VerifyHash, `https://github.com/verifyhash/ed448-scalar-inv-485` (MIT licence), Zenodo doi:10.5281/zenodo.25074433, listed on Neill Clift's record page https://additionchains.com/LargeChains.html. Length 485 = 439 squarings + 46 multiplications, computes x^(q-2) for the Ed448 group order q = 2^446 - 13818066809895115352007386748515426880336692474882178609894547503885. Replayed independently with exact integers (`../audit_scripts/check_verifyhash_ed448_485.py`).
- libtorsion `src/fields/scalar.h`, `q448_sc_invert` at commit 64eb3cb7: 443 S + 64 M = 507.
- libdecaf (SourceForge ed448goldilocks) `src/per_curve/scalar.tmpl.c`, `scalar_invert` at commit 41f5d283: 3-bit sliding window, simulated exactly as 443 S + 108 M = 551.

---

## 1. libtorsion (GitHub issue at https://github.com/bcoin-org/libtorsion/issues/new)

**Title:** Shorter addition chain available for Ed448 scalar inversion (q448_sc_invert: 507 -> 485 operations)

**Body:**

Hi, this is a small optional performance note, not a bug.

`q448_sc_invert` in `src/fields/scalar.h` computes x^(q-2) mod q for the Ed448 group order using an addition chain of 507 operations (443 squarings + 64 multiplications, counted at commit 64eb3cb7).

VerifyHash published a 485-operation chain for exactly this exponent on 10 December 2026 (439 squarings + 46 multiplications):
- repository (MIT): https://github.com/verifyhash/ed448-scalar-inv-485
- archive: https://doi.org/10.5281/zenodo.25074433
- listed on Neill Clift's addition-chain records page: https://additionchains.com/LargeChains.html

It uses 4 fewer squarings and 18 fewer multiplications, so it is cheaper for any squaring/multiplication cost ratio, and it remains a fixed sequence, so constant-time behaviour is unchanged. I replayed the chain with exact integers and it ends at q-2 with the stated counts.

If you are interested, swapping it in would make Ed448 scalar inversion roughly 4-5 % cheaper. All credit for the chain goes to VerifyHash. Thanks for libtorsion.

---

## 2. libdecaf / Ed448-Goldilocks (SourceForge ticket at https://sourceforge.net/p/ed448goldilocks/tickets/ ; needs a SourceForge account; optional cc by email to Mike Hamburg only if a confirmed address is found)

**Title:** Fixed addition chain for scalar inversion (485 operations vs ~551 for the sliding window)

**Body:**

Hi, an optional performance note, not a bug.

`scalar_invert` in `src/per_curve/scalar.tmpl.c` computes x^(q-2) for the Ed448 group order with a 3-bit sliding window. By exact simulation at commit 41f5d283 this costs 443 squarings + 108 multiplications = 551 Montgomery operations.

A fixed addition chain of 485 operations (439 squarings + 46 multiplications) for exactly this exponent was published by VerifyHash on 10 December 2026:
- repository (MIT): https://github.com/verifyhash/ed448-scalar-inv-485
- archive: https://doi.org/10.5281/zenodo.25074433
- listed at https://additionchains.com/LargeChains.html

That is 62 fewer multiplications (about 12 % fewer operations), with a fixed, data-independent operation sequence. I replayed it with exact integers and it ends at q-2 with the stated counts. For comparison, libtorsion currently uses a 507-operation chain for the same exponent.

All credit for the chain goes to VerifyHash. Thanks for maintaining libdecaf.
