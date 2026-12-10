# Novelty / status check: certified 3-D maximin LHDs, n >= 16 (2026-12-06)

**Target.** Prove the optimal minimum pairwise distance of Latin hypercube designs for k = 3, n >= 16.
- **Main metric:** squared L2.
- **Also:** L1, L-infinity, and k = 4 if cheap.

**Last exact result found.** van Dam, Husslage, den Hertog, Melissen, "Maximin Latin hypercube designs in two dimensions", *Oper. Res.* 55 (2007). For k = 3, Husslage–Rennen–van Dam–den Hertog, *Optim. Eng.* 12 (2011), state:
> "the three-dimensional designs of up to 15 points have been verified to be optimal (van Dam et al. 2009)"

The method was branch and bound.

**Checks run today:**

| Where | Query | Result |
|---|---|---|
| Web (2 searches) | "optimal maximin Latin hypercube design three-dimensional proof SAT n=16"; "exact maximin Latin hypercube designs branch and bound 2025 2026 arXiv certified optimal" | No SAT/CP/exact work for k = 3, n >= 16. Recent work is constructive (Wang–Xiao–Xu 2018, L1 from good lattice points), IP over restricted candidate columns (Vazquez–Xu, *Stat. Sinica* 34, 2024), or heuristic (LHD R package, R Journal 2025-033; SA papers arXiv 1608.07225, 1307.6835). |
| GitHub `gh search repos` | "maximin latin hypercube", "maximin LHD", "latin hypercube SAT" | Only alanrvazquez/IP-Algorithm-for-Maximin-LHD (last updated 2022-08-30). No racer. |
| spacefillingdesigns.nl | live site | HTTP 503 |
| spacefillingdesigns.nl | Wayback snapshot 2026-10-12 | Page is JavaScript-rendered, and the Internet Archive was "Temporarily Offline", so the design tables could not be retrieved. |

**Consequences of the missing tables:**
- Best-known designs were rebuilt independently, with our own annealer and the SAT solver.
- Our values for n = 4..10 match the published k = 3 L2 optima (6, 11, 14, 17, 21, 22, 27). These were re-derived as an encoding check.

**Verdict.** No evidence that anyone has certified k = 3, n >= 16, or done SAT/LRAT certification at all. The target is open as far as public sources show.
