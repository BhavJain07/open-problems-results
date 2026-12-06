# Open-loop optimality of ABABB in Parrondo's capital-dependent games

> Earlier Markdown draft. The authoritative text is `paper/main.tex` (paper/main.pdf); priority wording there is "we know of no earlier proof".

*Sci-Fi, Computed: parrondo-atlas (round 3 revision, after two adversarial audits). The LaTeX version is in `paper/main.tex` and `paper/main.pdf` (12 pages). Idea credit: the lab instrument "The Fottengill Process" (`lab/fottengill-process`), after Lloyd Biggle, Jr., *Gypped* (1956).*

## Abstract

We study the capital-dependent Parrondo games of Harmer and Abbott with modulus 3. In them, a parameter $\varepsilon\ge0$ is subtracted from every coin's win probability: $a=\tfrac12-\varepsilon$, $p_1=\tfrac1{10}-\varepsilon$, $p_2=\tfrac34-\varepsilon$. Following the literature we call $\varepsilon$ the **house edge**: it is a probability shift, quoted as a number, not a percentage.

Two earlier results point at ABABB:

- Velleman and Wagon (2000/01) found by search that ABABB has the largest drift among all periodic patterns of period at most 12, at $\varepsilon=0.005$.
- Dinis (2008) reduced open-loop play to control of the belief distribution on a simplex, and found numerically, at $\varepsilon=0$, that ABABB is best over all sequences.

We give a rigorous proof (to our knowledge the first) of this optimality, as an exact certificate. For every $\varepsilon\in[0,\,0.0936067181]$, a range containing both $\varepsilon=0$ and $\varepsilon=0.005$, no **open-loop** strategy beats ABABB's long-run expected gain. An open-loop strategy is any sequence of games fixed in advance or randomised independently of the outcomes, from any initial capital.

- **Method.** The certificate is an exact average-reward Bellman inequality on the belief simplex. The relative value function is the maximum of 7–19 linear functions, whose coefficients are rational functions of $\varepsilon$ checked on 40 intervals.
- **Losing range.** ABABB has positive drift only for $\varepsilon<0.0363944$. On $(0.0363944,\,0.0936067181]$ it is the **least-losing** open-loop strategy, so the crossover below is between two losing strategies.
- **Where it stops.** ABABB **ceases to be optimal** beyond $\varepsilon_\times=0.09360671814\ldots$, where its drift crosses that of ABABABB. ABABABB is certified optimal on $[0.0936067182,\,1/10]$.
- **Corollary.** For $\varepsilon>0.0363944\ldots$ every open-loop strategy loses.

We also give:

- exact winning thresholds for the 50/50 mixture and several patterns;
- the closed form $\sqrt{(37\sqrt{185}-503)/1352}=0.0137176\ldots$ for the largest edge that some random mixture survives;
- the volume $V_M$ of the paradox region for $M=3,\dots,10$, certified to 15 significant digits with Arb ball quadrature. It is not monotone: $V_3<V_4>V_5>\dots>V_{10}$.

Known results are credited: the drift formula; the fair-plus-fair theorem (Pyke 2003), with a short alternative proof; the optimal mixing probability (a corollary of Ethier–Lee 2009); and the belief-simplex reduction (Dinis 2008).

One command re-verifies every claim from saved certificates in about 60 s.

## 1. Introduction

In the canonical capital-dependent games:

- **Game A** is a coin with win probability $a$.
- **Game B** uses a bad coin $p_1$ when the capital $X\equiv0\pmod M$, and a good coin $p_2$ otherwise.
- The classic choice is $M=3$, $a=\tfrac12-\varepsilon$, $p_1=\tfrac1{10}-\varepsilon$, $p_2=\tfrac34-\varepsilon$.

A and B both lose for $0<\varepsilon<1/10$. Yet the $\gamma$-mixture (play A with probability $\gamma$) and patterns such as ABB and ABABB win for small $\varepsilon$. The qualitative picture is classical (Harmer–Abbott 1999; Harmer–Abbott–Taylor 2000; Parrondo–Harmer–Abbott 2000; Pyke 2003; Ethier–Lee 2009).

We ask exact questions, each with a machine-checkable certificate:

1. What is the best way to combine the games without looking at the capital?
2. Up to which $\varepsilon$ (the amount taken off every coin's win probability) does each strategy win?
3. How large is the paradox region?

**New, as far as we know:**

- (a) A rigorous proof (to our knowledge the first) that ABABB is the optimal open-loop strategy. Dinis (2008) used the same belief-simplex reduction and found this numerically at $\varepsilon=0$ (grid backward induction, no error control); Luck 2019 and Ethier–Lee 2019 cite it as settled. Our proof is valid on all of $[0,0.0936067181]$, which includes Velleman–Wagon's $\varepsilon=0.005$. We also find that ABABB ceases to be optimal beyond $\varepsilon_\times$ (ABABABB takes over; we found no prior mention of this), with the corollary that no open-loop strategy wins for $\varepsilon>0.0364$.
- (b) The exact thresholds of AAB, AABB, ABB and ABABB, and the closed form for the best random mixture.
- (c) Volumes $V_M$ certified to 15 digits for $M=3..10$, and their non-monotonicity.

**Reproduced or known, credited** (not contributions):

- the ring-current formula (HAT 2000; Pyke 2003, eq. 4.9);
- B's exact drift and the 50/50 cubic (Pyke 2003, eqs. 5.11–5.12, where the cubic is implicit);
- $\gamma^*$ (a corollary of Ethier–Lee 2009);
- the fair-plus-fair theorem (Pyke 2003, Thm 4.1; Ethier–Lee 2009, Thm 2);
- the period-≤12 search (Velleman–Wagon 2000/01; we could not read their paper, so we cannot quote how they stated a conjecture about longer periods);
- the belief-simplex formulation of open-loop play and the numerical all-sequence optimality of ABABB at $\varepsilon=0$ (Dinis 2008).

Further related work:

- Costa–Fackrell–Taylor (2005) studied the region geometry.
- PHA 2000 compared regions on a mesh.
- Ethier–Lee (2012) computed exact volumes for a spatial model.
- Berresford–Rockett (2003) optimised over another family.
- Key–Kłosek–Abbott (2006) composed fair games into unfair ones.

## 2. Setup and the ring-current formula (classical)

Coins $w_i\in(0,1)$ (open, so the chain is irreducible), and $l_i=1-w_i$.

**Lemma 1.** Let $\tilde\pi_i=\sum_{k=0}^{M-1}\prod_{j=1}^{k}w_{i-j}\prod_{j=1}^{M-1-k}l_{i+j}$. Then for every $i$,

$$\tilde\pi_iw_i-\tilde\pi_{i+1}l_{i+1}=\textstyle\prod w-\prod l .$$

*Proof (telescoping, all $M$).*

1. In $\tilde\pi_iw_i$, term $k$ is the run of $k+1$ consecutive $w$'s ending at $i$, times $l_{i+1}\cdots l_{i+M-1-k}$.
2. In $\tilde\pi_{i+1}l_{i+1}$, term $k'$ is the run of $k'$ $w$'s ending at $i$, times $l_{i+1}\cdots l_{i+M-k'}$.
3. For $k'=k+1$ the two terms coincide, so everything cancels except $\prod w$ (the term $k=M-1$) and $\prod l$ (the term $k'=0$).
4. A constant current gives stationarity. Summing over the edges gives $\mu=M(\prod w-\prod l)/Z$, with $Z=\sum\tilde\pi_i>0$. ∎

The checker also verifies the edge lemma, balance, the drift identity and $Z>0$ symbolically for $M=2..10$.

With $f_M(x,y)=xy^{M-1}-(1-x)(1-y)^{M-1}$, $q_0=\gamma a+(1-\gamma)p_1$ and $q=\gamma a+(1-\gamma)p_2$, the paradox region is

$$a<\tfrac12,\quad f_M(p_1,p_2)<0,\quad f_M(q_0,q)>0.$$

This is the standard fairness criterion. B has two coins (residue 0 vs the rest) and A is one coin.

## 3. Thresholds along the classic family

All coins decrease with $\varepsilon$, so $f_3(q_0,q)$ is decreasing and each mixture has one threshold. Every root below is isolated to width $<10^{-30}$ with exact Sturm sequences.

| strategy | wins iff $0\le\varepsilon<$ | certificate |
|---|---|---|
| 50/50 mixture | 0.0131092957927… | unique real root of $320\varepsilon^3-16\varepsilon^2+229\varepsilon-3$ (implicit in Pyke 2003) |
| best random mixture | $\sqrt{(37\sqrt{185}-503)/1352}$ = 0.0137175874889… | $114244\varepsilon^4+85007\varepsilon^2-16$; double root at $\gamma\approx0.39674$ |
| AAB | 0.00929248932944… | Sturm |
| AABB | 0.0124075942045… | Sturm |
| ABB | 0.0326763599002… | Sturm |
| ABABB | 0.0363943594550… | Sturm |
| AB | never for $\varepsilon>0$ (fair at 0) | no root in (0, 1/10] |

**Lemma 2 (degree bound).** Take a word of length $L$, with the stationary law computed from the principal $2\times2$ minors of $I-P$.

- The drift is $N/D_t$, with $\deg D_t\le2L$ and $\deg N\le3L$. This is because each entry of $P_A$ and $P_B$ is affine in $\varepsilon$, and the belief after $k\le L-1$ steps has numerator degree $\le2L+k$.
- So the identity drift $=k\cdot$poly/den holds identically once it holds, with the same $k$, at $\max(3L+\deg\text{den},\deg\text{poly}+2L)+2$ points.

The checker now uses exactly this many points. Before the audit it used too few.

**Best mixture.** Two witnesses certify the threshold:

- a rational $(\varepsilon_{lo},\gamma_w)$ at which the mixture wins;
- $\varepsilon_{hi}=\varepsilon_{lo}+2\cdot10^{-12}$, at which the cubic in $\gamma$ has no root in $[0,1]$ and is negative.

## 4. Optimal mixing (corollary of Ethier–Lee 2009)

Ethier and Lee give $\mu_C$ in closed form. At $\rho=1/3$ ($\varepsilon=0$) it equals

$$D(\gamma)=\frac{12\gamma(1-\gamma)(2-\gamma)}{169+22\gamma-11\gamma^2}=\frac{-12h(1-h^2)}{180-11h^2},\qquad h=\gamma-1,$$

and the checker verifies this symbolically. $D$ is odd in $h$, so $D'$ is the biquadratic $11h^4-529h^2+180$. Hence

$$\gamma^*=1-\sqrt{11638-286\sqrt{1609}}/22=0.4145883\ldots,$$

with drift 0.0262012, against $18/709=0.025388$ at $\gamma=\tfrac12$. At $\varepsilon=0.005$: $\gamma^*=0.4081615$, drift 0.0166414 (the quartic there is irreducible and not biquadratic).

## 5. Fair plus fair (Pyke's theorem; an alternative proof)

**Proposition (Pyke 2003, Thm 4.1).** Let A be fair ($a=\tfrac12$) and B fair with $p_1<\tfrac12$, with $M\ge3$. Then every mixture with $0<\gamma<1$ wins. If $p_1>\tfrac12$, every mixture loses.

Pyke's version is more general: A may be any fair capital-dependent game with coin $\beta\ge\tfrac12$.

*Alternative proof.*

1. With $\phi=\operatorname{logit}$ and $t=1-\gamma$: $\phi(\tfrac12+t(x-\tfrac12))=2\,\mathrm{artanh}(t\tanh(\phi(x)/2))$.
2. Put $g(z)=\mathrm{artanh}(t\tanh z)$. It is odd, $g(0)=0$, and $g'(z)=t/(1+(1-t^2)\sinh^2z)$ is strictly decreasing on $[0,\infty)$. So $g$ is strictly concave there, and $n\,g(z)>g(nz)$ for $z>0$ and $n\ge2$.
3. B fair means $\phi(p_1)=-(M-1)\phi(p_2)$, so the mixture wins iff $(M-1)g(z)>g((M-1)z)$ with $z=\phi(p_2)/2>0$. ∎

For $M=2$ the mixture drift is a convex combination, so random mixtures are never paradoxical. z3 returns `unsat` for both encodings (the saved SMT-LIB files and an independent checker-side encoding) for $M=3..8$. These are SMT verifications, not proof objects.

## 6. Open-loop optimality of ABABB: a rigorous proof (new as a proof)

An **open-loop** strategy is a sequence $S_t\in\{A,B\}$ independent of all coin flips. It includes periodic patterns and $\gamma$-mixtures, but not capital-feedback rules. Let $\pi_t$ be the law of $X_t\bmod3$ given $S$. Then

- $\pi_{t+1}=\pi_tP_{S_t}$;
- the expected gain at step $t$ is $\pi_t\cdot r_{S_t}$, with $r_s=2w_s-1$.

This is a deterministic average-reward control problem on the belief simplex, with linear dynamics and rewards. The reduction is due to Dinis (2008), who solved it numerically on a grid at $\varepsilon=0$. Its finite-horizon values are maxima of linear functions.

**Lemma 3 (Bellman certificate).** Let $C\subset\mathbb R^3$ be finite and $g\in\mathbb R$. Suppose that for each action $s$ and each $c\in C$ there are convex weights $\lambda$ with

$$r_s+P_sc-g\mathbf1\le\sum_j\lambda_jc_j\quad\text{(componentwise)}.$$

Then $h(\pi)=\max_{c\in C}\pi\cdot c$ satisfies $\pi\cdot r_s+h(\pi P_s)\le g+h(\pi)$ on the simplex. Hence every open-loop strategy from any initial law has $\mathbb E[X_T-X_0]\le Tg+\operatorname{osc}h$.

If also $c_k=r_{s_k}+P_{s_k}c_{k+1}-g\mathbf1$ around a cycle $s$, then playing $s$ has gain exactly $g$ (telescoping), so $s$ is optimal.

*Construction.*

1. Take $g$ to be the exact ABABB drift and $c_0..c_4$ its relative values.
2. Add any vector $r_s+P_sc-g\mathbf 1$ that is not yet dominated. A float LP only finds candidates.
3. At $\varepsilon=0.005$ and $\varepsilon=0$ this closes after two additions ("A, then ABABB from phase 4" and "BA, then the same"). Every strict inequality has slack $\ge8\times10^{-3}$.

*Parametric certificate.*

- On each $\varepsilon$-interval the structure and the rational weights $\lambda$ are fixed. Every inequality is then a polynomial (over a common denominator $Q$ of degree ≤14) that must stay positive on the interval.
- The finder proves this by exact root counting. The checker re-proves it with its own Fraction polynomials and Arb interval bisection, and re-checks the cycle relations exactly.
- Coverage: 40 intervals for ABABB ($|C|$ from 8 to 19) and 32 for ABABABB ($|C|$ from 10 to 13).

**Theorem.** Classic family, $M=3$.

- Let $(U_t)$ be i.i.d. uniform coin flips.
- Let $S=(S_0,S_1,\ldots)$ be any **infinite open-loop strategy**: a sequence of game choices, deterministic or random, independent of $(U_t)$.
- Let $X_0\in\mathbb Z$ be arbitrary, and let $X_{t+1}=X_t\pm1$ according to whether $U_t<w_{S_t}(X_t\bmod 3)$. This is the actual capital process.

1. For every $\varepsilon\in[0,\,0.0936067181]$, every such $S$, every $X_0$ and every $T$:
   - $\mathbb E[X_T-X_0]\le T\,g_{ABABB}(\varepsilon)+K(\varepsilon)$;
   - hence $\limsup_{T\to\infty}\mathbb E[X_T-X_0]/T\le g^*(\varepsilon)=g_{ABABB}(\varepsilon)$;
   - this is attained by ABABB, for which $\mathbb E[X_T-X_0]/T\to g^*$.

   *Proof sketch.* Condition on $S=s$; by independence, $X_t \bmod 3$ is a time-inhomogeneous chain with kernels $P_{s_t}$. Apply Lemma 3 uniformly in $s$, then take the expectation over $S$.
   - $K(\varepsilon)=\operatorname{osc}_\Delta h=\max_{j,i}c_j(i)-\min_{\pi\in\Delta}\max_j\pi\cdot c_j$. It is bounded on each certified interval; $K(1/200)\approx0.677$ and $K(0)\approx0.680$.
   - At $\varepsilon=1/200$: $g^*=779810053265279380514829/11951648050262561194762300=0.0652470730\ldots$.
   - At $\varepsilon=0$: $g^*=3613392/47747645$.
2. For $\varepsilon\in[0.0936067182,\,1/10]$ the same holds with ABABABB.
3. $g_{ABABB}-g_{ABABABB}$ has exactly one sign change in $[0,1/10]$. It is at $\varepsilon_\times\in(0.0936067181,0.0936067182)$, the unique root there of a degree-24 integer polynomial (`certs/crossover.json`). The checker proves the identity at degree-bound points, counts the roots with its own Sturm sequences (numerator: exactly one, with a sign change; denominator: none).

So ABABB is the optimal open-loop strategy for $\varepsilon\le0.0936067181$ (in particular at V–W's $\varepsilon=0.005$), and it ceases to be optimal for $\varepsilon>\varepsilon_\times$. Both drifts are negative there: the crossover is between two losing strategies.

On the $10^{-10}$ gap only the non-tight bound $g\le g_{ABABB}+10^{-6}$ is certified; the checker verifies that this bound equals $g_{ABABB}+10^{-6}$ exactly. We did not close the gap. The number of pieces grows from 8 to 19 as $\varepsilon\uparrow\varepsilon_\times$, which suggests a certificate valid at $\varepsilon_\times$ must combine both cycles' families.

**Corollary.** For every $\varepsilon\in(0.0363944,\,1/10]$, every open-loop strategy has negative long-run expected gain. Only a capital-feedback strategy can win there. On $(0.0363944,\,0.0936067181]$, ABABB is the least-losing open-loop strategy.

*Proof.* It combines three facts, each certified by the checker:

1. **Optimality over all of $[0,1/10]$.** This is the Theorem, plus the gap bound $g\le g_{ABABB}+10^{-6}$ (identity checked exactly).
2. **$g_{ABABB}<0$ on $(0.0363944,\,0.0936067182]$.** By Sturm, the numerator has exactly one root in $(0,1/10]$, at $0.0363943594550$, and the denominator is root-free. The gap bound is also negative (exact sign check).
3. **$g_{ABABABB}<0$ on $[0.0936067182,\,1/10]$.** This is an exact sign check of $g_{num}/Q$ on all 32 intervals.

**Remark.** Feedback really is different. At $\varepsilon=1/200$, "A when $X\equiv0$, B otherwise" has drift $2902797/9230300\approx0.3145$.

## 7. Volume of the paradox region

$V_M$ is the volume of the region above for $\gamma=\tfrac12$ in $[0,\tfrac12]\times[0,1]^2$. For comparison, the volume where both A and B lose is $1/4$.

**Reduction to one dimension.**

- Write $\beta(y)=(1-y)^n/(y^n+(1-y)^n)$ with $n=M-1$.
- For fixed $(a,p_2=y)$, $p_1$ ranges over $(\max(0,u(a)),\beta(y))$, where $u(a)=2\beta(\frac{a+y}2)-a$ is decreasing.
- With the clipped solutions $A_1$ (of $u=\beta(y)$) and $A_0$ (of $u=0$):

$$V_M=\int_0^1\Big[\beta(y)(\tfrac12-A_1)-4\big(B(\tfrac{A_0+y}2)-B(\tfrac{A_1+y}2)\big)+\tfrac12(A_0^2-A_1^2)\Big]dy,\qquad B'=\beta .$$

Here $B$ is in closed form by partial fractions. The poles $\tfrac12+\tfrac i2\tan\frac{(2k+1)\pi}{2n}$ lie off $[0,1]$.

**Rigorous evaluation (Arb, python-flint).**

1. The clip pattern changes at zeros of four explicit functions. We enclose these in brackets of width $<10^{-24}$ using a second-order Taylor form, which also handles the triple zero at $y=\tfrac12$ forced by $\beta(1-s)=1-\beta(s)$.
2. On each piece we apply `acb_calc_integrate`, with the implicit roots enclosed by a parametric interval Newton step.
3. Each bracket contributes at most half its width.

**Cross-checks.**

- An independent quadrature in the other variable order ($p_2$ innermost) agrees to $10^{-14}$ relative.
- The exact box brackets from round 2 contain every ball.

| M | $V_M$ (radius < 1e-18) |
|---|---|
| 2 | 0 (exact) |
| 3 | 3.06155139901436e-4 |
| 4 | 3.18507014898210e-4 |
| 5 | 2.55515995326782e-4 |
| 6 | 1.97579432269411e-4 |
| 7 | 1.53889995404158e-4 |
| 8 | 1.21957744698349e-4 |
| 9 | 9.8466163744683e-5 |
| 10 | 8.0891600553105e-5 |

- **Shape.** $V_2<V_3<V_4>V_5>\dots>V_{10}$: unimodal on $2..10$, with the peak at $M=4$. We make no claim beyond 10.
- **Rarity.** For $M=3$ the paradox is $4V_3=0.122462\%$ of the (A loses, B loses) volume, about 1 pair in 817.
- **Any mixing probability.** Here we only have the box bracket $V_3^\exists\in[5.584,8.456]\times10^{-4}$, which is loose.

**Remark ($M=2$, periodic).** "$M=2$ never" holds only for random mixtures. At $M=2$ parity alternates deterministically, so periodic play locks onto it. With $a=0.49$, $p_1=0.05$, $p_2=0.9$:

- A drifts −0.02 and B drifts −0.05;
- AB started from even capital drifts +0.39, and from odd capital −0.46.

The checker verifies these exactly.

## 8. Verification

```
cd research
uv run python -m parrondo.derive   # finder: writes certs/ (~12 min; includes arbvol + openloop)
uv run python -m parrondo.verify   # checker: 11 claims PASS/FAIL, writes claims.json (~40 s)
uv run pytest                      # baseline + full verify (2 tests)
cd ../paper && (cd ../research && uv run python ../paper/figures/make_figures.py) && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

`check.py` shares no code with the finders (`derive.py`, `volume.py`, `openloop.py`, `arbvol.py`). It has its own:

- stationary solvers (tree formula and cofactors);
- Fraction polynomials and Sturm sequences;
- game matrices.

It also runs the external z3 binary plus an independent z3 encoding, and a column-count box algorithm. For the Bellman certificates it uses only the stored vectors and weights. One exception: the Arb volume check re-runs the (self-validating) ball quadrature, plus the independent float quadrature.

| id | status | statement (short) |
|---|---|---|
| baseline_harmer_abbott | PROVED | published drifts and fractions reproduced exactly |
| ring_current_region | PROVED | Lemma 1 (classical); symbolic $M\le10$ |
| eps_thresholds | PROVED | table in §3 |
| optimal_gamma | PROVED | $\gamma^*$, corollary of Ethier–Lee |
| fair_plus_fair_wins | PROVED | Pyke's theorem: alternative proof + SMT verifications |
| periodic_optimum | CERTIFIED | exact confirmation of the Velleman–Wagon search (747 words, period ≤ 12) |
| **openloop_optimum** | **CERTIFIED** | **§6 Theorem + Corollary (proof of Dinis's numerical finding, extended in ε)** |
| region_volume | CERTIFIED | $V_3..V_{10}$ to 15 digits; peak at $M=4$ |
| region_volume_any_gamma | CERTIFIED | box brackets incl. $V_3^\exists$ |
| no_paradox_cases | NEGATIVE | $M=2$ random mixtures only (+ periodic counterexample); AB never; 0.122462% |
| monte_carlo | MEASURED | 9 exact drifts inside pre-specified 99.9% CIs |

**Monte Carlo.** `prereg.json` (seed, $10^4$ players × 4000 games, tests T1–T3) was written before the simulation was run. However, it was first committed together with the results, so its priority cannot be verified. We call it *pre-specified*. It is a sanity check only.

### Formal verification (Lean 4)

The $\varepsilon=1/200$ case of the Theorem (part 1) is machine-checked in Lean 4 + Mathlib (toolchain v4.36.0, Mathlib rev. fc4f59e), using exact rationals. The files are in `formal/Formal/Parrondo/`.

1. **Bellman-certificate lemma** (`Bellman.lean`, over any linearly ordered field).
   - `bellman_step`: $\pi\cdot r_a+h(\pi P_a)\le g+h(\pi)$ on the simplex, under the domination hypothesis `Dominates`.
   - `bellman_telescope`: $\sum_{t<T}\pi_t\cdot r_{s_t}\le Tg+h(\pi_0)-h(\pi_T)$ for every sequence and every probability vector $\pi_0$.
   - `bellman_bound`: the same with the explicit constant $U-L$.
   - `cycle_telescope`: the equality version along a cycle.
2. **Open-loop reduction** (`Reduction.lean`, any modulus $M$).
   - The model is the finite path space $\{\text{win},\text{lose}\}^T$. The probability of a path is the product of the one-step probabilities, and $\mathbb E[X_T-X_0]=\sum_\omega P(\omega)(X_T-x_0)$.
   - `marginal_eq` / `dist_eq_prob`: $\pi_T=\delta_{x_0}P_{s_0}\cdots P_{s_{T-1}}$ is the law of $X_T \bmod M$.
   - `expectedGain_eq`: $\mathbb E[X_T-X_0]=\sum_{t<T}\pi_t\cdot r_{s_t}$.
3. **Instance $\varepsilon=1/200$** (`Instance.lean`).
   - The data are copied verbatim from `openloop.json`.
   - The kernel checks every certificate condition by exact rational evaluation (`decide +kernel`): the convex weights, the 14 vector inequalities, the 5 cycle identities, and the entry bounds.
   - Main theorem `Parrondo.Eps200.ababb_optimal`: for every open-loop sequence $s$, every $x_0\in\mathbb Z$ and every $T$, $\mathbb E_s[X_T-X_0]\le Tg^*+1$ and $\mathbb E_{ABABB}[X_T-X_0]\ge Tg^*-1$. Moreover, eventually $\mathbb E_s/T\le g^*+\delta$, and $\mathbb E_{ABABB}/T\to g^*$.
   - `openLoop_upper_mixture` extends the upper bound to finite mixtures (randomised open-loop play).

**Trust base.**
- The certificate facts are checked with `decide +kernel`, which is kernel reduction, not `native_decide`.
- No file uses `sorry` or `native_decide`.
- `#print axioms` for `ababb_optimal`, `openLoop_upper_mixture`, `bellman_telescope` and `expectedGain_eq` gives exactly `[propext, Classical.choice, Quot.sound]`. We re-ran `lake env lean Formal/Parrondo/Instance.lean` for this revision and got that output.
- "Kernel-verified" means exactly this.

**What the Lean theorem covers** ($\varepsilon=1/200$ only):
- all deterministic infinite sequences `s : ℕ → Game`;
- the capital process, through path sums over $\{\text{win},\text{lose}\}^T$;
- the finite-$T$ bound with $K=1$, and the eventual (limsup) form;
- attainment by ABABB;
- randomised strategies only as finite mixtures at a fixed $T$.

**Informal (not formalised):**
- general randomised strategies (the measure-theoretic conditioning step);
- the parametric $\varepsilon$-range and part 2 (ABABABB), $\varepsilon_\times$ and the corollary;
- the $\varepsilon=0$ instance;
- the ring-current identity, artanh subadditivity and the best-mixture resultant;
- a measure-theoretic infinite-horizon construction (the reduction uses finite path sums).


## 9. Limitations

- **Scope of the Theorem.** It covers the classic one-parameter family, $M=3$, and open-loop play only. It does not cover the $10^{-10}$ gap around $\varepsilon_\times$ (where only $g\le g_{ABABB}+10^{-6}$ is certified), general coins, or other $M$.
- **Uniqueness.** We do not prove that ABABB is the unique optimal pattern.
- **Volumes.** They are certified only for $M\le10$ and $\gamma=\tfrac12$. The any-$\gamma$ volume is only loosely bracketed. The 5-D history-game volume was abandoned.
- **Literature.** Our search may miss sources we could not read in full (Harmer–Abbott 2002 review; Ethier, *The Doctrine of Chances*).
- **Site.** The interactive map uses floating point. The certified statements are those in `research/claims.json`.

## References

1. G. P. Harmer, D. Abbott. Losing strategies can win by Parrondo's paradox. *Nature* 402, 864 (1999).
2. G. P. Harmer, D. Abbott. Parrondo's paradox. *Statistical Science* 14, 206–213 (1999).
3. G. P. Harmer, D. Abbott, P. G. Taylor. The paradox of Parrondo's games. *Proc. R. Soc. A* 456, 247–259 (2000).
4. J. M. R. Parrondo, G. P. Harmer, D. Abbott. New paradoxical games based on Brownian ratchets. *PRL* 85, 5226 (2000).
5. R. Pyke. On random walks and diffusions related to Parrondo's games. *IMS Lecture Notes* 42, 185–216 (2003); arXiv:math/0206150.
6. S. N. Ethier, J. Lee. Limit theorems for Parrondo's paradox. *Electron. J. Probab.* 14, 1827–1862 (2009).
7. S. N. Ethier, J. Lee. Parrondo's paradox via redistribution of wealth. arXiv:1202.2609 (2012).
8. D. Velleman, S. Wagon. Parrondo's paradox. *Mathematica in Education and Research* 9(3–4) (2000/01).
9. L. Dinis. Optimal sequence for Parrondo games. *Phys. Rev. E* 77, 021124 (2008); arXiv:1409.6497.
16. J.-M. Luck. A classification of Parrondo's paradoxes and winning strategies in a family of games. *Eur. Phys. J. B* 92, 180 (2019); arXiv:1905.04140.
17. S. N. Ethier, J. Lee. How strong can the Parrondo effect be? *J. Appl. Probab.* 56 (2019); arXiv:1901.08257.
10. A. Costa, M. Fackrell, P. G. Taylor. Two issues surrounding Parrondo's paradox. *Advances in Dynamic Games*, Birkhäuser (2005).
11. G. C. Berresford, A. M. Rockett. Parrondo's paradox. *IJMMS* 2003(62), 3957 (2003).
12. E. S. Key, M. M. Kłosek, D. Abbott. On Parrondo's paradox: how to construct unfair games by composing fair games. *ANZIAM J.* 47 (2006).
13. M. L. Puterman. *Markov Decision Processes.* Wiley (1994).
14. F. Johansson. Arb: efficient arbitrary-precision midpoint-radius interval arithmetic. *IEEE Trans. Comput.* 66, 1281 (2017).
15. L. de Moura, N. Bjørner. Z3: an efficient SMT solver. TACAS (2008).
