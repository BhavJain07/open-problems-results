# Tamura–Shafer, 3-nilpotent case: round 3 notes

Date: 2026-12-04/05. Scope: theory and light computation only, single core. No git writes, nothing posted.

**Summary.**
- **Proposition 2 (new, proved).** For every isomorphism ψ : P(T) → P(S) of 3-nilpotent power semigroups, ψ maps the z-free colours of T onto the z-free colours of S. The z-free colours are therefore intrinsic. This strengthens the parity lemma, which is the special case of atomic colours.
- **Theorem 3 (new, proved).** Merge all non-zero products of S into a single value; call the result S̄, the *support shadow*. Then ψ induces an isomorphism P(T̄) → P(S̄) that agrees with ψ off the annihilators.
- **Theorem 4 (new, proved): localisation.** Because S̄ is row/column-monochromatic, Theorem 6 of the paper applies to S̄. Consequently ψ maps P(K_T) onto P(K_S) for corresponding *support classes* K (elements with identical zero pattern in row and column). It also maps T-twin classes P([t]) onto Q_S-twin classes inside P(K_S).
- **Corollary 5 (new, proved): the support-twin theorem.** Suppose that in S any two elements of A = S ∖ Ann(S) with the same zero pattern (in row and column) have identical rows and columns. Then P(S) ≅ P(T) implies S ≅ T, for every semigroup T, at every order.
  - This **strictly contains Theorem 6** (row/column-monochromatic).
  - Coverage: 1,108,392 / 1,199,990 = **92.4 %** of the 3-nilpotent semigroups of order 7 (Theorem 6: 24.4 %).
  - At order 8, an estimated **≈ 94.6 %** of A383885(8), by stratified sampling.
- **Corollary 6 (new, proved): Criterion C.** A second F-independent sufficient condition, cheap to check for each S. With Corollary 5 it covers **99.69 %** at order 7 and an estimated **≈ 99.98 %** at order 8.
- **Theorem 7: localized frame certificate (LFC).** It replaces the paper's frame certificate (Theorem 8 / paper Thm 5.6).
  - It is a complete certificate for each S.
  - It costs ≈ 0.1–0.5 ms for an S with a split support class, and nothing for the others.
  - At order 7 it re-certifies all 1,199,990 S. Exactly 2 (one pair S, S^op) need the existing fake-frame invariant.
- **Order 8, what is left.** A purely computational enumeration of the order-8 3-nilpotent semigroups that have a *split* support class (≈ 5–6 % of them, ≈ 2·10⁸ classes), running Criterion C and the LFC on each. Estimated cost: **≈ 5–15 CPU-hours** plus generation, down from the CPU-weeks of the round-2 frame certificate. Only ≈ 10⁶ of them should need the full LFC enumeration. See §6.

Everything below the line "Proof" is a complete proof. Paper numbering: Lemma 5.2 (structure), Lemma 5.3 (functional elements), Theorem 5.4 (one-sided reduction), Lemma 5.5 (parity), Theorem 5.6 (= Thm 6, monochromatic), Theorem 5.8 (frame certificate).

---

## 0. Notation (as in the paper)

- S is 3-nilpotent with zero z.
- N = Ann(S). A = S ∖ N is the set of non-annihilators.
- Q = P(S). Z = {z}.
- N_P(X) = {Y : XY = P}, and N'_P(X) dually.
- Colours are the elements of Q². At_S denotes the atomic colours.
- **Light and heavy elements.** X ∈ Q is *light* if X ⊆ A, and *heavy* if X ∩ N ≠ ∅ and X ⊄ N.
- **Colour types.** Φ_S is the set of z-free colours (z ∉ P). M_S is the set of colours P with z ∈ P and P ≠ Z.
- Since S² ⊆ N, a product XY is z-free only if X and Y are light.
- **Support relation.** For a, b ∈ A, write a ≈ b (*support-twins*) if {y : ay = z} = {y : by = z} and {y : ya = z} = {y : yb = z}. The classes of ≈ are the *support classes*.
- **Split classes.** A support class K is *split* if it contains two elements that are not twins (their rows or columns differ in some non-zero entry). Otherwise K is a single twin class.

## 1. z-freeness is intrinsic

**Lemma 1 (even rows).** Let S be 3-nilpotent and X ∈ Q.
- (a) If z ∈ X, then |N_P(X)| is even for every colour P ≠ Z, and dually for N'.
- (b) If XY₀ is z-free for some Y₀, then Σ_{P ∈ Φ_S} |N_P(X)| = 2^{|R(X)|} − 1, where R(X) = {y ∈ S : z ∉ Xy} ≠ ∅. In particular |N_P(X)| is odd for some P ∈ Φ_S. Dually for N'.

*Proof.*
- (a) Since z ∈ X, z ∈ XY for every Y. Hence X(Y ∪ {z}) = XY ∪ {z} = XY, and X(Y ∖ {z}) = XY when Y ≠ {z}. So Y ↦ Y △ {z} preserves XY.
  - It is defined on N_P(X), because {z} ∉ N_P(X): X{z} = Z ≠ P.
  - It is a fixed-point-free involution, so |N_P(X)| is even.
- (b) XY is z-free iff Xy ∌ z for all y ∈ Y, iff Y ⊆ R(X). So the number of Y with XY z-free is 2^{|R(X)|} − 1. This number is odd, and R(X) ⊇ Y₀ ≠ ∅. ∎

**Proposition 2 (z-free colours are intrinsic).** Let S and T be 3-nilpotent and ψ : P(T) → P(S) an isomorphism. Then ψ(Φ_T) = Φ_S and ψ(M_T) = M_S.

*Proof.*
1. ψ is a bijection Q_T² → Q_S² with ψ(Z_T) = Z_S, so it suffices to show ψ(M_T) ⊆ M_S and, symmetrically, ψ⁻¹(M_S) ⊆ M_T.
2. Let C ∈ M_T and write C = X₀Y₀. Put U = X₀ ∖ N_T, which is nonempty since C ≠ Z, and X = U ∪ {z_T}.
3. As in the parity lemma, XY₀ = UY₀ ∪ {z_T} = C:
   - if X₀ meets N_T, then C = UY₀ ∪ {z_T};
   - otherwise C = UY₀ already contains z_T.
4. By Lemma 1(a) in T, every |N_P(X)| with P ≠ Z is even. Moreover N_C(X) ∋ Y₀ is nonempty.
5. Since ψ is an isomorphism with ψ(Z) = Z, every |N_P(ψX)| with P ≠ Z is even, and N_{ψC}(ψX) ≠ ∅.
6. Suppose ψC ∈ Φ_S. Then ψX has a z-free product, and Lemma 1(b) gives a P ∈ Φ_S (so P ≠ Z) with |N_P(ψX)| odd. This is a contradiction.
7. So ψC ∈ M_S. ∎

The parity lemma (paper 5.5) is the special case C ∈ At_T ∖ {Z} ⊆ Φ_T.

## 2. The support shadow

Let S be 3-nilpotent and not null, and fix p₀ ∈ S² ∖ {z}. The **support shadow** S̄ has the same underlying set and the product x∘y = z if xy = z, and x∘y = p₀ otherwise.
- S̄ is 3-nilpotent: x∘y ∈ {z, p₀} ⊆ N, so every triple product is z.
- Ann(S̄) = N, since the zero patterns are unchanged.
- S̄² = {z, p₀}, so S̄ is row/column-monochromatic.
- The twins of S̄ that lie in A are exactly the support-twins of S.

For a colour C of Q_S put μ_S(C) = Z if C = Z, {p₀} if C ∈ Φ_S, and {z, p₀} if C ∈ M_S. Then the product in P(S̄) is X∘Y = μ_S(XY).

**Theorem 3 (shadow).** Let ψ : P(T) → P(S) be an isomorphism with S and T 3-nilpotent and not null. Then there is an isomorphism ψ̄ : P(T̄) → P(S̄) with ψ̄(X) = ψ(X) for every X ∉ P(N_T).

*Proof.*
1. ψ maps Ann = P(N) onto Ann, so |N_T| = |N_S|.
2. Define ψ̄ = ψ off P(N_T). On P(N_T) take any bijection onto P(N_S) that sends Z ↦ Z, {γ₀} ↦ {p₀} and {z, γ₀} ↦ {z, p₀}. These are three distinct elements of P(N) on each side.
3. Claim: ψ̄ ∘ μ_T = μ_S ∘ ψ on Q_T². This holds by Proposition 2: ψ preserves Z, maps Φ_T onto Φ_S, and maps M_T onto M_S.
4. For X, Y non-annihilators: ψ̄(X∘Y) = ψ̄(μ_T(XY)) = μ_S(ψ(XY)) = μ_S(ψXψY) = ψ̄X ∘ ψ̄Y.
5. If X or Y is an annihilator (Ann P(T̄) = P(N_T)), both sides equal Z, since ψ̄ maps P(N_T) onto P(N_S) = Ann P(S̄). ∎

**Theorem 4 (localisation).** In the situation of Theorem 3:
1. For every support class K of T, ψ(P(K)) = P(K') for a support class K' of S with |K'| = |K|. This gives a bijection between the support classes.
2. For every t ∈ A_T, ψ maps the Q_T-twin class P([t]) onto a Q_S-twin class contained in P(K'), where K' is the class corresponding to the class of t.
3. Q_S-twin classes of light subsets of a support class K' are contained in P(K').

*Proof.*
- **Part 1.** S̄ is row/column-monochromatic. The proof of paper Theorem 5.6 (parity for z-containing colours; monochromaticity for z-free ones) shows ψ̄(At_{T̄}) ⊆ At_{S̄}. Steps 2–3 of the one-sided reduction (paper Theorem 5.4) then show that ψ̄ maps the Q_{T̄}-twin classes P([t]_{T̄}) bijectively onto the Q_{S̄}-twin classes P([s]_{S̄}), preserving sizes. These classes are the P(K) of support classes, and ψ̄ = ψ on them.
- **Part 2.** P([t]) is a Q_T-twin class (paper Lemma 5.3(3)), and ψ maps twin classes to twin classes. Also P([t]) ⊆ P(K).
- **Part 3.** Let X be a Q-twin of a light U ⊆ K'. Then Xy = Uy for every y ∈ S. Here Uy is z-free or equal to {z} according to the common support. So every x ∈ X has the support of K', and X ⊆ K'. ∎

**Corollary 5 (support-twin theorem).** Let S be a finite 3-nilpotent semigroup in which every support class is a twin class: whenever a, b ∈ A have the same zero pattern in row and column, they have the same row and column. Then P(S) ≅ P(T) implies S ≅ T, for every semigroup T.

*Proof.*
1. T is 3-nilpotent by the detection lemma. If S is null, the statement is trivial.
2. Let ψ : P(T) → P(S). For t ∈ A_T, Theorem 4 gives ψ({t}) ⊆ K' with K' a single S-twin class.
3. Elements of one twin class have equal products. So for t, t' ∈ A_T, ψ({tt'}) = ψ({t})ψ({t'}) = {ab} for any a ∈ ψ{t} and b ∈ ψ{t'}, which is atomic.
4. Since T² = {z} ∪ A_T A_T, ψ(At_T) ⊆ At_S. The one-sided reduction gives T ≅ S. ∎

**Remarks.**
- **Corollary 5 contains Theorem 6.** In a row/column-monochromatic S, support-twins a ≈ b with non-empty row support have uv = u'v for every v in that support, because column v has only one non-zero value. Hence their rows are equal, and likewise their columns. So there are no split classes.
- The hypothesis of Corollary 5 holds whenever no two distinct non-annihilators share a zero pattern. This is the generic situation.
- **Sanity check.** At order 7, every one of the 155 semigroups with a non-atomic frame has a split support class (`logs/frames_dump_n7.txt`, checked by script). This is consistent with Corollary 5.
- **z-free preservation was also tested directly.** Exact Aut(P(S))-orbits computed with nauty (`src/zfree.c`) never mix z-free and z-containing colours: all 3-nilpotent S of order ≤ 6, and the 155 order-7 S with non-atomic frames (which include all 66 exotic ones). This is consistent with Proposition 2.

## 3. Split classes: an F-independent criterion

Let ψ : P(T) → P(S) be an isomorphism and t ∈ A_T. Then U := ψ({t}) is light. By Theorem 4 it lies in some P(K) and has the following properties. Each is invariant under Q_S-twins, so it can be tested on any representative of the twin class.

- **(S1) Twin-class size.** The Q_S-twin class of U has 2^k − 1 elements for some k ≥ 1, because P([t]) has 2^{|[t]|} − 1.
- **(S2) Singleton form.** Consider the multiset of fibre sizes {|N_C(U)| ≠ 0 : C ∈ Q_S²}. It must equal {∏_{i∈J}(2^{c_i} − 1) : ∅ ≠ J ⊆ [m]} for some c₁, …, c_m ≥ 1 with Σ c_i = n and m ≤ |N|. The same holds on the right.
  - *Reason:* in T, the fibre of {t} over a colour C ⊆ (row values of t, including z) has ∏_{β∈C}(2^{c_β} − 1) elements, where c_β = |{y : ty = β}|.
  - There are m ≤ |T²| ≤ |N_T| = |N_S| distinct row values.
- **(S3) Neighbour colours.** Let y ∈ A_S lie in a *non-split* support class L. By Theorem 4, ψ(P(L_T)) = P(L), so ψ({t'}) is a Q-twin of {y} for every t' ∈ L_T. Hence Uy = ψ({tt'}) is either Z or the image of an atomic colour. Therefore, if Uy ≠ Z, then |N_{Uy}(X)| and |N'_{Uy}(X)| are of the form 2^k − 1 for every X ∈ Q_S. The same holds for yU.

**Corollary 6 (Criterion C).** Let S be 3-nilpotent. Suppose that for every split support class K, every U ⊆ K satisfying (S1)–(S3) lies inside a single S-twin class. Then S is globally determined.

*Proof.* Each ψ({t}) satisfies (S1)–(S3), so it lies in an S-twin class. The products ψ({t})ψ({t'}) are then atomic, and the proof finishes as in Corollary 5. ∎

## 4. Localized frame certificate (complete, per S)

**Theorem 7 (LFC).** Let S be 3-nilpotent. Call Σ a *candidate generator system* if it consists of:
- for each non-split support class K, the class P(K);
- for each split K, a set of distinct Q_S-twin classes inside P(K) satisfying (S1)–(S3), whose exponents k add up to |K|.

Given Σ, build S_Σ as follows:
- the generators are k points for each chosen class of size 2^k − 1;
- the values are the colours F = {Z} ∪ {UV : U, V representatives of classes in Σ};
- |N| − |F| isolated annihilators are added;
- the products are the colours, and every other product is Z.

Suppose that for every candidate Σ, either:
- |F| > |N|; or
- S_Σ ≅ S; or
- F violates the frame axioms (F1)–(F3), checked for all X ∈ Q, including Σ = {X : λ_F = ρ_F = n} up to twins; or
- P(S_Σ) ≇ P(S).

Then S is globally determined.

*Proof.* Given ψ, the family Σ = ψ(Σ_T), read as a set of twin classes, is a candidate by Theorem 4 and (S1)–(S3). Then F = ψ(At_T) is a genuine frame, so the first and third alternatives are impossible. As in the one-sided reduction, T ≅ S_Σ. So either T ≅ S, or P(S_Σ) ≅ P(T) ≅ P(S), and the fourth alternative is excluded. ∎

**Implementation.** `src/lfc3.c` (binary `lfc3`) implements Corollary 5, Criterion C and the LFC. Outcomes are counted in this order: no split class; only trivial (S1)–(S3) classes (Criterion C); certified by the LFC enumeration; residual, meaning a candidate with S_Σ ≇ S that passes the frame axioms and needs the fourth alternative.

Order 7 run on the full library: 1,199,990 S, 12 s.
```
n=5: 119  : no-split 114, Criterion C 2,     LFC 3,      residual 0
n=6: 4672 : no-split 4422, Criterion C 184,  LFC 66,     residual 0
n=7: 1199990: no-split 1108392, Criterion C 87852, LFC 3744, residual 2
```
- The 2 residual ones are library entry k = 203398 (S and S^op). They are exactly the S with the round-2 "fake" frame {1,4,6,c,e}. P(S_Σ) ≇ P(S) was already established there by the exact invariant in `nil3/src/frames.c` (fake_frame).
- So the LFC, together with that invariant, re-certifies the whole order-7 3-nilpotent case.
- The localisation removes most of the round-2 candidate frames: round 2 had 286 non-atomic frames and 8 fakes; the LFC leaves 2 residual pairs.
- Earlier LFC versions without (S2)/(S3) gave identical certification results (`src/lfc.c`, `src/lfc2.c`): the filters are only speed-ups, and the residual stays {203398}.

**Trust note.** The LFC code was written in this round and has not been independently audited. Its order-7 output agrees with the round-2 frame certificate, which is an independent program: every S certified there is certified here, and the only residual is a known fake frame.

## 5. Coverage

### Order 7 (exact, all 1,199,990 3-nilpotent S; `logs/stats_n7.txt`, lfc3 run)

| criterion | # S | share |
|---|---:|---:|
| Theorem 6 (monochromatic, paper) | 292,523 | 24.4 % |
| Corollary 5 (no split support class) | 1,108,392 | 92.4 % |
| + Criterion C | 1,196,244 | 99.69 % |
| + LFC enumeration (2 need the fake-frame invariant) | 1,199,990 | 100 % |

Breakdown by stratum (|A|, |N|, |S²|) of the round-2 data:
- 75 % of the order-7 3-nilpotent semigroups are (4, 3, 3).
- 24 % are (5, 2, 2), all monochromatic.

### Order 8 (estimates)

Strata sizes are estimated as #surjective tables / (|A|! (s−1)!). The estimates add up to 3.656·10⁹, against A383885(8) = 3.6615·10⁹.

| stratum (a=\|A\|, \|N\|, s=\|S²\|) | ≈ classes | share |
|---|---:|---:|
| (5,3,3) | 3.53·10⁹ | 96.4 % |
| (6,2,2) | 9.5·10⁷ | 2.6 % (all covered by Theorem 6) |
| (4,4,4) | 2.89·10⁷ | 0.79 % |
| (4,4,3) | 8.9·10⁵ | |
| (5,3,2) | 2.8·10⁵ | (Theorem 6) |
| (3,5,·), (4,4,2) | ≈ 1.7·10⁴ | |

Random labelled tables in each stratum were run through `lfc3`; output in `logs/lfc_rand_n8.txt`. Labelled sampling approximates class sampling, since almost all classes have trivial automorphism group.

| stratum | sample | no split (Cor. 5) | + Criterion C | left for LFC enumeration | LFC residual (S_Σ ≇ S, axioms pass) |
|---|---:|---:|---:|---:|---:|
| (5,3,3) | 200,000 | 189,208 (94.60 %) | 199,977 (99.989 %) | 23 | 0 |
| (4,4,4) | 50,000 | 39,439 (78.88 %) | 49,600 (99.20 %) | 400 | 0 |
| (4,4,3) | 50,000 | 45,069 (90.14 %) | 49,836 (99.67 %) | 164 | 0 |
| (6,2,2) | 20,000 | 20,000 | – | 0 | 0 |
| (5,3,2) | 20,000 | 20,000 | – | 0 | 0 |
| (3,5,3) | 5,000 | 4,316 | 4,836 | 164 | 0 |
| (3,5,4) | 2,000 | 1,510 | 1,838 | 162 | 5 S (8 candidates) |
| (3,5,5) | 1,000 | 660 | 851 | 149 | 0 |

**The 5 residual S in (3,5,4) are all fake frames.**
- An exact isomorphism invariant of P(·) (computed with deterministic hashing, so "differ" is sound; a collision could only hide a difference) distinguishes P(S_Σ) from P(S) in all 8 candidates. The invariant is fibre profiles, factorisation and square-root counts, plus 2 rounds of colour refinement (`src/pinv_check.py`, `logs/rescand_n8_a3s4.txt`).
- The same check confirms the 2 order-7 residuals (`logs/rescand_n7.txt`).
- These residuals look like the order-7 case k = 203398: three generators, one annihilator-like row.

Weighted over A383885(8):
- **Corollary 5 alone:** 0.9460·3.53·10⁹ + 9.54·10⁷ + 0.789·2.89·10⁷ + 0.901·8.9·10⁵ + … ≈ 3.459·10⁹, i.e. **≈ 94.6 %**.
  - Split S: ≈ 1.91·10⁸ in (5,3,3), ≈ 6.1·10⁶ in (4,4,4), ≈ 10⁵ elsewhere. In total **≈ 2.0·10⁸ classes**.
- **Corollary 5 + Criterion C:** **≈ 99.98 %**.
  - Left for the LFC enumeration: ≈ 4·10⁵ in (5,3,3), ≈ 2.3·10⁵ in (4,4,4), ≈ 3·10³ elsewhere. In total **≈ 6.5·10⁵ classes**.
- Only stratum (3,5,4) produced residual candidates, and all are fake (above).

## 6. Plan for finishing order 8

**Theory status.**
- Everything except the split-class semigroups is settled at every order by Corollary 5.
- At order 8 it remains to certify the ≈ 2·10⁸ classes with a split support class. Criterion C settles all but ≈ 6.5·10⁵ of them, and the LFC settles those (expected: all, possibly with a few fake-frame invariant checks).

**Computation.**
1. *Generation.* Only split-class tables need to be generated. Two options:
   - **(a)** Decode Smallsemi `data8-3nil` and filter on the support-twin test, which costs about 10⁻⁷ s per table. The cost is dominated by decoding 3.66·10⁹ entries, plus the opposites of non-self-dual entries.
   - **(b)** Use an orderly generator: support digraphs on a ≤ 6 vertices (with loops) having a nontrivial support class, times edge colourings by s − 1 values up to Aut(G) × Sym(values).
   - (b) avoids touching the 94.6 % that need nothing. It must be validated by recount against A383885(8), or at least against the split counts obtained from (a) on a slice.
2. *Certification.*
   - Criterion C costs ≈ 0.05–0.1 ms per S, dominated by building the 255×255 table of P(S); this could be restricted to the split classes.
   - ≈ 2·10⁸ × 0.08 ms ≈ **4–5 CPU-hours**.
   - The LFC enumeration on ≈ 10⁶ S costs ≈ 0.5 ms each, i.e. minutes.
3. *Residuals.* For any S_Σ ≇ S that passes the axioms, run the exact P-invariant from `nil3/src/frames.c` (fake_frame), adapted to n = 8.
4. *Audit.* Re-implement Corollary 5 and Criterion C independently. They are short. Validate on order 7 (numbers above) and on planted examples.

**Total estimate: ≈ 5–15 CPU-hours**, depending on the generator. Round 2 estimated CPU-weeks.

**Possible further theory, to shrink or remove the computation.**
- *Two-value case.* For |S²| = 3, any non-atomic frame forces |T²| = 3 and the colour pattern {γ₁} ↦ {p}, {γ₂} ↦ {p,q}, {γ₁,γ₂} ↦ {q} (§7 below). This yields the row/column condition NC_p. A full classification of split classes under NC_p looks within reach: the order-7 examples are all "merge b into {a,b}" re-coordinatisations, with S_F ≅ S.
- *Induction on split classes.* Apply the shadow idea to a coarsening that keeps already-rigid values separate. Proposition 2 is the key tool; any coarsening of the value set that ψ_* is proved to respect gives a further localisation.

## 7. The two-value case: extra facts (proved)

Let S² = {z, p, q} (the stratum (5,3,3) is of this form) and ψ : P(T) → P(S).

1. **|T²| = 3.**
   - If T had three non-zero values a, b, c, then Q_T² would contain Z, {a}, {b}, {c}, {z,a}, {z,b}, {z,c}, and a colour containing z, a and b, namely {t₁, t₃, w}{t₂, t₄}. That is 8 colours, but |Q_S²| ≤ 7.
   - If |T²| = 2, then T is monochromatic, and Theorem 6 applied to T gives S ≅ T, which contradicts |S²| = 3.
2. **Shape of a non-atomic frame.** So F = ψ(At_T) = {Z, {β}, {p,q}} with β ∈ {p, q}; say β = p. Applying the parity lemma to ψ⁻¹ gives ψ⁻¹({q}) = {γ₁, γ₂}. So ψ_* : {γ₁} ↦ {p}, {γ₂} ↦ {p,q}, {γ₁,γ₂} ↦ {q}.
3. **NC_p.** In S, every row (and column) is either all-p on its support or contains at most one p.
   - *Proof.* (F1) for P = {p,q} and X = {u} gives |N_P({u})| = (2^x − 1)(2^y − 1), where x and y are the numbers of p's and q's in row u. This must be of the form 2^k − 1. A product of two Mersenne numbers ≥ 3 is ≡ 1 mod 4, whereas 2^k − 1 ≡ 3 mod 4 for k ≥ 2. Hence min(x, y) ≤ 1 or xy = 0.
   - If y = 1 and x ≥ 2, then (F2) gives λ_F({u}) − |N| = c_z + 2x > |A|, which is impossible.
4. **Consequence.** If S violates both NC_p and NC_q, then S is determined. On (5,3,3) samples, the split ∧ (NC_p ∨ NC_q) part is ≈ 0.037 %. Criterion C is stronger in practice: 0.016 %.

## 8. Ideas tested and rejected or subsumed

- **"Injective product map ⇒ no non-atomic frames": false.** The order-7 entry k = 203442 has A = {a, b} with aa = p, ab = r, ba = s, bb = q, all four values distinct. It nevertheless has non-atomic frames {Z, p, pr, ps, pqrs} and {Z, q, qr, qs, pqrs}, both reconstructing S. Unique factorisation does not make singletons intrinsic. It is not needed anyway: such S is still determined (LFC).
- **"z-free colours can be recognised by parity of single fibre counts": false.** Fibre counts alone do not separate them: a z-free colour can have even counts, e.g. 2^{r_q}(2^m − 1), and a z-mixed colour can have odd counts. Proposition 2 needs the pairing of Lemma 1(a) (an element containing z has all counts even) with 1(b) (an element with a z-free product has an odd count in its z-free part).
- **The single-colour F1 test alone (round-2 "candidate colours") is weak at order 7.** 97,972 of the 907,467 non-monochromatic S have a z-free non-atomic colour passing it (`logs/stats_n7.txt`). Localisation is what makes the certificate cheap.

## 9. Files (all under round3/)

- `NOTES.md` — this file.
- `src/stats.c` — census by stratum, with the round-2 candidate-colour test → `logs/stats_n7.txt`.
- `src/frames_dump.c` — round-2 frame certificate with frame dumping → `logs/frames_dump_n7.txt`.
- `src/parse_dump.py` — reads the dump; output in `logs/frames_s4_n7.txt`.
- `src/zfree.c` — nauty test that automorphism orbits never mix z-free and z-containing colours.
- `src/lfc.c`, `src/lfc2.c`, `src/lfc3.c`:
  - `lfc.c` is the localized frame certificate;
  - `lfc2.c` adds the trivial-class count;
  - `lfc3.c` adds the (S3) filter.
  - Modes: `lib n dir` (Smallsemi-derived tables in `audit/work`) and `rand 8 a s count seed`.
- `src/run_strata.sh` — order-8 stratified samples → `logs/lfc_rand_n8.txt`.
- `src/sample_twins.py`, `src/sample_cov.py` — quick Python coverage estimates.
