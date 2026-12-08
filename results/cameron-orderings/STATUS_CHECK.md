# Status check: Cameron, compatible orderings of vector spaces (BCC30 Problem 30.7)

Checked 2026-12-08.

## Where the problem is posed

* **P. J. Cameron (ed.), "Problems from BCC30", arXiv:2409.07216 (v1, 11 Sep 2024; still the only
  version as of 2026-12-08, no journal reference).** Problem 30.7, "Compatible orderings of vector spaces",
  is presented by Cameron. It defines a total ordering of a vector space as compatible if the unique
  order-preserving bijection between any two subspaces of the same dimension is linear. It notes that
  lexicographic orders (field ordered arbitrarily) are compatible, and it asks how many compatible orderings
  F_q^n has. It says the answer is known for n = 1 and n = 2. No references are given.
* **Cameron's old problem pages.**
  * St Andrews list, now mirrored at https://cameroncounts.github.io/web/problems/oldprob_sta.html,
    Problem 24 "Orderings of vector spaces". This has the same question and says "formulae are known for
    the cases n = 1 and n = 2". It gives no date, references or solution note.
  * Older QMUL list, mirrored at https://cameroncounts.github.io/web/QM/oldprob.html, Problem 88. It asks
    which orderings have the property and how many there are. The page was last updated 31 Aug 2013 and has
    no solution note.
  * So the problem dates back to at least 2013. The pages give no citation for where the n = 1, 2
    formulae appear. The paper re-derives them (n = 1: q!; n = 2: an explicit sum) and checks them
    against the enumeration for q = 2, 3.
* **Cameron's blog (cameroncounts.wordpress.com).** No post on compatible orderings was found by web search.

## Search for later solutions

* arXiv API: full-text and abstract searches for "compatible orderings" / "compatible ordering" combined
  with "subspace" / "vector space" found no relevant paper. The hits were unrelated: Robinson spaces,
  Bruhat order, reconfiguration, and similar.
* Semantic Scholar citations of arXiv:2409.07216 (4 citing papers): Williams 2026 (tournaments),
  Hametner–Tyrrell 2026 (linear equations over finite fields), Biswas–Shankar–Sivasubramanian 2025
  (POPs), and Cambie–Provoost 2025 (edge-colouring games). None addresses Problem 30.7.
* Crossref: "Problems from BCC30" has no journal version. Earlier BCC problem lists appeared in Discrete
  Math., but BCC30 has not.
* Web searches (several phrasings, including "BCC30 compatible orderings solved", the Cameron blog and the
  problem-page phrasing) turned up nothing beyond the problem statements above.

**Conclusion.** No solution or partial result (beyond Cameron's remark that n = 1, 2 are known) was
found as of 2026-12-08. The problem appears open. Our result:

* settles the count for q = 2, 3 and all n ≥ 4;
* identifies the rule-order family and counts it exactly for all q and n ≥ 3;
* reduces the general case to one finite statement about F_q^4.

It appears to be new. Caveat: Google Scholar itself could not be queried directly. Semantic Scholar
citations and web search were used in its place.
