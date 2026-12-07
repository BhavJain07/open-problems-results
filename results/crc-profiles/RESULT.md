# Exact HD profiles of deployed 64-bit CRCs, and the 32-bit "(**)" Best-CRC cells

**Date:** 2026-12-07
**Code:** `src/`
**Raw outputs:** `runs/`
**Novelty check:** `STATUS_CHECK.md`

## Conventions

The conventions follow Koopman's CRC Zoo:
- **Polynomials:** given in Koopman implicit+1 notation; the normal form is in parentheses.
- **Length:** means **dataword length in bits**. The codeword is the dataword plus the CRC width.
- **HD=d cell:** the largest dataword length at which every error of weight < d is detected.
- **Witness:** the boundary of each cell. It is an undetected error pattern of weight d−1 whose span is exactly (boundary + 1 + width) bits. Positions are bit indices in the codeword polynomial c(x) = Σ x^p, and g(x) divides c(x).
- **Witness checks:** every witness was checked by `src/verify.py`. It uses plain Python big-integer polynomial arithmetic: square-and-multiply mod g, plus full long division for spans under 20000 bits. It shares no code with the search programs. All 25 witnesses pass (`runs/witness_check.txt`).

## 1. 64-bit CRCs: Zoo-style profiles

**Legend:**
- **Bold** = new value (the cell was missing, "?", or ">=" in the Zoo).
- "=Zoo" = recomputed here and identical to the Zoo.
- "Zoo" = taken from the Zoo, with the witness re-verified but minimality not re-searched.
- A value in [lo, hi] is a proved interval: lo comes from an exhaustive search, and hi from a verified witness.

### NVMe 64-bit guard CRC ("CRC-64/NVME", Rocksoft)

**0xd6c9e91aca649b2c (0xad93d23594c93659)**, primitive, so no odd/even restriction applies.

| HD | Max dataword length (bits) | How established | Witness (codeword bit positions) |
|---|---|---|---|
| 3 | **18446744073709551551** | g is primitive, so ord(x) = 2^64−1 | 0, 18446744073709551615 |
| 4 | **[1199999936, 19052264108]** | weight-3 Zech scan: exhaustive for span ≤ 1.2·10^9 | 0, 19028710549, 19052264172 |
| 5 | **3838716** | exhaustive (Zech near-collision, N = 2·10^7) | 0, 1188938, 1422297, 3838780 |
| 6 | **142570** | exhaustive (meet in the middle, N = 200000) | 0, 7485, 44519, 133025, 142634 |
| 7 | **12998** | exhaustive (Zech near-collision, N = 26000) | 0, 3875, 6346, 6625, 12686, 13062 |
| 8 | **4434** | exhaustive (meet in the middle, N = 6000) | 0, 153, 355, 727, 1750, 3925, 4498 |
| 9 | **≤ 2629** | witness only | 0, 636, 712, 817, 1023, 1642, 2138, 2693 |

**HD the NVMe guard guarantees at its logical block sizes** (codeword = 8·B + 64 bits):

| Block | 512 B (also 512+8 B) | 4 KiB (also 4096+8 B) | 16 KiB | 64 KiB |
|---|---|---|---|---|
| **HD** | **8** | **6** | **6** | **5** |

**Why each block size gets its HD:**
- **512 B:** no weight ≤ 7 error goes undetected below 4499 bits. The weight-8 witness of span 2693 makes HD exactly 8.
- **4 KiB:** weight-6 witness at 13062; no weight ≤ 5 error goes undetected below 142635 bits.
- **16 KiB:** the codeword is 131136 bits, which is below 142635.
- **64 KiB:** weight-5 witness; no weight ≤ 4 error goes undetected below 3838781 bits.

**Largest blocks with a given HD:**

| HD | Largest dataword |
|---|---|
| ≥ 6 | 142570 bits (17821 bytes) |
| ≥ 7 | 12998 bits (1624 bytes) |
| ≥ 8 | 4434 bits (554 bytes) |

### CRC-64-Jones (Redis)

**0xd6c9e91aca649ad4 (0xad93d23594c935a9)**, primitive.

| HD | Max length | Status | Witness |
|---|---|---|---|
| 3 | 18446744073709551551 | =Zoo (primitive) | 0, 18446744073709551615 |
| 4 | 12296205748 | Zoo; witness found here with one discrete log | 0, 11773565661, 12296205812 |
| 5 | 1626758 | =Zoo (exhaustive) | 0, 449287, 761589, 1626822 |
| 6 | 76349 | =Zoo (exhaustive) | 0, 26422, 31764, 71596, 76413 |
| 7 | 20947 | =Zoo (exhaustive) | 0, 1420, 10812, 13775, 15075, 21011 |
| 8 | **4938** (Zoo: ">=1024") | exhaustive (meet in the middle, N = 6000) | 0, 1956, 2380, 2654, 4647, 4800, 5002 |
| 9 | **≤ 3748** (Zoo: "?") | witness only | 0, 1180, 1355, 1580, 2168, 2663, 3449, 3812 |

### CRC-64-ECMA-182 (XZ, Go)

**0xa17870f5d4f51b49 (0x42f0e1eba9ea3693)**:
- **Factorisation:** (x+1)²·f15·f15·f15·f17.
- **Consequence:** every odd-weight error is detected, so HD(2k+1) = HD(2k+2).

| HD | Max length | Status | Witness |
|---|---|---|---|
| 3, 4 | 8589606850 | =Zoo; ord(x) = lcm(2, 32767, 131071) = 8589606914 | 0, 8589606914 |
| 5, 6 | 126701 | =Zoo (exhaustive, N = 130000) | 0, 28464, 32767, 126765 |
| 7, 8 | ≥ 32768 (Zoo) | not computed here (estimated at ≥ 10^13 operations) | — |
| 9, 10 | **≤ 2177** (Zoo: "?") | witness only | 0, 579, 971, 1109, 1392, 2116, 2120, 2241 |

**Comparison at the NVMe block sizes** (HD at 512 B / 4 KiB / 16 KiB / 64 KiB):

| CRC | 512 B | 4 KiB | 16 KiB | 64 KiB | Note |
|---|---|---|---|---|---|
| NVMe | 8 | 6 | 6 | 5 | |
| Jones | 8 | 6 | 5 | 5 | |
| ECMA | 8 | 8 | 4 | 4 | ECMA's 4 KiB value relies on the Zoo bound for weight 6 (≥ 32768) |

So the NVMe polynomial is strictly better than Jones at 16 KiB, and better than ECMA from 16 KiB up.

## 2. Validation against known Zoo entries (all exact matches)

| Polynomial | Cells reproduced |
|---|---|
| CRC-32, 0x82608edb | HD4 91607, HD5 2974, HD6 268, HD7 171, HD8 91, HD9 57, HD10 34, HD11 21 |
| CRC-32C, 0x8f6e37a0 | HD5/6 5243, HD7/8 177, HD9/10 47, HD11/12 20, HD13/14 8 |
| 0xba0dc66b | HD5/6 16360, HD7/8 152, HD9/10 18, HD11/12 16, HD13/14 4 |
| 0x9960034c | HD7/8 193, HD9/10 31, HD11/12 17 |
| 0xf8c9140a | HD9/10 66 |
| Jones | HD5 1626758 (Zech), HD6 76349 (meet in the middle), HD7 20947 (Zech) |
| ECMA | HD3/4 8589606850 (order), HD5/6 126701 (meet in the middle) |

**Engine checks:**
- **MacWilliams engines (`macw`, `macwgen`):** they match a brute-force dynamic-programming weight count on four random codes, with (x+1)^e·f for e = 0, 1, 2.
- **Cross-check:** the two engines give identical dual histograms for 0x9960034c at n = 2000 (`runs/macw/crosscheck.txt`).

## 3. Koopman "Best CRC" 32-bit cells marked (**)

### Metric

The metric is HW, the exact number of undetected errors of weight HD at the maximum length. It is computed with the MacWilliams identity from the complete weight histogram of the 2^32-word dual code. All arithmetic is exact, using big integers.

| Cell | Listed polynomial | Its exact HW at max length | Best within its algebraic family | Verdict |
|---|---|---|---|---|
| HD=5, len 65505 (n = 65537) | 0xd419cc15 | A5 = 2,345,705,022,664 | 0xd419cc15 is irreducible of order 65537 (Zetterberg type). All 2048 such polynomials give equivalent codes at n = 65537 (multipliers act transitively on the cyclotomic cosets mod 65537), so they all have this same HW. Checked numerically on 0x853ffe50: identical A5, A6 and A7. | **Confirmed best (tie) within the order-65537 class** |
| HD=6, len 32738 (n = 32770) | 0x9960034c | A6 = 800,656,417,066,280 (rank 501 of 660) | **0xf88c188f** ((x+1)²·f30, f30 = 0x6507f053): A6 = **800,655,276,526,296**. All 660 polynomials (x+1)²·f30 with ord(f30) = 32769 were computed: every one reaches 32738, and A6 ranges from 800,655,276,526,296 to 800,657,256,279,900. | **Replace within the family:** 0xf88c188f has 1,140,539,984 fewer undetected 6-bit errors (−1.4·10^-6 relative). Trade-off: its HD=7/8 length is 128, versus 193 for 0x9960034c. |
| HD=7 and 8, len 992 (n = 1024) | 0xf8c9140a | A8 = 13,975,287,721 (A7 = 0; rank 56 of 90 classes) | **0xbbeeadb1** (reciprocal 0xc6dabbee): A8 = **13,674,778,366** | **Replace within the family:** 2.15% fewer undetected 8-bit errors, at the same length 992 (witness 0, 1, 1023, 1024). Trade-off: its HD=9 length is 21, versus 66. |

**How the HD=7/8 family was searched:**
- **Exhaustive filter:** `fam` filtered all 156,849 polynomials (x+1)²·f10·f10'·f10'' (three distinct degree-10 irreducibles). It checked for no codeword of weight 2, 4 or 6 below 1024 bits.
- **Survivors:** 180 polynomials, forming 90 reciprocal pairs.
- **Counting:** HW was then computed exactly for each of the 90 classes.

### Scope caveat (important)

- **What is exact:** the "best" choice in each row is exact within the stated algebraic family.
- **What is not covered:** I did not re-run Koopman's exhaustive search over all 2^31 generators, so a polynomial of a different factorisation type that reaches the same maximum length is not excluded. Koopman reports the maximum lengths themselves as confirmed.
- **What to send Koopman:** the HD=6 and HD=7/8 replacements are concrete, checkable improvements over the listed polynomials under his own HW criterion. The HD=5 entry is confirmed, because every polynomial of its class ties.

## 4. Method (in `src/`)

**`crcsearch.c`** (any width ≤ 64):
- **Search:** meet in the middle on residues r_i = x^i mod g. It solves 1 + Σ_{s} r_{a_i} = Σ_{t} r_{b_j}, with s + t = w − 1 and every position < N.
- **Bucketing:** both sides are split into 2^k buckets by the low bits of the residue sum. Linearity lets each bucket's tuples be generated directly, with the last one or two elements drawn from a precomputed list of singles or pairs grouped by low bits.
- **Pruning:** a hit is kept only if its span can beat the best found so far.
- **Result:** exhaustive for weight w and span < N.
- **`-B`:** gives partial runs that only produce witnesses.

**`zech.c`** (primitive 64-bit g):
- **Discrete logs:** in GF(2^64) by Pohlig–Hellman, since 2^64−1 = 3·5·17·257·641·65537·6700417. Multiplication uses ARM PMULL with Barrett reduction.
- **Weight 3:** z = log(1 + x^k) gives the codewords {0, k, z} and {0, −z, k − z}. A scan up to k ≤ K is exhaustive for span ≤ 2K.
- **Even weight 2h:** P_X = x^c·P_Y becomes a near-collision of logs, log P_X − log P_Y = c ∈ [1, N). The logs of all h-sets of span ≤ N/2 are sorted, and all h-sets of span < N are streamed against them. Some split of a minimum-span codeword always has one half of span ≤ (D−1)/2.
- **Cost:** C(N, h−1) logs instead of C(N, h) lookups. This is what made weight 4 at 2·10^7 bits and weight 6 at 26000 bits feasible.

**`macw.c`** (g = (x+1)^e·f, f irreducible):
- **Dual sequences:** dual codewords are LFSR sequences, grouped into shift orbits of period ord(x).
- **Window weights:** all window weights of an orbit come from prefix sums, so the cost is O(2^deg) per (polynomial, length).
- **Bit-reversal:** the period-2 component for (x+1)² is handled exactly.

**`macwgen.c`:** brute-force dual histogram for any width-32 generator, using two 2^16 half-tables. It takes about 8 s at n = 1024.

**`macw.py`:** exact MacWilliams transform with big integers.

**`fam.c`:** exhaustive filter for HD ≥ 8 at a given length.

**`verify.py`:** independent witness checker.

## 5. Not done (each would need more than about 1 hour on 2 cores)

| Cell | What is missing | Estimated cost |
|---|---|---|
| NVMe HD=4 exact | Zech scan to k ≈ 9.5·10^9 | about 3 h |
| NVMe / Jones HD=9 exact | exhaustive weight 8 below about 2700 / 3800 bits | about 10^12 operations |
| ECMA HD=7/8 | exhaustive weight 6 beyond 32768 bits; the ring is not a field, so Zech does not apply directly | about 10^13 operations |
| HD ≥ 10 cells | only lower and upper bounds are known | — |
