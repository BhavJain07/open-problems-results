# Novelty / status check: CFG Problem C5, smallest cube tiled by incomparable boxes (2026-12-06)

**Targets.**
- (a) Is 10 the least n such that the n×n×n cube can be tiled by at least 2 pairwise incomparable integer cuboids? Jepsen gave a 7-piece non-trivial tiling of the 10-cube.
- (b) Which n admit a 9-tile incomparable tiling of the n×n square?

**Most recent statement of open status.** G. M. Georgiou, arXiv:2609.19536 v2 (21 Nov 2026), §5. The PDF is saved in `refs/`. It says:
> "Jepsen [6] … showed that no cube admits a six-piece incomparable tiling, and gave a seven-piece tiling of the 10 × 10 × 10 cube that is non-trivial, meaning that not every piece has the full cube edge among its dimensions. Whether 10 is the smallest cube admitting a non-trivial incomparable tiling appears to be open."

> "Corollary 3 determines the exceptional sizes for k = 7 (exactly n ≤ 33 …) and for k = 8 (exactly n ≤ 26). For k ≥ 9 they remain open."

The paper also says: "We cannot exclude other earlier work, in particular in the recreational-mathematics literature."

**Checks run today:**

| Where | Query | Result |
|---|---|---|
| arXiv abs page, 2609.19536 | — | v2 is current, dated 21 Nov 2026. The paper is 2-D only. It has no 3-D search and no k = 9 result. |
| Web | "smallest cube tiled by pairwise incomparable boxes Jepsen 10 cube" | Only 2609.19536 is relevant. |
| Web | "incomparable boxes tiling cube Grosek Jepsen Mathematics Magazine 1986" | Hits: 2609.19536; R. K. Guy, Amer. Math. Monthly 91 (1984), the source of the question; arXiv:2607.15894 (Lago Gómez, Jul 2026). |
| arXiv:2607.15894 | abstract | Different problem: minimum surface area of k boxes with pairwise *distinct dimension multisets*, not incomparable boxes. Does not address C5(a). |
| GitHub (`gh search repos` / `gh search code`) | "incomparable tiling", "incomparable rectangles", "incomparable cuboids" | No results. |

**Not checked.** Jepsen's original paper, *Math. Mag.* 59 (1986) 283–292, is not open access. Its explicit 10-cube coordinates were not retrieved, so our n = 10 witness is found independently. It is possible that Jepsen or a later recreational source already argued that n ≤ 9 is impossible. Georgiou, who surveyed the literature in Nov 2026, believes this is open.

**Verdict.**
- (a) Open as far as public sources show. No racer was found.
- (b) Explicitly open per Georgiou v2 (Nov 2026).
