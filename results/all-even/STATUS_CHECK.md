# Status check: Kalmanovich–Nivasch all-even sets (2026-11-30)

## Source
D. Kalmanovich, G. Nivasch, *All-even sets in R^2 and R^3*, arXiv:2610.38864v1 (28 Oct 2026).
The LaTeX source and ancillary C++ files are in `dl/src/`, and the PDF is `dl/paper.pdf`.

## Exact definitions (from the source)
- **All-even.** A finite nonempty set S ⊂ R^d is all-even if, for every direction ℓ, the number m_S(ℓ) of hyperplanes ⊥ ℓ meeting S is even.
- **Line-all-even.** S is line-all-even if, for every direction ℓ, the number n_S(ℓ) of lines ∥ ℓ meeting S is even.
- **Weak conjecture (Conj. 1.2).** No all-even set exists in R^3. This is Seoane-Sepúlveda's question.
- **Strong conjecture (Conj. 2.1).** No line-all-even set in R^3 affinely spans R^3.
  - Prop. 2.2: all-even ⇒ line-all-even in R^3.
  - Thm 3.3: the strong conjecture ⇔ every planar all-even set is height-rigid. Height-rigid means every admissible height function is affine, i.e. rank R(A) = n−3.
- **Conj. 9.1.** Every planar all-even set has a monotonically contagious triangle.
- **Problem 9.2.** Is every planar all-even set with n_A(ℓ) ≤ 8 for some ℓ height-rigid?
- **Proved in the paper:**
  - Thm 8.1 (six-line theorem): if n_A(ℓ) ≤ 6 for some ℓ, then A is height-rigid.
  - Every set they construct has property M.
  - No planar all-even set of size 6 exists.

## Follow-ups found (searched arXiv, the web, GitHub code/repos/issues, Zenodo)
1. **The strong conjecture (Conj. 2.1) is REFUTED.**
   - Source: GitHub `byigitt/line-all-even`, created 2026-11-27. It is unrefereed and credits "GPT-6.2 Astra", with verification by Claude.
   - The set has 316 integer points in [-4,4]^3. It is invariant under the full tetrahedral group T_d (coordinate permutations and even sign changes) and is not centrally symmetric.
   - It is spanning and line-all-even: there are 1597 secant directions, with line counts between 80 and 314, all even.
   - **We verified this independently** with our own checker `scripts/check_lae.py`, written from scratch without running their `verify.py`. Result: 0 odd line directions; the set affinely spans R^3.
   - By Thm 3.3, its generic planar projection is a planar all-even set that is **not height-rigid**. So "every planar all-even set is height-rigid" is false.
   - Its README notes the weak conjecture is untouched: for example, 9 planes ⊥ e_3 meet the set.
2. **Conj. 9.1 is REFUTED.**
   - Source: S. Levinstein, Zenodo 10.5281/zenodo.24536092 (2026-11-25), also on GitHub at `s66lem/conjectures`.
   - The counterexample is a 36-point cyclotomic all-even subset of the regular 210-gon with no monotonically contagious triangle. It is still height-rigid and has property C.
   - The authors claim a Lean proof; we did not check it.
3. **Other activity.**
   - `the-omega-institute/trureturing` issue #26450 (2026-11-04) is an automated partial attempt at the "repetition preserves M" question. It is unresolved.
   - `rainwangphy/aftd-platform` contains Lean formalisations of the paper's basic lemmas only.
4. We found no follow-up on the **weak conjecture** (Seoane-Sepúlveda's question: does an all-even set exist in R^3?) or on Problem 9.2.

## Verdict
- **Our assigned target (the height-rigidity / strong conjecture) is ALREADY SOLVED ELSEWHERE** (refuted, 2026-11-27). The counterexample checks out.
- The weak conjecture and Problem 9.2 remain open as far as we can find.
- We therefore did (a) an independent certification of the existing refutation, and (b) a bounded, time-boxed attempt at the still-open neighbouring questions. See WRITEUP.md.
