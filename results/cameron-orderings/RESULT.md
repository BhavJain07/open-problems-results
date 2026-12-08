# Compatible orderings of F_q^n (Cameron, BCC30 Problem 30.7)

A total order on V = F_q^n is *compatible* if, for any two subspaces of the same
dimension, the order-preserving bijection between them is linear.

**Main result.** For q = 2 and q = 3, and every n ≥ 4:

    #compatible orders of F_q^n = c(q) · |GL(n,q)|,   c(2) = 8,  c(3) = 600.

All of these orders are given explicitly below as "rule orders". For every q,
rule orders are compatible, and their number up to GL is

    c(q) = 4 · q! · (q-2)! · ((q+1)·q! + 1) · (3·q! + 1)^(q-3)

(this gives 8, 600, 1 695 936, 270 608 950 080, … for q = 2, 3, 4, 5, …). For
q ≥ 4 the classification reduces to one finite statement about F_q^4; see §5.

## 0. Basic facts

* **Free action.** GL(n,q) acts freely on compatible orders: a linear map that
  preserves an order is an automorphism of a finite chain, so it is the identity.
  So #orders = |GL(n,q)| · #orbits. The same argument shows that a compatible
  order on a subspace U determines any basis that "produces" it (*rigidity*).
* **Hyperplane lemma** (used by `search.py`). An order on F_q^n is compatible if
  and only if all hyperplanes carry the same compatible type.

## 1. Rule orders

Fix a basis b_1..b_n. For x ≠ 0, write x = Σ x_i b_i and define:

* k(x) = max{i : x_i ≠ 0}, the *block*;
* λ(x) = x_{k(x)}, the *leading coefficient*;
* d_i(x) = x_i / λ(x) for i < k(x), the *normalised lower coordinates*.

The parameters of a rule are:

* an ordered partition of F_q^* into *superclasses* S_1 < … < S_r;
* for each superclass S, a sign ε_S ∈ {+1, −1} and an ordered partition of S
  into *classes*;
* for each class C, a total order ≺_C on F_q and a total order μ_C on C;
* a zero slot z ∈ {0, …, r}.

Compare x ≠ y, both nonzero, lexicographically by the key

    ( superclass of λ ,  ε_S · k ,  class of λ ,
      (d_{k-1}, …, d_1) compared lexicographically with ≺_C ,  λ by μ_C ).

Then insert 0 immediately after the elements whose superclass is among
S_1..S_z. The key determines x, so this is a total order.

**Restriction property.** Let U ≤ V have dim m, and let u_1..u_m be its *reduced
basis* with respect to b. This means the pivots p_1 < … < p_m are increasing, u_j
has coordinate 1 at p_j, and u_j has coordinate 0 at the other pivots. Then the
rule order restricted to U is the *same rule* (same parameters) with respect to
u_1..u_m.

Proof. For x = Σ a_j u_j:

* k(x) = p_{k_U(x)}, so blocks are compared in the same direction;
* λ(x) = λ_U(x), because only u_{k_U} is nonzero at that pivot;
* for x, y in the same block, x/λ(x) − y/λ(y) lies in span(u_1..u_{k_U−1}), so
  the highest coordinate where d(x) and d(y) differ is a pivot p_t. At p_t,
  d(x) has the value a_t(x)/λ(x), which is the normalised U-coordinate.

The normalisation by λ is what makes this work. Raw coordinates would not.
The zero slot is also preserved. ∎

**Corollary (compatibility, all q, all n).** Two subspaces of the same dimension
carry the same rule with respect to their reduced bases, so the linear map
between those bases is the order-preserving bijection.

Counting parameter sets modulo the free scaling action x ↦ ax (a ∈ F_q^*) gives
the closed form for c(q) above. The derivation uses exponential generating
functions: the weight of a superclass is 2·a·x/(1−(a+1)x) with a = q!; the zero
slot contributes Σ(r+1)F^r = (1−F)^(−2). `formula.py` checks the closed form
against a brute-force parameter count for q ≤ 7.

For q = 2, F_2^* = {1}, so the rule reduces to: compare blocks (increasing or
decreasing), then the lower coordinates lexicographically with 0<1 or 1<0, and
put 0 first or last. That gives 2·2·2 = 8.

For q = 3 the 600 orbits are:

| family | λ-structure | nonzero orders | zero slots | orbits |
|---|---|---|---|---|
| block first, then λ | one superclass, classes {1},{2} | 2·6·6 = 72 | 2 | 144 |
| λ first (sign first) | superclasses {1},{2} | (2·6)² = 144 | 3 | 432 |
| point first, then λ | one superclass, one class {1,2} | 2·6 = 12 | 2 | 24 |

The λ-first family has three zero slots: 0 first, 0 last, or 0 exactly in the
middle, between the "positive" and "negative" halves.

## 2. Local-to-global theorem (all q)

**Theorem.** Let X be a rule and N ≥ 4. Let ≤ be an order on V = F_q^N whose
lines, planes and 3-spaces all carry the X-type (the X-rule order of that
dimension). Then ≤ is the X-rule order with respect to some basis of V.

Proof. Rigidity and the restriction property give, for every subspace W of
dim ≤ 3, a unique *X-basis* w^W that produces ≤|_W. For P ⊂ W, the X-basis w^P
is the reduced basis of P with respect to w^W.

*Step 1 (flag).* Write low(P) = ⟨u_1^P⟩ for a plane P. For points (1-dim
subspaces) ℓ ≠ m, set ℓ ◁ m iff low(ℓ+m) = ℓ. Inside any W of dim ≤ 3 containing
ℓ and m, low(P) is the point of P in the lowest W-block. So ◁ compares W-block
indices, and any three points lie in such a W. Hence ◁ is a strict weak order.

If ℓ ~ m (neither ◁ the other), then ℓ+m contains a point strictly ◁-below
both. Let F_j = {0} ∪ (points of rank ≤ j). This set is closed under spans,
since the points of ℓ+m have W-block ≤ max. Two distinct points of the same rank
j span a plane that meets F_{j−1}. So F_1 < … < F_N is a complete flag, and every
local W-flag is the trace of F on W. Write B_k = F_k \ F_{k−1}.

*Step 2 (coordinates).* For a line ℓ let g_ℓ be its X-basis vector, and put
λ(x) = t where x = t·g_⟨x⟩. By restriction, λ(x) is the W-leading coefficient of
x in every W ∋ x.

For x ∉ F_i and y ∈ B_i, write x = λ(x)·u_2 + β·u_1 in the X-basis of ⟨x,y⟩ and
set c_i(x) = β. Also set c_i = λ on B_i and c_i = 0 on F_{i−1}. In
W = ⟨x, x', y⟩ (and W = ⟨x, y, y'⟩), c_i is the W-coordinate at the pivot of
block i. So c_i is well defined (independent of y) and linear. The map
x ↦ (c_i(x)) is injective, because c_{k(x)}(x) = λ(x) ≠ 0. So it defines a
basis b with flag F, blocks k, and leading coefficients λ.

*Step 3.* For each plane P, the b-reduced basis of P is (g_low(P), u_2^P) =
u^P, using λ(u_2^P) = 1 and c_{k_1}(u_2^P) = 0. So ≤|_P equals the X-rule order
with respect to b on P (restriction property). Any two vectors lie in a common
plane, so ≤ is the X-rule order. ∎

## 3. Proof of the main result (q = 2, 3)

1. *Base case n = 4.* Exhaustive enumeration finds exactly 8 (q=2) and 600 (q=3)
   orbits. Two independent programs agree: `compat.c` and `check_direct.py`.
   `families.py` canonicalises every rule order and checks that the enumerated
   orbit set *equals* the set of rule orbits. So every compatible order on F_q^4
   is a rule order, and distinct rule orbits in the list are inequivalent.
2. *n ≥ 4.* Let ≤ be compatible. Restricted to any 4-subspace Y it is compatible,
   so by step 1 it is X_4 for some rule X. Lines, planes and 3-spaces of V all
   lie in such Y, and each dimension has a single type, so they carry X_1, X_2,
   X_3. By §2, ≤ = X_n.
3. *Counting.* Restriction to a 4-subspace maps n-orbits to 4-orbits. It is
   surjective: X_n restricts to X_4. It is injective: if X_4 ≅ X'_4, then X'_n
   has the 1-, 2- and 3-types of X, so §2 gives X'_n ≅ X_n. So the number of
   orbits is c(q) for every n ≥ 4. ∎

The extension maps observed in the data are consistent with this. Of the
3112 types at n=3 for q=3, exactly 600 extend, each uniquely. Every type at
n=4 extends uniquely to n=5.

## 4. Data

| q | n | orbits | compatible orders |
|---|---|---|---|
| 2 | 1 | 2 | 2 |
| 2 | 2 | 2 | 12 |
| 2 | 3 | 60 | 10 080 |
| 2 | 4 | 8 | 161 280 |
| 2 | 5 | 8 | 79 994 880 |
| 2 | 6 | 8 | 161 269 678 080 |
| 3 | 1 | 3 | 6 |
| 3 | 2 | 1 872 | 89 856 |
| 3 | 3 | 3 112 | 34 953 984 |
| 3 | 4 | 600 | 14 556 672 000 |
| 3 | 5 | 600 | 285 339 884 544 000 |
| 4 | 1 | 8 | 24 |
| 5 | 1 | 30 | 120 |

Checks:

* Rule orbits equal the enumerated orbits for (2,4), (2,5), (2,6), (3,4), (3,5).
* `check_direct.py` and `compat.c` agree on (2,2..5), (3,2), (3,3), (3,4), (5,1).
* `rulecheck.py` tested random rule orders for q=4 and q=5 (n=3, 4) with a
  direct compatibility test. There were no failures.
* q=4 at n=3 is not available: the enumeration did not finish within the time
  limit.

## 5. q ≥ 4: what is missing

§1 and §2 hold for every q. So for every q:

* compatible orders of F_q^n number at least (distinct rule orbits)·|GL|;
* the count is constant for n ≥ 4 as soon as the following holds.

**Missing lemma (finite for each q).** Every compatible order on F_q^4 is a rule
order. Equivalently, every 3-type that occurs inside a compatible order on F_q^4
is a rule 3-type. This is also exactly what would make the formula for c(q)
the full answer. The second ingredient, that distinct parameter sets modulo
scaling give inequivalent orders, is now proved for all q and n ≥ 3; see §6.

The lemma is open for q ≥ 4, because the n=4 enumeration (256 or 625 points) is
out of reach of the current search. Fields with more structure (q = 4, 5, …)
could in principle admit non-rule orders.

## Files

* `compat.c`: exhaustive orbit counter from the definition (`./compat q n [repfile]`).
* `check_direct.py`: independent Python counter.
* `search.py`: hyperplane-recursion search.
* `families.py`: builds the rule orders and compares orbits with `reps/`.
  Regenerate `reps/` with `./compat q n reps/qQnN.txt`.
* `rulecheck.py`: random rule orders, checked for compatibility for any q ∈ {2,3,4,5}.
* `formula.py`: closed form against brute-force parameter count.

## 6. Audit (2026-12-08)

The proof in §§0–3 was re-checked line by line and written out in full in
`paper/main.tex`. Findings:

* **§0 hyperplane lemma.** It is stated without proof, but the main proof does
  not use it. Only `search.py` uses it, and `search.py` is not part of the proof
  chain. The proof chain is `compat.c`, `check_direct.py` and `families.py`.
* **§1 restriction property.** Correct. The paper spells out the lex step: the
  first differing lower coordinate is at a pivot p_t, and the values there are
  the normalised U-coordinates.
* **§2 local-to-global.** Correct. It also holds for every N ≥ 2, not only N ≥ 4.
  Three gaps were filled in the paper:
  1. The deduction dim F_j = j from "two equal-rank points span a plane meeting
     F_{j−1}". The argument: two vectors independent mod F_{j−1} would give a
     contradiction.
  2. The comparison of ρ with the W-block (ρ(x) < ρ(y) ⟺ β_W(x) < β_W(y)) is
     stated as a separate lemma.
  3. Well-definedness and linearity of c_i are checked case by case
     (x ∈ F_{i−1}, ρ(x) = i, ρ(x) > i) inside a W of dim ≤ 3.
* **§3 main proof.** Correct. Step 3 (counting) was simplified. Once every
  compatible order is a rule order, the count follows from the new injectivity
  theorem, with no restriction bijection needed.
* **Gap closed: injectivity for all q.** For q ≥ 3 and n ≥ 3,
  ≤_{X,b} = ≤_{X',b'} iff X' = aX and b' = a^{-1}b for some a ∈ F_q^*.
  The proof:
  1. Lines force g' = a·g with a constant scalar a.
  2. For q ≥ 3 the low point of a plane is intrinsic. It is the unique generator
     whose removal leaves an affine line. So the flags agree.
  3. Superclasses, signs, classes, μ and the zero slot are read off by
     "interleaving".
  4. Comparing blocks 2 and 3 forces u12 = u13 = 0 and ≺' = ≺.

  For q = 2 the same statement follows from the 8 rule orbits being distinct at
  n = 3, which was computed. Hence **#rule orders of F_q^n = c(q)·|GL(n,q)| for
  every q and every n ≥ 3.** At n = 2 the statement fails: translating ≺_C
  gives the same orbit. `injcheck.py` is a random sanity check. It found
  0 mismatches at n = 3 for q = 3, 4, 5, and the expected mismatches at n = 2.
* **Closed form for c(q).** Derived by EGF in the paper. It is also valid at
  q = 2, read with the factor (3·q!+1)^{-1}.
* **Re-run on 2026-12-08** (fresh compile of `compat.c`):
  * Orbit counts: (2,2..6) = 2, 60, 8, 8, 8 and (3,2..5) = 1872, 3112, 600, 600.
  * The rep files are byte-identical to `reps/`.
  * `check_direct.py` gives the same counts for (2,2..5) and (3,2..4).
  * `families.py` reports rule orbits = enumerated orbits at (2,4..6) and
    (3,4..5). At n = 3 the rule orbits are a proper subset: 8 of 60 and
    600 of 3112.
  * `restr.py`: each 4-type restricts to a distinct 3-type.
  * `formula.py` agrees for q ≤ 7.
  * `lexcheck.py`: all lexicographic orders are rule orders.
* **q = 4.** `compat 4 3` now finishes in under 30 min on one core: 27 149 760
  orbits (4 926 052 454 400 orders), of which c(4) = 1 695 936 are rule orbits.
  So the 3-dimensional data in §4 above ("not available") is superseded.
  `compat 4 4` produced about 60 000 leaves in 9 min and was stopped. It needs
  at least 1.7M leaves, so several CPU-hours at minimum. (R_4) is equivalent
  to "F_4^4 has exactly 1 695 936 orbits". See the paper, §8.
