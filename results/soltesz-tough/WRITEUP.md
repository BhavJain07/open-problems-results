# MathOverflow 210811 (Soltész): minimally ε-tough graphs and degree-1 vertices

**Outcome: not settled.** We found no counterexample. **Exhaustively, no leafless minimally t-tough graph with t ≤ 1/2 exists on n ≤ 12 vertices.** For n ≤ 11 this was checked by two independent methods. Every exhaustive and randomized search we ran supports a YES answer with ε = 1/2, i.e. the t ≤ 1/2 case of the Katona–Varga generalised Kriesell conjecture. We have proved a few structural lemmas, but we have no proof of the question.

## 1. The question (exact form)

- **MathOverflow 210811 (D. Soltész, 2015):** is there an ε > 0 such that every minimally ε-tough graph has a vertex of degree 1?
- **formal-conjectures** `FormalConjectures/Mathoverflow/210811.lean` (PR 8738, merged 2026-11-30):
  `∃ ε : ℚ, 0 < ε ∧ ∀ V [Fintype V] G, IsMinimallyTough G ε → ∃ v, G.degree v = 1`.
  - `IsMinimallyTough` is the KSV18 definition: the toughness is exactly t, and G − e is not t-tough for every edge e.
  - IsTough(G,t) means t·c(G−S) ≤ |S| for every S with c(G−S) > 1.
- **Notation:** ω(H) is the number of components, and τ(G) is the toughness. "Leafless" means minimum degree δ ≥ 2.
- **Which ε matter:** a non-complete t-tough graph has δ ≥ ⌈2t⌉, so only ε ≤ 1/2 can work. The answer is YES iff some fixed rational ε ∈ (0, 1/2] has no leafless minimally ε-tough graph. The answer is NO iff every such ε has one.

## 2. Lemmas (proved here; elementary)

Throughout, G is connected and non-complete, and t = τ(G) ≤ 1/2.

**L1 (witness; KKV17 Prop. 2.5).** If G is minimally t-tough, then every edge e = uv has a witness set S ⊆ V∖{u,v} such that:
- e is a bridge of G − S; and
- ω(G − S) + 1 > |S|/t.

S = ∅ is allowed, exactly for bridges of G.
- *Proof.* G − e is not t-tough, so some S has ω(G−e−S) ≥ 2 and ω(G−e−S) > |S|/t.
- Since ω(G−e−S) ≤ ω(G−S) + 1, with equality iff u,v ∉ S and e is a bridge of G − S, two cases cover it:
  - if ω(G−S) ≥ 2, toughness of G gives ω(G−S) ≤ |S|/t, which forces equality;
  - if ω(G−S) = 1, then ω(G−e−S) ≥ 2 forces equality.

**L2 (KKV17 Prop. 2.1).** If t ≤ 1, then ω(G − S) ≤ |S|/t for every non-empty proper S.

**L3 (size of witnesses).** If t ≤ 1/2, every non-empty witness S, and every S with |S|/ω(G−S) ≤ 1/2, satisfies ω(G−S) ≥ 2|S|. Hence 3|S| ≤ n.
- This justifies the subset pruning |S| ≤ ⌊n/3⌋ used by all our programs: both τ and the minimality test only need these sets when τ ≤ 1/2.

**L4 (witness vertices).** If t ≤ 1 and S is a witness with |S| ≥ 2, then every b ∈ S is adjacent to more than 1/t components of G − S.
- *Proof.* ω(G − (S−b)) = ω(G−S) − a_b + 1, and by L2 this is at most (|S|−1)/t. Combining with L1 gives a_b > 1/t.
- Consequently, for t < 1/2, vertices of degree ≤ 2 lie in no witness of size ≥ 2.

**L5 (sandwich).** Let S be a tough set of G, with ω(G−S) = w and component sizes c_1, …, c_w. Then:
- G ⊆ J := K_s ∨ (K_{c_1} ∪ … ∪ K_{c_w});
- τ(J) = s/w = t;
- every H with G ⊆ H ⊆ J has τ(H) = t, since toughness is monotone under adding edges.

So G is reached from J by deleting the edges of J − G one at a time. Each deleted edge is non-critical at the moment it is deleted, and every intermediate graph has δ ≥ δ(G). Conversely, deleting a non-critical edge never changes τ.

**L6 (leaf blocks).** Let t ≤ 1/2, and let G be leafless and minimally t-tough with a cut vertex. Then every leaf block has at least 7 vertices, so n ≥ 13.
- *Proof.*
  1. Let B be a leaf block with cut vertex x. B is 2-connected and has at least 3 vertices; if B were K₂, its other vertex would have degree 1.
  2. Take an edge xa of B and a witness S for it. Then x ∉ S.
  3. Write T = S ∩ (B − x) and R = S ∖ V(B).
  4. If T = ∅, then B stays intact in G − S, so xa lies on a cycle of G − S and is not a bridge. Contradiction, so T ≠ ∅.
  5. Every vertex outside B reaches x without entering B − x. Hence ω(G−S) = ω(G−R) + r and ω(G−T) = 1 + r, where r is the number of components of B − x − T not adjacent to x.
  6. If R ≠ ∅, L2 gives ω(G−R) ≤ |R|/t and ω(G−T) ≤ |T|/t. Together with L1 this yields |T|/t − 1 < r ≤ |T|/t − 1, which is impossible. So S ⊆ V(B) ∖ {x,a}.
  7. Since B is 2-connected, |S| ≥ 2. By L3, ω(B−S) = ω(G−S) ≥ 4.
  8. The component containing x also contains a. So |B| ≥ 2 + 3 + 2 = 7.
  9. Two leaf blocks share at most one vertex, so n ≥ 13. ∎
- **Corollary.** A counterexample on n ≤ 12 vertices for the ε = 1/2 instance would have to be 2-connected.

## 3. Computations (all in C; Python is used only for glue and the small independent checker)

The code is in `code/`; logs and outputs are in `results/`.

| check | method | range | result |
|---|---|---|---|
| E1 | `geng -c -d2 n` piped into `mt` (C filter: exact τ by subset enumeration with the L3 pruning; minimality by the L1 witness/bridge test) | all connected graphs with δ ≥ 2, n ≤ 11 (902,884,343 graphs at n = 11; 9,808,209 at n = 10) | 2,140,249 graphs at n = 11 (74,942 at n = 10) have τ ≤ 1/2; **none is minimally τ-tough** |
| E2 | `dfs`: independent exhaustive generation via L5. Starts from every J (s ≤ n/3, w ≥ 2s, all partitions), deletes non-critical edges keeping δ ≥ 2, deduplicates with nauty canonical forms | n ≤ 12, δ ≥ 2 | state counts equal E1's exactly (74,942 at n = 10; 2,140,249 at n = 11); **no minimally tough state** at any n ≤ 12. At n = 12 there are 110,640,896 states, i.e. every connected graph with δ ≥ 2 and τ ≤ 1/2 on 12 vertices (99 min, 4.3 GB) |
| C1 | positive controls: `mt` and `dfs` with δ ≥ 1 on all connected graphs | n ≤ 9 | identical sets of minimally t-tough graphs with t ≤ 1/2 (2, 3, 8, 16, 39, 89 for n = 4…9; checked by labelg canonical comparison at n = 9); all have δ = 1 |
| C2 | `verify_bruteforce.py`: pure definitions, no pruning, exact fractions | all connected graphs, n ≤ 8 | agrees with `mt` graph-for-graph |
| R | `reduce`: randomized descent from J (L5) for every t = s/w ≤ 1/2 | n = 11–20, every (s,w) with s/w ≤ 1/2: 4,000 trials per configuration for n ≤ 14, 1,000 for n ≤ 17, 150 for n ≤ 20 (312 configurations) | no leafless minimally tough graph. Dead ends always keep ≥ 4 (≥ 2/t for t = 1/k) non-critical edges, all incident to pendant 2-connected blocks |
| F | structured families via `gen_families.py` and `mt` | all circulants with n ≤ 26 (4,879 graphs) | none has τ ≤ 1/2, so none is relevant. Line graphs are claw-free, so τ = κ/2 (Matthews–Sumner); τ ≤ 1/2 forces t = 1/2 with a cut vertex, a case covered by Katona–Varga's claw-free theorem (see STATUS_CHECK). Kneser graphs K(m,k), m ≥ 2k+1, are highly connected with τ > 1/2 |

**What the dead ends show.** In random descents, the obstruction is always a pendant 2-connected block, for example pendant cycles at a hub. The edges of such a block at its cut vertex are never critical. This is the phenomenon behind L6, and it suggests a proof route:
1. show that a leaf block always has a non-critical edge at its cut vertex; then
2. treat the 2-connected case.

We could not complete either step.

## 4. Lean

`formal/Formal/Soltesz/Statement.lean`:
- copies the FC definitions (`numComponents`, `IsTough`, `HasToughness`, `IsMinimallyTough`);
- records the question as `Soltesz.mathoverflow_210811 : Prop` and the ε = 1/2 instance as `half_instance`;
- proves `half_instance → mathoverflow_210811`, `isTough_zero` and `IsTough.anti`.

It compiles with standard axioms only, with no `sorry` and no `native_decide`. No counterexample was found, so there is nothing to kernel-certify.

## 5. Reproduce

```
cd code
cc -O3 -o mt mt.c
cc -O3 -o reduce reduce.c
cc -O3 -I../tools/nauty2_8_9 -o dfs dfs.c ../tools/nauty2_8_9/nauty.a
GENG=../../two-planar-chi/tools/geng
$GENG -cq -d2 11 0/2 | ./mt ; $GENG -cq -d2 11 1/2 | ./mt   # E1, about 30 min on 2 cores
./dfs 11 2 ; ./dfs 12 2 0 28                                 # E2
./dfs 9 1                                                    # C1
$GENG -cq 8 | python3 verify_bruteforce.py                   # C2
./run_reduce.sh '11 12 13 14 15 16 17 18' 1                  # R
```
