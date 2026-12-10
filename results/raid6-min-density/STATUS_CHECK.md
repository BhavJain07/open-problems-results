# Status check: minimum-density RAID-6 codes (checked 2026-12-08)

## Setting and terminology
- **Code:** k data disks, word size w, P = XOR, Q given by w x w binary matrices X_1 = I, X_2, …, X_k.
- **MDS:** every X_i and every X_i + X_j is invertible over GF(2).
- **Minimum density:** the Q block has kw + k − 1 ones (Blaum–Roth bound; Plank counts the whole coding matrix including P, giving 2kw + k − 1). Equivalently X_1 is a permutation and each X_i (i ≥ 2) is a permutation matrix plus one extra 1. WLOG X_1 = I.

## What the literature establishes
| Source | (w, k) covered | Notes |
|---|---|---|
| Blaum & Roth, "On lowest density MDS codes", IEEE Trans. IT 45 (1999) | w + 1 = p prime, k ≤ w (Jerasure / Plank use k ≤ w) | The lower bound and the construction. Our exhaustive data for w = 4, 6 shows k = w + 1 is also attainable when w + 1 is prime; see RESULT.md. |
| Plank, "The RAID-6 Liberation codes", FAST 2008 | w prime, k ≤ w | Construction. |
| Plank, UT-CS-08-611 / 612 (2008); "The RAID-6 Liber8tion code", IJHPCA 2009 / NCA 2008 | w = 8, k ≤ 8 | Pruned exhaustive search. Reports **48** classes for k = 8, up to simultaneous row/column permutation and reordering. Searched only up to k = w = 8. |
| Plank, Buchsbaum & Vander Zanden, "Minimum density RAID-6 codes", ACM TOS 6(4), 2011 | Survey of the above | The abstract (read on Plank's page) says the families are Blaum–Roth, Liberation and the special-purpose Liber8tion code. Full text paywalled (dl.acm.org returned 403). |
| Burke, "Minimal-density, RAID-6 codes: an approach for w = 9", MS thesis, UTK, May 2014 | w = 9 attacked by a parallel exhaustive search | **Outcome unknown.** The abstract says only that the w = 8 approach was extended to w = 9. The PDF (BBurkeFinal.pdf) could not be retrieved: core.ac.uk 403, trace bitstream not exposed, CiteSeerX redirects to the Wayback Machine (blocked for this agent). The thesis is not cited with a w = 9 code anywhere we could find, and Jerasure has no w = 9 minimum-density code. |
| Web / arXiv / GitHub search 2026-12-08 | Nothing newer | No later paper gives minimum-density codes for w = 9, 14, 15, 20, …, and none gives non-existence results. |

## Known vs open before this work
- **Known to exist (k ≤ w):** w prime (Liberation), w + 1 prime (Blaum–Roth), and w = 8 (Liber8tion).
- **Smallest open word sizes:** w = 9 (Burke's outcome unpublished/unknown), then 14, 15, 20, 21, 24–27, 32–35 (w and w + 1 both composite).
- **Maximum k for each w:** not addressed in the literature beyond "k ≤ w achievable" for the families above. No upper bounds on k are stated other than the trivial k ≤ w + 1 (the extra bits must lie in distinct rows). Whether k = w + 1 is possible was not discussed for w = 8.

## Caveat
Because Burke's thesis could not be read, a w = 9 result from 2014 may exist there. Whatever we claim for w = 9 should be phrased as "independently established, with machine-checkable certificates" until someone reads BBurkeFinal.pdf (trace.tennessee.edu/handle/20.500.14382/38697, MD5 e816add68e3638b2da0b4e5b2dcdac8d).
