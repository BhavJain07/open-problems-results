# Triage: less-raced open problems (top 15)

**Date:** 2026-11-29.

**Brief:** find significant second-tier problems that are not on the curated lists AI labs are sweeping, where a full solution or a clean counterexample is plausible in about a laptop-day using maths, computation (SAT/ILP/SDP/GAP/exact search) and Lean.

**Sources mined:**
- Kourovka Notebook v50 (arXiv 1401.0300, 2 Nov 2026): the full 21st issue, plus a keyword sweep of the 18th–20th issues.
- arXiv API sweeps of 2025–26 abstracts:
  - ~750 abstracts matching "we conjecture", "open problem" or "we ask" in math.CO, NT, GR, MG and PR;
  - the last 40 papers by each of 31 strong authors.
- Open Problem Garden category pages.
- MathOverflow unanswered questions sorted by votes (co.combinatorics, nt.number-theory, gr.group-theory, graph-theory), via the StackExchange API.
- The cairn-commons.com/status tracker, used to see what is already being raced.

**Scratch location:** /tmp/lr_dl. It was not kept.

## What we learned first: Kourovka is NOT less-raced any more

The coordinator's premise needs correcting. In 2026 the Kourovka Notebook is being swept by AI pipelines at least as hard as the Erdős list. Evidence:

- **Solved in the 21st issue (2026) alone:** about 35 of 150 problems. Many are marked "AI solution confirmed by …". The solvers are:
  - P. Monticone;
  - "Nilradical";
  - Kinyon–Urban;
  - A. Jayadevan;
  - K. Muliarchyk;
  - B. G. Di Siena;
  - OpenAI ("ten proofs"; soficity, 21.86).
- **Batch papers:**
  - Harmonic's Aristotle solved 8 Kourovka problems autonomously, with Lean (van Doorn–Judin–Monticone–Morrison, arXiv 2607.17477).
  - Ionin–Semidetnov 2608.29219 is LLM-assisted.
  - Gong–Yang–Zeng's "Albilich" (2607.27705) is an LLM+CAS pipeline aimed at Kourovka.
  - Mongo 2611.18465 solves four problems.
- **Pace:** arXiv shows about 50 Kourovka-solution papers from July to November 2026, several a week.
- **Concrete kills of items we had considered:**
  - **21.51 (Glauberman), p = 5, n = 6** was solved on 25 Nov 2026 (Gong–Chen–Li, arXiv 2611.34205).
  - **20.21 (Conder/Verret)** had a claimed non-existence proof (2601.01080), since withdrawn.
  - **21.130 (Sun)** and **20.21** are still open but sit squarely in the swarm's path.

So Kourovka items appear below only where our edge is heavy computation over group or character-table libraries, which LLM provers are less likely to do (#5, #11, #12). Everything else comes from recent paper conjectures, small-community questions, and SAT/construction problems with a recognised name.

**Other areas checked and found raced or solved (avoid):**
- Norine's antipodal colouring: proved in 2026 (2607.19276, 2611.16243).
- Chromatic number of the associahedron: two 2026 papers (2609.39015, 2610.11426).
- Weak Schur WS(5): FunSearch plus SAT, Nov 2026.
- Costas arrays 32/33: hopeless, with a 2026 symmetric census.
- Lonely runner: up to 13–15 runners in 2026.
- Unit distances: OpenAI, May 2026.
- Hadamard < 2000: Alpöge et al., Aug 2026.
- Kakeya, Komlós, union-closed, Schur S(6).
- Krenn's GHZ-graph conjecture: an AI-for-science magnet.
- Earth–Moon: a FrontierMath open problem.
- FrontierMath-Erdős (68 problems) and qtBench (29 algebraic-combinatorics problems) are AI benchmarks by design.
- The OPG and MathOverflow lists are mostly stale or first-tier. Only a few items survived (#4, #9, #14).

Scores (1–5): **S** = significance, **P** = chance of a full answer or clean counterexample within a laptop-day plus follow-up, **R** = race risk (5 = heavily raced).

---

## 1. Kotzig's perfect 1-factorisation conjecture: the smallest open case, K_64 (also K_66, K_70)
- **Source:**
  - Kotzig 1963.
  - The smallest open case is confirmed in Cheng–Sgueglia, arXiv 2607.09459 (Jul 2026, asymptotic version).
  - Maciosowski, arXiv 2610.20408 (Oct 2026), settles K_92 and lists the open orders ≤ 100 as 64, 66, 70, 76, 78, 88, 96, 100.
- **Statement:** does K_64 have a perfect 1-factorisation? That is, a partition of E(K_64) into 63 perfect matchings, the union of any two of which is a Hamilton cycle. The same question applies to K_66 and K_70.
- **Why significant:** a 60-year-old named conjecture in design theory. The smallest open case has resisted since K_56 fell (Pike 2019). A P1F of K_64 is a paper by itself.
- **Attack:**
  1. Impose symmetry, then search exhaustively for each symmetry type. Candidate types:
     - 1-rotational: a group of order 63 on 63 points plus ∞. There are four groups of order 63: Z_63, Z_3×Z_21, Z_7⋊Z_9 and Z_3×(Z_7⋊Z_3).
     - Even starters on a group of order 62 plus two fixed points.
     - Groups of order 21, 9 or 7 acting semiregularly with 1 fixed point.
  2. For each type, search for a "perfect starter" (a pairing of G∖{0} whose translates pairwise give Hamilton cycles). Use backtracking with incremental union-of-two-matchings cycle checks. Try SAT with lazy Hamiltonicity cuts as a second engine.
  3. Reuse the generation method of Ivanov–Tertitski (arXiv 2611.01807, Nov 2026), which made K_18 with non-trivial automorphisms feasible.
  4. Run 66 = 65+1 (groups of order 65) and 70 = 69+1 in parallel. Any hit counts.
- **Certificate / Lean:** a list of 63 matchings. Checking it in Lean by `decide` is easy: 1953 pairs of matchings, one Hamilton-cycle test each.
- **Openness:** both 2026 papers list 64 as open. Maciosowski solved 92, not 64, which suggests his method failed at 64. Not in Erdős or formal-conjectures.
- **Expected outcome:** either a P1F (a full solution of the smallest open case), or "no P1F with automorphism group containing H" for each H tried (a modest negative result).
- **Scores:** S5, P2, R2.

## 2. The "most wanted Folkman number" F_e(3,3;4): does the Hill–Irving graph G127 arrow (3,3)^e?
- **Source:**
  - Exoo's conjecture.
  - Radziszowski–Xu, "On the most wanted Folkman graph" (2007).
  - Lange–Radziszowski–Xu 2014: F_e(3,3;4) ≤ 786.
  - Bikov–Nenov, arXiv 1904.01937: lower bound ≥ 20/21. **Verify the current lower bound.**
- **Statement:** F_e(3,3;4) is the least n such that some K_4-free graph on n vertices has a monochromatic triangle in every red/blue colouring of its edges. Exoo conjectured that G127 = Cay(Z_127, cubic residues), which is 42-regular, K_4-free and has 2667 edges, has this property, which would give F_e(3,3;4) ≤ 127.
- **Why significant:**
  - The Erdős–Hajnal / Folkman question.
  - Graham's prize history.
  - The 20–786 gap is famous.
  - Proving G127 → (3,3)^e cuts the upper bound by a factor of 6.
- **Attack:** a pure SAT instance with 2667 edge variables and 2 clauses per triangle.
  1. Break the symmetry of Aut ⊇ Z_127⋊Z_42 (order 5334) with lex-leader / BreakID.
  2. Run cube-and-conquer with CaDiCaL/Kissat and produce an LRAT proof.
  3. In parallel, run strong local search (and SAT on vertex-deleted subgraphs) for a triangle-free 2-colouring. Finding one refutes Exoo's conjecture, which is a smaller but clean result.
  4. Fallback: prove G127 − S → (3,3)^e for small S, or certify arrowing for other K_4-free Cayley graphs of order < 786. Each of these is a new upper bound.
- **Openness:** in Nov 2026 the Radziszowski group is still publishing on small Folkman numbers (arXiv 2605.16542) with 786 standing. No G127 resolution found on arXiv. **Re-check Heule's and others' SAT work on the day.**
- **Expected outcome:** high-variance. Likely the instance is too hard and we get partial subgraph results. The upside is large.
- **Scores:** S5, P2, R2.

## 3. The last open 5-vertex case of existence of F_e(3,3;H): H = complement of P_2 ∪ P_3
- **Source:** Hassan–Radziszowski–Van Overberghe, arXiv 2605.16542 (May 2026). After they settle H = W_5, exactly one 5-vertex graph H is left for which existence is open.
- **Statement:** H = complement of P_2 ∪ P_3 is K_5 minus the edges ab, cd and de. It has 7 edges, contains triangles and is K_4-free. Is there a finite H-free graph G with G → (3,3)^e, i.e. every red/blue edge colouring has a monochromatic triangle?
- **Why significant:**
  - It closes the 5-vertex classification of the Folkman existence problem.
  - It comes from the leading group in the area.
  - It is posed explicitly and is fresh (6 months old).
  - The authors supply theory "to aid in uncovering existence".
- **Attack:**
  1. Generate H-free candidates: semi-polycirculant graphs (their generator), Cayley graphs on groups up to ~200, and locally linear graphs.
  2. Filter cheaply (e.g. every edge in many triangles, independence-number bounds).
  3. Run a SAT arrowing check with LRAT. Existence needs one witness.
  4. Alternatively, prove non-existence structurally: H-freeness forces local structure that permits a canonical good colouring. This is the "no" direction for a pure-maths proof.
- **Certificate:** the graph plus an UNSAT proof of 2-colourability without monochromatic triangles. The H-freeness check is trivial.
- **Openness:** posed May 2026, and no follow-up on arXiv. Not on any curated list.
- **Expected outcome:** a witness (full answer YES) or a proof of non-existence. Either way a short paper.
- **Scores:** S3, P3, R1.

## 4. Is there an 8-chromatic 2-planar graph?
- **Source:**
  - Posed as an open problem in the beyond-planarity colouring literature (the dynamic-colouring-of-1-planar-graphs paper, arXiv 1911.10917, and later versions).
  - MathOverflow 346655.
  - Karpov, DMGT 2023: every 2-planar graph is 9-colourable.
  - Angelini–Bekos–Kaufmann–Schneck: K_8 is not 2-planar.
- **Statement:** a graph is 2-planar if it has a drawing in which every edge is crossed at most twice. The known bounds are 7 ≤ max χ ≤ 9. Does some 2-planar graph have χ ≥ 8?
- **Why significant:** a natural "Four Colour Theorem for k-planar graphs" question with a 2-unit gap. For 1-planar graphs the answer (6) is classical (Ringel/Borodin). Any 8-chromatic example, or a proof of 7, would be cited in graph drawing.
- **Attack:**
  1. Start with optimal 2-planar graphs, which have 5n−10 edges and are exactly pentangulations with a pentagram in every face (Bekos–Kaufmann–Raftopoulou 2017). Generate pentangulations, i.e. duals of 5-regular planar graphs, with plantri up to n ≈ 60. SAT-test 7-colourability.
  2. Next, near-optimal graphs: local modifications that keep 2-planarity (adding edges through ≤ 2 crossings, verified by an exact crossing-count checker on the drawing).
  3. Glue K_7's along 2-planar-compatible interfaces (Hajós-type with a drawing check).
  4. If every optimal graph is 7-colourable, try to prove it via the pentagram structure. That would be a partial result.
- **Certificate:** an explicit drawing (rotation system plus crossing list) plus an UNSAT 7-colouring proof. Lean can check both finitely.
- **Openness:** a fresh 2025–26 search found the bounds still at 7–9. Low traffic (graph-drawing community only).
- **Expected outcome:** an 8-chromatic example (full answer), or "all optimal 2-planar graphs on ≤ N vertices are 7-colourable" plus a structural lemma.
- **Scores:** S3, P3, R1.

## 5. Robinson's Ψ conjecture: is Ψ_{p,G} always a character (even a projective one)?
- **Source:**
  - G. R. Robinson, arXiv 2505.03976 (v4, 2025–26).
  - MathOverflow 478499 (42 votes, 0 answers).
  - Kourovka 21.113 (open in v50).
- **Statement:** Ψ_{p,G}(y) = #{p-elements of C_G(y)} if y is p-regular, and 0 otherwise. It is a generalised character. (a) Is it always a character? (b) Is it afforded by a projective RG-module, i.e. is it a non-negative integer combination of PIM characters?
- **Why significant:** Robinson is a leading figure in modular representation theory. For groups of Lie type in defining characteristic, Ψ = St². Known cases are S_n (Scharf), groups with a normal p-complement, and PSL_2(q)/SL_2(q).
- **Attack (our edge is computation):** a GAP sweep.
  1. Compute ⟨Ψ, χ⟩ for all χ ∈ Irr(G). For (b), also compute the Brauer-table PIM decomposition.
  2. Run it over SmallGroups (non-p-groups, order ≤ 2000), perfect groups, primitive groups of degree ≤ 4095, and every CTblLib table with Brauer tables (almost simple groups and their maxes).
  3. Prioritise groups where Sylow p is non-abelian and the group is not p-solvable.
  4. If no counterexample turns up, aim for a proof for p-solvable groups (Fong–Swan lifting) or for groups with cyclic Sylow p (Brauer trees).
- **Openness:** open in Kourovka v50 (2 Nov 2026). The MO question is unanswered. No refutation on arXiv.
- **Race risk:** Kourovka swarm, but LLM provers have not cracked it. A large computational sweep is less their style.
- **Expected outcome:** a counterexample (clean "No"), or a sizeable verified table plus a new proved family (partial, still publishable).
- **Scores:** S4, P3, R3.

## 6. Vertex-minimal triangulations of RP^5 and RP^6 (Guyer–Steinerberger–Yang conjecture)
- **Source:** Guyer–Steinerberger–Yang, arXiv 2603.07808 (Mar 2026).
- **Statement:** their 24-vertex triangulation of RP^5 is the antipodal quotient of a centrally symmetric 6-polytope. They conjecture that every triangulation of RP^5 has ≥ 24 vertices. Their RP^6 triangulations have 45 and 49 vertices; the previous record was 53.
- **Why significant:**
  - Minimal triangulations of RP^d are a classical combinatorial-topology problem (Kühnel, Lutz, Arnoux–Marin, Balagopalan).
  - The conjecture is fresh and comes from a well-cited author.
  - The general lower bound for d = 5 is about 22, from the Arnoux–Marin-type bound (d+1)(d+2)/2 + 1. **Verify.** That leaves a 2-vertex window.
- **Attack:**
  1. Run Lutz-style BISTELLAR random bistellar-flip reduction with simulated annealing, starting from their 24-vertex and 49/45-vertex complexes and from standard RP^5 triangulations.
  2. Run an equivariant search for centrally symmetric 6-spheres on 44 or 46 vertices whose antipodal quotient is simplicial (no antipodal pairs in any face), using vertex-transitive group actions.
  3. Verify the homology / RP^5 type exactly by computing H_*(·; Z) and π_1 = Z/2, and the PL type via bistellar equivalence to a known RP^5.
- **Openness:** no follow-up found on arXiv. Small community.
- **Expected outcome:** a 23-vertex RP^5, which refutes the conjecture (clean); or an RP^6 below 45, a new record (modest); or nothing.
- **Scores:** S3, P3, R1.

## 7. Milojević–Sudakov: P[X ≥ E X] ≥ p for weighted Bernoulli sums when p ≤ 1/3
- **Source:** Milojević–Sudakov, arXiv 2606.30287 (Jun 2026).
- **Statement:** let w_1, …, w_m > 0 with Σw_i = 1, let v_i be i.i.d. Bernoulli(p), and let X = Σ w_i v_i. Conjecture: for all 0 ≤ p ≤ 1/3, P[X ≥ p] ≥ p.
- **Why significant:**
  - Strong authors.
  - Tied to a version of the Manickam–Miklós–Singhi conjecture; they prove it only for small p.
  - It sits in the Feige / Samuels family of "probability of exceeding the mean" inequalities.
  - A proof, or a sharp counterexample showing that 1/3 is wrong, is a clean note.
- **Attack:**
  1. For fixed m, the event {X ≥ p} is a weighted threshold family F ⊂ 2^[m], and P(F) = Σ_{S∈F} p^{|S|}(1−p)^{m−|S|}.
  2. Enumerate the threshold functions for m ≤ 8–9 (known lists).
  3. For each family, LP-test the set of p for which it is realisable with threshold exactly p·Σw, and minimise P exactly over these semi-algebraic p-intervals using exact rationals and Sturm sequences.
  4. This finds the true extremisers for small m. Look for a counterexample near p = 1/3, or for structure (e.g. one heavy weight plus many equal light ones) that suggests an inductive proof.
  5. Then attempt the proof via their MMS reduction plus an exact treatment of the remaining p-range.
- **Openness:** 5 months old, and no follow-up found on arXiv.
- **Expected outcome:** a counterexample (if 1/3 is not the true threshold), or a proof for a wider p-range; a full proof is possible. Small-m exact tables are guaranteed.
- **Scores:** S3, P3, R2.

## 8. All-even point sets in R^3 (Seoane-Sepúlveda's question; Kalmanovich–Nivasch conjecture)
- **Source:** Kalmanovich–Nivasch, arXiv 2610.38864 (Oct 2026). The question is Seoane-Sepúlveda's, presented by F. Santos in 2026.
- **Statement:**
  - A finite S ⊂ R^d is *all-even* if, for every direction ℓ, the number of hyperplanes ⊥ ℓ meeting S is even. Do all-even sets exist in R^d for d ≥ 3?
  - KN conjecture: no line-all-even set in R^3 affinely spans R^3. This would imply no all-even sets in R^3.
  - They show the conjecture is equivalent to "every planar all-even set is height-rigid", a linear-algebra property. They prove it for sets covered by ≤ 6 parallel lines.
- **Why significant:** a brand-new, crisp question from recognised geometers (Santos). Either answer is a paper.
- **Attack:**
  1. The only relevant directions are those spanned by pairs of points, so parity is a finite condition.
  2. Run an ILP/SAT search for planar all-even sets on grids (up to ~12×12) and on lattice-like and Q(√d) configurations.
  3. Test height-rigidity of each set found by an exact rank computation.
  4. A non-height-rigid planar all-even set gives a spanning line-all-even set in R^3 and refutes the conjecture. If all are rigid, push their ≤ 6-lines proof to 7–8 lines, possibly with computer case analysis.
- **Openness:** posted 28 Oct 2026, with no follow-ups.
- **Expected outcome:** a counterexample (full), or an extended rigidity theorem (partial).
- **Scores:** S2–3, P3, R1.

## 9. Can a regular icosahedron have a rational point on each face? (MathOverflow 452847)
- **Source:** MathOverflow 452847 (2023, 53 votes, unanswered).
- **Statement:** is there a regular icosahedron in R^3 each of whose 20 (closed) faces contains a point of Q^3? It is easy for the other Platonic solids.
- **Why significant:** modest. It is a famous-looking, crisp MO question that is still unanswered. Low race risk; quick to settle either way.
- **Attack:**
  1. A plane contains rational points along an affine Q-subspace. For an icosahedron with vertices in Q(√5)^3, each face plane n·x = c with n, c ∈ Q(√5) meets Q^3 in the rational line {n_1·x = c_1, n_2·x = c_2}.
  2. Act by rational rotations (Cayley/quaternion parametrisation), Q(√5)-scalings and translations, and search for placements where all 20 such lines cross their face triangles (numerics first, then exact verification).
  3. If that fails, seek a Galois or height obstruction. The 7-dimensional placement space versus 20 incidence conditions suggests the answer depends on special algebraic families.
- **Certificate:** explicit coordinates. The check is exact arithmetic in Q(√5), which Lean can do.
- **Expected outcome:** an explicit construction (likely YES via Q(√5) placements) or an impossibility proof.
- **Scores:** S2, P4, R1.

## 10. Dvořák–Lidický–Mohar: 4-colouring graphs with one crossing
- **Source:** Dvořák–Lidický–Mohar, arXiv 2504.08327 (2025).
- **Statement:** conjecture: every graph of minimum degree 5 with no separating triangles that is drawn in the plane with one crossing is 4-colourable. It has been verified for ≤ 28 vertices.
- **Why significant:** strong authors. It is a natural strengthening at the edge of the Four Colour Theorem (one crossing; K_6 shows the hypotheses matter) and has consequences they explore.
- **Attack:**
  1. Generate the class (via plantri: triangulations with one designated quadrilateral carrying the crossing, minimum degree 5, no separating triangles) to 30–34 vertices.
  2. Decide 4-colourability by SAT. A counterexample settles it.
  3. In parallel, attempt a Kempe-chain / reducible-configuration proof specialised to the crossing.
- **Openness:** no follow-up found on arXiv. Small community.
- **Expected outcome:** most likely an extended verification (partial). A counterexample is possible but less likely.
- **Scores:** S3, P2, R1.

## 11. Kourovka 21.90 (Makhnëv): a Q-polynomial DRG of diameter 3 with Γ_2 and Γ_3 strongly regular
- **Source:** Kourovka 21.90 (open in v50).
- **Statement:** does there exist a Q-polynomial distance-regular graph Γ of diameter 3 such that the distance-2 graph Γ_2 and the distance-3 graph Γ_3 are both strongly regular?
- **Why significant:** algebraic graph theory. A complete answer is a classification paper.
- **Attack (algebraic plus exact computation):**
  1. Γ_i is strongly regular iff A_i has exactly 3 eigenvalues, i.e. iff column i of the eigenmatrix P takes only 2 values on the non-principal eigenspaces.
  2. Combine this with Leonard-system parametrisations of Q-polynomial diameter-3 intersection arrays (Terwilliger; Bannai–Ito types).
  3. Solve symbolically (Gröbner) for each type.
  4. Prune with feasibility conditions: integrality, Krein, absolute bound, Terwilliger.
  5. Match survivors against known graphs and nonexistence results (BCN, Van Dam–Koolen–Tanaka survey).
- **Race risk:** it is in the Kourovka swarm, but it needs real computer algebra.
- **Expected outcome:** a full classification of feasible parameter sets, which probably settles the question (likely "only trivial or imprimitive cases").
- **Scores:** S2–3, P3, R4.

## 12. Qian's codegree conjectures: Kourovka 21.109 and 20.80 (counterexample sweeps)
- **Source:** Kourovka 21.109 and 20.80 (G. Qian), both open in v50.
- **Statements:**
  - **21.109:** for solvable G, is the derived length ≤ |Cod(G)| − 1, where cod(χ) = |G : ker χ|/χ(1)?
  - **20.80:** G is solvable iff all its P-characters (constituents of 1_M^G for maximal M) are monomial. Necessity is proved; is sufficiency true?
- **Why significant:** each is a named conjecture in character theory. A single counterexample settles it.
- **Attack:** GAP sweeps.
  - **For 21.109:** solvable SmallGroups of order ≤ 2000. Focus on p-groups of order 2^8, 2^9, 3^6, 3^7, 5^6 and 5^7, where derived length 3–4 with few codegrees is plausible.
  - **For 20.80:** non-solvable groups up to order ~10^5 (perfect-groups library, almost simple groups, and their small extensions). Test monomiality of every P-character.
- **Race risk:** both are in the Kourovka swarm, and LLM+CAS pipelines (Albilich) may also be doing this.
- **Expected outcome:** a counterexample, or a verified range. Medium-low value if no counterexample turns up.
- **Scores:** S3, P2, R4.

## 13. Heesch's problem in the plane: a tile with finite Heesch number ≥ 7
- **Source:**
  - The record is 6 (Bašić 2021).
  - In 3D, Heesch numbers are now known to be unbounded (Bašić, arXiv 2610.24281, Oct 2026).
  - Džuklevski, arXiv 2610.02579.
- **Statement:** is there a plane tile with finite Heesch number 7 (and ultimately, are planar Heesch numbers bounded)?
- **Why significant:** Heesch's problem is a recognised classic (Grünbaum–Shephard). A planar record of 7 would be notable, given the 2026 attention on 3D.
- **Attack:**
  1. Run Kaplan's SAT-based Heesch solver on larger polyforms, e.g. polyhexes, polyiamonds and polykites of size 12–20, prioritising shapes with Heesch number ≥ 4 found among smaller ones.
  2. Explore parametrised Bašić-style constructions in which notch geometry is tuned by search.
- **Expected outcome:** probably only new statistics. A Heesch-7 tile has low probability.
- **Scores:** S3, P1–2, R3 (Bašić is active).

## 14. Reed's conjecture for triangle-free graphs with Δ ≤ 6 (MathOverflow 37923)
- **Source:** MathOverflow 37923 (55 votes, unanswered since 2010). Special case of Reed's ω, Δ, χ conjecture.
- **Statement:** does every triangle-free graph with maximum degree ≤ 6 have χ ≤ 5? Also for graphs of girth ≥ 5? This is known for Δ ≤ 4. Kostochka gives χ ≤ 2Δ/3 + 2.
- **Why significant:** it is the first open case of Reed's conjecture for triangle-free graphs.
- **Attack:**
  1. Counterexample search: a 6-vertex-critical triangle-free graph with Δ ≤ 6. Such a graph has ≥ 32 vertices, since the smallest triangle-free 6-chromatic graph has order 32–40 (Goedgebeur). Do SAT-based generation with degree caps up to ~45 vertices.
  2. Proof route: discharging with computer-verified reducible configurations for a minimal counterexample (degree-6 regular, high local structure).
- **Expected outcome:** probably partial, e.g. "no counterexample on ≤ N vertices" or a girth ≥ 5 proof.
- **Scores:** S4, P1–2, R2.

## 15. Football pool problem K_3(6,1): 71 ≤ K ≤ 73
- **Source:**
  - Classic (Kamps–van Lint; Östergård).
  - The cairn-commons tracker gives Kéri's table, last updated 2011.
  - New SDP bounds for covering codes appeared in Gijswijt–Polak, arXiv 2504.01932 (2025).
- **Statement:** what is the minimum size of a ternary code of length 6 with covering radius 1? Is it 72 or 73?
- **Why significant:** a decades-old named coding-theory problem.
- **Attack:**
  1. Run an isomorph-free exhaustive classification of 71- and 72-element candidate codes. Branch on the weight distribution and local structure (Östergård-style), with ILP sub-solves under S_3 ≀ S_6 symmetry.
  2. Seed with Gijswijt–Polak's Lasserre-type SDP cuts to prune.
- **Expected outcome:** a lower bound of 72 would be a real result but needs substantial CPU. More likely we get partial structural lemmas.
- **Scores:** S3, P1–2, R2 (the SDP group is active).

---

## Recommended first batch (concurrent, 5)
- #3 (Folkman H-existence)
- #4 (2-planar χ = 8)
- #5 (Robinson Ψ sweep)
- #6 (RP^5/RP^6 bistellar)
- #7 (Milojević–Sudakov exact small-m)

These have the best ratio of significance to probability, low race risk, and clean certificates.

Run #1 (Kotzig K_64) and #2 (G127) as long background SAT/search jobs, since they are high-upside and high-variance. #9 is a quick filler.

## Every attempt must still begin with a same-day status check
Several items are 2025–26 conjectures, which is exactly why they are less raced; follow-ups can appear within weeks. Specific checks:
- **#2:** re-check any recent SAT work on G127.
- **#5, #11, #12:** check the Kourovka WordPress uploads (kourovkanotebookorg.wordpress.com) as well as arXiv, because many 2026 solutions appear only there.
