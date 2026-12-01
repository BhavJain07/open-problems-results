# Audit: "every signed graph on 8 vertices is switching-reconstructible" (arXiv 2611.13901, Bondy–Mercier question)

**Auditor:** independent adversarial audit agent, 2026-11-30.
**Scope:** WRITEUP.md, STATUS.md, STATUS_CHECK.md, `formal/Formal/SignedRecon/{Defs,Examples}.lean`, and a novelty re-check.
**Method:** I wrote my own implementation **before reading `src/`**. It is in `audit/code/`: `gen_graphs.py` (pynauty) and `audit_recon.c`, plus a first-principles `brute_small.py`. Logs are in `audit/results/`.

## Verdicts

| Claim | Verdict |
|---|---|
| n = 8: every signed graph is reconstructible (sign-preserving isomorphism, deck = multiset of the n single-vertex switchings) | **CONFIRMED** (independent recomputation, two modes, all OEIS counts matched) |
| Corollary: 5 ≤ n ≤ 11 all reconstructible; any counterexample with n > 4 has n ≥ 12 and 4 \| n | **CONFIRMED** (n = 8 by computation, other n by the paper's Prop. 2.4, which is numbered 2.3 in the writeup) |
| Reduction (same deck ⇒ same Γ and same labelled switching class; isomorphism classes inside a class = Stab-orbits) | **CONFIRMED** by hand, and also made unnecessary by my "full-Aut, cross-class" run |
| n = 4: 61 of 66 non-reconstructible, exactly 5 reconstructible | **CONFIRMED** (first-principles brute force, plus my C code) |
| Weak-isomorphism side result: 7,085 non-reconstructible weak classes in 3,509 groups at n = 8; none at n = 5–7 | **CONFIRMED** (exact full recount) |
| Lean: Paper4 pair and Weak8 pair | **CONFIRMED**: builds, standard axioms only, statements faithful |
| Refutes Tan's (2023) claim of 8-vertex examples, "for the paper's notion" | **CONFIRMED, and stronger than stated**: Tan's own formal setup is colour-preserving (see Novelty) |
| n = 12 targeted search | Evidence only, as the writeup says. Not re-run; the filter logic was checked by hand. |
| Overall | **CONFIRMED with minor CAVEATS** (citation numbering and page; one new related repo to log). Nothing disputed. |

## 1. Independent recomputation at n = 8

**Graph enumeration.** I used my own edge-addition closure, deduplicated by nauty canonical certificates (pynauty 2.8.8.1). This is not the authors' canonical augmentation. It gives 11, 34, 156, 1044 and **12,346** graphs for n = 4 to 8 (A000088).

**Automorphisms.** Brute force over all n! permutations, independent of nauty. |Aut| was asserted equal to nauty's group order for every graph, with no mismatch.

**Switching classes.** I used a fully reduced row-echelon basis of the cut space (span of the vertex stars) over GF(2). The coset representative is the reduction to zero on the pivot bits. This is not the authors' spanning-tree normalisation. The rank was asserted to equal n − #components.

The code has two independent modes.

- **Mode H (uses the reduction).** For each Aut-orbit of switching classes:
  - compute H = {g : reduce(g·rep) = rep};
  - label each τ = rep ⊕ cut(A) by min_{h∈H} h·τ;
  - take the deck to be the sorted labels of τ ⊕ cut({v}), and look for equal decks with different labels.
  - Self-check: the deck is constant on each label (asserted).
- **Mode FULL (no reduction steps 2–3).** Each τ is labelled by the minimum over the **whole** Aut(Γ). The (deck, label) pairs for **all** signed graphs on Γ, across all switching classes, are pooled and compared. It also asserts that every label occurs in exactly one class. This uses only the trivial fact that every card has underlying graph Γ.

**Results at n = 8** (3 processes; ~50 s each in mode H, ~100 s each in mode FULL):

| | mode H | mode FULL | OEIS |
|---|---|---|---|
| graphs | 12,346 | 12,346 | A000088: 12,346 |
| switching classes up to iso | 4,925,635 | 4,925,635 | A007127 (def. 3, a(8)): 4,925,635 |
| signed graphs up to iso | 591,901,884 | 591,901,884 | A004102 a(8): 591,901,884 |
| **non-reconstructible** | **0** | **0** | — |

**Smaller n.** For n = 4 to 7, both modes reproduce 18/66, 100/792, 1242/25506 and 43425/2302938. The non-reconstructible counts are 61, 0, 0, 0.

**Positive controls.** The detector does fire:
- n = 4 gives 61 non-reconstructible classes in 24 groups in both modes.
- The weak mode at n = 8 finds thousands of collisions (§3).

The authors' totals (2,449,008 + 2,476,627 classes; 294,603,431 + 297,298,453 isomorphism classes; 0 collisions) agree with mine.

## 2. Reduction and definitions (checked by hand)

**Definitions.** I checked these against the arXiv v1 PDF, §2.1–2.2:
- isomorphism: σ₁(u,v) = σ₂(φu, φv), which is sign-preserving;
- σ_v changes the sign of every edge at v;
- the deck is the multiset of the n isomorphism classes of the (Γ, σ_v);
- reconstructible: every signed graph with the same deck is isomorphic.

The writeup and the Lean `Defs.lean` match. `SameDeck` (a bijection π with card v ≅ card π v) is equivalent to multiset equality.

**Reduction steps 1–4.** All are correct.
- If card (Γ, σ_v) ≅ (Γ, σ'_w) via φ ∈ Aut Γ, then σ' ∈ φ[σ]. So G' ≅ (Γ, φ⁻¹σ') with φ⁻¹σ' ∈ [σ].
- An isomorphism between τ₁, τ₂ ∈ [σ] maps [σ] to itself, so it lies in H.
- The affine-action formula h·σ_A = σ_{C_h Δ h(A)} is also correct (h·cut(A) = cut(hA)).

My FULL mode does not depend on steps 2 and 3 at all.

**Prop. 2.4 of the paper** (n ≢ 0 mod 4 ⇒ reconstructible) covers n = 5, 6, 7, 9, 10 and 11. My computation independently confirms n = 5, 6 and 7.

**n = 4.** A first-principles brute force (all 3^6 labelled signed graphs, canonical form = minimum over the 24 relabellings, decks straight from the definition) gives 66 classes, 61 non-reconstructible and 5 reconstructible. The 5 are:
- the empty graph;
- K₂+K₂ with one + and one − edge;
- C₄ with 2 adjacent negative edges;
- two signings of K₄.

This matches Example 2.3 of the paper ("exactly five", as noted by Bondy–Mercier). The same brute force at n = 5 gives 0 of 792.

**Fig. 1 pair.** I rendered the paper's Fig. 1 (page 5) and compared it with `Paper4.M1/M2`. The transcription is exact (left: 12+, 23−, 24+, 34−; right: 12+, 13−, 23−, 34−).

## 3. Weak-isomorphism side result

My weak mode uses H_w = {(g, ε) : ε·g·[σ] = [σ]}, where ε = −1 is global negation (x ↦ x ⊕ E). It merges the class orbits of [σ] and [−σ]. Full n = 8 run:
- **7,085 non-reconstructible weak classes in 3,509 groups** (2262+2547+2276 and 1119+1266+1124). This is exactly the authors' figure.
- 0 at n = 5, 6 and 7.
- n = 4 gives 27 of 36 (not claimed by the authors).
- Total weak classes: 36, 406, 12796, 1151800 and 295,955,002 for n = 4 to 8. I found no OEIS entry to cross-check these against.

The collisions lie on 403 underlying graphs, **including 23 collision groups on K₈**. Via Remark 2.1 of the paper, these are pairs of 8-vertex graphs whose Seidel-switching decks agree up to complementation of the cards.

## 4. Lean

I ran `lake build Formal.SignedRecon.Defs Formal.SignedRecon.Examples` and it succeeded. Printing axioms for `Paper4.sameDeck`, `Paper4.not_iso`, `Paper4.not_reconstructible`, `Weak8.sameDeck` and `Weak8.not_weakIso` gives `[propext, Classical.choice, Quot.sound]` for each. There is no sorry and no `native_decide`.

The statements are faithful:
- `Reconstructible` quantifies over all finite `W : Type`, with `SameDeck` as above.
- `Weak8.not_weakIso` uses an invariant (the negative-pair count goes to the negative count or the positive count). This is correct: 2 is neither 6 nor 10.

As stated, the n = 8 theorem itself is not formalised. The Lean covers only the two examples.

## 5. Novelty (PIPELINE checklist, re-pulled 2026-11-30 ~21:00 local)

1. **erdosproblems.** N/A: this is not an Erdős problem.
2. **arXiv.** The API searches for "switching reconstruction" and "switching deck" (newest first) return only 2611.13901 (2026-11-10), plus an unrelated MXene paper and McKay–Schweitzer 1308.0675 (digraphs; it has no 2-edge-coloured computation, which I checked by grepping its full text). Semantic Scholar shows 0 citations of 2611.13901.
3. **GitHub code search "2611.13901".** Results:
   - AFTD Lean files: all about OP-1525 or the paper's definitions; no n = 8 result.
   - an RSS dump.
   - **barzfen/emergent-horizon-framework `research/signed-graph-reconstruction/`** (commits from 2026-11-13). This is **not listed in STATUS_CHECK.md**. I read README and SIGN-01/02/03: it is unrelated physics-flavoured probing. It explicitly says "Switching-deck reconstruction remains open for this research thread", and it contains no search and no examples. It is not prior art, but it should be logged.
   - A search for "switching deck" finds only lefttosolve2 statements on Stanley's problem and on digraphs.
4. **Zenodo.** "switching deck" gives 0 hits. "signed graph switching reconstruction" gives nothing relevant.
5. **OEIS.** I verified A004102 (offset 0, a(8) = 591901884), A007127 (offset 1, definition 3 = switching classes of signed graphs, a(8) = 4925635) and A000088.
8. **AFTD.** I re-pulled `kb.json.gz` (generated 2026-11-30T16:13:34Z). Item **1526** is still `"status": "open", "links": []`. Item 1525 is now `"status": "formalized"`, with many partial links. All of these concern balanced near-equal parts, none concern n = 8.
   - lefttosolve2: the tree API returned HTTP 502 at audit time. I could not re-pull it, so I rely on the authors' check from earlier the same day.
9. **Open Problem Garden** (Mercier category). Only the digraph problem appears.

**Tan's thesis.** I downloaded it from ORA (uuid:5b6d514c-241f-4a77-8fa2-55fd069df278) and read it.
- The claim is on **printed p. 35** (PDF p. 43), not p. 34 as the writeup and STATUS_CHECK say: "there are examples of non-reconstructible two-edge-coloured graphs on 8 vertices. In fact, this is a special case of Stanley's problem …". No example is given.
- **Which notion?** The passage says reconstructible "up to automorphism of the underlying graph". In §5 (printed p. 85) Tan formally fixes the 2-edge-coloured problem with "∼: two elements of G are equivalent if they are related by an automorphism of the underlying graph". That is **colour-preserving**, exactly the paper's notion. So the n = 8 result refutes Tan's remark **on Tan's own stated notion**, not just "for the paper's notion".
- On p. 29, Tan himself cites Royle's search: all graphs on 5 to 8 vertices are Stanley-switching-reconstructible. So the K₈ special case cannot be the source of his examples.
- The writeup's guess that Tan meant weak isomorphism is plausible: weak examples exist, including on K₈. It is still speculation and should stay labelled as such.

**Novelty verdict.** No prior construction, exhaustive search or resolution of the n = 8 case was found. The result appears new.

## 6. Issues and caveats (all minor)

1. **Numbering.** In arXiv v1 the relevant items are Problem 2.2, **Example 2.3** ("exactly five") and **Proposition 2.4** (n ≢ 0 mod 4). WRITEUP and STATUS_CHECK cite "Example 2.2" and "Prop. 2.3". Fix before any outreach.
2. **Tan citation.** Use printed p. 35, not p. 34. Strengthen the sentence to say that Tan's own formalism (p. 85) is colour-preserving.
3. **STATUS_CHECK.md** should record barzfen/emergent-horizon-framework (not prior art) and the fact that AFTD 1525 has changed status.
4. **Scope wording.** The headline "at most 11 vertices (other than 4)" is correct for n ≥ 5. n ≤ 3 is also fine, since n ≢ 0 mod 4. The headline is accurate.
5. **n = 12 search.** This is evidence only, and correctly labelled as such.
   - The filter logic is right: W with σ_W ≅ σ lie in {C_h Δ union of components}, so their number is at most |H|·2^c, and Tan's Thm 5.17 threshold at n = 12 is 2^5 = 32.
   - I did not re-run the search.

## Reproduce (auditor)

```
python3 -m venv /tmp/v && /tmp/v/bin/pip install pynauty
for n in 4 5 6 7 8; do /tmp/v/bin/python audit/code/gen_graphs.py $n > /tmp/g$n.txt; done
cc -O2 -o /tmp/ar audit/code/audit_recon.c
for i in 0 1 2; do /tmp/ar 8 3 $i 0 < /tmp/g8.txt; done   # mode H (sign-preserving)
for i in 0 1 2; do /tmp/ar 8 3 $i 2 < /tmp/g8.txt; done   # mode FULL (no reduction)
for i in 0 1 2; do /tmp/ar 8 3 $i 1 < /tmp/g8.txt; done   # weak
python3 audit/code/brute_small.py 4; python3 audit/code/brute_small.py 5
```
