# Adversarial audit: parrondo-atlas (round 2)

Auditor scope: PAPER.md, research/claims.json, research/certs/, projects/VERIFIABLE.md. Every claim was re-derived with fresh code in this directory before I read the producer (`derive.py`, `volume.py`) or the checker (`check.py`). I read those afterwards only to look for bugs and circularity. Nothing outside `audit/` was edited.

Reproduce: `cd audit && uv run python a1_exact.py {ring|baseline|thresh}; uv run python a2_gamma.py; uv run python a3_fairfair.py; uv run python a4_periodic.py 18; uv run python a5_volume.py fixed; uv run python a5_volume.py any 300 600; uv run python a6_history.py`

| script | what it does (independently of the producer) |
|---|---|
| `a1_exact.py` | Stationary laws from diagonal cofactors of I−Q, not the tree formula. Exact drifts. Own Sturm chains and sympy real-root isolation for every threshold. Ring identity M=2..10, with w,l as independent indeterminates, plus a random-rational linear-solve cross-check. |
| `a2_gamma.py` | D(γ) exactly. Factorisation of D′, root counts, the radical closed form, the resultant elimination for the best mixture, and the sign of max_γ F at threshold ± 1e-6. |
| `a3_fairfair.py` | Own z3 encoding with t = 1−γ, M=3..10, both directions. The M=2 identity. A numeric stress test of the concavity inequality for M ≤ 200. |
| `a4_periodic.py` | Own Lyndon generator (Duval) and own Fraction Gaussian solver, over all 747 words. A float extension to length 18 (31,042 words). The M=2 periodic counterexample. |
| `a5_volume.py` | Volume as a 2-D integral, using the exact p1-section (both inequalities are linear in p1). Adaptive quadrature for M=3..8 and a grid estimate for any γ. |
| `a6_history.py` | PHA 2000 history-game drifts. |

## 1. Verdicts

| claim | verdict | evidence |
|---|---|---|
| baseline_harmer_abbott | **CONFIRMED** | Every fraction is reproduced exactly. Examples: B = −73443/8446300; mix = 223/14200; π_B = (32401, 13031, 39031)/84463; 5/13, 245/709, 727/1418; AB…ABABB at ε=1/200 and ε=0. Published values also agree: Ethier–Lee have 18/709, 2416/35601, 32/1609, 4/163; Velleman–Wagon have ABABB 0.0652471. History game: B′ = −2/301 and mix = 4/693 at ε=3/1000, and B′ is fair at ε=0. |
| ring_current_region | **CONFIRMED WITH CAVEATS** | The identity, balance and Z-positivity hold symbolically for M=2..10. The caveats: (a) the result is classical (Harmer–Abbott–Taylor 2000; Pyke 2003 eq. 4.9), so it is not a contribution; (b) the "M ≤ 8 symbolic + appeal to the tree theorem" framing is needlessly weak, because a three-line telescoping proof covers all M (§3, Lemma 1). |
| eps_thresholds | **CONFIRMED** (novelty: partial) | All polynomials are reproduced *exactly* (identical integer coefficients). One root in (0, 1/10) each: 0.0131092957927, 0.00929248932944, 0.0326763599002, 0.0124075942045, 0.0363943594550. No denominator roots. AB numerator has no root in (0, 1/10]. The mixture cubic has a unique real root, since its derivative 960ε²−32ε+229 > 0. Best mixture: resultant_γ(F, F_γ) = (114244ε⁴+85007ε²−16)/12800000. The closed form √((37√185−503)/1352) = 0.0137175874889614 is correct (it is the positive root, ε²>0 branch). The double root sits at γ = 0.39673631 ∈ (0,1), and max_γ F = ±1.4×10⁻⁶ at threshold ∓ 10⁻⁶. The right branch was chosen. |
| optimal_gamma | **CONFIRMED** (novelty: weak) | D(γ) at ε=0 = 12γ(1−γ)(2−γ)/(169+22γ−11γ²). D′ ∝ 11γ⁴−44γ³−463γ²+1014γ−338, which has roots −5.91, 0.41459, 1.58541, 7.91 and is symmetric about γ=1 (11h⁴−529h²+180). Exactly one root lies in (0,1) and the denominator is nonzero on [0,1], so it is the global max. The radical simplifies to 0 in the quartic, and D(γ*) = 0.0262012101273. At ε=1/200: γ* = 0.408161454110744 and D = 0.0166413910398. That quartic is irreducible and not biquadratic, and the paper correctly gives no radical form for it. |
| fair_plus_fair_wins | **CONFIRMED WITH CAVEATS**. The novelty claim is **REFUTED**. | The hand proof is correct (checked line by line, §2 below). My own z3 encoding returns unsat for M=3..10 in both directions, the producer's 12 SMT files return unsat with the z3 binary, and the M=2 fair+fair mixture is exactly fair. **But the winning direction is Pyke 2003, Thm 4.1, in greater generality**: A may be any fair capital-dependent game with coin β ≥ 1/2. Ethier–Lee 2009 restate it (Thm 2) for M=3. The losing direction follows by the w ↔ 1−w symmetry. |
| periodic_optimum | **CONFIRMED** (novelty: none; it is a reproduction) | Own enumeration finds 747 Lyndon words. ABABB is best at ε=1/200 (gap to the runner-up ABABABBABABB: 0.00476) and at ε=0 (3613392/47747645). 707/747 win at ε=1/200, and 744 at ε=0 (A, B, AB are exactly fair). The float extension to all 31,042 words of length ≤ 18 still has ABABB on top. **This is exactly the Velleman–Wagon (2000/01) search up to period 12 at ε=0.005, which the paper does not cite.** |
| region_volume | **CONFIRMED WITH CAVEATS** | My high-accuracy (non-rigorous) quadrature lands inside every bracket: V₃ = 3.0615514×10⁻⁴, V₄ = 3.1850701×10⁻⁴, V₅ = 2.5551600×10⁻⁴, V₃^∃ ≈ 5.815×10⁻⁴ (grids 300/600 agree to 3×10⁻⁴ relative). The ordering V₄ > V₃ > V₅ holds and the brackets are disjoint. Further values: V₆ = 1.9758, V₇ = 1.5389, V₈ = 1.2196 (×10⁻⁴), so V is unimodal with its peak at M=4. The box predicates are sound (§2). The caveats: the brackets are very loose for something that reduces to a 1-D integral of elementary functions (V₅ ±7%, V^∃ +45%), and finder and checker share the cell predicates. |
| no_paradox_cases | **CONFIRMED WITH CAVEATS** | (ii) and (iii) are confirmed; (iii) is V₃/(1/4) = 0.12246%. **(i) is overstated.** "M=2, for any coins and any mixing" holds for *random* mixtures only. For M=2 the capital's parity alternates deterministically, so periodic play is paradoxical. Example: a=0.49, p1=0.05, p2=0.9. A drifts −0.02 and B drifts −0.05, but AB from even capital drifts +0.39 (from odd capital, −0.46). |
| monte_carlo | **CONFIRMED** (low value) | It is internally consistent. "Pre-registered" cannot be verified: prereg.json and mc.json were first committed together (9402b64). It adds nothing to exact results for a finite ergodic chain. |

**Overall.** Every number in the paper is correct. I found no wrong root branch, no wrong closed form, and no unsound certificate. The problems are **novelty and attribution**:
- Two of the four "new" headline items are already in the literature: fair+fair is Pyke 2003, and γ* is a one-line corollary of the Ethier–Lee 2009 closed form.
- The periodic search is Velleman–Wagon's.
- The ring identity is classical.

What survives as new:
- the exact thresholds, notably ABABB's;
- the elegant best-mixture threshold √((37√185−503)/1352);
- the rigorous volume brackets and the non-monotonicity in M;
- the certified, reproducible packaging.

That is a solid short note (e.g. a *Fluct. Noise Lett.* or *Math. Intelligencer* style piece, or an arXiv math.PR note). It is **not publishable as written** because of the novelty claims in §2 of the paper.

## 2. Issues by severity

### Critical (must fix before arXiv)
1. **Fair+fair theorem is known.**
   - *Problem:* Pyke (2003), Thm 4.1: "the random mixture of two fair games G(m,β,β′) and G(m,p,p′) is a winning game whenever m ≥ 3 and 1/2 ≤ β < p ≤ 1". With β = 1/2 this is exactly the paper's p1 < 1/2 case, and it is more general. Ethier–Lee 2009, Thm 2 credits Pyke.
   - *Fix:* delete "new" item (d). Present the artanh-concavity argument as a short alternative proof and state its relation to Pyke. Better still, extend it to Pyke's generality (fair A with β > 1/2), which the same subadditivity argument may handle.
2. **Periodic optimum is a reproduction.**
   - *Problem:* Velleman & Wagon searched all patterns up to period 12 at ε = 0.005 and found ABABB best (6.52¢/game). They conjectured it optimal for all periods. Dinis 2008 supports this numerically (Bellman, ε = 0, all sequences).
   - *Fix:* cite V&W and recast (v) as "exact-arithmetic confirmation of the V&W search".

### Major
3. **γ* novelty is overstated.**
   - *Problem:* Ethier–Lee 2009 give μ_C(0) = 3γ(1−γ)(2−γ)(1−ρ)³(1+ρ)/[8(1+ρ+ρ²)² + γ(2−γ)(1−ρ)²(1+4ρ+ρ²)]. At ρ = 1/3 this is my D(γ), and the quartic follows immediately.
   - *Fix:* call it a corollary of their formula. Credit them for D(γ), and note the h = γ−1 parity (D is odd in h) as the reason the quartic is biquadratic.
4. **Thresholds: credit Pyke.**
   - *Problem:* Pyke eqs. (5.11)–(5.12) give the exact B drift −2ε(147−24ε+240ε²)/(169−16ε+240ε²). The exact mixture drift's numerator is −6(320ε³−16ε²+229ε−3); Pyke states only the linearisation 0.0254 − 1.9368ε and "some ε₀".
   - *Fix:* cite Pyke for the cubic. Claim novelty only for the explicit roots, the periodic-word thresholds and the best-mixture closed form.
5. **Periodic-drift certificate has a logical gap.**
   - *Problem:* `check.py` verifies drift = k·poly/den at `len(poly)+len(den)+1` rational points. A finite-point check proves a rational-function identity only together with an *a priori* degree bound on the true drift's numerator and denominator, and neither the paper nor the checker states one. A naive bound for a length-L word with M=3 is deg num ≤ 2L+L and deg den ≤ 2L. For ABABB that needs 26 points; the checker uses 24.
   - *Mitigation:* the statement is true. My symbolic computation reproduces identical polynomials.
   - *Fix:* state and prove the degree bound and use that many points, or check the identity symbolically, which takes seconds.
6. **Volume brackets are needlessly crude.**
   - *Problem:* for fixed γ, the p1-section is the explicit interval (max(0, (β(q)−γa)/(1−γ)), β(p₂)), with β(y) = (1−y)^{M−1}/(y^{M−1}+(1−y)^{M−1}). So V_M is a 2-D integral of a piecewise-rational function, and for M=3 the a-integral is elementary (log/arctan). A referee will ask why only 2–3 digits are given.
   - *Fix:* certify V_M to 10+ digits with rigorous quadrature (Arb `acb_calc_integrate`, or interval Taylor models), handling the algebraic breakpoints explicitly. Do the same for V^∃ (inner inf over γ by interval branch-and-bound), whose current bracket is wide (upper bound 45% above my estimate). Then report V_M for M = 3..10 to show the peak at M = 4.
7. **Scope of "M=2 never".**
   - *Problem:* see the verdict table; periodic play at M=2 is paradoxical.
   - *Fix:* write "for random mixtures (any γ)", and add a remark on M=2 periodic parity-locking.

### Minor
8. **z3 "certificates" are solver verdicts, not proof objects.** The checker also only re-runs the producer's SMT files; it never checks that they encode the stated theorem. I checked the encoding by hand and with an independent encoding, and it is correct.
   - *Fix:* add a checker-side check that the encoding is correct, or use z3 `(get-proof)` or an independently built SMT file. Call these "SMT verifications".
9. **Finder and checker volume predicates are identical in logic.**
   - *Problem:* they share the corner tests and the Bernstein test. Only the traversal differs (octree vs column), so a shared error in a predicate would go undetected. The predicates are sound: f_M is increasing in both arguments; the Bernstein coefficient formulas (blossoms of q₀q² − (1−q₀)(1−q)²) are correct; the classification is hereditary, so octree = grid. The spot check covers only M=3, γ=1/2.
   - *Fix:* add a genuinely different check, such as the quadrature value in this audit (which lies inside every bracket).
10. **"For every modulus M the paradox region is semialgebraic…" (abstract (i)).**
    - *Problem:* this is presented as a result, but it is the standard fairness criterion.
    - *Fix:* move it to Methods. Also state the scope: B has two coins (residue 0 vs the rest), and A is a single coin.
11. **Pre-registration cannot be verified.**
    - *Fix:* timestamp the hash of prereg.json separately (an earlier commit or an OSF upload), or say "pre-specified".
12. **Coins at 0 or 1 make Z or irreducibility degenerate.** This is a measure-zero issue on the box boundary and harmless for volumes.
    - *Fix:* add one sentence restricting to open (0,1) coins.
13. **Prior-work section is missing sources.** It omits Pyke 2003, Velleman–Wagon, Harmer–Abbott–Taylor 2000 (general M), Berresford–Rockett 2003, Key–Kłosek–Abbott 2006, Ethier–Lee 2012 (exact volumes in spatial games), and the Stochaos 2000 mesh analysis of the parameter space.

## 3. Independent proof notes

**Lemma 1 (ring current, all M; replaces the M ≤ 8 symbolic check).** Take the tree weights π̃_i = Σ_{k=0}^{M−1} (w_{i−k}⋯w_{i−1})(l_{i+1}⋯l_{i+M−1−k}).
- In π̃_i w_i, term k is the run of k+1 w's ending at i, times l_{i+1}⋯l_{i+M−1−k}.
- In π̃_{i+1} l_{i+1}, term k′ is the run of k′ w's ending at i, times l_{i+1}⋯l_{i+M−k′}.
- Pairing k′ = k+1 cancels everything except ∏w (first sum, k = M−1) and ∏l (second sum, k′ = 0).

So π̃_i w_i − π̃_{i+1} l_{i+1} = ∏w − ∏l for every i. This is a polynomial identity with independent w, l, which I verified for M ≤ 10.

The current is constant, so balance holds: π̃_i = π̃_i(w_i + l_i) = π̃_{i−1}w_{i−1} + π̃_{i+1}l_{i+1}. Summing the currents gives μZ = M(∏w − ∏l).

**Fair+fair proof check.**
- φ(½ + t(x−½)) = 2 artanh(t tanh(φ(x)/2)) ✓.
- g′(z) = t/(1 + (1−t²)sinh²z) ✓, which is strictly decreasing on [0,∞) for t ∈ (0,1). So g is strictly concave there with g(0) = 0. Hence (M−1)g(z) > g((M−1)z) for z > 0 and M ≥ 3 ✓.
- Signs: φ(q₀) = −2g(z₁) and φ(q) = 2g(z₂) ✓.
- The proof is correct and complete for all M ≥ 3.
- Numerically, the minimum of (M−1)g(z) − g((M−1)z) over 2×10⁵ random (M ≤ 200, t, z) samples is positive.

**Box soundness.**
- ∂ₓf_M = y^{M−1} + (1−y)^{M−1} > 0 and ∂_y f_M = (M−1)[x y^{M−2} + (1−x)(1−y)^{M−2}] ≥ 0. The mixture coins are nondecreasing in (a, p1, p2) for every γ. So the inside/outside corner tests are sound and hereditary.
- The any-γ Bernstein coefficients are increasing in the top-corner coordinates. So "outside" is hereditary too, and octree bracket = uniform-grid bracket, as claimed.
- int64 bounds: for M=5 at depth 11, 2D⁵ = 2⁶¹ < 2⁶², OK.

## 4. Literature findings

| result | status | source |
|---|---|---|
| Fairness criterion p₁p₂^{M−1} vs (1−p₁)(1−p₂)^{M−1}, drift by cofactors | known | Harmer, Abbott & Taylor, Proc. R. Soc. A 456:247 (2000) [doi:10.1098/rspa.2000.0516](https://doi.org/10.1098/rspa.2000.0516); Pyke 2003 eq. (4.9)–(5.11) [arXiv:math/0206150](https://arxiv.org/abs/math/0206150); classical random walk in a periodic environment |
| Exact drifts 18/709, 2416/35601, 32/1609, 4/163; μ_C(0) as a function of γ, ρ | known | Ethier & Lee, EJP 14:1827 (2009) [doi:10.1214/EJP.v14-684](https://doi.org/10.1214/EJP.v14-684), [arXiv:0902.2368](https://arxiv.org/abs/0902.2368). They give only existence of ε₀ (Cor. 3, Thm 7), with no numeric thresholds. |
| Mixture threshold cubic 320ε³−16ε²+229ε−3 | implicit, not stated | Pyke 2003: the exact λ₃ formula has this numerator; he gives only 0.0254 − 1.9368ε + O(ε²) |
| Pattern thresholds (AAB, ABB, AABB, ABABB) | not found → likely new (routine) | none of the above |
| Best-mixture threshold √((37√185−503)/1352) | not found → likely new | — |
| γ* = 0.41459 at ε=0 | not stated, immediate corollary | Ethier–Lee 2009 closed form. Berresford & Rockett, IJMMS 2003(62):3957 [doi:10.1155/S0161171203301425](https://doi.org/10.1155/S0161171203301425), optimise over a different family. |
| Fair + fair ⇒ win, all M ≥ 3 | **known** | Pyke 2003, Thm 4.1 (more general); Ethier–Lee 2009, Thm 2 |
| ABABB best up to period 12 (ε=0.005) | **known** (conjectured optimal for all periods) | Velleman & Wagon, "Parrondo's paradox", Mathematica in Education and Research 9(3–4) (2000/01), [library.wolfram.com/infocenter/Articles/4073](https://library.wolfram.com/infocenter/Articles/4073); Dinis, PRE 77:021124 (2008) [doi:10.1103/PhysRevE.77.021124](https://doi.org/10.1103/PhysRevE.77.021124), [arXiv:1409.6497](https://arxiv.org/abs/1409.6497) (numerical DP, ε=0) |
| Volume of paradox region | relative/mesh only for capital games; exact for a different model | PHA, PRL 85:5226 (2000) [arXiv:cond-mat/0003386](https://arxiv.org/abs/cond-mat/0003386) ("about 50 times larger" parameter space for history games, via a mesh on a slice); Harmer et al., AIP Conf. Proc. 502:544 (2000); Ethier & Lee, spatial games, exact volumes for N=3..13 [arXiv:1202.2609](https://arxiv.org/abs/1202.2609). No absolute V_M or M-comparison found → V_M brackets and the non-monotonicity are likely new. |
| Making fair games unfair by composition | related | Key, Kłosek & Abbott, ANZIAM J. 47 (2006) (link not verified) |
| Certified / semialgebraic / proof-assistant treatment | not found | — |

Limitations of the search: I could not see the full text of Harmer–Abbott 2002 (FNL review), Harmer–Abbott–Taylor–Parrondo 2001 (Chaos), Costa–Fackrell–Taylor 2005, Abbott 2010, Lai–Cheong 2020, or the body of Ethier's *Doctrine of Chances* (pp. 155–157, Problem 4.16; the answer key gives no threshold). A plot-read γ* or threshold could exist there, and a referee may know of one.

## 5. What a referee would demand
1. Correct attribution as above (Pyke, Velleman–Wagon, Ethier–Lee), and a rewritten novelty paragraph.
2. A general-M proof of the ring identity (Lemma 1) instead of "symbolic for M ≤ 8".
3. Sharp, rigorously certified volumes (Arb-style quadrature), V_M for a range of M, and ideally an explanation of why the peak is at M = 4.
4. The degree bound for the finite-point rational-identity check, or a symbolic check.
5. A genuinely new periodic result. The obvious target is V&W's conjecture: **ABABB maximises the long-run drift among all periodic, indeed all open-loop, sequences**. It can be certified with an average-reward Bellman inequality on the belief simplex Δ² (find a bias function h with g* + h(π) ≥ max_{s∈{A,B}} [r_s(π) + h(πP_s)]), checked by interval branch-and-bound. That would turn Dinis's numerical result into a theorem and is the strongest upgrade available.
6. A broader scope for the thresholds and γ*: as functions of (ε, M) or over general (a, p₁, p₂), rather than the single classic family.

## 6. Lemmas most worth formalising in Lean
1. **Ring-current identity for all M** (Lemma 1). Pure commutative-ring algebra over `Finset.prod` / `Fin M`. Together with Z > 0 for coins in (0,1), it gives sign μ = sign(∏w − ∏l). Everything else rests on it, and it is cheap to formalise.
2. **Fair+fair subadditivity.** For t ∈ (0,1), z > 0 and n ≥ 2: n·artanh(t tanh z) > artanh(t tanh(nz)), via `StrictConcaveOn` and g(0) = 0. Combine it with the log-odds reformulation to get the theorem for all M ≥ 3. An alternative is to prove the polynomial form q₀q^{M−1} > (1−q₀)(1−q)^{M−1} directly.
3. **Best-mixture threshold.** max_{γ∈[0,1]} F(ε,γ) > 0 ⇔ 0 < ε < √((37√185−503)/1352). This is semialgebraic: F is decreasing in ε, the discriminant/resultant is 114244ε⁴+85007ε²−16, and the double root lies at γ ∈ (0,1). It is a good target for `polyrith`/`nlinarith`, with the monotonicity lemma for f_M (also reusable for box-subdivision soundness).

---

## Response to audit (round 3 revision)

Re-verify: `cd research && uv run python -m parrondo.verify` (11/11 PASS, ~40 s) and `uv run pytest` (2/2). The paper is `paper/main.pdf` (11 pp.; source `paper/main.tex`), mirrored in `PAPER.md`.

| # | issue | response / fix | where |
|---|---|---|---|
| 1 | Fair+fair is Pyke 2003 Thm 4.1 (Critical) | **Accepted.** Novelty claim dropped. Now stated as Pyke's theorem (Ethier–Lee 2009 Thm 2 credited). Our artanh-subadditivity argument is presented as a short alternative proof for a = 1/2. We did not attempt Pyke's full generality (β > 1/2). | paper §5; claim `fair_plus_fair_wins` |
| 2 | Periodic optimum is the Velleman–Wagon search (Critical) | **Accepted.** V&W (2000/01) and Dinis 2008 are cited, and the claim is recast as "exact-arithmetic confirmation of the V&W search". **Upgrade:** the V&W conjecture is now proved, in a stronger open-loop form, for ε ∈ [0, 0.0936067181] (see below). | §6; claims `periodic_optimum`, `openloop_optimum` |
| 3 | γ* is a corollary of Ethier–Lee (Major) | **Accepted.** γ* is presented as a corollary of the Ethier–Lee closed form. The checker now verifies symbolically that D(γ) equals the EL formula at ρ = 1/3 and is odd in h = γ − 1, which is why the quartic is biquadratic. | §4; `check_ethier_lee_gamma` |
| 4 | Credit Pyke for the thresholds (Major) | **Accepted.** Pyke's B drift (eqs. 5.11–5.12) is cited, and the 50/50 cubic is described as implicit in his formula. Novelty is claimed only for the explicit roots, the pattern thresholds and the best-mixture closed form. | §3 |
| 5 | Finite-point identity check lacks a degree bound (Major) | **Fixed.** Lemma 2: with the cofactor solver, deg D_t ≤ 2L and deg N ≤ 3L. The checker now uses max(3L + deg den, deg poly + 2L) + 2 points (ABABB: 27 or more, up from 24). | §3 Lemma 2; `check_eps_thresholds` |
| 6 | Volume brackets crude (Major) | **Fixed.** New rigorous Arb quadrature (`arbvol.py`). The 3-D volume is reduced to a 1-D integral with closed-form inner part (partial fractions). Pattern changes are isolated by a 2nd-order Taylor form, which handles the triple zero at y = 1/2. `acb_calc_integrate` runs on analytic pieces, with a parametric interval Newton for the implicit roots. Results: V_3..V_10 with radius < 1e-18. The independent scipy quadrature (other variable order) agrees to 1e-14 relative, and the box brackets contain every ball. Non-monotonicity is stated precisely: V_2 = 0 < V_3 < V_4 > V_5 > … > V_10, with no claim beyond 10. The any-γ volume remains a loose box bracket (not improved; disclosed). | §7; claims `region_volume`, `region_volume_any_gamma` |
| 7 | "M = 2 never" overstated (Major) | **Fixed.** Now restricted to random mixtures. The auditor's periodic counterexample (a = 0.49, p1 = 0.05, p2 = 0.9: A −0.02, B −0.05, AB from even +0.39, from odd −0.46) is verified exactly and added as a remark. | §7 remark; `check_m2_periodic` |
| 8 | z3 "certificates" are verdicts; encoding unchecked (Minor) | **Fixed.** They are renamed "SMT verifications". The checker adds an independent z3 encoding (t = 1 − γ, built in check.py), which is unsat in 12/12. | §5; `check_z3` |
| 9 | Finder and checker share volume predicates (Minor) | **Fixed** for the headline volumes. The Arb result is cross-checked by a genuinely different method (scipy quadrature in the other variable order) and by the box brackets. | `check_volumes_arb` |
| 10 | Semialgebraic region presented as a result (Minor) | **Fixed.** It is now described as the standard fairness criterion in the setup. The scope is stated: B has two coins (residue 0 vs the rest) and A has one. | §2 |
| 11 | Pre-registration unverifiable (Minor) | **Accepted.** We now say "pre-specified" and state explicitly that prereg.json was committed together with the results. | §8; claim `monte_carlo`; site |
| 12 | Coins at 0/1 (Minor) | **Fixed.** One sentence now restricts to open coins in (0,1) (a measure-zero boundary). | §2 |
| 13 | Missing prior work (Minor) | **Fixed.** Added Pyke 2003, Velleman–Wagon, HAT 2000, Berresford–Rockett 2003, Key–Kłosek–Abbott 2006, Ethier–Lee 2012 and Puterman. The "what is new" paragraph is rewritten. | §1 |
| §5.2 | General-M proof of the ring identity | **Done.** Lemma 1 has the telescoping proof for all M. The checker verifies the edge-current lemma itself symbolically for M = 2..10. | §2 |
| §5.5 | V&W conjecture via a belief-simplex Bellman certificate | **Done (CERTIFIED), with an unexpected twist.** See below. | §6 |
| §5.6 | Broader scope (ε, M, general coins) | Not done. We give V_M for M = 3..10 and the full ε-range for the open-loop optimum; thresholds remain on the classic family. | Limitations |
| §6 | Lean targets | Listed as a TODO subsection in the paper: (1) ring-current identity for all M; (2) n·artanh(t·tanh z) > artanh(t·tanh(nz)); (3) best-mixture threshold via the resultant 114244ε⁴ + 85007ε² − 16. | §8 |

**The Velleman–Wagon result.**
- **Setup.** Open-loop play (choices independent of all coin flips) is deterministic control of the law π of X mod 3, with π ↦ πP_s and reward π·r_s.
- **Certificate.** A finite set C with convex weights λ such that r_s + P_s c − g ≤ Σλ_j c_j for all s and c ∈ C. This gives h = max_c π·c with π·r_s + h(πP_s) ≤ g + h(π) on the simplex, so E[X_T − X_0] ≤ Tg + osc h for every open-loop strategy (Lemma 3).
- **At single points.** At ε = 1/200 and ε = 0, C is the 5 ABABB relative-value vectors plus 2 transients ("A then phase 4", "BA then phase 4"). All 14 rows are exact rational inequalities, with slack ≥ 8e-3 where not tight.
- **Parametric.** Vectors are rational functions of ε, with fixed λ on each interval:
  - 40 intervals cover [0, 0.0936067181] for ABABB (|C| = 8..19);
  - 32 intervals cover [0.0936067182, 1/10] for ABABABB (|C| = 10..13).
  - Positivity is shown by SymPy root counting in the finder, and by independent Fraction polynomials plus Arb bisection in the checker. Mutation tests (perturbed g, altered λ, extended range, wrong cycle) are all rejected.
- **The twist: the conjecture is false for large edges.** The drifts of ABABB and ABABABB cross at ε× = 0.09360671814…, the unique root in [0, 1/10] of a degree-24 polynomial. Above it ABABABB is the certified optimum.
- **The gap.** The 1e-10 window around ε× carries only the bound g ≤ g_ABABB + 1e-6.
- **Corollary.** For ε > 0.0363944 no open-loop strategy wins.
- **Not covered.** Uniqueness of the optimal pattern, other M, general coins, and feedback strategies (which do far better: 0.3145 at ε = 0.005).
