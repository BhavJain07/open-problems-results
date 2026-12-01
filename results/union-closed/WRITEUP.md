# The entropy constant for union-closed families: independent certification up to 0.3828852595, and why richer single-letter relaxations stay below 0.3828852600

*Open-problems track, union-closed sets (Tao constant 6a). Status: ALREADY SOLVED ELSEWHERE. We add an independent re-certification and some negative structural results.*

## Abstract
Let `c_UC` be the largest `c` such that every finite union-closed family `F ≠ {∅}` has an element in at least `c|F|` members.

Liu (2023) reached `c_L ≈ 0.382709` under numerically verified hypotheses. Two preprints from September and October 2026 remove the conditionality and improve it:
- Costa–Sadhu (arXiv:2610.02295) prove `c_UC ≥ c_L` and `c_UC ≥ 0.3828852549667978`.
- Jiang (arXiv:2609.08291) proves `c_UC ≥ 0.38288525`.

Both prove that the underlying "product method" cannot exceed `C* = 0.38288525996678…`.

This note contributes four things:
1. An **independent, rigorous re-certification** of the product-method bound, using our own interval code (Arb ball arithmetic via python-flint, forward-mode AD, mean-value branch-and-bound) and our own parameters. We certify the M-side inequality for constants up to `c0 = 0.3828852595`, with a separate run at the comfortable value 0.382884. Combined with Costa–Sadhu's analytic K-side lemma, which we re-check exactly, this gives `c_UC ≥ 0.3828852595`. That is 4.6·10⁻¹⁰ above the published 0.3828852549667978 and 5·10⁻¹⁰ below the ceiling C*. The increment is cosmetic and is not claimed as a meaningful improvement. Its point is an independent confirmation that the 2026 claims hold, and that the product method is now numerically closed.
2. **Negative structural results** on going past C* by richer relaxations (§5). These cover:
   - every quadratic or conditionally-positive-definite convex minorant of Liu's C3 infimum;
   - "perspective" minorants;
   - our own lemma that conditionally-i.i.d. shared-randomness protocols have maximal correlation at most `sup Var(Q_U(x))/(x(1−x))`. Even this extra structure does not prevent "component hiding".

   These agree with Moffat's (unpublished) refined ceiling and confirm it independently.
3. **Lean 4 formalisation** (standard axioms only, no `native_decide`):
   - the finite-support certificate-checking lemma (pointwise (K) + (M) ⇒ Liu's criterion);
   - the finite-support ceiling theorem of the product method;
   - the two exact polynomial certificates (Bernstein) of Costa–Sadhu.
4. A status check (`STATUS_CHECK.md`). The formal-conjectures file still marks `0.38272 < C6a` as open; per the preprints it is settled.

## 1. Framework (Liu's criterion)
We work in complemented coordinates: `x` is the conditional probability that a coordinate of the uniform random member is 0, and `H` is the natural-log binary entropy.

Liu's Proposition 3 says the following. Suppose protocols `Π⁽ʲ⁾` with weights `w_j` satisfy, for every law `P` on [0,1] with `m(P) = ∫x dP ≥ m`,
`Σ_j w_j inf_{ρ∈K_j(P)} ∫∫ H(Π⁽ʲ⁾(0,0)) dρ ≥ γ ∫H dP` for some `γ > 1`.
Then `c_UC ≥ 1 − m`.

For the independent protocol `K = {P⊗P}`, and the integrand is `H(xy)`. For a conditionally-i.i.d. shared-randomness protocol (`Q_U(x)` with `E_U Q_U(x) = x`) the integrand is `H(r(x,y))`, where `r(x,y) = E_U[Q_U(x)Q_U(y)]`. Every induced law lies in
`C3(P) = closure conv{Q⊗Q}` with marginal `P`.

Liu's Example 5 is `Q_U(x) = x ± ℓ x(1−x)`, with `r_ℓ = xy(1 + ℓ²(1−x)(1−y))`.

**Product method.** Suppose that pointwise on [0,1]²
- (K) `H(r(x,y)) ≥ ψ(x)ψ(y)`, and
- (M) `2m[α H(xy) + β ψ(x)ψ(y)] ≥ xH(y) + yH(x)`.

Then the criterion holds with weights `α, β`. The reason is Jensen: `∫∫ψψ dρ ≥ (∫ψ dP)²` for `ρ ∈ C3(P)`.

Our Lean file `Formal/UnionClosed/Reduction.lean` proves this implication for finitely supported `P` and finite mixtures `ρ = Σ λ_k Q_k⊗Q_k`. These are exactly the laws that arise from finite families, since conditional probabilities then take finitely many values.

## 2. Status (summary of STATUS_CHECK.md)
- Liu's `c_L` was made rigorous by Costa–Sadhu (Thm 1.1).
- Costa–Sadhu reach 0.3828852549667978 with ℓ0 = 1409/2000 (Thm 1.2).
- Jiang reaches 0.38288525 with an Example-4 type profile.
- Both prove the product-method ceiling `C*`.
- Moffat (GitHub, Claude-agent-produced, not refereed) claims the whole single-letter method is capped at the same value.

So the task "certify Liu, then improve with richer couplings" had been completed by others about two months before this attempt.

## 3. The certified theorem
**Theorem.** `c_UC ≥ 0.3828852595 = 765770519/2·10⁹`.

*Ingredients.*
- **(i) Liu's criterion** (Liu Prop. 3; also Jiang Prop. 3.1, which is self-contained).
- **(ii) K-side:** `H(r_{ℓ0}(x,y))² ≥ H(g_{ℓ0}(x))H(g_{ℓ0}(y))` with `ℓ0 = 1409/2000` and `g(x) = r(x,x)`. This is Costa–Sadhu Lemma 6.1. Its proof is analytic: mixed-derivative sign of `log H∘r` and monotonicity of `uH'(u)/H(u)`. Its finite inputs are:
  - Prop. A.4, a Bernstein positivity on `[0,45/64]²`;
  - `g(45/64) > 1/2`;
  - identity (38).

  We re-derived all three exactly (`cert/verify_ks.py`, sympy rationals). The minimal Bernstein coefficient `4652778828628843621308587/8388608·10¹⁸` matches the published value. Prop. A.4 is also proved in Lean (`Bernstein.lean`). We read and checked the analytic part by hand; we did not re-derive it by computer. A floating-point grid check in the original coordinates (`cert/sanity_grid.py`) shows no violation.
- **(iii) M-side** with `ψ = √(H∘g_{ℓ0})`, `m = 1 − c0`, `α = 1/(2m) + 10⁻¹⁰`, `β = 1 − α`. Proved by `cert/verify_ms.py`; see §4.
- **(iv) Combination** (Lean `certificate_implies_criterion`). For `m(P) ≥ 1 − c > m` the criterion holds with `γ = (1 − c)/m > 1`. Letting `c ↑ c0`, we get `c_UC ≥ c0`.

## 4. The M-side certificate (our own code)
In log coordinates `x = e^{−s}`, `y = e^{−σ}` (with `s ≤ σ`), (M) is equivalent to
`F0 = α G(s+σ) − (G(s)+G(σ))/(2m) + β √(W0(s)W0(σ)) > 0`,
where `G(u) = e^u H(e^{−u})` and `W0(u) = e^{2u}H(g(e^{−u}))`.

We follow Costa–Sadhu's analytic case split, with our constants re-verified:
- **Case 1:** `G(σ) ≥ (178/25)G(s)`. Margin `(8β/5)√(178/25) − 1/(2m) = 2.85·10⁻⁶`.
- **Case 2:** `s, σ ≥ 2`. Margin 0.405.
- **Case 3:** `s, σ ≤ 2⁻¹⁰`. Margin 0.242.
- **Compact remainder:** `2⁻¹¹ ≤ t ≤ 17`, `0 ≤ ξ ≤ 15/17`.

Independent elements of our implementation:
- **Numerically stable exact identities.** `G(u) = u + (1−x)φ(x)` and `W0(u) = A(2u − log A) + A(1−g)φ(g)`, where `A = 1 + τ(1−x)²` and `φ(z) = −log(1−z)/z`. `φ` and `φ'` get monotone enclosures (positive power series). This removes the `e^u·H(e^{−u})` blow-up that makes naive interval evaluation fail for large `u`.
- **Global inequalities.** `W0 ≥ (8/5)G` and `G(16v) ≥ (178/25)G(v)` are proved for all `v > 0`. We use our own elementary tail bounds (`v ≤ 10⁻⁴` or `10⁻³`; `v ≥ 5` or `1`) and interval bisection in between (787 and 687 intervals).
- **Compact region.** Mean-value bounds with gradients from forward-mode dual numbers over Arb balls. There is no tangency or Hessian step: the parameters lie strictly below the ceiling, so the minimum is positive. 9776 boxes were visited and 5024 accepted. The minimal certified lower bound is `1.5·10⁻¹²`, near `(t, ξ) ≈ (0.3698, 0)`, which is the diagonal point `x ≈ 0.6909`.

`c0 = 0.3828852599` fails, as it must close to `C*` for this ℓ0. `c0 = 0.382884` passes with a minimal box bound of `2·10⁻⁸`.

The full run takes about 10 s on one core. Logs are in `logs/`, and everything reruns with `cert/run_all.sh`.

## 5. Going beyond C*: what we tried and why it fails
We set up the most general convex relaxations we could think of and solved them numerically as SDPs (`explore/`). We then identified analytically why each one is capped.

**(a) Conditionally-PSD (quadratic) minorants.** Replace `ψψ` by `Ψ = k + (ℓ(x)+ℓ(y))/2`, with `k` a PSD kernel and `ℓ` an arbitrary linear term. Then `ρ ↦ ∫∫Ψ dρ` is still bounded below by `∫∫Ψ dP dP` on C3. This strictly contains the product method, and the linear term was meant to beat the boundary obstruction.

Grid SDPs (cvxpy/Clarabel) for Example 5 (ℓ = 0.6, 0.8, 1), Example 4 (a = 0.3, 0.5, 0.7) and mixtures all return the product-method values. The linear term gives exactly zero improvement: for example, Ex5(1) gives 0.382710 (Liu), and Ex4(0.3) gives 0.382869.

The reason is a lemma.

*Lemma (quadratic obstruction).* For every protocol, `K(0,y) = 0`, because a surely-present bit forces the union bit to 1. Let `G` be a convex quadratic minorant of `Q ↦ ∫∫K dQdQ` that vanishes on the edge `[δ0, δ1]`, as (M) forces. Then `G` has the same first-order slope towards `δ_y` at `δ1` as at `δ0`, and that slope is `≤ 0`. So the dependent term contributes only `O(η²)` at `(1−η)δ1 + ηδ_y`, and the endpoint condition `2mα ≥ 1` survives. Together with the diagonal Dirac test, this gives exactly `C*`.

The argument does not use pointwise domination, so copositive relaxations are also covered.

**(b) Perspective minorants** `G(P) = Σ_j (∫ψ_j dP)² / ∫ω dP`. These are convex and can give first-order gain at `δ1` if `ω(1) = 0`. SDP: still pinned at `2mα ≥ 1`. The reason: the law `αδ0 + (1−α)δ_z` forces `ω(0) > 0`, and then the law `βδ1 + αδ0 + ηδ_y` kills the first-order term again.

**(c) The true C3 infimum.** For `P = βδ1 + αδ0 + ηδ_y` the adversary mixes the `y`-atom into a component with the `0`-atoms. Then `inf_{C3} ∫∫K dρ ≤ η²K(y,y)/(α+η)`. This is "component hiding", and it gives Moffat's refined ceiling: `C*` is a ceiling for the whole criterion, not only for its relaxations.

**(d) A maximal-correlation lemma (new to us; proof in `NOTES_maxcorr.md`).**

*Lemma.* For a conditionally i.i.d. shared-randomness protocol, let `λ := sup_x Var_U(Q_U(x))/(x(1−x))`. Then for every coordinate `i` and every `f`,
`E[f(S)f(T)] ≤ λ E f(S)² + (1−λ)(E f(S))²`.
That is, the maximal correlation of `(S,T)` is at most `λ`. For example, `λ = a²` for Example 4 with constant `a`, and `λ = ℓ²/4` for Example 5.

*Proof idea.* Write `E[f(S)f(T)] = E[E[f|V]²]` and use the martingale decomposition along the coordinates. The increments are orthogonal because `E_{U_k}Q_{U_k} = x_k`, and conditional Jensen gives the factor `λ` in each step.

So the true induced laws lie in `C3 ∩ {ρ_max ≤ λ}`, which is smaller than C3. However, hiding remains possible inside this smaller class. The `y`-atom only needs to sit in components of total weight `a_A`, with `a_A/(1−a_A) ≤ λ(1−q)/q`, and this costs only `O(η²)`. So the cap `C*` persists. This confirms the claim in Moffat's README for maximal-correlation classes.

**Conclusion.** Any further progress needs either
- a genuinely non-single-letter argument, for example a global budget showing that hiding a small-mass atom at coordinate `i` costs mutual information `I(X_{<i}; Y_{<i})` elsewhere (hiding costs `Θ(η)` information but saves `Θ(η·H(y))` entropy), or
- a different use of union-closure.

We did not find such an argument.

## 6. Lean formalisation
Files are in `formal/Formal/UnionClosed/`. Each is checked with `lake env lean`. The axioms are `propext, Classical.choice, Quot.sound`. There is no `sorry` and no `native_decide`.
- `Reduction.lean`:
  - `sq_sum_le_sum_sq_weighted`;
  - `mixture_square_lower` (Lemma 2.3, finite form);
  - `certificate_implies_criterion`: pointwise (K) and (M) imply Liu's criterion with the i.i.d. and conditionally-i.i.d. protocols, for finitely supported laws and finite C3 mixtures.
- `Ceiling.lean`: `endpoint_bound` (`2mw0 ≥ 1`, via a limit η→0⁺) and `product_method_ceiling`. If (55) holds for all finitely supported laws on [0,1], with `ψ_j(1) = 0` and `ψ_j² ≤ log 2`, then `1 − m ≤ 1/2 − (qH(q) − H(q²)/2)/log 2` for every `q`. This uses Mathlib's `Real.binEntropy`.
- `Bernstein.lean`: Costa–Sadhu Props. A.2 and A.4 as strict polynomial inequalities on `[0,43/64]²` and `[0,45/64]²`. They are proved by an explicit Bernstein identity (`ring`) plus `positivity`. The file is generated by `cert/gen_lean_bernstein.py`.

**Not formalised:**
- the entropy reduction (Liu's Prop. 3: chain rule, conditioning) and its link to `Constant6a.C6a`;
- the analytic K-side lemma;
- the interval branch-and-bound.

So the Lean work does not prove any `C6a` lower bound. It certifies the algebraic and certificate-checking layer and the ceiling.

## 7. Novelty and caveats
- **Not novel:** rigorous `c_L`, the improvement to ≈ 0.3828852, and the ceiling `C*`. All are due to Costa–Sadhu and Jiang (Sep/Oct 2026, unrefereed preprints). The whole-method ceiling is due to Moffat (unpublished). Our constant exceeds theirs by 4.6·10⁻¹⁰. That increment comes only from choosing `m` closer to `C*`; it is mathematically insignificant and should not be advertised as a record.
- **Our independent contributions:**
  - independent interval code that confirms the 2026 claims, including a stable reformulation that avoids the tangency/Hessian step;
  - exact re-derivation of the polynomial certificates;
  - the SDP and structural analysis of richer relaxations, including the quadratic-obstruction argument and the maximal-correlation lemma, which we have not seen stated;
  - Lean files.
- **Trust base:**
  - Liu's Prop. 3, or Jiang's self-contained reduction;
  - the analytic part of Costa–Sadhu Lemma 6.1, read and checked by hand;
  - python-flint/Arb;
  - the case analysis of Costa–Sadhu Lemma 6.2, which we re-verified with our constants. Its analytic sub-steps (W0 increasing, the D-bounds, the Case 3 integral) were checked by reading.
- The maximal-correlation lemma is proved in `NOTES_maxcorr.md`. It has not been audited.
