# Status check: MinT base-2 digital nets (2026-12-06/07)

## Live MinT (fetched over http)

MinT (mint.sbg.ac.at) was fetched over http. The site says: "Last update to the database: 2024-09-05". The raw HTML is in `raw/`; `src/parse_mint.py` parses it.

Table "maximal s depending on m, t", base 2. The columns are:
- **ed:** digital, existence.
- **bd:** digital, bound.
- **cd:** constructive and digital, which equals ed in every cell below.

| (t,m) | ed (lower) | bd (upper) | MinT reason for the upper bound |
|---|---|---|---|
| (3,8) | 10 | 11 | digital (3,8,12): m-reduction to (3,7,12), then the embedded OA is the dual of a [12,5,5] code, killed by the Fontaine–Peterson bound |
| (3,9) | 9 | 10 | arbitrary (3,9,11): generalized Rao bound |
| (3,10) | 7 | 9 | OOA LP bound kills (3,10,10) |
| (3,11)…(3,15) | 7 | 8 | OOA LP bound at (3,11,9), plus m-reduction |
| (6,10) | 32 | 33 | [34,24,5] code bound ("BoV") |

- **Lower-bound sources:** the (3,8,10) net is a "linear code embedding found in a computer search". (3,9,9) is a shift-net. (3,10..15,7) is Niederreiter–Xing.
- **Size of the gap list:** 236 cells in total have ed ≠ bd for t ≤ 17 and m ≤ 30. The list is printed by the parser snippet in this directory's history.
- **Cross-check against the brief:** the gap values match the brief exactly.

## Novelty

- **Web and arXiv search:** searches for these specific parameter sets, and for exhaustive classification or non-existence results on binary digital nets with t=3, returned nothing.
- **Related work found:**
  - Trinker 2011 (DCC): LP bounds with higher-degree polynomials.
  - Edel–Bierbrauer: BCH families.
  - Clayman et al.: older net tables.
  - None of these closes these cells, and MinT (which tracks the literature) still lists them as open.
- **What this rests on:** MinT has not been updated since 2024-09. No newer paper was found that claims (3,8) = 10 or (3,9) = 9.
