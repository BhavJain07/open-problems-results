# Status check: Bailey–Cameron Questions 5.1–5.3 (checked 2026-12-06)

Source: R. A. Bailey, P. J. Cameron, "Combinatorics of optimal designs", Surveys in
Combinatorics 2009 (LMS LN 365), §5.2. The preprint was downloaded from
webspace.maths.qmul.ac.uk/p.j.cameron/preprints/optimal.pdf (dl/optimal.pdf, text in dl/o.txt).
The exact wording of the questions is quoted from that file.

- **Q5.1:** In a loopless graph, is the maximum effective resistance R_ij always attained by some
  pair {i, j} whose distance apart is maximal?
- **Q5.2:** Suppose a design is optimal in D(v,b,k), or in its equireplicate subclass. Does
  λ_ij > λ_mn imply V_ij < V_mn? If the design is a regular-graph design, does
  d(i,j) < d(m,n) imply V_ij < V_mn?
- **Q5.3:** Among equireplicate designs, is a design with the lexicographically earliest
  sequence (W_2, W_3, …) of closed-walk counts (Paterson 1983) always A-optimal?

## What was searched

- Web searches, several phrasings, standard and extended modes:
  - question numbers together with "effective resistance", "pairwise variance" and "concurrence";
  - Paterson's walk sequence and A-optimality;
  - minimum Kirchhoff index of regular graphs.
- Bailey & Cameron, "Using graphs to find the best block designs" (arXiv 1111.3768, 2011, in
  *Topics in Structural Graph Theory*, CUP 2013). Full text downloaded (dl/bc2011.txt) and searched.
- Johnson, Walters et al., "Optimal resistor networks" (arXiv 2206.08095). Full text searched. It
  has its own conjectures and questions, but none of these three.
- Bailey's Michigan Math. J. 2009 paper on variance, concurrence and distance: only the abstract
  page could be reached (Project Euclid returned nothing).
- Google Scholar's "cited by" list could not be queried from here.

## Findings

- **Q5.1: ALREADY ANSWERED (negatively) by the original authors.** arXiv 1111.3768, §6.6,
  Example 2: "In [7, Question 5.1] we … asked if … Here is a counter-example." The example is the
  3-cube with two leaves on one vertex (v = 10, b = 14).
  - **New here:** the minimal counterexamples, found exhaustively:
    - fewest vertices for a simple graph: v = 7, b = 8;
    - fewest vertices for a multigraph: v = 4;
    - fewest blocks: b = 7.
  - **Also new:** an infinite family on which the ratio maxR / max_{diameter pairs} R is unbounded.
    These are modest additions.
- **Q5.2: no answer found in the literature.**
  - The 2011 follow-up repeats only the general remark that variance is not monotone in
    concurrence or distance "in general". Those are examples of bad designs, such as the paper's
    Fig. 3 graph and Example 3.8.
  - Nothing addresses the version restricted to *optimal* designs. Tjur (1991) gave only heuristic
    support for it.
- **Q5.3: no answer found.** The only known results are Cheng's asymptotic theorem (b large), which
  the question itself cites, and Paterson's own remark that among *non-optimal* designs the ranking
  can be reversed.

**Caveat:** a quiet answer in the statistics literature (JSPI, Metrika, JRSS-B, Biometrika
2009–2026) cannot be fully excluded without access to Scholar or Web of Science citation lists.
Before any submission, ask Bailey directly; this needs the user's OK.

## Outcome after computation (see RESULT.md)

- **Q5.1:** refuted already (2011). We added minimal counterexamples and an unbounded family.
- **Q5.2(a):** refuted. The smallest case is D(7,10,2): one design is the unique A- and the unique
  D-optimum, and the subdivided K_{3,3} has V(edge) = 9/13 > V(non-edge) = 2/3.
- **Q5.2(b):** no counterexample in the searched range.
- **Q5.3:** refuted at v = 14, r = 5. The unique earliest-sequence graph loses to the circulant
  C14(1,4,7) by 1787/11400285 in the sum of R.
