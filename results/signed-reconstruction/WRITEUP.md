# Switching reconstruction of signed graphs: every signed graph on at most 11 vertices (other than 4) is reconstructible

**Problem.** Cavaleri–Donno–Spessato, arXiv 2611.13901 (Nov 2026); question of Bondy–Mercier (2011, §6). Do non-reconstructible signed graphs exist on more than 4 vertices? Bondy and Mercier raised it for 8 vertices, and Tan (DPhil thesis, 2023, p. 34) claimed 8-vertex examples without giving one.

**Definitions** (the paper's §2, used verbatim):
- A signed graph is (Γ, σ), with Γ simple and σ : E → {±1}.
- Isomorphism is sign-preserving.
- σ_v is σ switched at v.
- The switching deck is the multiset of the isomorphism classes of (Γ, σ_v), v ∈ V.
- A signed graph is reconstructible if every signed graph with the same deck is isomorphic to it.

## Main result (computer-assisted)

**Theorem.** Every signed graph on 8 vertices is reconstructible from its switching deck.

Together with Prop. 2.4 of the paper (n ≢ 0 mod 4 implies reconstructible), every signed graph on n vertices with 5 ≤ n ≤ 11 is reconstructible. A non-reconstructible signed graph on more than 4 vertices, if one exists, has at least 12 vertices, and the number of vertices is divisible by 4.

What this settles and what it doesn't:
- It answers Bondy–Mercier's 8-vertex question in the negative.
- It shows that Tan's remark (p. 34) about 8-vertex examples is false for signed (two-edge-coloured) graphs with colour-preserving isomorphism.
- The general question (n ≥ 12) remains open.

**Side result.** If isomorphism may also swap all signs ("weak isomorphism", the convention the paper uses only for 2-vertex-coloured graphs), there ARE non-reconstructible signed graphs on 8 vertices. There are 7,085 weak-isomorphism classes, and none on 5 to 7 vertices. One explicit pair on 2C₄ is proved in Lean. This may be what Tan had in mind; it is not the paper's question.

## Method

### Reduction (proof)

Let G = (Γ, σ) and suppose G' has the same deck.

1. Every card of G has underlying graph Γ, so G' ≅ (Γ, σ') for some σ'.
2. A card (Γ, σ_v) ≅ (Γ, σ'_w) via some φ ∈ Aut(Γ). Hence σ' is switching-equivalent to φ·σ, and G' ≅ (Γ, τ) with τ in the labelled switching class [σ] = {σ_A : A ⊆ V}.
3. For τ₁, τ₂ ∈ [σ], τ₁ ≅ τ₂ if and only if g·τ₁ = τ₂ for some g ∈ Aut(Γ). Any such g fixes [σ], so it lies in H = Stab_{Aut Γ}([σ]). Hence the isomorphism classes inside [σ] are exactly the H-orbits.
4. All cards of τ ∈ [σ] lie in [σ].

So G is non-reconstructible if and only if some τ₁, τ₂ ∈ [σ] lie in different H-orbits but have the same multiset of H-orbits of cards.

For h ∈ H write h·σ = σ_{C_h}. Then h·σ_A = σ_{C_h Δ h(A)}, so H acts affinely on the switching sets A.

### Exhaustive search

The search is in `src/search.c` (C, about 70 s per half at n = 8, 2 processes). For every graph Γ on n vertices up to isomorphism:
1. Generate Γ by canonical augmentation, using a true canonical form: the minimum over all vertex orders compatible with a degree-based invariant.
2. Compute all of Aut(Γ) by backtracking.
3. For every Aut(Γ)-orbit of labelled switching classes (class index = signs on non-tree edges of a spanning forest after switching the tree edges positive), compute H and the cocycle C_h.
4. Label each σ_A by the minimum edge-bitmask over its H-orbit.
5. Compute decks as sorted label lists and find equal decks with different labels.

### Validation and independent checks

| check | n=4 | n=5 | n=6 | n=7 | n=8 |
|---|---|---|---|---|---|
| graphs Γ (A000088) | 11 | 34 | 156 | 1044 | 12346 |
| switching classes up to iso (A007127) | 18 | 100 | 1242 | 43425 | 4,925,635 |
| signed graphs up to iso (A004102) | 66 | 792 | 25506 | 2,302,938 | 591,901,884 |
| non-reconstructible iso classes | **61** | 0 | 0 | 0 | **0** |

- **Counts.** All counts equal the OEIS values. Since the labels reproduce A004102 exactly, labels are exactly the isomorphism classes; since the switching-class counts reproduce A007127, the enumeration of classes is complete.
- **n = 4.** 61 of 66 classes are non-reconstructible, so exactly 5 are reconstructible. This matches Example 2.3 of the paper ("exactly five isomorphism classes … are reconstructible").
- **Paper's Fig. 1 pair.** Verified by brute force (`src/checker.py paper4`) and in Lean.
- **Second implementation (`src/verify.c`).** It finds the stabilizer by brute-force membership of g·σ ⊕ σ in the cut space, and labels by direct permutation of signatures, with no cocycle formula. It gives identical numbers for n = 4 to 8, including 0 at n = 8 (about 105 s per half).
- **First-principles brute force (`src/bruteforce_small.py`).** No reduction is used: all 3^C(n,2) labelled signed graphs, with decks computed straight from the definition. It gives n = 4: 61/66 and n = 5: 0/792.

### Weak-isomorphism variant

`src/weak.c` lets isomorphisms also swap all signs. At n = 8 it finds 7,085 non-reconstructible weak classes in 3,509 collision groups; there are none for n = 5, 6, 7. One example, independently checked by `src/checker.py weakpair` and in Lean:
- Underlying graph: C₄ on 0–6–1–7 plus C₄ on 2–4–3–5.
- G1: only the edge 06 is negative.
- G2: edges 06, 16 and 17 are negative.

## Targeted search at n = 12 (negative, not exhaustive)

`src/target12.c` uses the filter from Tan's thesis, Thm 5.17. Because switching at all of V is the identity for signed graphs, a non-reconstructible σ on 2m vertices has at least 2^{m−1} sets W with σ_W ≅ σ (counting only sets with |W| ≡ 0 mod 4). These W lie among the ≤ |H|·2^c sets C_h Δ (unions of components), where c is the number of components. So only switching classes with |H|·2^c ≥ 32 need to be examined, and these are fixed by an automorphism of prime order. For each prime-order automorphism the program enumerates its fixed subspace of the class space, or samples it if the dimension is above 18.

Families searched (3,920 underlying graphs on 12 vertices):
- all circulants on Z₁₂;
- all Cayley graphs of Z₂×Z₆, D₆, A₄ and Dic₃;
- Z_r-circulants (r = 8 to 11) plus 12 − r extra vertices (empty or complete among themselves, each joined to all or none of the circulant);
- disjoint unions and joins of two circulants;
- lexicographic and Cartesian products of all graphs on 2, 3, 4, 6 vertices.

Each underlying graph had a 3 s CPU cap and was run on 2 processes. The family list is `results/fam12_graphs.txt` (it may contain isomorphic duplicates); the output is `results/t12_fam_{a,b}.txt`.

**Result: no collision.**
- 3,744 graphs were processed; 176 were skipped because |Aut| > 10⁵.
- 1.34·10⁸ switching classes were examined. 1.02·10⁶ passed the |H|·2^c ≥ 32 filter and got the full deck analysis.
- For **2,081 graphs the analysis is complete**: they have at most 4 components, and every class with a nontrivial stabiliser was enumerated. Given Tan's Thm 5.17 and the correctness of the code, every signed graph on these underlying graphs is reconstructible.
- The remaining 1,663 graphs were only sampled. This group includes 150 graphs with ≥ 5 components, where trivial-stabiliser classes are not excluded by the filter and were not enumerated.

This is evidence, not a theorem.

## Lean

Files: `formal/Formal/SignedRecon/Defs.lean` and `Examples.lean`. Both build; all proofs use only the standard axioms (propext, Classical.choice, Quot.sound) and `decide` / `decide +kernel`, with no `native_decide`.

`Defs.lean` states the paper's definitions faithfully:
- `SignedGraph V`: a symmetric, loopless function V → V → ℤ with values in {−1, 0, 1}, which is the paper's extension of σ by 0 on non-edges;
- `Iso`, `switch`, `SameDeck` (a bijection π with card v ≅ card π v, i.e. equal multisets of classes), `Reconstructible`;
- the invariant lemmas `negCount_eq_of_iso` and `negCount_of_weakIso`.

`Examples.lean` contains:
- `Paper4.sameDeck`, `Paper4.not_iso`, `Paper4.not_reconstructible`: the paper's Fig. 1 pair (a sanity check of the formal definitions);
- `Weak8.sameDeck`, `Weak8.not_weakIso`: the 8-vertex weak-isomorphism example.

**Not formalised.** The n = 8 theorem is an exhaustive computation over 5.9·10⁸ signed graphs (4.9·10⁶ switching classes). A kernel-checked proof would need a formalised reduction plus a certificate per class, which is far beyond `decide`. The negative is backed by two C implementations, the OEIS-count cross-checks and a first-principles brute force for small n.

## Reproduce

```
cd open-problems/signed-reconstruction/src
cc -O2 -o /tmp/sr_search search.c && /tmp/sr_search 8 2 0; /tmp/sr_search 8 2 1   # ~70 s each
cc -O2 -o /tmp/sr_verify verify.c && /tmp/sr_verify 8 2 0; /tmp/sr_verify 8 2 1
python3 bruteforce_small.py 4; python3 bruteforce_small.py 5; python3 checker.py paper4
cc -O2 -o /tmp/sr_weak weak.c && /tmp/sr_weak 8
python3 gen12.py > fam12.txt && cc -O2 -o /tmp/sr_t12 target12.c && /tmp/sr_t12 < fam12.txt
python3 gen_lean.py ../../../formal/Formal/SignedRecon/Examples.lean   # from results/*_cert.json
```

## Audit (2026-11-30): CONFIRMED (see audit/AUDIT.md)
- **Independent recomputation.** pynauty graph enumeration, brute-force automorphisms and a different coset representation, in two modes. Mode FULL does not use the stabiliser reduction at all. Both give 591,901,884 classes and 0 non-reconstructible at n = 8, and 7,085 weak-variant classes in 3,509 groups.
- **Tan's thesis.** The claim is on printed p. 35 with no example. Tan's own setup (p. 85) is colour-preserving, so our n = 8 result refutes his remark on his own notion.
- **Numbering fixed** to arXiv v1: Example 2.3 and Proposition 2.4.
- **Additional source checked:** the GitHub repo barzfen/emergent-horizon-framework (Nov 2026) says the question "remains open". AFTD item 1525 is now formalised (balanced case), which doesn't affect this result.
