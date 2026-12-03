# Tamura–Shafer (finite case): novelty and race check

Checked 2026-12-02/03 (US Eastern), by a literature subagent plus spot re-checks of the PDFs.

## Verdict
- The finite problem is **open**. No source settles it either way.
- No source reports a computer check of global determinism for all semigroups of small order. The only nearby computation is Damele–Loi, Remark 9.4: they computed the kernel K(M) of the power-monoid automorphism map for monoids of order ≤ 5. That is a different question, and only for monoids.
- **Race risk:** TRBF/kogaion lists this exact problem as a CANDIDATE, found by its scout on 2026-11-27 and not yet attacked. Its notes say an exhaustive smallsemi search to order 7–8 "is feasible". Separately, Zenodo record 24767517 (2026-12-03) claims Lyapin Problem 5.3, the neighbouring problem in the same notebook section.

## Sources checked

| Source | Result |
|---|---|
| arXiv 2610.29525, Liu–Tringali (21 Oct 2026), *Kobayashi's problem for power semigroups of inverse semigroups* | Settles inverse semigroups. Says the problem "remains open for finite semigroups" (p. 1). No computation. |
| arXiv 2611.27457, Damele–Loi (20 Nov 2026), *The Tamura–Shafer Problem for Monoids* | Every monoid is determined by P(M) among all semigroups. Says the general finite case "is still open". Remark 9.4: a computer search of K(M) for monoids of order ≤ 5 (not global determinism). PDF grepped by hand. |
| arXiv 2611.40845, Li–Tringali–Wang (30 Nov 2026), *On cancellativity and power semigroups* | Cancellative semigroups; for finite semigroups this means groups. No computation. |
| arXiv 2604.04763, Bershadsky–Kublanovsky–Mashevitzky (Apr 2026), *Lyapin's notebook* | Problem 5.1 is exactly the finite question. |
| arXiv 2510.00772, Li–Tringali; 2606.01917, Liu–Tringali | Groups against arbitrary semigroups; "globally closed" classes. |
| arXiv 2502.05746, Yu–Zhao (Feb 2025) | Completely regular semigroups are globally determined. |
| arXiv 2402.11475, Tringali | Commutative cancellative. Says the finite case is open (p. 2), "despite some authors claiming" otherwise. |
| arXiv 2611.38655 (Bonzio–Cossu); 2509.23818 and 2601.22469 (Rago) | About reduced power monoids P_1 and P_fin,1; not P(S). |
| Classical | Shafer 1967 (groups); Kobayashi 1984 and Gould–Iskra–Tsinakis 1984 (semilattices); Tamura 1986 (completely 0-simple); Gan–Zhao 2014 (Clifford); Tamura 1987 (announcement without proofs); Hamilton–Nordahl 2009, p. 5 (open). |
| GitHub code and repo search ("power semigroup", "Tamura-Shafer", "globally determined", "smallsemi power") | No computation of this problem found. |
| lefttosolve2/open-math-agents (tree grep) | No semigroup, Tamura or power-semigroup files. |
| rainwangphy/aftd-platform `web/data/kb.json.gz` | No hits. |
| TRBF/kogaion (STATUS.md line 143, ledger) | `lyapin-5-1-power-semigroups-finite-tamura`, status CANDIDATE, not attacked. |
| Zenodo search | 24767517 (Lyapin 5.3, by Zixuan He). Nothing on 5.1. |
| MathOverflow 456604 | Cited as a discussion of whether the finite case is open; the page itself could not be fetched. |

## Classes known to be globally determined (finite case)
- Groups (Shafer 1967).
- Semilattices (Kobayashi 1984; Gould–Iskra–Tsinakis 1984).
- Completely simple and completely 0-simple semigroups (Tamura 1986).
- Clifford semigroups (Gan–Zhao 2014).
- Completely regular semigroups, which include bands and rectangular groups (Yu–Zhao 2025).
- Inverse semigroups (Liu–Tringali 2026).
- Monoids, even against arbitrary semigroups (Damele–Loi 2026).
- Not found anywhere: nilpotent or 3-nilpotent semigroups, general commutative semigroups, or any "all semigroups of order ≤ n" statement.

The vast majority of semigroups of order 7 are 3-nilpotent, which none of these classes covers. So the order ≤ 7 computation is genuinely new coverage.
