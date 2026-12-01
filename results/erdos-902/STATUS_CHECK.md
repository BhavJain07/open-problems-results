# Erdős #902 (Schütte's tournament problem): status check, 2026-11-29

Raw downloads are in `web/`: the problem page, the forum thread and OEIS A362137.

## Verdict
**Open.** f(4) is unknown. The current window is **52 ≤ f(4) ≤ 67**: 52 comes from a November 2026 preprint audited by a third party but not refereed; the published bound is 48. The main problem (the order of f(n)) is also open. Nobody has posted a construction on fewer than 67 vertices.

## Sources checked
- **erdosproblems.com/902**: status open, 4 comments, 0 proof claims. Forum posting is suspended site-wide. Comments:
  - Graham–Spencer 1971 gives a constructive but weaker bound.
  - J. Wilder (Aug 2026) has a Lean formalisation of the classical bounds plus f(1) and f(2).
- **OEIS A362137** (Paley-only sequence 1, 3, 7, 19, 67, 331, 1163): "a(4)=67 ... only the smallest sizes of the known solutions".
- **formal-conjectures `ErdosProblems/902.lean`** (pinned commit in `sources/FC_COMMIT`):
  - Defines `HasPropertyS G n` and `f n := sInf {m | n ≤ m ∧ ∃ G : Digraph (Fin m), G.IsTournament ∧ HasPropertyS G n}`.
  - Main statement: the asymptotic Θ question (open).
  - Variants: f(1)=3 (proved), f(2)=7, the Erdős bounds, f(3)=19 and the Szekeres bounds. There is no f(4) statement.
- **Reid, McRae, Hedetniemi, Hedetniemi**, Australas. J. Combin. 29 (2004) 157–172, read in full.
  - Section 2 gives f(4) ≥ 47 (Szekeres); Corollary 7 gives f(4) ≥ 48 according to later sources.
  - **Key prior work:** "Fisher verified via computer that the smallest rotational [= circulant] tournament with domination number 5 [= S_4] is QRT67". The source is D. Fisher, private communication, 1996. No data or method was published.
- **Jeffries, arXiv:2604.08790** (Apr 2026), Schütte's property for sets of tournaments:
  - Repeats that the Szekeres bounds are the best known.
  - Cites Bozóki (Miskolc Math. Notes 2014): Fisher showed P67, P331 and P1163 are the smallest Paley S_4, S_5 and S_6 tournaments.
  - The f(4) entry is not marked as exact.
- **GitHub jaredwilder/erdos902** and **jaredwilder/erdos902-tournament-f4** (Sep 2026):
  - Lean proof of the classical sandwich and a Lean QR67 certificate (f(4) ≤ 67).
  - Candidate f(4) ≥ 49, conditional on a catalogue.
  - **Cyclic (circulant) CEGAR SAT: no circulant S_4 tournament for odd n = 33..45** (receipts, second solver). n = 49 and 65 timed out.
  - **Both Cayley families of order 49** (Z_49 and F_7^2): UNSAT with DRAT.
  - Paley half-sets at orders 47 and 59 fail.
- **GitHub Vittal-Mukunda/erdos-902-schutte** (25 Nov 2026), paper "Improved lower bounds for Schütte's tournament problem":
  - **f(4) ≥ 52** by hand, plus f(n) ≥ (n+5/2)2^{n-1} − 1 and an asymptotic constant of 0.7695.
  - Audited as VERIFIED by pw/erdosproblemaday-verification (26 Nov 2026).
  - Also gives a 70-vertex S_4 tournament (not better than 67).
- **arXiv searches** ("paradoxical tournament", Schütte tournament, property S_k, quadratic residue tournament): nothing else relevant. arXiv:2205.08357 (strong S_k) does not improve f(4).

## Implications for this attempt
- The circulant sweep below 67 is **not new as a claim** (Fisher 1996, unpublished). Wilder certified it for n ≤ 45 and for order 49 only. A certified, reproducible sweep of n = 47..65 is an independent verification. It is not a new theorem.
- Still unexplored as far as we found:
  - Cayley tournaments on non-cyclic groups of order 55, 57 and 63 (Z_3×Z_21 and the non-abelian groups).
  - Orbit-structured (non-vertex-transitive) tournaments on 52..66 vertices.
  - General local search on 52..66 vertices.
  
  A construction on fewer than 67 vertices would be new.
- Improving the lower bound past 52 needs an understanding of the brand-new Mukunda argument. That is out of scope for a ~6 h attempt unless something cheap appears.
