# Status check: Berndt–Bhat–Meyer–Xie–Zaharescu Conjecture 1.1 (arXiv:2501.03234)

Checked 2026-11-29.

## The problem
- The paper is arXiv:2501.03234 v3 (9 Jan 2026), published in Results Math. 81:25 (2026).
- Define S(h,k) = Σ_{j=1}^{k-1} (-1)^{j+1+⌊hj/k⌋} and S(k) = Σ_{h=1}^{k-1} S(h,k).
- **Conj 1.1** (the formal-conjectures version): S(k) > 0 for every odd prime k.
- Conj 4.1–4.3 (Conj 3.1–3.2 in the paper): S(k) > k, 2k, 3k beyond 5, 233, 3119.
- **Conj 3.3 / FC 4.4**: S(k)/k → ∞ along primes, and S(k) < C k^{1+ε}.
- What the paper proves: reciprocity S(d,c)+S(c,d)=1 for coprime c, d of opposite parity, from earlier work; S(h,k)=0 for h, k both odd; and only lower bounds of size −k²/4 (Theorems 6.1 and 6.3). No positivity result.
- The Lean target is `FormalConjectures/Arxiv/2501.03234/ArithmeticSumS.lean` at FC commit 7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc.

## Follow-ups found (web search, Nov 2026)
1. **github.com/samsonmaximus/theta-sum** (Samson Fraser, human plus Claude Opus 5.5, 2026). It claims:
   - |S(p)| ≤ (2/π²) p (log p + 2)² for every odd prime p, unconditionally;
   - S(p) = ½ p log p + O(p (log p)^{19/20}), using the published Bourgain–Garaev short-Kloosterman bound. This would give Conj 3.3 and FC 4.4, and so Conj 1.1 for all *sufficiently large* p, with an uncomputed, astronomically large threshold;
   - S(p) > 0, > 2p (p > 233) and > 3p (p > 3119) for all p ≤ 6·10⁶, checked by computer;
   - a Lean development of "BG bound ⇒ Conj 3.3", with BG as a hypothesis.
   The repository explicitly says Conj 1.1 is still open in the range from 6·10⁶ up to the ineffective threshold. It is not peer reviewed.
2. **formal-conjectures issue #7589** (24 Oct 2026). It reduces all four conjectures to a lower bound on rest(k), and verifies rest(k) ≥ 0 for k ≤ 10⁵. It states that this is "not a proof".
3. **lefttosolve2/open-math-agents PRs** (Nov 2026). These are agent attempts on conj_1_1, 4_2 and 4_4. They say the remaining infinite hypothesis is open.
4. AlphaProof Nexus results list: we did not fetch it. None of the hits above point to a Nexus solution.

## Conclusion
- **Conjecture 1.1 is still OPEN** in full generality, but it is under heavy and recent attack.
- The asymptotic S(p) ~ ½ p log p has been claimed (item 1). That leaves only an *effective* version, plus computation up to the effective threshold.
- Our own upper bound |S(p)| ≤ (2/π²)p(log p+2)², derived independently in this session, is **identical to item 1's Theorem 1.1** (same constant). It is therefore not new.
