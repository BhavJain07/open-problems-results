# Novelty re-check: CRC HD profiles (NICHE_INDUSTRY #1 and #3)

**Date:** 2026-12-06

## Sources checked

**Koopman CRC Zoo, 64-bit page** (users.ece.cmu.edu/~koopman/crc/crc64.html, fetched today):
- **Status:** still "UNDER CONSTRUCTION", last update 11/2019.
- **Entries:** five polynomials only: Jones, CRC-64-ISO, FOP-64, CRC-64-ECMA and CRC-64/6sub8x.
- **NVMe:** the NVMe / Rocksoft polynomial (0xad93d23594c93659 normal; Koopman notation 0xd6c9e91aca649b2c) is **absent**.
- **Open cells, as listed today:**
  - **ECMA:** HD=7,8 ">=32768"; HD=9,10 "?"; HD=11 ">=168"; HD=12–16 "?"; HD=17 ">=60"; HD=18 "?".
  - **Jones:** HD=8 ">=1024"; HD=9,10 "?"; HD=11–16 lower bounds only.

**Koopman "Best CRC Polynomials"** (users.ece.cmu.edu/~koopman/crc/index.html, fetched today):
- **Flagged entries:** the 32-bit entries 0xd419cc15 (HD=5, 65505), 0x9960034c (HD=6, 32738) and 0xf8c9140a (HD=7, 992) are still marked (**): "HD confirmed, but minimum weight selection at maximum length has been approximated".
- **Weight data:** the per-polynomial files c32/0x…_len.txt give example codewords only, not weight counts at maximum length.

**reveng CRC catalogue, CRC-64/NVME entry:**
- **Contents:** the parameters, attributed to the NVM Command Set Spec 1.0d (Dec 2023), plus codeword test vectors.
- **Missing:** no Hamming-distance data.
- **madler/crcany:** its table links CRC-64/NVME to the Koopman page, but shows "–" in the HD column.

**Linux kernel crc64-rocksoft patch threads** (K. Busch, 2022, lore.kernel.org): parameters only, no HD analysis.

**Web search** ("CRC-64/NVME … Hamming distance", "Koopman CRC zoo 64-bit … NVMe rocksoft", "best CRC polynomials 0xd419cc15 …"):
- **NVMe CRC:** nothing on its HD profile.
- **Starred entries:** nothing resolving the ** entries.

**GitHub** (`gh search repos`, `gh search code`):
- **Repo searches with zero results:** "crc64 hamming distance", "koopman crc zoo", "crc nvme hamming distance", "crc64 minimum distance".
- **Code hits** for the Koopman-notation constant: only catalogue tables (crcany, a Wikipedia dump).

**Racer lists:** no CRC items on the AI-racer trackers checked earlier for the scout (see NICHE_INDUSTRY.md).

## Verdict

- **Still open:** no published HD profile exists for the NVMe 64-bit guard CRC. The ECMA and Jones open cells are unchanged since 2019, and the 32-bit (**) cells are unresolved.

## Caveat

- **Book not checked:** Koopman's 2024 book (*Understanding Checksums and Cyclic Redundancy Checks*) could not be checked full-text.
