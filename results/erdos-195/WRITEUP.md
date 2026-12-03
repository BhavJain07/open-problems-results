# Erdős #195: monotone 4-APs in listings of ℤ (work of 2026-12-03)

**Outcome: not solved.** We give a rigorous, Lean-verified *structural obstruction*. The
mechanism behind Ho's 4AP-free listing of ℕ is the "symmetric-centre" property (SC). Ho's
listing has it, while **no listing of ℤ has SC, for any 2-adic designation**. So Ho's
construction, and any refinement of it that keeps SC, cannot settle #195. 4AP-free listings
of ℤ that violate SC are not excluded. The problem remains open in both directions.

## 1. The exact statement

- **erdosproblems.com/195** (curl, 2026-12-03): "What is the largest k such that in any
  permutation of ℤ there must exist a monotone k-term arithmetic progression
  x₁<⋯<x_k?"
  - Geneson [Ge19] proved k ≤ 5; Adenwalla [Ad22, arXiv:2211.04451] proved k ≤ 4.
  - Comments: 0. Proof claims: 0. Posting is suspended site-wide.
- **Which order type?**
  - Adenwalla §1 defines a permutation as a one-sided sequence a₁,a₂,a₃,… and treats
    *doubly infinite* permutations separately. The doubly infinite ℤ case is a separate open
    question.
  - Formal Conjectures `ErdosProblems/195.lean` (since PR #5808, Sep 2026) quantifies over
    `f : ℕ ≃ ℤ`. It defines a monotone k-AP as `i₁<⋯<i_k` with `f i₁,…,f i_k` an increasing
    or decreasing AP; Tao's comment on #196 confirms this reading.
  - So the question is: **is there a bijection ℕ → ℤ (an ω-type listing) with no monotone
    4-AP?** If so, k = 3; if not, k = 4.
- **Background claims checked against the sources:**
  - Every listing of ℕ (DEGS 1977, Ho p.1), and hence of ℤ, has a monotone 3-AP.
  - Ho (arXiv:2609.12780, 11 Sep 2026) gives a 4AP-free listing of ℕ, settling #196.
    Kohlmeyer–Kruer found it independently, with a Lean proof.
  - For ℤ the best known result is 5AP-free (Adenwalla).
  - The brief's "orderings of ℕ" means ω-listings.

## 2. Race check
Full details are in STATUS_CHECK.md. As of 2026-12-03 **nobody has solved or claimed** the ℤ
4-AP case. Partial results:
- Roma-Shem (Lean): only the sign shape (−(2s+t), −s, t, 2t+s) remains to be excluded.
- Alex-lop (Lean): 2^t-restricted versions; an overview paper that says "this road ends".
- TRBF/kogaion: stalled; bounded-lag listings are impossible for λ ≤ 4 (SAT).
- Thompson 2609.13350.
- Geneson 2608.12604: β_ℤ(4) = 1.

## 3. Ho's construction, and exactly where it breaks for ℤ

Ho's construction works on ℕ₀ with the order ◁: m ◁ n iff, at the lowest bit where m and n
differ, m has a 1. Two properties drive it:
- (i) ◁ has no monotone 3-AP;
- (ii) for any 4-AP a,b,c,d: a◁b ⇔ c◁d.

A finite word P is *safe* if the completion C(P) (P, followed by everything else in ◁-order)
is 4AP-free. Lemma 1: any finite set written in reverse ◁-order is safe. Lemma 2 extends a
safe P to cover a target set T, by induction on max P:
- recurse on the even part and the odd part (◁ is self-similar under 2x↦x and 2x+1↦x);
- place a block O of new odds before the new evens E;
- force every odd ≤ 2·max E into O.

The odd forcing kills mixed-parity 4-APs via the inequalities d = 2c−b ≤ 2c and c = 2b−a ≤ 2b.
Both inequalities use nonnegativity.

Transplanted to ℤ, the same construction fails in three independent ways:

**(B1) The bounds.** In the case "c odd, b even", a can be a *new* odd in O and b a new even in
E with the opposite sign. Then c = 2b − a = 2b + |a| is not bounded by any saturation range,
so c lands after E, and (a,b,c,d) is monotone in C(Q). No choice of O fixes this, because O
must lie before all of E at once. (This is the "compatibility" failure the scout found.)

**(B2) The base case and the 2-adic completion are dead on negatives.** On ℤ, the recursion
x ↦ ⌊x/2⌋ has two fixed points, 0 and −1. In the 2-adic order on ℤ, 0 is the ◁-maximum and
−1 is the ◁-minimum.

*Lemma B2.* The one-letter word (−1) has no proper safe extension. Proof:
- Suppose Q starts with −1 and contains some other element. Pick b ∈ Q∖{−1} of maximal |b|.
- Then 2b+1 and 3b+2 are not in Q, since |2b+1|,|3b+2| > |b| and neither equals −1.
- −1 is the ◁-minimum, so −1 ◁ b, and (ii) gives 2b+1 ◁ 3b+2.
- So (−1, b, 2b+1, 3b+2) is a monotone 4-AP in C(Q).

*Corollary.* In any nested chain of safe words (2-adic completion) that covers ℤ, no negative
integer is ever placed. Proof:
- Restrict to the class a mod 2^k and rescale. This commutes with completion, because ◁ is
  self-similar.
- A negative x is the ◁-least element of its class x + 2^kℤ whenever 2^k ≥ |x|.
- For k large, x is also the first listed element of that class.
- Then the whole class stays empty after x, by Lemma B2 applied to the rescaled class.
- (Computer check: `code/dead_check.py`, witness (−1,b,2b+1,3b+2) for all |b| ≤ 10⁵.)

**(B3) The mechanism itself.** This is the main result below. It explains why no patch of
(B1)–(B2) inside the same framework can work.

## 4. The symmetric-centre property (SC)

A **2-adic designation** D chooses, for every level k and every residue class mod 2^k, one of
its two subclasses mod 2^(k+1) as the *centre half*. Say x is a *centre at level k* if it lies
in the centre half of its class mod 2^k. Write y ≺ x for "y is listed before x".

> **SC_D:** whenever y ≺ x, k = v₂(x−y), and x is a centre at level k, the reflection
> 2x − y is also listed before x.

Equivalently: for every centre x at level k, the set of elements of x+2^k(2ℤ+1) listed before x
is symmetric about x.

**Lemma 1 (SC ⇒ no monotone 4-AP).** Let a,b,c,d be listed in this order and form an AP with
difference r, and let k = v₂(r).
- b and c agree mod 2^k and differ mod 2^(k+1), so exactly one of them is a centre at level k.
- If b is the centre: a ≺ b forces c = 2b−a ≺ b.
- If c is the centre: b ≺ c forces d ≺ c.

Either way we contradict the listed order. ∎ (No sign condition is used.)

**Lemma 2 (Ho's listing satisfies SC, ℕ-version).** Take D₀: the centre half is always the one
with bit 0. For each P produced by Ho's Extend, C(P) satisfies SC_{D₀} restricted to ℕ: the
reflection 2x−y is only required when it is ≥ 0. Hence the limit listing satisfies it too.

*Proof* by induction along Ho's recursion:
- **Base.** In the reverse-◁ block, no y ≺ x has bit_k(y)=1 at a centre level of x. In the
  ◁-tail, the reflection has the same bit as y, so it lies ◁-earlier.
- **Evens of P.** Their predecessors are the same as in C(P).
- **New evens e ∈ E.** All odds in [0,2e] lie in P∪O, before e. This is exactly Ho's saturation.
- **Tail evens.** All odds precede all evens.
- **Levels ≥ 1.** Restricting to a parity class and rescaling turns SC_{D₀} at levels ≥ 1
  into SC_{D₀} for C(P₀) and C(P₁). Both rescalings preserve the sign of the reflection.

*Computer check:* `code/sc_check_ho_long.py` on Ho's prefix of length 354 (it covers [0,15],
with entries up to 2^12): 13,130 constrained pairs, 0 violations.

So Ho's theorem is really "ℕ has an SC_{D₀} listing", and Lemma 1 turns that into
4AP-freeness.

**Theorem (no SC listing of ℤ).** For every 2-adic designation D, no listing ℕ ≃ ℤ satisfies
SC_D.

*Proof.*
- **Setup.** Let p∞ ∈ ℤ₂ be the 2-adic integer that takes the *non-centre* half at every level.
  Put d(y) = v₂(y − p∞) ∈ ℕ∪{∞}.
- **(K)** If d(t) > d(y), then y is a centre and t a non-centre at level v₂(t−y). This is
  because t follows p∞ one level further than y does. Equivalently: if t is not a centre
  against y, then d(t) ≥ d(y).
- **(Records)** Let x be listed when B has been listed, with x > max B. Then each reflection
  2x−y (y ∈ B) exceeds max B, so it is listed later. So x must be a non-centre against every
  y ∈ B, and (K) gives d(x) ≥ max_B d. The same holds for x < min B.
- **(Interior)** Let min B < t < max B, with M = max B and m = min B.
  - If t were a centre against both M and m, SC would put 2t−M ≥ m and 2t−m ≤ M in B. That
    forces t = (M+m)/2, and then d(t) ≥ min(d(M),d(m)) − 1.
  - Otherwise (K) gives d(t) ≥ d(M) or d(t) ≥ d(m).
  - So every interior t satisfies d(t) ≥ min(d(M),d(m)) − 1.
- **(Conclusion)**
  - Pick z with d(z) ≥ 2. Once the listing has passed z, the current maximum and minimum are
    records listed after z, so they have depth ≥ 2.
  - From then on, every listed element has depth ≥ 1.
  - But the integers of depth 0 form a whole parity class, which is infinite.
  - If p∞ ∈ ℤ, the argument is even shorter: after p∞ is listed, no record is possible. ∎

Ho escapes because on ℕ there are no *minimum* records, and the reflection is only required
when 2t − M ≥ 0. Interior elements t < M/2 are therefore unconstrained by the maximum. The
two-sided record structure of ℤ is exactly what breaks the mechanism.

**Corollary.**
- Restricting to a residue class and rescaling preserves SC with the induced designation.
- So if a 4AP-free listing of ℤ exists, then for *every* designation D, every L and every class
  a mod 2^L, SC_D fails inside that class at some level ≥ L.
- In other words, it fails at infinitely many levels. Its 4-APs must be blocked in a way that is
  not 2-adically coherent, at all scales.
- This is consistent with Alex-lop's listings, which avoid monotone 4-APs whose difference is
  not divisible by 2^t: there SC only needs to hold at levels < t.

**Lean.** `formal/Formal/Erdos195/`:
- `SymCentre.lean`: abstract SC; `SC.no_mono4AP`; `SC.impossible`.
- `TwoAdic.lean`:
  - every coherent designation gives the axioms;
  - `Designation.SC_no_mono4AP`;
  - `Designation.no_SC_listing` (the Theorem for every designation).
- `Example.lean`: the bit-0 designation is a `Designation` (non-vacuity).
- `Audit.lean`: all four main theorems use only [propext, Classical.choice, Quot.sound].
  There is no `sorry`, no `native_decide` and no `decide`.
- The statement uses `f : ℕ ≃ ℤ` and the Roma-Shem/FC-style monotone-4-AP predicate
  `f i + f k = 2 f j ∧ f j + f l = 2 f k`.
- **Not formalised:** Lemma 2 (Ho ⇒ SC on ℕ), Lemma B2 and its corollary.

## 5. What remains possible
SC is sufficient but far from necessary. The exact criterion is: a listing is 4AP-free iff, for
every r > 0, the set M_r of centres of monotone 3-APs with difference r has no two elements at
distance r. SC forces M_r into one fixed 2-adic half, uniformly over all r of a given
valuation. Routes not excluded by the theorem:
- (a) M_r controlled in an r-dependent way. For example, the designation could depend on the
  odd part of r. Whether the theorem extends to that case is open; the proof uses a single
  path p∞.
- (b) Constructions that use a residue-tree completion other than Ho's, e.g. alternating
  odd-first and even-first levels, whose min/max paths are not integers (−1/3, −2/3). These
  escape B2, but their limits need not satisfy SC, so neither our theorem nor B2 rules them
  out.
- (c) Sign-split constructions (Roma-Shem's route), which already reduce to one shape.

## 6. Computation
- **Literal finite version.** "An ordering of [−n,n] with no monotone 4-AP" exists for every n,
  trivially:
  - DEGS: every finite set of integers has a 3AP-free ordering.
  - Explicitly, the 2-adic order restricted to [−n,n] works (checked for n = 50, 150, 300).
  - CaDiCaL 3.1.0 confirms SAT instantly for n = 5, 10, 20, 30, for both k = 3 and k = 4.
    The decoded orderings are re-verified independently in `sat/certificates.txt`.
  - This says nothing about #195. Compactness (König) on these instances only yields a linear
    order of ℤ, and the 2-adic order is already a 3AP-free linear order of ℤ. Such orders are
    not of type ω, and the ω-type is the whole difficulty.
- **Meaningful finite versions.** These are compactness-correct, with bounded lag or bounded
  positions. They have been done elsewhere:
  - kogaion: λ ≤ 4 impossible, at n = 92 (SAT/DRUP);
  - Alex-lop: ratio 9/2;
  - Roma-Shem: ratio 2 with any additive constant, Lean.
  We did not duplicate them.
- **SC search.** Exhaustive and random searches for SC words on ℤ (`code/sc_search.cpp`,
  `code/sc_reach.cpp`, `code/sc_lemma_test.py`) die almost immediately. Random SC-legal words
  inside [−150,150] reach a mean length of 7.2 (max 14) over 8 designations. The record and
  interior lemmas were checked on 1,245 random placements. All of this is consistent with the
  theorem.

## Files
- `code/ho_nat.py`: reimplementation of Ho's Extend (reproduces 0,1,3,2,11,7,15,9,5,6,4,2063,…).
- `code/sc_check_ho_long.py`: SC check on Ho's prefix.
- `code/dead_check.py`: Lemma B2 witness check.
- `code/finite_sat.py`: literal finite SAT and decoder; `sat/certificates.txt` holds the results.
- `code/sc_search.cpp`, `code/sc_reach.cpp`, `code/sc_proto.py`, `code/sc_lemma_test.py`: SC
  exploration.
- `formal/Formal/Erdos195/{SymCentre,TwoAdic,Example,Audit}.lean`: Lean proofs.
