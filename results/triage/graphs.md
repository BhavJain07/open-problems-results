# Triage: graphs / Ramsey / hypergraphs / extremal batch

Scope: 139 candidates (status open, tags graph theory / ramsey / chromatic / hypergraphs / turan / cycles / combinatorics / intersecting, minus "number theory"). 26 of them have no formal-conjectures file (unformalised); I read their statements from erdosproblems.com.
Status checks: erdosproblems.com problem page + forum thread, fetched with curl on 2026-11-29 (WebFetch gets 403; curl with a browser UA works). **No arXiv/literature search was done.** Each shortlist item needs a proper status check at attempt time. The forum is much more active in 2026 than the metadata suggests, with many AI-assisted posts.

## Ranked shortlist

### 1. #85 Is f(n) = 1 + (max min-degree of a C4-free graph on n vertices) eventually monotone?
- Statement: f(n) = least k such that min degree >= k forces C4; asks whether f(n+1) >= f(n) for large n. f(n) is equivalent to R(C4, K_{1,n}).
- Why attackable: this is a finite extremal question, "does a C4-free graph with min degree d exist on N vertices". A forum comment (Alfaiz/others) says f(48)=8, f(50)=8 (Hoffman-Singleton) and "f(49) is tough". If a C4-free graph with delta=7 does NOT exist on 49 vertices, then f(49)=7 < f(48)=8. That would be a small non-monotonicity, though the problem says "large n". Even a clean table of delta_max(n) for n ~ 40..60 is a real contribution (OEIS A006672 is a different sequence, max edges).
- Approach: SAT/ILP with the constraint "each pair of vertices has <=1 common neighbour", plus min-degree >= 7. Add degree-sequence/counting cuts and symmetry breaking: lex-leader on a degree-7 vertex's neighbourhood, with the 7 neighbours' remaining neighbours forced into a partial layered structure. A vertex of degree d in a C4-free graph forces a near-Moore structure at d=7, N=49..56. Expect cube-and-conquer with CaDiCaL/kissat, 11 cores, hours to days. Alternative is orderly generation of the layered structure. Output is a DRAT/LRAT certificate plus Lean-checkable witnesses for the SAT side.
- Status: open on site (2 comments). Last page edit Dec 2025.
- Risk: moderate. Someone may have computed f(49) since. The UNSAT side is likely very hard (this is "tough" for a reason). The SAT side (finding a delta=7 graph on 49) would be a quick win if it exists.

### 2. #902 Schütte problem: smallest n-paradoxical tournament, f(4) and f(5)
- Statement: f(n) = fewest vertices of a tournament in which every n-set is dominated by some other vertex. f(1)=3, f(2)=7, f(3)=19 (Szekeres-Szekeres 1965).
- Why attackable: f(4) is unknown; best known construction is the Paley tournament on 67 vertices (OEIS A362137: 1,3,7,19,67,331,1163; "no reasonable values for n>6"). The lower bound is only about n*2^n, roughly 64. Any non-Paley tournament on <67 vertices with property S_4 improves the upper bound. Non-Paley circulants, or Paley-like tournaments on non-prime orders, are barely explored.
- Approach: (a) exhaustive search of circulant tournaments on Z_N for odd N < 67 (2^((N-1)/2) orientations, at most 2^32 bits; prune with a SAT encoding of "every 4-set has a common in-neighbour", i.e. a covering by translates). (b) Local search / SAT on general tournaments on 40 to 66 vertices (about C(N,4) clauses of width N). (c) Cayley tournaments on Z_p x Z_q, and quadratic-residue variants. (d) A UNSAT proof of f(4) >= something bigger would also count. Expect minutes to hours for the circulant sweep; the general case is a heavy local search.
- Status: open; 4 comments, no proof claims, nothing computational. A Lean note formalises only the classical bounds f(1), f(2) and the elementary sandwich bounds.
- Risk: low activity. The honest risk is that Paley 67 is optimal among symmetric examples. Even then, a verified table "no circulant S_4 tournament below 67" is a clean partial result.

### 3. #629 n(4): fewest vertices of a bipartite graph that is not 4-choosable
- Statement: n(2)=6, n(3)=14 known; n(4) unknown. m(4)=23 <= n(4) <= 4*n(2)+16 = 40. (Erdős-Rubin-Taylor: m(k) <= n(k) <= m(k+1).)
- Why attackable: the finite problem is a 2QBF, namely a bipartite graph G on N vertices and a list assignment from a bounded palette such that no proper list colouring exists. CEGAR works well here; the existing upper bound 40 may be improvable.
- Approach: SAT over (graph, lists) with lazy refutation of colourings; or fix the structure as in the HMT96 constructions (complete bipartite-like with lists given by a non-2-colourable 4-uniform hypergraph). The Erdős-Rubin-Taylor reduction links this to property-B hypergraphs, so use the m(4)=23 extremal hypergraph (Östergård).
- Status: open; **forum has a June 2026 post of computational notes on n(4)** with public code (sp4cerat/Wunderlampe-). Others are active.
- Risk: moderate to high. Someone is already working on it and the wall is compute. Do a literature check first; consider only if the repo's approach has an evident gap.

### 4. #585 Max edges of a graph with no two edge-disjoint cycles on the same vertex set
- Statement: lower bound n log log n (Pyber-Rödl-Szemerédi), upper bound n (log n)^O(1) (CJMMM24). Unformalised, 0 comments, 0 forum activity.
- Why attackable: it is a clean extremal problem. Exact values for n <= ~14 are SAT-computable by CEGAR (add a no-good for each pair of edge-disjoint same-vertex-set cycles found). Possible findings: small extremal graphs that suggest a better construction than PRS95; data comparisons with n log log n.
- Approach: SAT/ILP with lazy constraints "no two edge-disjoint cycles C, C' with V(C)=V(C')"; orderly graph generation (geng) as an independent check for n <= 11. Expect real values up to n ~ 12..14.
- Status: open, with a strong recent upper bound (2024). Nothing computational known to me.
- Risk: the chance that data produces a better asymptotic construction is low. Value is mostly a new OEIS-style table plus a possible small-n surprise. Needs a Lean formalisation of the statement from scratch (no formal-conjectures file).

### 5. #84 Cycle sets: the number f(n) of distinct cycle-length sets of n-vertex graphs
- Statement: f(n) = number of sets A subset of {3..n} that occur as the exact set of cycle lengths of some n-vertex graph. Known: f(n)=o(2^n) (Verstraete), f(n)/2^{n/2} -> infinity is open.
- Why attackable: exact f(n) for n <= 10 is a geng sweep (~12M graphs at n=10); n=11..12 by smarter generation, e.g. only 2-connected graphs, or monotone closure (adding edges only adds cycles). Probably no OEIS entry; a new sequence plus structural description of the maximal "cycle-length sets" would be a genuine contribution.
- Approach: nauty geng with a fast cycle-length bitmask routine; or DP over subsets. Verify with an independent implementation.
- Status: open; page not read in detail for recent progress beyond Verstraete (n - n^{1/10} exponent), and a further improvement is mentioned there.
- Risk: data will not settle the asymptotic questions. Likely to be "OEIS-style partial result" only.

### 6. #1016 Pancyclic graphs: minimal h(n) such that some n-vertex graph with n+h(n) edges has cycles of all lengths 3..n
- Statement: log2(n-1) - 1 <= h(n) <= log2 n + log* n + O(1) (Bondy, proved by Griffin 2013 / George-Khodkar-Wallis). Erdős believed the upper bound is closer to the truth.
- Why attackable: exact h(n) for n up to ~25 via SAT: Hamiltonian cycle + chords structure (a pancyclic graph is Hamiltonian-adjacent: enumerate Hamiltonian cycle plus h+1 chords, check cycle lengths by bitmask DP). The search space is chord sets, which is small: C(n,2) choose about log2 n. Gives h(n) tables that discriminate log2 n + c from log2 n + log* n or 1.5 log2 n.
- Approach: enumerate chord sets up to dihedral symmetry for h = 1..~6, n up to ~40 (at n=40 and h~5 about 780^5/120 ~ 2.4e12, so need pruning by symmetry and incremental cycle-length sets, or SAT). Note a pancyclic graph need not contain a Hamiltonian cycle plus chords in the most general form, but any pancyclic graph is Hamiltonian, so n edges form the Hamiltonian cycle and h extra edges are chords.
- Status: open; forum has a long literature note (Jia 1996: h <= 1.5 log2 n + 1). Asymptotic question is not touched by data.
- Risk: small-n values may already exist in the Lai-Liu 2014 survey; check. Gives a table only.

### 7. #813 Erdős-Hajnal: h(n) = min clique number of an n-vertex graph where every 7 vertices contain a triangle
- Statement: n^{1/3} <~ h(n) <~ n^{1/2}; Bucic-Sudakov 2023: h(n) >> n^{5/12 - o(1)}. 0 comments.
- Why attackable: exact small values h(n) for n <= ~35 by SAT (clique number <= k-1 and "every 7-set contains a triangle", i.e. the complement has no 7-set that is triangle-free in G). A table could suggest extremal structure (blow-ups / Cayley graphs) improving the n^{1/2} upper construction exponent. The 7-set condition is C(n,7) clauses of triangle disjunctions; fine up to n ~ 40.
- Approach: SAT with cardinality + lex symmetry breaking; cube-and-conquer for the harder UNSAT cases.
- Status: open, 0 comments, no activity.
- Risk: asymptotic conclusions from n <= 40 are weak; value is mostly small-case table plus structure hints. Low risk of already solved.

### 8. #600 e(n,r): min edges forcing an edge in >= r triangles, given every edge is in a triangle
- Statement: F_r(n) = max edges with every edge in 1..r-1 triangles; asks whether F_{r+1}(n)-F_r(n) -> infinity and F_{r+1}/F_r -> 1.
- Why attackable: exact F_2(n), F_3(n) for n <= ~20 by SAT/ILP (symmetry-broken). A forum comment gives a reduction: F_3(n) > F_2(n) unless every extremal graph has codegree of non-edges in {0} union [3,inf). Computing F_2, F_3, F_4 tables and extremal graph structure tests this directly and is a legitimate partial result (e.g. "F_{r+1}(n) > F_r(n) for all n in [..]").
- Approach: ILP/SAT with triangle-count constraints per edge (counting via auxiliary triangle variables, n^3/6 variables). Expect n <= 20..25.
- Status: open; 1 forum post with a reduction (active-ish, not claimed).
- Risk: asymptotic questions are not decided by a finite table; ties to Ruzsa-Szemerédi-type structure which is deep.

### 9. #112 Directed Ramsey k(n,m): small values (independent n-set vs transitive tournament on m)
- Statement: every digraph on k vertices has an independent n-set or a transitive tournament TT_m. Known: k(n,m) << n^{m-1}; Larson-Mitchell k(n,3) <= n^2. Unformalised.
- Why attackable: exact values k(3,3), k(4,3), k(3,4) by SAT (orientations of graphs with alpha < n and no TT_m); verification is symmetric. Possibly improves the Larson-Mitchell bound constants.
- Approach: variables per ordered pair (3 states: none, ->, <-); constraints on independent n-sets and TT_m, k up to ~20..30.
- Status: open; not fully checked for small-value literature. Probably small values appear in dynamic survey-type tables for oriented Ramsey numbers.
- Risk: moderate that small values are already tabulated (oriented Ramsey numbers).

### 10. #1159 Blocking sets in projective planes with bounded intersection (does a constant C exist?)
- Statement: for every finite projective plane, is there a point set S with 1 <= |S ∩ l| <= C for all lines l? Erdős-Silverman-Stein get C = O(log n). Appears on Green's open problem list.
- Why attackable: for PG(2,q) q <= ~13 and the non-Desarguesian planes of order 9, solve the ILP "min C s.t. 1 <= |S ∩ l| <= C". If C stays at 3, 4 or 5 for every plane tried, that is evidence; a plane forcing large C would be striking. Also searches for algebraic constructions (Baer-subplane-like, conics plus tangents).
- Approach: ILP/SAT, q^2+q+1 variables and equally many constraints; easily scales to q ~ 31 with CP-SAT.
- Status: open, 1 comment, edited April 2026.
- Risk: data only; the conjecture is about all orders. But a pattern (C(q) bounded by a small constant, with an explicit construction) could become a real theorem for infinite families (e.g. all prime q).

### 11. #642 Hamburger-Szegedy: max edges with every cycle having more vertices than chords
- Statement: is f(n) = O(n)? Best upper bound n (log n)^8 (Draganic-Methuku-Munhá Correia-Sudakov 2024); trivial lower bound linear.
- Why attackable: exact f(n) for n <= ~16 by SAT with lazy cycle constraints. A superlinear-looking sequence would be big news; a clean table with extremal graphs (maybe 2n-3-type) is the realistic outcome.
- Approach: CEGAR: find graph, find violating cycle (cycle with chords >= length), add no-good.
- Status: open (4 comments). Recent paper at n polylog. 
- Risk: low chance of insight; mostly confirms linear behaviour for small n. Listed because it is cheap.

## Interesting but too deep (or too active) for this machine
- #20 sunflower (prize $1000): f(3,3), f(4,3) exact are open but heavily studied; sunflower-free family constructions by SAT might improve lower bounds, but ALWZ-type activity is intense and small cases rarely matter.
- #616 local transversal bound t(r): bounds floor(3r/16+7/8) <= t <= ceil(r/5) coincide for r <= 10 and first leave a gap at r = 11 (t in {2,3}); finite in principle (11-uniform hypergraphs on <= 30 vertices) but far beyond SAT reach.
- #614 f(n,k): a forum note (2026) already reduces it to finite-family Turán problems, and a user flagged "working on it". Avoid.
- #1011 f_r(n): f_4 already settled with Lean proofs in Sept 2026 (Kitamura); active.
- #934 h_t(d): h_3(4)=71 proved with LRAT + Lean in 2026; active (also pc=2).
- #82 regular induced subgraphs: active (Dyson-McKay 2026, 108 certified exact F values already posted). Avoid.
- #1033 Bollobás-Erdős degree-sum triangles: conjecture refuted in July 2026; estimating h(n) still open and active.
- #1013 / #1104 h_3(k), triangle-free chromatic number: min order of a triangle-free k-chromatic graph; h_3(5)=22 known, h_3(6) in [32,40]; hard SAT, active (15 posts). 
- #626, #627 girth/chromatic and chi/omega limits: asymptotic; smallest girth-6 4-chromatic graph order is a possible SAT target but very hard.
- #901 m(5): upper bound 51; improving it (local search for a non-2-colourable 5-uniform hypergraph with < 51 edges) is classical and well-trodden.
- #500, #712, #1157, #1158, #719 hypergraph Turán (K_4^3 etc.): flag-algebra territory; famous deep problems.
- #86 Q_n C4-free density, #1035 hypercube in dense graphs, #576 ex(n;Q_k): small values accessible but long-standing and asymptotic.
- #810 anti-Ramsey C4 (negative answer implies Ajtai-Szemerédi-type results), #809: deep.
- #544, #1030, #77, #1029, #165, #1182 etc.: Ramsey R(3,k)-type asymptotics, deep.
- #61 Erdős-Hajnal, #62 / #738 / set-theoretic Ramsey: not computational.
- #566, #568, #569, #567 size-Ramsey linearity: finite checks don't touch the asymptotic claim.
