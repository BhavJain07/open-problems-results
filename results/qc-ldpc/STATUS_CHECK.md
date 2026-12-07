# Novelty check: minimum circulant size for fully connected (J,L) QC-LDPC codes (2026-12-06/07)

Object: N_min(J,L,g) is the smallest circulant size p such that some J x L exponent matrix
(all-ones base matrix, single-edge) has Tanner-graph girth >= g. Existence is not monotone in p, so the
published "minimum" means the smallest such p.

## What is published

| Source | What it gives | Exact (exhaustive)? |
|---|---|---|
| Fossorier, IEEE T-IT 50(8), 2004 | Fossorier's cycle condition; computer-search tables for small (J,L) | search only |
| Karimi and Banihashemi, IEEE T-IT 59(7), 2013 | girth-8 bound (J-1)(L-1)+1 (= 2L-1 for J=3); girth-10 bound | bounds |
| Tasdighi, Banihashemi and Sadeghi, "Efficient search of girth-optimal QC-LDPC codes", IEEE T-IT 62(4), 2016 | exhaustive (claimed) minimum N for (3,n): girth 6 n=4..12, **girth 8 n=4..9**, girth 10 n=4..6 (37, 61, 91), girth 12 n=4,5 (73, 151) | yes (as summarised in arXiv 1709.00825, Sec. I) |
| Tasdighi et al., "Symmetrical constructions for regular girth-8 QC-LDPC codes", IEEE T-Comm 2017 | girth-8 constructions (upper bounds) | no |
| Amirzade and Sadeghi, arXiv 1709.00825 | girth-10 bound N >= C(m,2)·n(n-1)+1 (= 3n(n-1)+1 for m=3); (3,7) g10 at N=145, (3,8) g10 at N=211; disputes the completeness of the 2016 isomorphism-class counts | bound + upper bounds |
| Tasdighi/Amirzade/Sadeghi, arXiv 1803.08141 | trapping-set-constrained girth-8 tables (not plain girth) | n/a |
| Battaglioni et al., arXiv 1804.06454 | heuristic search, compact girth 10/12 | no |
| **Tasdighi and Boutillon (IRS), arXiv 2003.08707, 2020** "Integer Ring Sieve..." Table III | best found N: (3,n) g10 n=7..25 (133, 181, 241, 301, 373, ...), g12 n=4..15; (4,n) g10 n=4..17 (73, 133, 199, 247, 403, ...), (6,n) g8; corrects the m>3 girth-10 lower bound (counterexample (4,7) at 247 < 253) | no (greedy; upper bounds) |
| Ranganathan, Divsalar, Wesel, arXiv 1504.04975 | improved g8 bound under a constraint | bound |
| Smarandache and Mitchell, arXiv 2108.01637 | unifying construction framework | no |
| Xiong, Wang, Ma, Yan, arXiv 2412.02526 (Dec 2024) | (3,L) g8 lower bound p >= sqrt(5L^2-11L+13/2)+1/2; explicit construction at L^2/2+L/2+floor((L-1)/2) | bound + construction |
| Donovan, Rao, Üsküplü, arXiv 2205.00563 (2022) | girth 6 only | n/a |

2025-2026 search (arXiv API title/abstract queries "lifting degree" + girth, "exponent matrix" + girth,
"circulant size" + girth; Semantic Scholar list of papers citing Tasdighi 2016 from 2022 on; web search):
nothing newer gives exact minimum N tables. Citing papers from 2024-26 (girth-8 random constructions with structural
shaping, (3,23) and (3,29) Tanner codes, trapping-set elimination, girth-constrained bipartite graph bounds
arXiv 2506.11268) do not give exact (3,L) or (4,L) minima. No SAT/ILP certification of any cell was found.

Correction to the brief: the brief cites 145/211 for (3,7)/(3,8) at girth 10. The 2020 IRS paper already
improved these to **133** and **181** (lower bounds 127 and 169). Those are the real open windows.

## Open cells chosen

- (3,L) girth 8 for L >= 10: exhaustive minimum not published (Tasdighi 2016 stops at n=9).
- (3,7) girth 10: window [127, 133].
- (3,8) girth 10: window [169, 181] (attempted only if feasible).

Caveat: the 2016 IEEE table itself could not be downloaded (paywalled); the girth-8 values 9, 13, 18, 21, 25, 30
for n=4..9 are what our own exhaustive search reproduces, and they match the values commonly quoted from that paper.

## Addendum: (4,L) girth 8
The best published values come from the following sources. Exhaustive minima for J=4 were not found in any source.
- Tasdighi–Banihashemi–Sadeghi, "Symmetrical constructions for regular girth-8 QC-LDPC codes", IEEE T-Comm 65(1), 2017. This is the HS search, as quoted in arXiv 2404.14962, Table I. Its values are 23, 24, 30, 39 and 48 for L = 5..9.
- arXiv 2404.14962 (2024), Example 4, with values 21 for (4,5) and 29 for (4,7).

These cells were therefore added to the search.
