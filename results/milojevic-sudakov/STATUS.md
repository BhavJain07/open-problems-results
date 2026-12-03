# STATUS: PARTIAL (round 3, 2026-12-03)

The Milojević–Sudakov Conjecture 1 (arXiv:2606.30287) is **still open on (1/4, 1/3)**.

**New external input.** Fan–Chen (arXiv:2611.41040, Nov 2026) claim MMS for n ≥ 4k. Via MS's own observation (also Fan–Chen Cor. 5.2), this gives **(0, 1/4] ⊂ G, conditional on Fan–Chen**. This is not our result.
- Our spot checks found no gap. Fan–Chen is not independently verified in full.
- Conditionally, the conjecture ⇔ G is dense from the left in (1/4, 1/3].

**Prior work (credited):**
- First Proof Submission 3A (ProofCouncil):
  - colouring criterion;
  - 2/b for b ≥ 6;
  - 1/2 is good;
  - closure under products and limits;
  - reduction to [1/6, 1/3];
  - pivot-dust sharpness.
- Barritz: m ≤ 7.
- AEFT: 1/n.
- MS: p ≤ 10⁻⁴⁶; MMS ⇒ p ≤ 1/4; Conjecture 3; the α₀ ≈ 3.1479 construction.
- Fan–Chen: MMS for n ≥ 4k.

**Ours:**
1. **Quantitative supermultiplicativity** α(qr) ≥ α(q)α(r), and the ratio reduction to (1/6, 1/3]. Both are in Lean, with standard axioms only.
2. **12 good values in (1/4, 1/3):** 7/27, 6/23, 5/19, 4/15, 7/26, 3/11, 5/18, 7/25, 7/24, 5/17, 3/10, 7/23.
   - Together with 2/7 and 1/3, these are the only good values known there.
   - The 7 with k ∈ {6, 7} rest on HS's CPLEX runs.
   - The 32 values below 1/4 are superseded (conditionally).
3. **Conjecture verified for ≤ 10 weights.** Exact certificates, independently checked.
4. **Limits of the MMS route.**
   - Proved: pointwise MMS fails for 3k < n < α₀k, so the colouring criterion can never certify p ∈ (1/α₀, 1/3).
   - Proved: MMS(3k+2, k) fails for k ≥ 10.
   - Observation: the class y ≥ 0 is the whole MMS class.
   - Evidence only: Fan–Chen-type arguments are capped near p ≈ 0.27.
5. **Obstruction:** no interval is obtainable by perturbation (pivot-dust).

**Docs:** `paper/main.pdf` (amsart, 8 pp), `MMS_BRIDGE.md`.

**Not achieved:**
- any good value above 7/23 other than 1/3;
- exact MMS(n,8) for 26 ≤ n ≤ 31;
- m = 11.
