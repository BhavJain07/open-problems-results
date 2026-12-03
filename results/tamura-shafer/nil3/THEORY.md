# Tamura–Shafer for 3-nilpotent semigroups: what is proved

Date: 2026-12-03. Status: **partial.** The full statement ("3-nilpotent semigroups are globally determined") is **not** proved. This file proves:
- a reduction theorem;
- a parity lemma;
- a theorem for a large natural subclass;
- that isomorphisms of power semigroups need **not** preserve singletons, even for 3-nilpotent semigroups. This rules out the obvious proof strategy.

It also gives a per-semigroup certificate that settles every 3-nilpotent semigroup of order ≤ 7 against all T.

Every lemma was machine-checked on all semigroups of order ≤ 7 (`src/lemmas.c`; logs in `logs/`), with 0 failures. At order 7 this covers 1,627,672 semigroups and 3,038,549 parity witnesses.

## 0. Notation

- S is **3-nilpotent** if S³ = {xyw} is a single element z. Then z is a zero: z·x = (aaa)x = aa(ax) ∈ S³, and similarly x·z = z.
- N = Ann(S) = {x : xS = Sx = {z}}. Then S² ⊆ N, because (xy)w ∈ S³.
- A₁ = S \ N, the non-annihilators.
- x ≈ y (**twins**) if xw = yw and wx = wy for all w. N is one twin class. The classes inside A₁ are written [a].
- Q = P(S): the nonempty subsets of S, with XY = {xy}. Write Z = {z}.
- For P, X ∈ Q: N_P(X) = {Y : XY = P} and N'_P(X) = {Y : YX = P}.
- **Colours** are the elements of Q² = {XY}. The **atomic colours** are 𝒜_S = {{β} : β ∈ S²}.
- For C ⊆ S write P⁺(C) for the set of nonempty subsets of C.

## 1. Basic lemmas (all proved; all checked for n ≤ 7, 0 failures)

**Lemma 1 (detection).** For any semigroup T, P(T) is 3-nilpotent ⟺ T is 3-nilpotent. Hence, if P(S) ≅ P(T) and S is 3-nilpotent, then T is 3-nilpotent and |T| = |S|.

*Proof.*
- (⇐) XYW = {xyw} = {z}.
- (⇒) The singletons give {x}{y}{w} = {xyw}. All of these equal the single element of P(T)³, so all xyw are equal.
- Finally, |P(S)| = 2^{|S|} − 1. ∎

**Lemma 2 (structure).** Let S be 3-nilpotent.
- (a) Q is 3-nilpotent with zero Z.
- (b) Ann(Q) = P⁺(N), so |N| = log₂(|Ann Q| + 1).
- (c) Q² ⊆ P⁺(S²), and {β} ∈ Q² ⟺ β ∈ S².
- (d) For β ∈ S² and X ∈ Q, set C_β(X) = {y : xy = β for all x ∈ X}. Then N_{{β}}(X) = P⁺(C_β(X)), and dually for N'. For fixed X, the sets C_β(X) are pairwise disjoint, and their union is {y : |Xy| = 1}.

*Proof.*
- (a) is Lemma 1.
- (b) Elements of N multiply to z. If x ∈ X \ N, then some w has xw ≠ z or wx ≠ z. So X{w} ≠ Z or {w}X ≠ Z.
- (c) XY ⊆ S², and {β} = {x}{y} if β = xy.
- (d) XY = {β} ⟺ xy = β for all x ∈ X and y ∈ Y ⟺ Y ⊆ C_β(X). The sets are disjoint because y ∈ C_β ∩ C_γ forces β = xy = γ. ∎

Consequently, for an atomic colour P, **every** set N_P(X) and N'_P(X) has 2^c − 1 elements. The same holds for any intersection of such sets, and for any intersection with the zero-ideals N_Z(W) and N'_Z(W), because these are of the form P⁺(C ∩ C').

**Lemma 3 (functional elements).** Let λ(X) = Σ_{P ∈ 𝒜_S} log₂(|N_P(X)| + 1), and let ρ(X) be the dual sum.
- Then λ(X) = |{y : |Xy| = 1}| ≤ n, with equality iff all x ∈ X have the same row.
- Hence Σ_S := {X ∉ Ann Q : λ(X) = ρ(X) = n} = ⋃_{a ∈ A₁} P⁺([a]).
- The Q-twin class of every X ∈ P⁺([a]) is exactly P⁺([a]).

*Proof.*
- The formula for λ is Lemma 2(d).
- Equality λ(X) = n means |Xy| = 1 for every y, i.e. all x ∈ X have the same row. The same argument applies to columns.
- "Same row and same column, and X ⊄ N" means X ⊆ [a] for some a ∈ A₁.
- Let X' be a Q-twin of X ⊆ [a]. Then X'{y} = {ay} and {y}X' = {ya} for all y, so X' ⊆ [a].
- Conversely, all nonempty subsets of [a] have identical rows and columns in Q. ∎

## 2. The reduction theorem

**Theorem 4 (one-sided reduction).** Let S and T be 3-nilpotent, and let ψ : P(T) → P(S) be an isomorphism with ψ(𝒜_T) ⊆ 𝒜_S. Then T ≅ S.

*Proof.*

1. ψ preserves annihilators, twins and Z. Since |Ann P(T)| = |Ann P(S)|, we get |N_T| = |N_S|.

2. **ψ maps Σ_T into Σ_S.** Note that |N^T_P(X)| = |N^S_{ψP}(ψX)|. Take X ∈ Σ_T. Then
   Σ_{P' ∈ ψ(𝒜_T)} log₂(|N_{P'}(ψX)| + 1) = n.
   Since ψ(𝒜_T) ⊆ 𝒜_S and λ_S ≤ n, we get λ_S(ψX) = n. Dually ρ_S(ψX) = n, so ψX ∈ Σ_S.

3. **Twin classes correspond.** By Lemma 3, ψ sends each class P⁺([t]) (t ∈ A₁(T)) onto a twin class P⁺([s]) with |[s]| = |[t]|, and distinct classes to distinct classes. The class sizes add up to |A₁(T)| = n − |N_T| = n − |N_S| = |A₁(S)|. So the induced map on classes is a bijection. Choose bijections θ : [t] → [s] for all classes.

4. **Products of A₁-elements.** For t ∈ A₁(T), ψ({t}) is a Q-twin of {θt}. Twins have equal products, so for t, t' ∈ A₁(T):
   ψ({tt'}) = ψ({t})ψ({t'}) = {θt}{θt'} = {θ(t)θ(t')}.

5. **The map on T².** For γ ∈ T², ψ({γ}) ∈ 𝒜_S is a singleton {θγ}. This makes θ injective on T², with θ(z_T) = z_S.
   - Since T² = {z_T} ∪ A₁(T)A₁(T), its image is {z_S} ∪ A₁(S)A₁(S) = S².
   - Extend θ by any bijection N_T \ T² → N_S \ S². These sets have equal size.

6. **θ is an isomorphism.** For t, t' ∈ A₁(T), θ(tt') = θ(t)θ(t') by step 4. Every product involving an element of N is the zero on both sides, and θ maps N_T onto N_S. ∎

So global determinism of a 3-nilpotent S follows as soon as one knows that **some** isomorphism P(T) → P(S) maps atomic colours to atomic colours.

## 3. Parity

**Lemma 5 (parity).** Let S be 3-nilpotent, and let P ∈ Q² with z ∈ P and |P| ≥ 2. Then some X ∈ Q has |N_P(X)| even and positive. Hence no isomorphism P(T) → P(S) maps an atomic colour of P(T) to P, because atomic colours have |N(X)| ∈ {0, 1, 3, 7, …} for every X.

*Proof.*
1. Write P = X₀Y₀ and U = X₀ \ N. If U were empty, then P = {z}. So U ≠ ∅.
2. Put X = U ∪ {z}. Then XY = UY ∪ {z} for every Y.
3. X₀Y₀ = UY₀ ∪ (X₀ ∩ N)Y₀. Since z ∈ P, either z ∈ UY₀ or X₀ ∩ N ≠ ∅. In both cases XY₀ = UY₀ ∪ {z} = P, so N_P(X) ≠ ∅.
4. The map Y ↦ Y △ {z} preserves UY ∪ {z}, because Uz = {z}. It cannot produce ∅: that would need Y = {z}, but X{z} = Z ≠ P.
5. So this map is a fixed-point-free involution of N_P(X), and |N_P(X)| is even. ∎

Machine check: every z-containing non-singleton colour of every 3-nilpotent semigroup of order ≤ 7 has this witness (`lemmas.c`, L4).

**Theorem 6 (row/column-monochromatic 3-nilpotent semigroups).** Let S be 3-nilpotent with zero z, such that every row and every column of its Cayley table contains at most one non-zero value. That is, xy ≠ z ≠ xy' ⇒ xy = xy', and yx ≠ z ≠ y'x ⇒ yx = y'x. Then for **every** semigroup T, P(S) ≅ P(T) implies S ≅ T.

In particular this holds for all 3-nilpotent S with |S²| ≤ 2. This class contains 106/119 of the 3-nilpotent semigroups at order 5, and 3,068/4,672 at order 6. At order 7 it is 292,523/1,199,990 (24%), so the fraction falls with n (`logs/lemmas_n7.log`).

*Proof.*
1. Let ψ : P(T) → P(S) be an isomorphism. By Lemma 1, T is 3-nilpotent.
2. Take γ ∈ T². The colour P = ψ({γ}) inherits the property that |N_P(X)| is 0 or odd for all X.
3. If z ∈ P, then |P| = 1 by Lemma 5.
4. If z ∉ P, then P = UW is a "z-free rectangle". If it had two distinct values, some row or some column of the rectangle would contain two distinct non-zero values, contradicting the hypothesis. So |P| = 1.
5. Thus ψ(𝒜_T) ⊆ 𝒜_S, and Theorem 4 gives T ≅ S.

(Conversely, a row x with two non-zero values xy ≠ xy' gives the z-free colour {x}{y, y'} of size 2. So the hypothesis is exactly "all z-free colours are atomic".) ∎

## 4. Exotic isomorphisms: why the naive proof cannot work

**Proposition 7.** There are 3-nilpotent S for which some automorphism of P(S) maps a singleton {a} to a non-singleton and an atomic colour to a non-atomic one.

- **Example (order 5).** S = {0, 1, 2, a, b} with aa = ab = 1, ba = bb = 2, and all other products 0. Let π swap the A-parts {a} ↔ {a, b} and fix {b}. On B = {0, 1, 2}, act by the induced relabelling f(U) ↦ f(πU), where f(U) = {1 if a ∈ U, 2 if b ∈ U}. This is an automorphism of P(S), verified entry by entry (`scripts/exotic_check.py`). It maps {a} ↦ {a, b} and {1} ↦ {1, 2}.
- **Example (order 6, commutative, all rows and columns of A₁ distinct).** aa = 1, ab = ba = 3, bb = 2. The type swap {a} ↔ {a, b}, with the colour relabelling 1 ↔ 123 and 3 ↔ 23, is an automorphism of P(S) (verified).
- **Census** (exact Aut(P(S))-orbits with nauty, `src/autorb.c`). Among 3-nilpotent semigroups of order 3, 4, 5, 6, 7 there are 0, 0, 2, 11 and 66 such S, out of 2, 10, 119, 4,672 and 1,199,990. At order 7 the exact orbits were computed for the 155 S with non-atomic frames; this suffices, because an exotic automorphism α yields the non-atomic frame α(𝒜_S). Five of the 66 have pairwise distinct rows and columns on A₁.

**Consequence.** The singletons, Σ_S and 𝒜_S are **not** isomorphism-invariant in general. No intrinsic characterisation of them exists, and a proof for all 3-nilpotent semigroups must be non-canonical. Lemma 5 shows that the only possible "fake atomic" colours are z-free. Theorem 6 is exactly the class where no z-free colour can fake.

## 5. Frames: a complete per-semigroup certificate

Let ψ : P(T) → P(S) be any isomorphism and put F = ψ(𝒜_T). Then F satisfies the following, all invariant under isomorphism:

- **(F0)** Z ∈ F.
- **(F1)** For P ∈ F and all X, W, the sets N_P(X), N'_P(X) have size 2^c − 1. All their pairwise intersections with N_P(W), N'_P(W), N_Z(W) and N'_Z(W) have odd or zero size.
- **(F2)** λ_F(X) := Σ_{P ∈ F} log₂(|N_P(X)| + 1) ≤ n, and dually ρ_F(X) ≤ n.
- **(F3)** Let Σ_F = {X ∉ Ann Q : λ_F = ρ_F = n}. Each twin class of Q inside Σ_F has size 2^k − 1, and Σ k = n − |N|.
- **(F4)** |F| ≤ |N|.
- **(F5)** Σ_F Σ_F ⊆ F, and F = {Z} ∪ Σ_F Σ_F.

Each condition holds for 𝒜_T in P(T) by Lemmas 2 and 3, and transports along ψ.

**Reconstruction.** Define S_F as follows:
- k points for each twin class of size 2^k − 1 in Σ_F;
- one point for each colour in F;
- |N| − |F| isolated annihilators;
- the product of points from classes C and C' is the colour X_C X_{C'}, and all other products are Z.

The proof of Theorem 4 shows S_F ≅ T.

**Theorem 8 (frame certificate).** Suppose that for every F ⊆ Q² satisfying (F0)–(F5) and containing a non-atomic colour, either S_F ≅ S or P(S_F) ≇ P(S). Then S is globally determined against all semigroups T.

*Proof.* T is 3-nilpotent by Lemma 1. Let F = ψ(𝒜_T).
- If F ⊆ 𝒜_S, apply Theorem 4.
- Otherwise S_F ≅ T and P(S_F) ≅ P(T) ≅ P(S). The hypothesis then forces S_F ≅ S. ∎

**Computation (`src/frames.c`).** All 1,199,990 3-nilpotent semigroups of order 7 satisfy the hypothesis of Theorem 8. So do all of order ≤ 6.
- At order 7, 1,199,835 have no non-atomic frame at all.
- 155 have non-atomic frames (286 frames in total). All of these reconstruct S, except 8 "fake" frames, whose S_F has P(S_F) ≇ P(S) by an exact hash-free invariant.
- Sanity check: S_{𝒜_S} ≅ S for every S.

This is an **independent re-proof of the 3-nilpotent part of the order-7 theorem**. It is per-S and valid against arbitrary T, uses no comparison between different library entries, and uses no nauty.

## 6. What is not proved

- Global determinism of all 3-nilpotent semigroups. The obstruction is z-free non-singleton colours that pass every necessary test (Proposition 7 shows that this can genuinely happen).
- A route that would work: prove that every frame reconstructs S, i.e. that the hypothesis of Theorem 8 always holds. We have no proof. At order ≤ 7 non-atomic frames are rare (155/1.2M at n = 7) and all are benign.
- Lean: not attempted for the partial results. The task asked for formalisation only if a full proof was found.
