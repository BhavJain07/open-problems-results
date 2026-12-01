# Erdős #1073: status check (2026-11-29)

**Statement** (erdosproblems.com/1073; the formal-conjectures file `ErdosProblems/1073.lean` at FC commit 7efc6d1b says the same): let A(x) be the number of composite u < x such that n!+1 ≡ 0 (mod u) for some n. Is A(x) ≤ x^{o(1)}?
Source: [HaSu02], i.e. Hardy and Subbarao, "A modified problem of Pillai and some related questions", Amer. Math. Monthly 109 (2002) 554–559. Guy's *Unsolved Problems in Number Theory* also mentions it, in A2.

## Sources checked
- **erdosproblems.com/1073**, fetched with curl. Status OPEN. Last edited 06 Oct 2025. 0 comments, 0 proof claims, 0 proof expositions. Nobody is listed as "currently working on" it, and the reactions are all "None". Thanks are given to Stijn Cambie and Wouter van Doorn.
- **Forum thread /forum/thread/1073**: 0 comments, and posting is suspended.
- **teorth/erdosproblems `problems.yaml`** (EP commit in `sources/EP_COMMIT`): status `open`, last update 2025-10-05.
- **The mirror primereboot.pages.dev/erdos/problem/1073** carries a "SOLVED" badge. Its text is a verbatim copy of the problem with no solution or reference, so we treat the badge as a mirror artefact and disregard it.
- **OEIS A256519** ("Composites c for which ... (c-k)! ≡ -1 mod c"). It is the same set, because every prime factor of u exceeds n (see WRITEUP §1). There are 36 terms in the data and a b-file of 719 terms, all u < 10^8, by Charles R. Greathouse IV (2015). The entry contains no asymptotic or heuristic comment.
- **Web searches** covered the problem itself, "composite divisors of n!+1", Hardy–Subbarao, Garaev–Luca–Shparlinski, Guy A2, and Erdős–Stewart/Luca on n!+1. They turned up no paper that bounds A(x) above or below, and no paper giving the heuristic in WRITEUP §3.
  - Related literature, none of which addresses A(x):
    - Erdős–Hardy–Subbarao: the EHS numbers and the Pillai primes are both infinite. This is #1074.
    - Garaev–Luca–Shparlinski (arXiv math/0403422, math/0403424) prove bounds on the number of solutions of n! ≡ λ (mod p).
    - Papers on the largest prime factor of n!+1 (arXiv 2103.14894; Bull. LMS "Prime divisors of shifted factorials").
    - Erdős–Stewart and Luca on n!+1 = products of small primes.
- **Not done:** I could not obtain the full text of Hardy–Subbarao 2002 or of Guy A2. Either may contain a remark on A(x). Novelty caveat below.

## Known bounds (as far as found)
- The only lower bound found is the trivial A(x) ≫ log x / log log x: for primes p ≥ 5, (p-1)!+1 is a composite multiple of p.
- The only upper bound found is the trivial A(x) ≤ x. I found nothing published beyond these.

**Conclusion: the problem is open and not settled. I proceeded with the attempt.**
