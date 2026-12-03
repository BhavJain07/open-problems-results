# AUDIT2: second independent referee for `openloop_optimum`

**Verdict: CONFIRMED WITH CAVEATS.** The mathematics is correct. I re-verified the full certificate (all 72 ε-intervals, the gap, and both point certificates) with my own exact checker. The checker shares no code with the project, and it does not trust the certificate's `structure`, `origin` or `cycle_indices` metadata. The caveats concern novelty framing and attribution, plus two statements that the project's own checker does not actually check. They are not errors in the theorem.

Files in this directory: `model.py` (game model and exact periodic drift, sympy), `check_cert.py` + `check_cert.log`, `mutate.py` + `mutate.log`, `crossover.py` + `crossover.log`, `brute.py` + `brute20.txt`, `horizon.py` + `horizon.log`. Run any of them with `uv run python <file>` inside `audit2/`. The full certificate check takes about 80 s; most of that is the symbolic drifts.

## 1. The reduction and Lemma 3 (checked by hand)

- **Belief dynamics.** Let S be independent of the coin flips. Write each flip as an iid uniform U_t, so X_{t+1} = X_t ± 1 according to whether U_t < w_{S_t}(X_t mod 3). Conditional on S = s, the chain X mod 3 is then time-inhomogeneous Markov with kernels P_{s_t}. So π_{t+1} = π_t P_{s_t}, and E[X_{t+1} − X_t | S] = Σ_i π_t(i)(2w_{s_t}(i) − 1) = π_t·r_{s_t}. Correct.
- **Lemma 3.** Fix π ≥ 0 and s, and let c* attain h(πP_s). Then (πP_s)·c* = π·(P_s c*). Domination gives π·(r_s + P_s c* − g1) ≤ Σ_j λ_j π·c_j ≤ h(π). This holds for every π in the simplex (in fact the whole positive orthant). No region bookkeeping is needed, because the domination is a componentwise vector inequality and π ≥ 0. h is a finite max of linear functions, so it is continuous and bounded on Δ², with osc h < ∞.
- **Telescoping.** For deterministic s, Σ_{t<T} π_t·r_{s_t} ≤ Tg + h(π_0) − h(π_T) ≤ Tg + osc h. For randomised S independent of the flips, take E over S. The bound is uniform in s and π_0, so it covers any period, any mixture, any starting capital (π_0 a vertex) and any law of X_0. Hence limsup_T E[X_T − X_0]/T ≤ g. Correct.
- **Attainment.** g is the exact ABABB (resp. ABABABB) drift. I checked this as a rational-function identity in ε against my own drift computation, so attainment does not depend on the stored cycle relations.
- **Minimax remark.** "A certificate exists iff max_π(π·v − h(π)) ≤ 0" is correct: it is von Neumann minimax for a finite matrix game.
- **Scope.** The statement is about expected gain. That is what the theorem says; it makes no almost-sure claim. Feedback strategies are correctly excluded. At ε = 1/10, p₁ = 0, which is harmless: Lemma 3 needs no irreducibility, and P_ABABB and P_ABABABB still have unique stationary laws.

No gap in the proof.

## 2. Independent certificate check (`check_cert.py`)

Inputs trusted: only the numbers C / C_num, Q, g / g_num and λ (or `equal_to`) in `certs/openloop.json` and `certs/openloop_param.json`.

- **Point certificates at ε = 1/200 and ε = 0.** |C| = 7. All 14 dominations hold exactly in rationals. g equals my independently computed ABABB drift (779810053265279380514829/11951648050262561194762300 and 3613392/47747645). The minimum strict slack is 8.41e-3 at ε = 1/200 and 1.19e-2 at ε = 0, which matches the paper's "≥ 8×10⁻³".
- **Parametric certificates: all intervals checked, not a sample.**
  - ABABB: 40 intervals, chaining exactly from 0 to 936067181/10¹⁰.
  - ABABABB: 32 intervals, chaining exactly from 468033591/5·10⁹ to 1/10.
  - Gap [0.0936067181, 0.0936067182]: certified with g = g_ABABB + 10⁻⁶. The g identity is verified exactly.
- **Totals.** 5868 polynomial sign conditions verified, plus Q sign-definiteness on every interval and g_num/Q ≡ drift (+δ) as rational functions.
- **Sign method (mine, different from both the finder and the project checker).** I take the square-free factorisation and keep only the odd-multiplicity part q. I require that q has no root in the open interval, using exact Sturm counts via sympy `count_roots` with endpoint roots removed. I then evaluate p at a non-root rational sample. This proves p ≤ 0 on the closed interval. Tangential zeros and zeros at the endpoints are allowed, and identically-zero (`equal_to`) rows are accepted.
- **ε-uniformity argument verified.** On each interval, λ is constant and C, g are rational functions with common denominator Q (no root on the interval). So each componentwise inequality is exactly a polynomial sign condition, and certifying it on the closed interval proves the inequality for every real ε in that interval. This is sound.
- **Mutation tests (`mutate.log`).** The checker rejects g lowered by 10⁻⁷ (a tight cycle row fails), a corrupted λ, and the interval-0 certificate transplanted to [0.094, 0.097]. It accepts a weakened g + 10⁻⁶.

## 3. Brute force and the crossover

- **All periodic patterns up to length 20** (`brute20.txt`): 111,013 Lyndon words, at 13 values of ε. Floats were used to screen, and the top 8 were re-ranked exactly.

| ε | best | exact gap to 2nd |
|---|---|---|
| 0 | ABABB | 3.1e-3 |
| 1/200 | ABABB | 3.1e-3 |
| 1/50 | ABABB | 2.6e-3 |
| 1/25 | ABABB | 1.9e-3 |
| 3/50 | ABABB | 1.2e-3 |
| 2/25 | ABABB | 5.3e-4 |
| 9/100 | ABABB | 2.1e-4 |
| 0.093 | ABABB | 4.2e-5 |
| 0.09360671814 | ABABB | 2.4e-13 |
| 0.09360671815 | ABABABB | 4.6e-13 |
| 0.094 | ABABABB | 2.8e-5 |
| 0.097 | ABABABB | 1.4e-4 |
| 1/10 | ABABABB | 1.9e-4 |

- **Non-periodic sequences** (`horizon.log`). I computed the exact finite-horizon open-loop optimum over all 2^T sequences, up to T = 60. Pruning by componentwise dominance loses nothing here, because P_s ≥ 0. max_π V_T(π) − T·g* stays bounded (about 0.54–0.62) at ε ∈ {0, 0.005, 0.09, 0.0936, 0.097}. This is consistent with the theorem.
- **Crossover (`crossover.log`), computed independently.**
  - g_ABABB − g_ABABABB = N(ε)/D(ε), each of degree 24.
  - N is irreducible over ℚ. It equals 12 × the project's degree-24 polynomial.
  - N has exactly one root in [0, 1/10], and D has none. So there is exactly one sign change (+ at 0, − at 1/10).
  - **ε× = 0.0936067181434918669683315834…**, which lies in (0.0936067181, 0.0936067182).
  - The ABABB threshold is 0.036394359455043764683.

## 4. Review of the project's code (bugs and holes)

- `openloop.py` (finder). Its sign test `nonneg_on` is sound: it uses count_roots of the numerator and denominator on the closed interval plus a midpoint sign. Floats are used only to propose λ, which are then rationalised. No failed intervals.
- `check.py::check_openloop`. It is sound for what it checks: Arb sign with bisection, exact `equal_to`, and exact cycle relations, which imply that g is the cycle gain. Two statements in the paper are **not** checked by it:
  1. **Gap claim.** On the gap it checks only that the bound g_num/Q is negative. It does not check that g_num/Q = g_ABABB + 10⁻⁶. I checked this identity exactly, so the claim stands.
  2. **Theorem part 3.** "Changes sign exactly once in [0, 1/10]" is only checked through the signs at the two gap endpoints. Uniqueness needs the root count, which I verified (irreducible N, 1 root, D root-free). **Fix:** add a Sturm count of `crossover.json`'s polynomial on [0, 1/10] and a root-freeness check of the denominator to check.py.
- Minor issue in `check.py`. Its midpoint g sanity check runs only on interval 0. This is harmless because the cycle relations already pin down g.

## 5. Gaps and caveats, with fixes

1. **Novelty framing (most important).** Dinis, *Phys. Rev. E* 77, 021124 (2008), [arXiv:1409.6497](https://arxiv.org/abs/1409.6497), already:
   - formulates exactly this reduction: open-loop control as control of the distribution (π₀, π₁, π₂) on the simplex, "an open-loop control problem … solved as a closed-loop optimization problem over an infinite collection of identical systems";
   - solves it by backward induction on a 2000×2000 grid at ε = 0;
   - states that "ABABB… is indeed the best sequence".

   Later literature treats this as settled at ε = 0. Luck, *Eur. Phys. J. B* 92, 180 (2019), [arXiv:1905.04140](https://arxiv.org/abs/1905.04140), writes "The universal optimality of the game ABABB was already demonstrated by Dinis". Ethier & Lee, "How strong can the Parrondo effect be?", *J. Appl. Probab.* 56 (2019), [arXiv:1901.08257](https://arxiv.org/abs/1901.08257), write "Dinis (2008) found that the pattern ABABB has the highest rate of profit".

   Dinis's argument is numerical: a discretised grid with no error control, and an observed limit cycle of maps. What is genuinely new here:
   - (a) the first rigorous proof, an exact-arithmetic Bellman certificate;
   - (b) a proof valid on a whole ε-interval, including V–W's ε = 0.005;
   - (c) the discovery that ABABB stops being optimal, with ABABABB taking over beyond ε× (I found no prior mention of ABABABB or of an ε-crossover);
   - (d) the corollary that no open-loop strategy wins for ε > 0.0363944.

   **Fix:** credit Dinis for the belief-simplex formulation and for the (numerical) all-sequences claim at ε = 0. Describe the new result as "a rigorous proof (certificate) of Dinis's numerical finding and of the V–W conjecture, extended in ε, plus a crossover". The current text, "Dinis found the same optimum … by numerical DP over finite horizons", understates his claim. The phrase "Lemma 3 … standard average-reward optimality inequality applied to the belief process" is fine.
2. **The attribution "Velleman–Wagon conjecture" is unverified.** The paper (Mathematica in Education and Research 9(3–4):85–90, [library.wolfram.com/infocenter/Articles/4073](https://library.wolfram.com/infocenter/Articles/4073)) is not readable online. Dinis says only that period ≤ 12 searches found ABABB best. Check the exact wording before writing "conjectured that it is optimal for every period". Also, V–W worked at ε = 0.005 only, so "the conjecture fails for ε > ε×" is a reinterpretation. Better: "ABABB ceases to be optimal for ε > ε×".
3. **The 10⁻¹⁰ gap around ε×.** It is disclosed, and only the bound g ≤ g_ABABB + 10⁻⁶ is proved there. This is enough for the corollary but not for exact optimality. **Possible fix:** extend the ABABB intervals to end exactly at the algebraic number ε×, and start the ABABABB intervals there. Each inequality is a polynomial; certify its sign on [ε_lo, ε×] by Sturm counting against an isolating interval of the degree-24 root. Some inequalities will vanish exactly at ε×; those must be handled by factoring out N.
4. **Constant K(ε).** The theorem states E[X_T − X_0] ≤ T·g + K(ε) without giving K. This is fine (K = osc h per interval), but say that K is bounded on each interval if uniformity is wanted.

None of these caveats affects the truth of the theorem.

## 6. Literature checked

- Dinis 2008 (above). Numerical belief-DP at ε = 0; ABABB optimal over all sequences. Same reduction; no proof; no ε dependence.
- Luck 2019 (above). Weak-contrast regime of fair capital-dependent games; exhaustive search to period 30; ABABB optimal there, citing Dinis. The "infinite sequence of transitions to longer periods" in that paper concerns the history-dependent games with a < 1/2, not this family.
- Ethier & Lee 2019 and "How strong can the Parrondo effect be? II" ([arXiv:2001.00291](https://arxiv.org/abs/2001.00291)). Cite Dinis for ABABB at ε = 0. They maximise the rate over parameters, not over patterns at fixed classic parameters.
- Velleman & Wagon 2000/01 (above). The period ≤ 12 search at ε = 0.005.
- Dinis & Parrondo, "Optimal strategies in collective Parrondo games", EPL 63 (2003), [arXiv:cond-mat/0212358](https://arxiv.org/abs/cond-mat/0212358). Collective feedback, a different problem. Cleuren & Van den Broeck (EPL 67 (2004); PRE 70, 067104 (2004)) treat the primary paradox and multi-player strategies, also different.
- No hits for "ABABABB" together with Parrondo, nor for any rigorous proof of all-period or open-loop optimality. To my searching, (a)–(d) above are new.

## 7. Lean 4 + Mathlib targets (in priority order)

1. **Bellman-certificate lemma (pure linear algebra, highest value, easy).** Let ι be a Fintype, C : Finset (ι → ℝ) nonempty, P_s row-stochastic and nonnegative, r_s : ι → ℝ, g : ℝ. Assume ∀ s, ∀ c ∈ C, ∃ λ in stdSimplex over C with r_s + P_s.mulVec c − g ≤ Σ λ_j c_j. Then for every sequence s : ℕ → Act and π₀ ∈ stdSimplex, with π_{t+1} = vecMul π_t P_{s_t}:
   Σ_{t<T} π_t ⬝ᵥ r_{s_t} ≤ T·g + h(π₀) − h(π_T), where h π = C.sup' (π ⬝ᵥ ·).
   Corollary: limsup (1/T)·Σ ≤ g, and the same bound for any probability measure over sequences, by integrating.
2. **Open-loop reduction.** For a time-inhomogeneous finite Markov chain on ZMod 3 driven by a deterministic s, E[X_T − X_0] = Σ_t π_t ⬝ᵥ r_{s_t}. This can be stated with PMF / explicit distribution recursion, to avoid heavy measure theory.
3. **Concrete instance at V–W's ε = 1/200 (and ε = 0).** The 7-vector certificate gives 14 rational vector inequalities, plus the 5-cycle identities giving g = g_ABABB. This is closable by `norm_num` / `decide` on ℚ, and together with 1–2 yields a fully formal proof that ABABB is the optimal open-loop strategy at ε = 0.005, i.e. the V–W instance. Strongly recommended as the flagship formal result.
4. (Optional, harder.) The parametric version. Polynomial positivity on intervals needs a verified Sturm or Bernstein-bound procedure, or a certificate in the form of SOS/Bernstein coefficients checked by `norm_num`. Bernstein-basis coefficient positivity on each interval would be the cheapest to formalise.

---

## Response to audit 2

Re-verify: `cd research && uv run python -m parrondo.verify` (11/11 PASS, ~45 s) and `uv run pytest` (2/2). The paper is `paper/main.pdf` (12 pp.). It compiles with no undefined references and no overfull boxes.

| # | item | response |
|---|---|---|
| §5.1 | Novelty framing / credit Dinis | **Accepted.** Dinis 2008 (PRE 77:021124, arXiv:1409.6497) is credited for the belief-simplex reduction of open-loop play and for the numerical all-sequence optimality of ABABB at ε = 0. Luck 2019 (arXiv:1905.04140) and Ethier & Lee 2019 (arXiv:1901.08257) are cited as treating it as settled. Novelty is now stated as: (a) the first rigorous proof (an exact certificate); (b) validity on all of ε ∈ [0, 0.0936067181], including V–W's ε = 0.005 and Dinis's ε = 0; (c) ABABB ceasing to be optimal beyond ε×, with ABABABB taking over; (d) the corollary that no open-loop strategy wins for ε > 0.0363944. New title: "A rigorous proof that ABABB is the optimal open-loop strategy for Parrondo's games, where it stops being optimal, and exact thresholds and certified volumes". Applied in the paper, PAPER.md, claims.json, site, README, LAUNCH, RESULTS and STATUS. |
| §5.2 | "V–W conjecture" unverified; "fails" is a reinterpretation | **Accepted.** "The conjecture fails" is replaced everywhere by "ABABB ceases to be optimal beyond ε×". The paper says V–W worked at ε = 0.005 and that we could not read their paper, so we cannot quote how (or whether) they stated a conjecture about longer periods. The section is renamed "Open-loop optimality of ABABB: a rigorous proof". |
| §4.1 | Gap identity not checked | **Fixed.** `check_gap_identity` verifies g_num/Q = g_ABABB + 10⁻⁶ as a rational-function identity, using degree-bound + 2 points (Lemma 2 bounds) and k = 1 fixed at one point. |
| §4.2 | Uniqueness of the crossover not checked | **Fixed.** The finder now stores the denominator in `certs/crossover.json` as well. `check_crossover` does three things: (i) it proves g_ABABB − g_ABABABB = k·N/D at 57 points, the degree bound being max(31 + 24, 24 + 24) + 2; (ii) its own Sturm count gives exactly 1 root of N in [0, 1/10], with N(0)·N(1/10) < 0 and the sign change inside (0.0936067181, 0.0936067182); (iii) D has 0 roots in [0, 1/10]. A mutation test (one coefficient +1) is rejected. |
| §5.3 | Close the 1e-10 gap (optional) | **Not done.** The number of linear pieces grows from 8 to 19 as ε ↑ ε×. This suggests that a certificate valid exactly at ε×, where both cycles are optimal, must merge the ABABB and ABABABB families; a straight extension to an algebraic endpoint would not suffice. That was out of the 30-minute budget. The gap stays disclosed, with the bound g ≤ g_ABABB + 10⁻⁶ (now exactly checked), which suffices for the corollary. |
| §5.4 | K(ε) | **Fixed.** Stated explicitly: K(ε) = osc_Δ h = max_{j,i} c_j(i) − min_{π∈Δ} max_j π·c_j. It is bounded on each certified interval, because the c_j are rational with a root-free denominator there. K(1/200) ≈ 0.677 and K(0) ≈ 0.680, consistent with the empirical 0.54–0.62 of `horizon.log`. |
| §4 minor | Midpoint g sanity check only on interval 0 | Left as is. As noted, the exact cycle relations already pin down g on every interval. |
| §7 | Lean targets | **Updated.** The paper's TODO now leads with the flagship targets: (1) the Bellman-certificate lemma (finite type, Finset C, nonnegative stochastic P_s, telescoping Σ π_t·r ≤ Tg + h(π₀) − h(π_T)); (2) the open-loop reduction for a time-inhomogeneous chain on ZMod 3; (3) the concrete ε = 1/200 instance (7 vectors, 14 rational inequalities plus 5 cycle identities, by norm_num). Then the ring-current identity, artanh subadditivity and the best-mixture resultant. |
