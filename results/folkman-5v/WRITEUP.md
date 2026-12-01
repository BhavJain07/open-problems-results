# F_e(3,3; complement of P2 ∪ P3) exists

**Date:** 2026-11-29.

**Problem:** Hassan–Radziszowski–Van Overberghe, arXiv 2605.16542, Problem 1. It was first posed as Xu–Liang–Radziszowski, arXiv 1705.06268, Problem 4.1(a).

**Answer: YES.** There is a finite graph G with no subgraph isomorphic to H = \overline{P_2 ∪ P_3} such that every red/blue colouring of E(G) contains a monochromatic triangle. This completes the 5-vertex classification:

> **For a graph H on 5 vertices, F_e(3,3;H) exists if and only if H contains K_4 or \overline{P_2 ∪ P_3}. Equivalently, H has a K_4 minor.**

The proof is non-constructive. It is a short deduction from the girth Ramsey theorem of Reiher and Rödl (arXiv 2308.15589, Annals of Math. Studies, in press 2026). We found no explicit witness.

## 1. Notation
- **H:** we label H on {a,b,c,d,e} as K_5 − {ab, cd, de}. Its edges are ac, ad, ae, bc, bd, be, ce, so H is K_{2,3} (parts {a,b} and {c,d,e}) plus the edge ce. "H-free" means no subgraph isomorphic to H; the copy need not be induced.
- **Arrowing:** G → (K_3)_r means every r-colouring of E(G) has a monochromatic triangle. For r = 2 this is G → (3,3)^e.

## 2. The key lemma (elementary)
**Lemma 1.** Let G be K_4-free, and suppose every 4-cycle of G has a chord. Then G is H-free.

*Proof.* Suppose G contains H on vertices a, b, c, d, e.
1. a–c–b–d–a is a 4-cycle, so ab or cd is an edge.
2. If ab is an edge, then {a,b,c,e} spans a K_4 (edges ab, ac, ae, bc, be, ce).
3. So cd is an edge. Now a–d–b–e–a is a 4-cycle, so ab or de is an edge.
4. ab gives the K_4 again. de gives a K_4 on {a,c,d,e} (edges ac, ad, ae, cd, ce, de).

Every case contradicts K_4-freeness. ∎

**Lemma 2.** Let 𝔑 be a *forest of triangles* in the sense of Reiher–Rödl, Definition 1.5 with F = K_3: triangles F_1, …, F_m, where each F_j meets the earlier vertex set in at most one vertex, or in an edge of an earlier triangle. Then the union graph ⋃𝔑 is K_4-free and every 4-cycle in it has a chord. The same holds for every induced subgraph. Hence every *partial K_3-forest* is H-free.

*Proof.* Induct on m.
1. When F_m is added, edges between old vertices are old edges, since the connector is a vertex or an old edge.
2. A new vertex v has exactly two neighbours, the other vertices of F_m, and they are adjacent.
3. So a K_4 that uses v would need three neighbours of v: impossible.
4. A 4-cycle through v passes through v's two neighbours, which are adjacent: that edge is a chord.
5. Configurations made only of old vertices are handled by induction.
6. Both properties concern the absence of a configuration, so they pass to induced subgraphs. Then apply Lemma 1. ∎

(Lemma 2 says partial K_3-forests are exactly the chordal K_4-free graphs. We only need the easy direction.)

## 3. The theorem it is combined with
**Girth Ramsey theorem** (Reiher–Rödl, arXiv 2308.15589, Theorem 1.6). For every linear hypergraph F and all r, n ∈ ℕ, there is a linear hypergraph G with G → (F)_r such that every set of at most n vertices of G induces a partial F-forest.

Here we take F = K_3 (a graph, hence linear) and colour the edges of G. Their proof (§13, "Proof of Theorem 1.6") deduces this from Theorem 1.7 / 13.12 by choosing, for each edge inside X, a system copy containing it.

## 4. Main results
**Theorem A.** F_e(3,3;H) exists for H = \overline{P_2 ∪ P_3}. More generally, F_e(3,…,3;H) exists for every number of colours r.

*Proof.*
1. Apply Theorem 1.6 with F = K_3, r = 2 (or any r) and n = 5. This gives a finite graph G with G → (K_3)_r in which every 5-set of vertices induces a partial K_3-forest.
2. If G contained H, the five vertices of the copy would induce a partial K_3-forest containing H. That contradicts Lemma 2.

n = 4 already suffices: Theorem 1.6 with n = 4 makes G K_4-free with every 4-cycle chorded, and Lemma 1 applies. ∎

**Theorem B (general criterion).** Let H be any finite graph that is not a subgraph of a K_4-free chordal graph. Equivalently, H has treewidth ≥ 3, i.e. H has a K_4 minor. Then F_e(K_3,…,K_3 [r colours]; H) exists for every r ≥ 2.

*Proof.* Same argument with n = |V(H)|. The union of a forest of triangles is chordal and K_4-free, because it is built from triangles by clique-sums along cliques of size ≤ 2. So every n-set of G induces a chordal K_4-free graph, which cannot contain H. ∎

**Converse for many colours.** Reiher–Rödl–Schacht (arXiv 2502.09830, Theorem 1.3, for F a cycle, here C_3 = K_3) show the following: for every forest of triangles 𝔑 there is an r with the property that every graph G →(K_3)_r contains ⋃𝔑.

Every K_4-free chordal graph is an induced subgraph of such a union. To see this, take a perfect elimination ordering: each vertex has a back-neighbourhood that is a clique of size ≤ 2, and we complete it to a triangle with fresh vertices.

Hence for every H of treewidth ≤ 2, F_e^r(3;H) fails to exist for some r. Together with Theorem B:

> **F_e(K_3,…,K_3 [r colours]; H) exists for all r if and only if H has a K_4 minor.**

For r = 2 alone, the K_4-minor condition is sufficient but not necessary. For example, K_6 → (3,3)^e and K_6 avoids every 7-vertex graph.

**Corollary C (all 5-vertex graphs, r = 2).** F_e(3,3;H) exists ⇔ K_4 ⊆ H or \overline{P_2∪P_3} ⊆ H ⇔ H has a K_4 minor.

*Proof.*
- **"If":** Folkman's theorem (for K_4 ⊆ H) and Theorem A, using monotonicity.
- **"Only if":** every other 5-vertex graph is a subgraph of the gem K_1+P_4 or of the book B_3 = K_2+3K_1. Neither F_e(3,3;K_1+P_4) nor F_e(3,3;B_3) exists (Xu–Liang–Radziszowski, Theorems 8 and 6), and non-existence passes to subgraphs.
- **Computer check:** `scripts/classify5.py` (output in `logs/classify5.out`) checks all of these claims over the 34 graphs on 5 vertices:
  - exactly 7 graphs avoid every K_4-free chordal supergraph;
  - they are the 5 graphs containing K_4, plus W_5, plus \overline{P_2∪P_3};
  - every other graph is ⊆ gem or ⊆ B_3;
  - the criterion coincides with having a K_4 minor. ∎

This also re-derives the existence of F_e(3,3;W_5) (since W_5 ⊇ H), which 2605.16542 proved explicitly with a 64-vertex graph. In the language of Xu–Liang–Radziszowski, the answer to their Problem 4.1(a)/(b) is YES/YES.

## 5. Bounds
- **Lower bound:** 21 ≤ F_e(3,3;4) ≤ F_e(3,3;H). This is Corollary 4 of 2605.16542 (a minimal witness is K_4-free) combined with Bikov–Nenov.
- **Upper bound:** finite, but we have no usable explicit value. The partite construction behind the girth Ramsey theorem is explicit in principle but astronomically large.
- **Note:** any explicit H-free witness on N vertices would give F_e(3,3;4) ≤ N. So a witness with N < 786 would improve the famous Lange–Radziszowski–Xu bound.

## 6. Explicit attempts (negative, certified)
1. **Known (3,3)^e-arrowing / Folkman candidate graphs all contain H.** `scripts/hfree.py` finds explicit copies (a, b, c, e, d) in:
   - G_127 = L(127,5) (Exoo's cubic-residue graph);
   - L(785,53);
   - G_786 (Lange–Radziszowski–Xu witness for F_e(3,3;4) ≤ 786);
   - G(941,5) (Dudek–Rödl).

   Dense circulants have pairs with many common neighbours spanning edges.
2. **The natural H-free candidates do not arrow.**
   - *Why these graphs:* any distance-regular graph with c_2 ≤ 2 whose local graph is triangle-free is automatically H-free and K_4-free. The locally Petersen graphs satisfy the conditions of 2605.16542, Theorem 3: the links are triangle-free and C_4-free, every edge lies in 3 triangles, and the degree is 10 ≥ 8.
   - *Construction:* `scripts/lp_graphs.py` builds three graphs and checks their intersection arrays and local graphs:
     - the Conway–Smith graph (63 vertices, {10,6,4,1;1,2,6,10}), as a Z_3-voltage cover of K(7,2);
     - the Doro graph (65 vertices, {10,6,4;1,2,5}), from the Baer sublines PG(1,5) ⊂ PG(1,25) in one PSL(2,25)-orbit, adjacent when disjoint;
     - K(7,2) (21 vertices), which contains H.
   - *Result:* Conway–Smith and Doro are both H-free and K_4-free (`scripts/hcheck_file.py`), but both have good 2-colourings. kissat found them, and the independent checker `scripts/verify_colouring.py` verified them (`certs/*.col`). So neither arrows.
3. **Why SAT-scale explicit witnesses look out of reach.** Let G be H-free and K_4-free, and let u be a vertex with link L_u.
   - The triangles on a link edge xy other than uxy have apices outside N[u].
   - Two different link edges cannot share an apex v: otherwise C(u,v) would contain an edge and ≥ 3 vertices, giving a copy of H.
   - Hence |V(G)| ≥ 1 + d(u) + Σ_{xy ∈ E(L_u)} (τ(xy) − 1), where τ(xy) is the number of triangles on xy. This bound is rigorous.

   We add a heuristic on top of it. Random NAE-3-SAT becomes unsatisfiable at about 2.1 clauses per variable, and here that ratio is (average τ)/3. So a "generic" witness needs average τ ≳ 6. Links must have girth ≥ 5, so by the Moore bound the degree is ≳ 40, and the count above then gives roughly ≥ 700–1000 vertices. Proving UNSAT at that size is beyond SAT (even G_127 → (3,3)^e is still open). We therefore stopped the explicit search. No UNSAT (arrowing) certificate exists for any explicit H-free graph.

## 7. Formalisation (Lean 4 + Mathlib, `formal/Formal/Folkman/CoP2P3.lean`)
The file uses only the standard axioms `propext`, `Classical.choice` and `Quot.sound`. It has no `sorry` and no `native_decide`. Check it with `lake env lean Formal/Folkman/CoP2P3.lean`. It proves:
- `H_eq_compl`: the formal H is the complement of P_2 ∪ P_3, by `decide`.
- `not_contains_H_of`: Lemma 1, for graphs on an arbitrary type.
- `TriForest.noK4`, `TriForest.c4Chorded` and `TriForest.not_contains_H`: Lemma 2, for unions of forests of triangles. Our `IsTriForest` is slightly more permissive than RR Definition 1.5.
- `exists_Hfree_arrowing_of_girthRamsey`: Theorem A, *conditional* on the hypothesis `GirthRamseyK3`. This hypothesis is RR Theorem 1.6 for F = K_3, r = 2, n = 5, stated with an explicit `Arrows33` and `PartialForest5`.

## 8. Trust base
- **Girth Ramsey theorem** (Reiher–Rödl, about 137 pages, in press). This is the only deep input, and it is **not** formalised. We rely on Theorem 1.6 as stated in the arXiv version. We read the statement and its deduction from Theorem 1.7 in §13, but we did not re-verify the main proof.
- **Lemmas 1 and 2:** elementary and Lean-checked.
- **Corollary C "only if":** relies on Xu–Liang–Radziszowski, Theorems 6 and 8 (short, elementary proofs, re-read by us), plus the computer enumeration in `classify5.py`.
- **Converse for many colours:** relies on Reiher–Rödl–Schacht, Theorem 1.3. It is not needed for the answer to Problem 1.
- **Negative explicit results:** good colourings checked by an independent Python checker.

## 9. Novelty assessment
- **What is new:** the answer to an explicitly posed open problem (2017, restated 2026), the clean criterion "K_4 minor" for all r, and the completed 5-vertex table.
- **What is not new:** the mathematical depth is entirely in Reiher–Rödl. Our contribution is the observation that their local-forest structure (all small vertex sets chordal and K_4-free) excludes \overline{P_2∪P_3}. We consider it likely that the Folkman community had not connected the two, since the 2026 paper poses the question as open. An audit should still ask the girth-Ramsey authors' circle whether the consequence is folklore.

## Files
- `STATUS_CHECK.md`, `STATUS.md`
- `scripts/hfree.py`: H-copy finder, and the checks on G127 / L(785,53) / G786 / G941.
- `scripts/lp_graphs.py`: builds K(7,2), Conway–Smith and Doro.
- `scripts/hcheck_file.py`: H and K_4 check for an edge-list file.
- `scripts/arrow_cnf.py`: CNF that is UNSAT ⇔ G → (3,3)^e.
- `scripts/model_to_colouring.py`, `scripts/verify_colouring.py`: independent good-colouring checker.
- `scripts/classify5.py`: 5-vertex classification checks.
- `graphs/*.edges`, `cnf/*.cnf`, `certs/*.col` (good colourings), `logs/`.
- `tools/` (gitignored): cadical, kissat, drat-trim, cake_lpr binaries. Only kissat was used, since all instances were SAT.

## Audit corrections (2026-11-29, see audit/AUDIT.md)
- **Proof CONFIRMED in every step.** Novelty is narrower than §9 claimed. The r-colour "K4-minor" criterion is NOT new: it is in Y. Wigderson's PCMI 2025 notes (Theorem 17.10, attributed to Reiher–Rödl; https://www.ias.edu/sites/default/files/Notes12.pdf). Remove it from "what is new".
- **What is ours:** connecting that known consequence to Problem 1 of Hassan–Radziszowski–Van Overberghe 2026 (also Problem 3(b) of Hassan et al. 2021, arXiv 2110.03121, and Problem 4.1(a) of Xu–Liang–Radziszowski 2017), which their papers still list as open. Also the full 5-vertex table, best stated as: F_e(3,3;H) exists ⇔ H contains K4 or the subdivided K4.
- **Converse argument:** add the missing sentence: the shared pair is an edge of an earlier triangle.
- **Outward steps** (each needs the user's OK): a 2–3 page arXiv note; emails to Radziszowski / Van Overberghe and Reiher / Rödl.
- **Still genuinely open:** an explicit H-free witness, or any explicit upper bound.
