/-
Exact-arithmetic checks of the filter side of two certified counterexamples
(CelesTrak GP snapshot of 2026-12-11, window 2026-12-12 00:00 UTC + 7 d).

Filter: Hoots–Crawford–Roehrich apogee/perigee filter with threshold D = 5 km,
fed with the TLE mean elements read as Kepler elements; the semi-major axis is
obtained from the TLE (Kozai) mean motion by Kepler's third law
`a³ (2π n / 86400)² = μ`  (n in rev/day).  We allow any `μ ∈ [398600, 398601]`
km³/s², which covers WGS-72 (398600.8) and WGS-84 (398600.4418).

The SGP4 side (both objects come within 5 km) is certified in interval
arithmetic by `certify.py`; see the paper.  Here Lean checks that the filter
rejects the pair for every pad below the stated value.
-/
import Mathlib

namespace Conjunction.Instances

open Real

/-- If `a > 0` satisfies Kepler's third law with mean motion `n` (rev/day),
then `L < a` as soon as `L³ (2·3.141593·n/86400)² < μ`. -/
lemma kepler_lower {a n μ L : ℝ} (ha : 0 < a) (hn : 0 < n) (hL : 0 < L)
    (hK : a ^ 3 * (2 * π * n / 86400) ^ 2 = μ)
    (hc : L ^ 3 * (2 * 3.141593 * n / 86400) ^ 2 < μ) : L < a := by
  by_contra h
  push Not at h
  have h1 : a ^ 3 ≤ L ^ 3 := pow_le_pow_left₀ ha.le h 3
  have hk0 : 0 ≤ 2 * π * n / 86400 := by positivity
  have hk : 2 * π * n / 86400 ≤ 2 * 3.141593 * n / 86400 := by
    have := pi_lt_d6  -- π < 3.141593
    gcongr
  have h2 : (2 * π * n / 86400) ^ 2 ≤ (2 * 3.141593 * n / 86400) ^ 2 := pow_le_pow_left₀ hk0 hk 2
  have : a ^ 3 * (2 * π * n / 86400) ^ 2 ≤ L ^ 3 * (2 * 3.141593 * n / 86400) ^ 2 :=
    mul_le_mul h1 h2 (by positivity) (by positivity)
  linarith

/-- If `a > 0` satisfies Kepler's third law, then `a < U` as soon as
`μ < U³ (2·3.141592·n/86400)²`. -/
lemma kepler_upper {a n μ U : ℝ} (ha : 0 < a) (hn : 0 < n) (hU : 0 < U)
    (hK : a ^ 3 * (2 * π * n / 86400) ^ 2 = μ)
    (hc : μ < U ^ 3 * (2 * 3.141592 * n / 86400) ^ 2) : a < U := by
  by_contra h
  push Not at h
  have h1 : U ^ 3 ≤ a ^ 3 := pow_le_pow_left₀ hU.le h 3
  have hk : 2 * 3.141592 * n / 86400 ≤ 2 * π * n / 86400 := by
    have := pi_gt_d6  -- 3.141592 < π
    gcongr
  have h2 : (2 * 3.141592 * n / 86400) ^ 2 ≤ (2 * π * n / 86400) ^ 2 :=
    pow_le_pow_left₀ (by positivity) hk 2
  have : U ^ 3 * (2 * 3.141592 * n / 86400) ^ 2 ≤ a ^ 3 * (2 * π * n / 86400) ^ 2 :=
    mul_le_mul h1 h2 (by positivity) (by positivity)
  linarith

/-- **ONEWEB-0577 (56066) vs QIANFAN-203 (69802).**  TLE: n₁ = 13.16594052
rev/day, e₁ = 0.0000783; n₂ = 13.47923745 rev/day, e₂ = 0.0036245.
The perigee radius of 56066 exceeds the apogee radius of 69802 by more than
90 km, so the apogee/perigee filter with D = 5 km rejects the pair for every
pad below 85.2 km — yet SGP4 brings them within 4.416 km on 2026-12-16 22:28:55.921 UTC. -/
theorem oneweb0577_qianfan203 (μ a₁ a₂ : ℝ) (hμ : 398600 ≤ μ ∧ μ ≤ 398601)
    (ha₁ : 0 < a₁) (ha₂ : 0 < a₂)
    (hK₁ : a₁ ^ 3 * (2 * π * 13.16594052 / 86400) ^ 2 = μ)
    (hK₂ : a₂ ^ 3 * (2 * π * 13.47923745 / 86400) ^ 2 = μ) :
    5 + 85.2 < a₁ * (1 - 0.0000783) - a₂ * (1 + 0.0036245) := by
  have l := kepler_lower (L := 7575.89) ha₁ (by norm_num) (by norm_num) hK₁ (by norm_num; linarith)
  have u := kepler_upper (U := 7458.05) ha₂ (by norm_num) (by norm_num) hK₂ (by norm_num; linarith)
  nlinarith

/-- **KANOPUS-V 5 (43876) vs STARLINK-38010 (69727).**  TLE: n₁ = 15.22700493,
e₁ = 0.0001709; n₂ = 15.40941072, e₂ = 0.0002053.  Gap > 51.7 km, so the filter
with D = 5 km rejects for every pad up to 46.7 km; SGP4 miss 3.161 km. -/
theorem kanopusv5_starlink38010 (μ a₁ a₂ : ℝ) (hμ : 398600 ≤ μ ∧ μ ≤ 398601)
    (ha₁ : 0 < a₁) (ha₂ : 0 < a₂)
    (hK₁ : a₁ ^ 3 * (2 * π * 15.22700493 / 86400) ^ 2 = μ)
    (hK₂ : a₂ ^ 3 * (2 * π * 15.40941072 / 86400) ^ 2 = μ) :
    5 + 46.7 < a₁ * (1 - 0.0001709) - a₂ * (1 + 0.0002053) := by
  have l := kepler_lower (L := 6875.83) ha₁ (by norm_num) (by norm_num) hK₁ (by norm_num; linarith)
  have u := kepler_upper (U := 6821.48) ha₂ (by norm_num) (by norm_num) hK₂ (by norm_num; linarith)
  nlinarith

end Conjunction.Instances
