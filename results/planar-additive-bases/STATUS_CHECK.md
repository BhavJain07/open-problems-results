# Status check: minimum planar additive bases (NICHE_REALWORLD #3)

Checked 2026-12-06. Verdict: **open beyond what is listed below**. One correction to the brief: the published frontier for squares is s = 13, not 11.

## What is already known (do not claim)

| Source | What it settles |
|---|---|
| Kohonen, Koivunen, Rajamäki, "Planar additive bases for rectangles", J. Integer Seq. 21 (2018), Art. 18.9.8 (arXiv 1711.08812). Copy in `dl/raj.pdf`, text in `dl/raj.txt`. | **Table 1, squares:** k(s,s) for s ≤ 13: 1,3,4,7,8,11,12,14,16,19,20,23,24,26. The s = 13 value comes from exhaustive search ("no solutions with 25 elements"). The arXiv v1 abstract says only "up to 11"; the journal version adds s = 12, 13. **Table 2, rectangles:** k(sx,sy) for all sy ≤ sx ≤ 11. **Tables 3–5, restricted case** (A ⊆ [0,sx/2]×[0,sy/2]): squares to s = 46, rectangles to 26, sy = 2 to sx = 120. |
| OEIS A295771 (squares; a(12), a(13) added by J. Kohonen, Dec 2018), A306608 (rectangle table; its data covers only x+y ≤ 11), A295774 (restricted). Copies in `dl/`. | Nothing beyond the paper. |
| Semantic Scholar: the 5 papers citing 1711.08812 | 1803.02219 and the 2018 sparse rectangular array paper (both by the same group, on array design); 1912.00551 (hybrid beamforming); a 2025 OJSP Cramér–Rao array-design paper; 2601.15126 (the same group's book chapter, Jan 2026). **None gives new minimal planar bases.** |
| Web search ("planar additive bases", hexagonal / Eisenstein additive basis, A2-lattice sum co-array) | Only the paper and its mirrors. The coprime sensing papers over Eisenstein integers (arXiv 1808.07505/07511) give hole-free hexagonal co-array designs from CRT. They contain no minimality results and no additive-basis tables. |
| OEIS full-text search: "planar additive basis", "hexagonal additive basis"; the height-1 rectangle sequence 3,4,5,5,6,6,7,7,8,8,9,9,9,9,10,… | Only the three KKR sequences. The height-1 sequence is not in OEIS. Nothing hexagonal. |
| GitHub | The brief reports that GitHub has nothing on planar additive bases. Not re-checked today. |

## What is open (targets for this run)

- k(s,s) for s ≥ 14.
- k(sx,sy) for sx ≥ 12, every sy ≥ 1 (sy = 0 is the 1-D postage-stamp problem, OEIS A001212).
- Every hexagonal (triangular-lattice) version: the paper names it only as future work.
- KKR's question: can efficiency (s+1)²/k² exceed 1/4 asymptotically? Rectangles: open. Hexagons: see RESULT.md.

## Correction to the brief's mechanism

- **Forced points.** The brief says the corners (sx,0), (0,sy), (sx,sy) are forced into A. They are not. The boundary basis omits them, because for example (sx,0) = (sx/2,0) + (sx/2,0). The only points forced in general are (0,0), (1,0) and (0,1); each has a unique decomposition in Z²≥0.
- **Symmetry group.** The full dihedral group of the grid is **not** a symmetry of the sum problem. A reflection x ↦ s−x sends A+A ⊇ R to sums covering [s,2s]. The only valid symmetry is transposition (x,y) ↦ (y,x), and only for squares. This matches KKR's counts, e.g. m_u(9) = (3531 + 53)/2. For centred hexagonal targets the full D6 *is* valid, because it acts linearly and fixes the target.
