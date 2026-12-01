# Šoltés fraction above 4/5: attempt write-up

**Question** (Dobrynin, arXiv:2611.09416, Nov 2026). Is there a connected graph G ≇ C₁₁ with Šoltés fraction R₀(G) > 4/5?

- R₀(G) is the fraction of vertices v such that G − v is connected and W(G − v) = W(G).
- Dobrynin's 2400-vertex 4-regular graph attains exactly 4/5.

**Outcome: NO PROGRESS on the question itself.** No graph with R₀ > 4/5 was found. What we did produce:

- an exhaustive negative result for n ≤ 9;
- a systematic map of the natural single-condition constructions, with near misses and an explanation of why they fail;
- a reusable Lean pipeline (faithful statement plus a distance-certificate lemma). It is sanity-checked on C₁₁.

## 1. Set-up and the main mechanism (hub gadgets)

Write Δ(v) = W(G) − W(G − v) = T(v) − inc(v), where:

- T(v) is the transmission of v;
- inc(v) is the total increase of distances among the other pairs when v is deleted.

Dobrynin's 4/5 graph and Dobrynin's G(d,r) family are both **hub gadgets** over an arc-transitive base graph H of valency d:

- **Ports.** Each vertex x of H becomes d "ports", one per arc (x,u).
- **External edges.** Port (x,u) is joined to port (u,x).
- **Port graph F.** Ports at the same x are joined by a graph F (∅, K_d, or a C_d invariant under the local action).
- **Hubs.** Add r hubs per x, each adjacent to all d ports of x.

If Aut(H) is arc-transitive and F is invariant, all ports form one orbit. Then "ports are Šoltés" is a **single integer equation** Δ_port = 0, and R₀ = d/(d + r). Exceeding 4/5 needs one of:

- r = 1 and d ≥ 5;
- r = 2 and d ≥ 9;
- some other orbit structure in which the Šoltés orbit has more than 4/5 of the vertices.

**Scaling heuristic.** For fixed H, Δ ≈ B·S − B²·P, where B = d + r is the gadget mass. Zero needs B ≈ S/P. Tree-like H, with unique geodesics and long detours, has large P. With B = d + 1, only very tree-like bases come near zero.

We validated the code against known values:

- W(C₁₁) = 165, with all 11 vertices Šoltés.
- G(2,1), the 12-vertex 2/3 graph, has 8 Šoltés vertices.
- Dobrynin's Theorem-1 member G(30,26) (n = 3360) has Δ_port = 0 exactly.

## 2. Results

### 2a. Exhaustive small graphs (scripts/smalln.py, results/smalln.txt)

All connected graphs on n ≤ 9 vertices were generated up to isomorphism (pynauty certificates, vertex augmentation).

| n | connected graphs | max # Šoltés vertices |
|---|---|---|
| ≤ 6 | — | 0 |
| 7 | 853 | 1 |
| 8 | 11,117 | 1 |
| 9 | 261,080 | 2 |

So no graph with n ≤ 9 has R₀ > 4/5; in fact R₀ ≤ 2/9 there. This is very likely already known, and it is only a sanity check.

### 2b. Hub gadgets over generalised polygons and other arc-transitive bases (lottery1/2, sides.txt)

Bases tested:

- generalised polygons (bipartite Moore graphs): PG(2,q) for q ≤ 9 and the GQ W(q) for q ≤ 5 (and W(7));
- odd graphs and doubled odd graphs;
- Hoffman–Singleton.

Gadget variants: F ∈ {∅, K_d}; r ∈ {0,1,2,3}; hub cliques; pendant leaves on hubs; hub–hub and hub–neighbour-port decorations; side-dependent gadgets (different (F, r) on points and lines). Every vertex orbit is evaluated (pynauty).

Closest single-condition configurations (all ports in one orbit, R₀ would be d/(d+1)):

| base H | d | n | Δ_port with F = K_d, r = 1 |
|---|---|---|---|
| PG(2,4) incidence | 5 | 252 | **+99** |
| W(5) incidence | 6 | 2184 | **+144** |
| W(4) incidence | 5 | 1020 | −885 |
| PG(2,5) | 6 | 434 | +382 |
| PG(2,7), PG(2,8), PG(2,9) | 8–10 | 1026–2184 | +1548 … +3794 (r = 2 for d ≥ 9 still +1733 / +2864) |
| odd graphs O₅, O₆, doubled O₅ | 5–6 | 756–6468 | +3459 … +66422 |

The PG(2,4) row was cross-checked by an independent pure-Python run.

Vertex-transitive (r = 0, i.e. arc graphs) values: A(W(2)) = −115 (n = 90), A(W(3)) = +40 (n = 320), A(PG(2,2)) = +21 (n = 42). A zero here would be a Šoltés graph.

Two-orbit near misses (both port orbits must vanish):

- W(5) with hubs ×2 on lines only and F = K₆ on points only: Δ = (+996, **−20**), R₀ would be 6/7.
- PG(2,4) with one hub plus a pendant leaf on lines only: Δ = (+90, −30).
- W(4) with hubs on points only: Δ = (+67, +125), R₀ would be 10/11.

No configuration had a Šoltés orbit of size > 4n/5.

### 2c. Generic arc-transitive bases are not tree-like enough (cayleygad.c, cosgad.c, haargad.c, circgad.c)

The same gadget was placed on many base families:

- arc-transitive circulants;
- Haar graphs of Z_N with multiplicative S;
- normal Cayley graphs of PSL(2,p), PGL(2,p), S₆, A₇;
- coset graphs Cos(Γ, ⟨k⟩, ⟨k⟩t⟨k⟩), i.e. arc-regular quotients of Z_d * Z₂ in A₅ … PSL(2,19).

These give Δ_port ≫ 0, with inc/T ≤ 0.80 at d = 5, 6, and the gap barely closes as the group grows. Only the near-Moore bases (generalised polygons) reach inc/T ≈ 1.

### 2d. Orbital lotteries (orblot.c, orbdriver.py)

Every graph invariant under a group A that is transitive on ports keeps the single-condition structure. These graphs are exactly the unions of A-orbitals.

- **PG(2,4) gadget group** (|A| = 241,920; 18 orbitals): all invariant graphs with ≤ 8000 edges were checked: 25,136 of the 2¹⁸ orbital unions, including the 2,024 with ≤ 3000 edges. None has R₀ > 4/5. Toggling 1–6 orbitals at distance ≤ 5 (about 10⁴ graphs each for r = 1, 2) gave none within |Δ| < 10.
- **W(4) gadget** (17 orbitals at distance ≤ 6, subsets ≤ 3): every addition jumps Δ from −885 to ≥ +1791.
- **Vertex-transitive arc graphs** A(W(2)) (all 4096 orbital graphs), A(PG(2,3)), A(O₄), A(W(3)): no Δ = 0. A zero would have been a Šoltés graph.

### 2e. Why the natural routes fail (the obstruction we hit)

**(i) Symmetric modifications are coarse.** Any A-invariant change adds or removes at least |ports|/2 edges. Each such change moves Δ_port by Θ(T), several hundred to a few thousand here. So the single equation Δ_port = 0 becomes a lottery with about 1/(several hundred) chance per configuration. The near-zero configurations are few: essentially generalised polygons of order 4–5. All our modifications of the near-zero ones push Δ further positive.

**(ii) Cambie's tuning trick does not reach 4/5.** Cambie (arXiv:2406.03451) attaches a pendant tree at a centre c. That shifts Δ uniformly, but only for vertices that lie on no geodesic from c. In every tree-like base this is at most the last BFS layer, about ≤ 1/2 of the ports for polygons. Cambie's own conditional 5/7 is the best this gives at valency 7.

**(iii) Serial ports cannot both be Šoltés.** Our derivation: if an H-edge is realised by a path of two port vertices p₁–p₂ (in an edge-flip-symmetric setting), then Δ(p₁) − Δ(p₂) = T_{G−p₂}(p₁) − T_{G−p₁}(p₂) ≈ −2n ≠ 0. The same computation with ≈ −n applies to a middle vertex on a subdivided edge. So extra "Šoltés mass" cannot be bought by lengthening edges.

**(iv) Generic arc-transitive bases** (Cayley or coset graphs of moderate order) are too far from Moore-like to bring Δ near 0 with only one hub per gadget.

## 3. Lean (formal/Formal/Soltes/)

**`Basic.lean`** (compiles; standard axioms):

- `Soltes.wiener`, `IsSoltesVertex` (G − v is `G.induce {v}ᶜ`), `soltesCount`.
- **`Soltes.OpenQuestion`**: the faithful statement `∃ n (G : SimpleGraph (Fin n)), G.Connected ∧ IsEmpty (G ≃g cycleGraph 11) ∧ 4n < 5·soltesCount G`. It is not proved, since it is open.
- `dist_eq_of_cert`: a BFS certificate equals `SimpleGraph.dist`.
- `wiener_eq_of_cert`, `wiener_induce_eq_of_cert`: all-pairs certificates give connectivity and the exact Wiener index of G and of G − v, stated on the ambient type so that `decide +kernel` can check them.

**`C11.lean`** (compiles; `#print axioms` gives only propext, Classical.choice, Quot.sound; no `native_decide`):

- `Soltes.c11_all_soltes` and `soltesCount_c11 : soltesCount (cycleGraph 11) = 11`.
- This shows the definitions behave as intended, with R₀(C₁₁) = 1.
- The certificates were generated by `scripts/gen_lean_certs.py`, and `decide +kernel` checks all 11 deletions in seconds.
- A future witness graph needs only the same template, with the certificate matrices regenerated.
- The kernel cost is about n³·deg. That is fine for n ≲ 60; graphs with hundreds of vertices would need orbit (automorphism) reductions.

`Formal.lean`, the library root, was **not** edited because it is outside this task's write scope. To include the files in `lake build Formal`, add `import Formal.Soltes.Basic` and `import Formal.Soltes.C11`.

## 4. Files

- `scripts/graph.h`, `evalg.c`: BFS Wiener evaluator.
- `sanity.c`: C₁₁, G(2,1), G(30,26).
- `bases.py`: GF(q), PG(2,q), W(q), Wenger and biaffine planes, odd graphs, Hoffman–Singleton, gadget builders.
- `lottery1.py`, `lottery2.py`, `orbdriver.py` + `orblot.c`, `vtlottery.py`: the symmetric lotteries.
- `circgad.c`, `haargad.c`, `cayleygad.c`, `cosgad.c`: generic arc-transitive bases.
- `anneal.c`: simulated annealing. It was weak: it reached only 4 Šoltés vertices at n = 12, against the known 8.
- `smalln.py`: the n ≤ 9 exhaustive search.
- `check_independent.py`: pure-Python re-check of C₁₁ and of the PG(2,4) gadget values Δ_port = 99 and Δ_hub = 1262.
- `gen_lean_certs.py`: Lean certificate generator.
- `results/*.txt`: raw outputs.

## 5. What might work next

1. **2-condition solve.** Treat the two-orbit near misses as a two-equation lottery over a large family. Candidates: W(5) with (996, −20), PG(2,4) with (90, −30). The orbital unions of the point/line-separating group are a natural family.
2. **Larger polygon bases.** Run full orbital-union lotteries on W(5) (n = 2184, Δ = +144) and on generalised hexagons GH(4) (d = 5, Δ presumably ≪ 0, n ≈ 16k). Any hit there is far beyond what kernel-`decide` Lean can certify without symmetry reduction.
3. **Pentavalent and hexavalent arc-transitive graphs of girth 7–8 and order 50–400.** A census or coset enumeration in GAP/Magma, which is not available here, would give the dense supply of near-zero single-condition tickets that this attempt lacked. This is the analogue of Dobrynin's scan of the tetravalent census.
