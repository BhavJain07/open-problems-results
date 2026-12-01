# Status check: Erdős #366 (with #364 and #137), 2026-11-29

Sources were fetched with curl on 2026-11-29; raw copies are in `web/`.

## erdosproblems.com
- **#366** (page last edited 16 Jul 2026): **OPEN.** The question: is there a 2-full n with n+1 3-full? The page says that, by OEIS A060355, the reverse orientation has only (8, 9) and (12167, 12168) for n < 10^22.
  - Forum: 3 comments. Turturean (Apr 2026) shows that abc implies finitely many solutions; Sothanaphan; marinov asks for an explicit bound.
  - Proof claims: 1, by Theofil Xeff (GPT/Fable, Jul 2026). Assuming Baker's explicit abc, it shows n < 10^16136778163. This is conditional and only an upper bound; it does not settle the problem.
- **#364** (last edited Apr 2026): **OPEN.** No three consecutive powerful numbers are known. There are partial results by Chan (arXiv 2503.21485) and She (arXiv 2507.16828) for special shapes. The page cites "no such n < 7.38e28 by A076445", but the A076445 table is explicitly *conjectured* to be complete (Alekseyev). The rigorous exhaustive bound is 10^22 (A060355 b-file).
- **#137** (last edited Jan 2026): **OPEN.** The forum has abc-conditional finiteness arguments (Hughes, Sawin) and unconditional ranges n < k^{5+δ} via Pandey. Nobody has posted a numerical search for k = 3.

## OEIS
- A060355 (n, n+1 both powerful): the b-file has 39 terms, all of them < 10^22 (D. Johnson). This is the accepted rigorous frontier for consecutive powerful pairs.
  - I checked with sympy: the only terms with a 3-full member are 8 (8 = 2^3) and 12167 (= 23^3). This matches the site.
- A076445 (powerful pairs differing by 2): Alekseyev's table goes to 7.38e28. It is conjectural, meaning "certainly in the sequence, not known to be consecutive".

## Recent literature and code, 2024–2026
- arXiv 2609.25011 (Sep 2026) gives a Lean-kernel-certified "no powerful triple below 10^14". It says itself that it is not a record: the exhaustive bound is 10^22.
- arXiv 2608.23418 and 2605.06697 (2026) are special-shape and AP results for #364. They contain no new search bound.
- arXiv 2603.27990 (Tao et al.?, "very bad intervals") is asymptotic.
- GitHub `yoshio-yzoe/erdos-366-computations` (created 2026-11-28, not posted on the site) has three results for #366:
  - a direct search to n+1 ≤ 10^18, which is *below* the A060355 frontier;
  - a Mordell-curve reduction using the Bennett–Ghadermarzi tables, which rules out all (y, b, c) with y^3 b^2 c^4 ≤ 10^7 for every size;
  - the case n+1 = a^3 for Y ≤ 10^4 and a < 10^300, with one candidate left undecided.
  None of this pushes the exhaustive bound past 10^22.
- The remaining GitHub hits are Lean formalisations of Golomb's 12167 example (#365, JSP-000301) and unrelated repos.

## Conclusion
All three problems are open. For #366 in both orientations, and for the weaker question of consecutive 3-full numbers, the rigorous exhaustive frontier is **10^22**, inherited from A060355. Nobody is publicly running a larger search. **Proceed.**
