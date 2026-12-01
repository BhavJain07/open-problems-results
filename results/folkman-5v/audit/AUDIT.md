# Adversarial audit: existence of F_e(3,3; complement of P2 ∪ P3)

**Date:** 2026-11-29. **Auditor:** independent referee-style pass. I wrote no files outside `folkman-5v/audit/`.

**Bottom line:**
- **The mathematics is correct.** F_e(3,3; \overline{P_2∪P_3}) exists. The deduction from Reiher–Rödl (RR) Theorem 1.6 is valid, and I found no gap I could exploit.
- **The novelty claim must be cut back substantially.** The general criterion (Theorem B plus its many-colour converse) is already stated in the literature. Yuval Wigderson's PCMI 2025 lecture notes (IAS) give it as Theorem 17.10, attributed to Reiher–Rödl: *"A graph F is Ramsey obligatory for K_3 iff F is a subgraph of a triangle tree."* Triangle trees are exactly 2-trees, so this criterion is "no K_4 minor". It is followed by: "given any graph F which is not a subgraph of a triangle tree, Reiher and Rödl are able to construct a graph G which is q-color Ramsey for K_3, yet does not contain F as a subgraph."
- **Consequence:** H = \overline{P_2∪P_3} is the once-subdivided K_4, so the answer to Problem 1 is a one-line instance of a published (lecture-note) statement. That statement predates the problem's 2026 restatement, and the Folkman-number authors were evidently unaware of it: 2605.16542 does not cite Reiher–Rödl.

## Verdicts per claim

| # | Claim | Verdict |
|---|---|---|
| 1 | Definition of F_e(3,3;H) matches the source papers | **CONFIRMED** |
| 2 | Lemma 1 (K_4-free + every C_4 chorded ⇒ H-free) | **CONFIRMED** (by hand, Lean, exhaustive check) |
| 2' | Lemma 2 (union of a K_3-forest is K_4-free and chordal, so partial K_3-forests are H-free) | **CONFIRMED** |
| 3 | Instantiation of RR Thm 1.6 (F = K_3, r = 2, n = 5, or even n = 4) | **CONFIRMED** (minor cosmetic caveats, below) |
| A | Theorem A: F_e(3,3;H) exists, and F_e^r(3;H) exists for all r | **CONFIRMED** |
| B | Theorem B + converse: exists for all r ⇔ H has a K_4 minor | **CONFIRMED, but NOT NEW** (Wigderson PCMI 2025, Thm 17.10, attributed to RR; RR §1 also remarks on the easy direction) |
| C | 5-vertex classification for r = 2 | **CONFIRMED** (XLR Thms 6 and 8 re-checked; monotonicity direction correct; independent recomputation agrees) |
| L | Lean file | **CONFIRMED** (compiles; standard axioms; the hypothesis is faithful and in fact weaker than RR 1.6) |
| N | Novelty: "answer to an open problem, new K_4-minor criterion" | **DISPUTED.** The criterion is known. Only the observation that it settles Problem 1 / XLR 4.1(a) appears unrecorded. |
| §6 | Negative explicit results (Conway–Smith, Doro do not arrow; G127 etc. contain H) | **CONFIRMED** (spot-checked Conway–Smith and Doro) |

## 1. Definitions (CONFIRMED)
- **Xu–Liang–Radziszowski, arXiv 1705.06268 v2, §1.**
  - F_e(H_1,H_2;H) is "the smallest integer n for which there exists an H-free graph G of order n such that G → (H_1,H_2)^e".
  - G → (H_1,H_2)^e means every red/blue edge colouring has a red H_1 or a blue H_2 *subgraph*.
- **Hassan–Radziszowski–Van Overberghe, arXiv 2605.16542 v1, §1.1.** The definition is the same: "smallest number of vertices of any graph G such that G is H-free and G → (a_1,…)^v; edge Folkman numbers … similarly".
- **H-free means no subgraph, not "no induced subgraph".** The sources' own arguments force this reading:
  - "each edge belongs to at most one K_3 in any J_4-free graph" is only true for non-induced J_4;
  - the proof of HRV Theorem 3(1) says "K_4 + a vertex adjacent to two of its vertices forms \overline{P_2∪P_3}", which is a non-induced containment.
- **The graph is the complement.** The overline is lost in plain-text extraction, but XLR Theorem 9 says explicitly "the complement of P_2 ∪ P_3". HRV 2605.16542 Problem 1 is the same graph. So H = K_5 − {ab, cd, de} = K_{2,3} + one edge in the 3-side, which matches the writeup and the Lean `H_eq_compl`.
- **The claim matches** "G → (3,3)^e and G contains no (non-induced) copy of H". Note that a graph avoiding all non-induced copies also avoids induced ones, so the claim is the stronger of the two readings in any case.
- **Earlier posing:** the problem was also posed as Problem 3(b) in Hassan et al., arXiv 2110.03121 (2021). STATUS_CHECK should mention this history.

## 2. Key lemma (CONFIRMED)
- **By hand:** a–c–b–d is a 4-cycle, so its chord is ab or cd.
  - ab gives a K_4 on {a,b,c,e}.
  - cd: then a–d–b–e is a 4-cycle, so its chord is ab or de. ab again gives a K_4 on {a,b,c,e}; de gives a K_4 on {a,c,d,e}.
  - Every edge used is in H or is the chord being assumed. The proof is correct.
- **Exhaustive check** (`audit/audit_checks.py`, written from scratch):
  - all 1024 labelled graphs on 5 vertices: 768 satisfy the hypothesis, 0 contain H;
  - all 32768 labelled graphs on 6 vertices: 15391 satisfy the hypothesis, 0 contain H.
  - Five vertices already constitute a complete proof. Both hypotheses are hereditary and H has 5 vertices, so a counterexample on any number of vertices restricts to a 5-vertex counterexample. Larger n adds nothing, which is why I did not run 7–8 vertices.
- **Lemma 2:**
  - 400 random triangle forests, built under RR Def. 1.5 exactly (connector empty, a single vertex, or an edge of an earlier triangle). Every union was K_4-free and chordal, and no 5-subset contained H.
  - The inductive proof in the writeup is right. Under (ii) the connector z_j must be a 2-set that is an edge of an earlier copy, and |z_j| = 3 is impossible because z_j must be an edge. So old–old adjacencies never increase, and each new vertex has exactly two, mutually adjacent, neighbours.

## 3. Reiher–Rödl instantiation (CONFIRMED; cosmetic caveats)
**Source.** I read arXiv 2308.15589 v1 and also the final version on Reiher's homepage (`girth-final.pdf`). Theorem 1.6, Definition 1.5 and the §13 proof are textually the same in both.

**Definition 1.5.**
- A set N of copies of F is a forest if some enumeration has every z_j = (∪_{i<j} V(F_i)) ∩ V(F_j) satisfy (i) |z_j| ≤ 1, or (ii) z_j ∈ (∪_{i<j} E(F_i)) ∩ E(F_j).
- G is a *partial F-forest* if it is an **induced** subhypergraph of ∪N.

**Theorem 1.6.** For every linear F and all r, n there is a linear H with H → (F)_r such that every X ⊆ V(H) with |X| ≤ n induces a partial F-forest.

**Checks.**
- **Edge colourings, not vertex colourings.** Footnote on p. 2: "Henceforth all colourings are colourings of edges." The arrow asks for an *induced* monochromatic copy, which for K_3 is just a triangle. So H → (K_3)_2 is exactly G → (3,3)^e.
- **Uniformity.** F = K_3 is a linear 2-graph, so H is a simple graph. The paper's arrow is for k-uniform F and k-uniform H. Even if one read H as non-uniform, passing to its 2-uniform part would preserve both properties.
- **Locality.** K_4-freeness and the chorded-C_4 condition are properties of 4-sets, and H-freeness is a property of 5-sets. So n = 5 suffices, and n = 4 already suffices via Lemma 1. The writeup's remark on this is correct.
- **Strength of what is used.** The argument needs "induced subgraph of a K_4-free chordal graph". It would survive even if "partial" meant a non-induced subgraph, because H is not a subgraph of any K_4-free chordal graph (§4 below). So it does not depend on the induced/non-induced reading of Def. 1.5.
- **Deduction of 1.6 in §13, p. ~6756.** It applies Theorem 1.7 with n' = n^k, fixes one system copy per edge inside X, and calls Theorem 1.7 to complete N^- to a forest N. Then H[X] = (∪N)[X] up to isolated vertices.
  - Two cosmetic flaws in RR's text: "X ⊆ E(H)" should read V(H), and vertices of X isolated in H[X] that lie in no chosen copy are not literally in V(∪N).
  - Both are trivially repaired: add a fresh disjoint abstract copy, since Def. 1.5 copies need not lie in H. Neither affects the application.

**Caveats (not errors).**
- The entire depth is in RR (about 137 pp., Annals of Math. Studies). It is not formalised, and the writeup does not hide this.
- The writeup says "every 5-set". RR gives "≤ n". These are equivalent here.

## 4. Generalisations
**Theorem B (CONFIRMED).**
- A union of K_3-forests is built by clique-sums of triangles along K_1 or K_2, so it is chordal with ω ≤ 3. Every n-set of G therefore induces a K_4-free chordal graph.
- "H ⊆ some K_4-free chordal graph" ⇔ tw(H) ≤ 2 ⇔ no K_4 minor. This is standard: chordal with ω ≤ 3 means tw ≤ 2, and partial 2-trees are subgraphs of 2-trees, which are chordal and K_4-free.

**Converse via Reiher–Rödl–Schacht 2502.09830 v2, Thm 1.3 (CONFIRMED).**
- The statement is: "Let F be a cycle or a balanced complete multipartite graph with ≥ 2 edges. For every forest of copies of F there is r such that every G →^{n.n.i.} (F)_r contains ∪(forest)." K_3 = C_3 qualifies.
- The perfect-elimination embedding of a K_4-free chordal graph into a triangle-forest union is correct.
  - It needs one sentence the writeup omits: the connector {x,y} is an edge *of an earlier copy*. This holds because every edge is created inside the triangle of its later endpoint.
  - The embedding is induced: fresh vertices are adjacent only within their own triangle.
- RR §1 already says "It is not difficult to see that every such forest of copies of F needs to be contained in every Ramsey hypergraph of F with sufficiently many colours." So RRS is a convenient citation, not a necessity.

**Novelty of B: NOT NEW.** Wigderson's PCMI 2025 notes, Def. 17.7 / 17.8 / Thm 17.10 (https://www.ias.edu/sites/default/files/Notes12.pdf, §17, p. 69–70), state the full criterion with explicit attribution to RR:
- F is Ramsey-obligatory for K_3 (for all large q) ⇔ F is a subgraph of a triangle tree (a 2-tree) ⇔ no K_4 minor.
- The notes also state the avoidance consequence for F not of that form.

**Corollary C, r = 2 classification (CONFIRMED).**
- **XLR Theorem 6** (B_3 = K_2 + 3K_1).
  - A B_3-free G has links of maximum degree ≤ 2, so each link component is bipartite or an odd cycle.
  - Take a minimum-order G and any vertex u. G − u is still B_3-free, so by minimality some colouring of G − u has no monochromatic triangle, and it extends to u. So no B_3-free graph arrows.
  - I re-checked the extension rule: an odd cycle is split as U_1 (one edge e) and U_2 (independent), and the spokes to U_1 get the colour opposite to χ(e). It is valid.
- **XLR Theorem 8** (gem K_1 + P_4). The links are P_4-free, so their components are stars (bipartite) or K_3, and the same extension works. This is valid.
- Both are genuinely *non-existence of F_e(K_3,K_3;·)* results, proved via edge colourings.
- **Monotonicity direction is correct.**
  - If H' ⊆ H and every (3,3)^e-arrowing graph contains H, then every such graph contains H'. So non-existence passes to subgraphs.
  - Existence passes to supergraphs: an H'-free witness is H-free.
- **Independent recomputation** (my own code, not `classify5.py`). Over all 34 isomorphism classes on 5 vertices, these four criteria coincide:
  - (a) contains K_4 or H;
  - (b) is not a subgraph of the gem or of B_3;
  - (c) has a K_4 minor (brute-force branch sets);
  - (d) is not a subgraph of any K_4-free chordal graph. Five vertices suffice here, since one can restrict to the image of V(H).
- **Exactly 7 classes qualify:** K_4 ∪ K_1, K_4 + pendant, K_4 + a degree-2 vertex, J_5, K_5, W_5, and H.
- **Disconnected graphs.** XLR Thm 9 covers only connected graphs. The disconnected 5-vertex graphs are all subgraphs of gem or B_3, or contain K_4, and the computation covers them. I also inspected `classify5.py`: its logic is sound and its output agrees with mine.
- **H = once-subdivided K_4** (checked). This is the cleanest way to state Corollary C: the minimal 5-vertex graphs with a K_4 minor are K_4 ∪ K_1 and the subdivided K_4.

## 5. Lean (CONFIRMED)
- **Compiles.** `cd formal && lake env lean Formal/Folkman/CoP2P3.lean` exits 0 (about 4.5 min wall time, mostly Mathlib import).
- **Axioms.** All four `#print axioms` report only `[propext, Classical.choice, Quot.sound]`. There is no `sorry`, `admit`, `native_decide`, or `axiom` declaration.
- **The `GirthRamseyK3` hypothesis is faithful, and in fact *weaker* than RR 1.6**, so RR 1.6 implies it:
  - it uses only r = 2;
  - it only constrains injective `Fin 5 → V`;
  - `PartialForest5` asks for an *induced* embedding into the union of an `IsTriForest`, and that notion is more permissive than Def. 1.5 (it allows `z ⊆ S`, whose only extra case is a duplicate triangle);
  - `Arrows33` colours `Sym2 V` with no restriction to edges, which is equivalent;
  - `W : Type` in universe 0 is harmless.
- **Main theorem.** `∃ V [Fintype V] G, Arrows33 G ∧ ¬ Contains G P23ᶜ`, where `Contains` means non-induced containment by an injective homomorphism. This is exactly "F_e(3,3; \overline{P_2∪P_3}) exists".
- **The theorem is conditional, as disclosed.** Its value is in checking the combinatorial core: Lemma 1, Lemma 2, and the fidelity of H.
- **Possible improvement.** The hypothesis could be weakened to the n = 4 local conditions (`NoK4` and `C4Chorded` on every 4-set), which would make the trust interface even smaller. This is optional.

## 6. Novelty assessment (DISPUTED as stated in WRITEUP §9)
**What exists already.**
- **RR 2023, Thm 1.6.** This is the tool. RR do not mention Folkman numbers, chordality or treewidth; I grepped both the arXiv and final versions.
- **RRS 2025/2026.** No mention of Folkman numbers or these graphs.
- **Wigderson, PCMI 2025 lecture notes, Theorem 17.10.** This *is* the general criterion (all q colours), explicitly attributed to Reiher–Rödl. It is presented as a known consequence, together with the remark that it re-proves the k = 3 case of Folkman's theorem. So Theorem B and the "iff K_4 minor (for all r)" statement are **known / folklore** within structural Ramsey theory.

**What appears unrecorded.**
- The observation that this criterion settles HRV Problem 1, XLR Problem 4.1(a) and Hassan et al. 2021 Problem 3(b), because \overline{P_2∪P_3} is the subdivided K_4.
- Also unrecorded: the r = 2 five-vertex table it completes, and re-deriving F_e(3,3;W_5) non-constructively.

**Were HRV aware?**
- HRV 2605.16542's reference list has no Reiher–Rödl entry; its only "girth" reference is Lazebnik–Verstraëte.
- My searches (arXiv / web, Nov 2026, for citations of the problem and for "girth Ramsey" + Folkman) turned up no resolution and no remark connecting the two.
- So the Folkman community had not made the connection. The structural-Ramsey community had the general statement but did not name the Folkman instance.

**Verdict.** This is a *bridging observation*: correct, useful to the Folkman community, and settling a named open problem. It is not a new theorem. Under the user's "novelty weighted heavily" rubric it scores low-to-moderate.

## 7. Issues to fix in WRITEUP / STATUS
1. **§9 Novelty.** Remove "the clean criterion 'K_4 minor' for all r" from "what is new". Cite Wigderson PCMI 2025 Thm 17.10 (attributed to RR) as prior statement of Theorem B + converse. Reframe Theorem A as "an immediate corollary of a known consequence of RR, apparently unnoticed in the Folkman literature".
2. **STATUS_CHECK.** Add the Hassan et al. 2021 (arXiv 2110.03121) Problem 3(b) history and the Wigderson-notes prior art.
3. **Converse paragraph.** Add the sentence that the connector {x,y} is an edge of an earlier triangle, which is needed for Def. 1.5(ii).
4. **Corollary C.** State the slicker equivalent: "contains K_4 or the subdivided K_4". \overline{P_2∪P_3} *is* the 1-subdivision of K_4.
5. **§3.** Optionally note RR's §13 typo ("X ⊆ E(H)" for V(H)) so referees do not trip over it. It is harmless.
6. **"STATUS: SOLVED".** Keep the status, but qualify it everywhere as "answered by direct application of the RR girth Ramsey theorem (general criterion already in Wigderson's PCMI 2025 notes)".

## 8. Publishable as a short note?
- **As a research article: no.** A referee who knows the area will point to RR / Wigderson Thm 17.10, and the mathematical content is a two-line corollary.
- **As a 2–3 page arXiv note** ("Remarks on F_e(3,3;H) for 5-vertex H via the girth Ramsey theorem"): **yes, reasonable**, provided RR are credited and the Wigderson notes are cited. It could go to arXiv math.CO, or to a venue like *Electronic J. Combin.* (short-note section) or *Australas. J. Combin.*, but acceptance is uncertain because of folklore status.
  - It would contain the observation, the full r = 2 five-vertex classification, the H ⊆ W_5 re-derivation, the lower bound F_e(3,3;H) ≥ F_e(3,3;4) ≥ 21, and the certified negative explicit results (Conway–Smith and Doro are H-free and K_4-free but not arrowing).
- **The most valuable action** is to email Radziszowski / Van Overberghe (problem posers) and Reiher / Rödl. A joint remark, or inclusion in the journal version of 2605.16542, is the likely best outcome.
- **The open quantitative question remains genuinely open and interesting:** any explicit H-free witness, or any finite explicit upper bound.

## Files
- `audit/audit_checks.py`: independent checks (Lemma 1 exhaustive on 5 and 6 vertices, random RR forests, 34-class classification with four criteria, H ≅ subdivided K_4). Runtime is about 35 s. Output:
  ```
  Lemma 1, all labelled graphs on 5 vertices: 768 satisfy hypothesis, 0 contain H
  Lemma 1, all labelled graphs on 6 vertices: 15391 satisfy hypothesis, 0 contain H
  random RR triangle forests: violations = 0
  classification: 7 of 34 classes contain K4 or H; criteria (a)-(d) agree: True
  H isomorphic to subdivided K4: True
  ```
- **Spot checks of §6:**
  - `verify_colouring.py` confirms valid good colourings for Conway–Smith (63 vertices, 315 triangles) and Doro (65 vertices, 325 triangles).
  - My own common-neighbourhood test confirms both are K_4-free and H-free, and that K(7,2) contains H.
