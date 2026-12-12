import Mathlib

/-!
# Machine-checked discrepancies in the U.S. Standard Atmosphere, 1976

Document: *U.S. Standard Atmosphere, 1976*, NOAA/NASA/USAF, NASA-TM-X-74335
(NTRS 19770009539).  Printed page numbers are cited (PDF page = printed + 15 in
the NTRS scan).

Each theorem below is an exact statement over `ℚ` or `ℝ`: either a rational
identity/inequality about printed numbers, or a rational enclosure of an
equation value (transcendental parts are bracketed by elementary certificates:
squares for square roots, integer powers for the rational power of ten in
eq (53)).  No `sorry`.
-/

namespace StandardsAudit.USSA1976

/-! ## Table 2 (printed p. 2) versus the text -/

/-- Table 2 prints `R* = 8.31432 × 10⁻³ N·m/(kmol·K)`; the text (p. 3) gives
`8.31432 × 10³`.  With the printed value, `R*/N_A` differs from the printed
Boltzmann constant `k = 1.380622 × 10⁻²³` by a factor `10⁶` (to 6 digits). -/
theorem table2_Rstar_factor_1e6 :
    let Rprinted : ℚ := 831432 / 10 ^ 8
    let NA : ℚ := 6022169 * 10 ^ 20
    let k : ℚ := 1380622 / 10 ^ 29
    999990 < k / (Rprinted / NA) ∧ k / (Rprinted / NA) < 1000010 := by
  norm_num

/-- With the text value of `R*`, `R*/N_A` agrees with `k` only to about
`2.3 × 10⁻⁶` relative (the text itself notes the inconsistency). -/
theorem table2_k_vs_Rstar_over_NA :
    let R : ℚ := 831432 / 100
    let NA : ℚ := 6022169 * 10 ^ 20
    let k : ℚ := 1380622 / 10 ^ 29
    R / NA < k ∧ (k - R / NA) / k < 3 / 10 ^ 6 ∧ 2 / 10 ^ 6 < (k - R / NA) / k := by
  norm_num

/-- Table 2 prints `r₀ = 6.356766 × 10⁶ km`; eq (17) text uses `6,356,766 m`
(= 6.356766 × 10³ km): a factor `10³`. -/
theorem table2_r0_factor_1e3 :
    ((6356766 : ℚ) * 1000) / (6356766 / 1000 * 1000) = 1000 := by norm_num

/-- Table 2 prints `σ = 3.65 × 10⁻¹ m`; text (pp. 4, 17) gives `3.65 × 10⁻¹⁰ m`. -/
theorem table2_sigma_factor_1e9 :
    ((365 : ℚ) / 10 ^ 3) / (365 / 10 ^ 12) = 10 ^ 9 := by norm_num

/-! ## Table 11 (printed p. 20): metric→English "divide by" factors -/

/-- Number density m⁻³ → ft⁻³: the correct divisor is `1/(0.3048)³ = 35.3146667…`,
but Table 11 prints `3.531466672 × 10²`, ten times too large. -/
theorem table11_N_factor_off_by_10 :
    let printed : ℚ := 3531466672 / 10 ^ 7
    let ft : ℚ := 3048 / 10000
    printed * ft ^ 3 > 9999999 / 1000000 ∧ printed * ft ^ 3 < 10000001 / 1000000 := by
  norm_num

/-- Thermal conductivity W/(m·K) → BTU/(ft·s·°R) with the thermochemical BTU
(1054.3502644 J): the correct divisor is `6226.4775…`, but Table 11 prints
`6.226477504 × 10⁻³`, a factor `10⁶` too small. -/
theorem table11_kt_factor_off_by_1e6 :
    let printed : ℚ := 6226477504 / 10 ^ 12
    let correct : ℚ := (10543502644 / 10 ^ 7) / ((3048 / 10000) * (5 / 9))
    999999 < correct / printed ∧ correct / printed < 1000001 := by
  norm_num

/-! ## Table 8 (printed p. 9): the molecular-weight ratio `M/M₀` -/

/-- Eq (19) with `Γ = 1`, `r₀ = 6356766 m`: geometric height of a geopotential height. -/
def zOfH (H : ℚ) : ℚ := 6356766 * H / (6356766 - H)

/-- The left half of Table 8 lists `H = 84500 m'`, `Z = 85638.4 m`, `M/M₀ = 0.999679`.
Eq (19) puts this point above `Z = 85500 m`, where the right half lists
`M/M₀ = 0.999641`.  Since the text says `M/M₀` decreases from 1 to 0.9995788
between 80 and 86 km (and both halves are listed as nonincreasing), no
nonincreasing profile `M/M₀(Z)` can take both tabulated values: the entry
0.999679 is inconsistent (the smooth continuation is ≈ 0.999626). -/
theorem table8_entry_inconsistent :
    ¬ ∃ f : ℚ → ℚ, Antitone f ∧ f 85500 = 999641 / 10 ^ 6 ∧
        f (zOfH 84500) = 999679 / 10 ^ 6 := by
  rintro ⟨f, hf, h1, h2⟩
  have hz : (85500 : ℚ) ≤ zOfH 84500 := by unfold zOfH; norm_num
  have := hf hz
  rw [h1, h2] at this
  norm_num at this

/-- The printed geometric height for `H = 84500` (85638.4) is itself correct to 0.1 m. -/
theorem table8_Z_of_84500 : |zOfH 84500 - 856384 / 10| < 1 / 20 := by
  unfold zOfH; rw [abs_lt]; constructor <;> norm_num

/-! ## Eq (53), thermal conductivity, at sea level (`T = 288.15 K`)

`k_t = 2.64638 × 10⁻³ · T^{3/2} / (T + 245.4 · 10^{-12/T})`  [J/(m·s·K)].
At `T = 288.15 = 5763/20` we have `12/T = 80/1921`, so the power of ten
`y = 10^{-80/1921}` is pinned down by the exact identity `y^1921 = 10⁻⁸⁰`;
`√T` is bracketed by squares.  The resulting enclosure is
`0.0253257 < k_t(288.15) < 0.0253260`. -/

/-- The transcendental factor `10^{-12/T}` at `T = 288.15`. -/
noncomputable def yTen : ℝ := (10 : ℝ) ^ (-(80 / 1921 : ℝ))

lemma yTen_pos : 0 < yTen := Real.rpow_pos_of_pos (by norm_num) _

lemma yTen_pow : yTen ^ (1921 : ℕ) = 1 / 10 ^ 80 := by
  unfold yTen
  rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]
  rw [show (-(80 / 1921 : ℝ)) * ((1921 : ℕ) : ℝ) = -((80 : ℕ) : ℝ) by norm_num,
    Real.rpow_neg (by norm_num), Real.rpow_natCast]
  norm_num

lemma big_lo_nat : (90856 : ℕ) ^ 1921 * 10 ^ 80 < 100000 ^ 1921 := by decide +kernel

lemma big_hi_nat : (100000 : ℕ) ^ 1921 < 90857 ^ 1921 * 10 ^ 80 := by decide +kernel

/-- If `y > 0`, `y^n = 1/c` and `a^n · c < b^n` in `ℕ`, then `a/b ≤ y`. -/
lemma root_ge {y : ℝ} {n c : ℕ} (hn : n ≠ 0) (hc0 : 0 < c) (hy : 0 < y)
    (hyn : y ^ n = 1 / (c : ℝ)) (a b : ℕ) (hb : 0 < b) (h : a ^ n * c < b ^ n) :
    (a : ℝ) / b ≤ y := by
  by_contra hc
  push Not at hc
  have hb' : (0 : ℝ) < b := by exact_mod_cast hb
  have hC : (0 : ℝ) < c := by exact_mod_cast hc0
  have h1 : y ^ n < ((a : ℝ) / b) ^ n := pow_lt_pow_left₀ hc hy.le hn
  rw [hyn, div_pow, lt_div_iff₀ (by positivity), one_div_mul_eq_div,
    div_lt_iff₀ hC] at h1
  have hc' : ((a : ℝ) ^ n * c) < (b : ℝ) ^ n := by exact_mod_cast h
  linarith

/-- If `y ≥ 0`, `y^n = 1/c` and `b^n < a^n · c` in `ℕ`, then `y ≤ a/b`. -/
lemma root_le {y : ℝ} {n c : ℕ} (hn : n ≠ 0) (hc0 : 0 < c) (_hy : 0 ≤ y)
    (hyn : y ^ n = 1 / (c : ℝ)) (a b : ℕ) (hb : 0 < b) (h : b ^ n < a ^ n * c) :
    y ≤ (a : ℝ) / b := by
  by_contra hc
  push Not at hc
  have hb' : (0 : ℝ) < b := by exact_mod_cast hb
  have hC : (0 : ℝ) < c := by exact_mod_cast hc0
  have h1 : ((a : ℝ) / b) ^ n < y ^ n := pow_lt_pow_left₀ hc (by positivity) hn
  rw [hyn, div_pow, div_lt_iff₀ (by positivity), one_div_mul_eq_div,
    lt_div_iff₀ hC] at h1
  have hc' : (b : ℝ) ^ n < (a : ℝ) ^ n * c := by exact_mod_cast h
  linarith

lemma yTen_pow' : yTen ^ (1921 : ℕ) = 1 / (((10 : ℕ) ^ 80 : ℕ) : ℝ) := by
  rw [Nat.cast_pow, Nat.cast_ofNat]; exact yTen_pow

lemma yTen_ge : (90856 / 100000 : ℝ) ≤ yTen := by
  have h := root_ge (n := 1921) (c := 10 ^ 80) (by norm_num) (by positivity) yTen_pos
    yTen_pow' 90856 100000 (by norm_num) big_lo_nat
  have e : ((90856 : ℕ) : ℝ) / ((100000 : ℕ) : ℝ) = 90856 / 100000 := by norm_num
  rwa [e] at h

lemma yTen_le : yTen ≤ (90857 / 100000 : ℝ) := by
  have h := root_le (n := 1921) (c := 10 ^ 80) (by norm_num) (by positivity) yTen_pos.le
    yTen_pow' 90857 100000 (by norm_num) big_hi_nat
  have e : ((90857 : ℕ) : ℝ) / ((100000 : ℕ) : ℝ) = 90857 / 100000 := by norm_num
  rwa [e] at h

/-- Eq (53) as printed (coefficient `2.64638 × 10⁻³`). -/
noncomputable def kt53 (T : ℝ) : ℝ :=
  2.64638e-3 * T ^ (3 / 2 : ℝ) / (T + 245.4 * (10 : ℝ) ^ (-12 / T))

lemma rpow_three_halves {T : ℝ} (hT : 0 < T) : T ^ (3 / 2 : ℝ) = T * Real.sqrt T := by
  rw [show (3 / 2 : ℝ) = 1 + 1 / 2 by norm_num, Real.rpow_add hT, Real.rpow_one,
    ← Real.sqrt_eq_rpow]

lemma sqrt_288_15_bounds :
    (1697498 / 100000 : ℝ) ≤ Real.sqrt 288.15 ∧ Real.sqrt 288.15 ≤ 1697499 / 100000 := by
  constructor
  · rw [show (1697498 / 100000 : ℝ) = Real.sqrt ((1697498 / 100000) ^ 2) by
      rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt (by norm_num)
  · rw [show (1697499 / 100000 : ℝ) = Real.sqrt ((1697499 / 100000) ^ 2) by
      rw [Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_le_sqrt (by norm_num)

/-- Rational enclosure of eq (53) at the sea-level temperature 288.15 K. -/
theorem kt53_sea_level_bounds :
    (253257 / 10 ^ 7 : ℝ) < kt53 288.15 ∧ kt53 288.15 < 253260 / 10 ^ 7 := by
  have hT : (0 : ℝ) < 288.15 := by norm_num
  have hy : (10 : ℝ) ^ (-12 / (288.15 : ℝ)) = yTen := by
    unfold yTen; congr 1; norm_num
  obtain ⟨hs1, hs2⟩ := sqrt_288_15_bounds
  have hy1 := yTen_ge
  have hy2 := yTen_le
  unfold kt53
  rw [rpow_three_halves hT, hy]
  have hden : (0 : ℝ) < 288.15 + 245.4 * yTen := by linarith
  constructor
  · rw [lt_div_iff₀ hden]; nlinarith
  · rw [div_lt_iff₀ hden]; nlinarith

/-- **Table III (printed p. 101), Z = 0, k_t column**: the printed entry
`2.5362 - 5` (= 2.5362 × 10⁻⁵ J/(m·s·K)) is outside its rounding interval
`[2.53615, 2.53625] × 10⁻⁵` from eq (53) — and it remains outside even after the
known factor-1000 correction (`[2.53615, 2.53625] × 10⁻²`): the mantissa is also
wrong (0.14 % high).  Eq (53) gives 2.5326 × 10⁻². -/
theorem tableIII_kt_sea_level_wrong :
    kt53 288.15 ∉ Set.Icc (253615 / 10 ^ 10 : ℝ) (253625 / 10 ^ 10) ∧
    kt53 288.15 ∉ Set.Icc (253615 / 10 ^ 7 : ℝ) (253625 / 10 ^ 7) ∧
    kt53 288.15 / 1000 ∉ Set.Icc (253615 / 10 ^ 10 : ℝ) (253625 / 10 ^ 10) := by
  obtain ⟨h1, h2⟩ := kt53_sea_level_bounds
  refine ⟨?_, ?_, ?_⟩ <;> rintro ⟨a, b⟩ <;> linarith

/-- **Table 10 (printed p. 20)**: the sea-level value `k_{t,0} = 2.5326 × 10⁻³`
is not within rounding of eq (53), but ten times it is: an exponent error
(the correct value is `2.5326 × 10⁻²`). -/
theorem table10_kt0_exponent_off_by_10 :
    kt53 288.15 ∉ Set.Icc (253255 / 10 ^ 8 : ℝ) (253265 / 10 ^ 8) ∧
    kt53 288.15 ∈ Set.Icc (253255 / 10 ^ 7 : ℝ) (253265 / 10 ^ 7) := by
  obtain ⟨h1, h2⟩ := kt53_sea_level_bounds
  refine ⟨?_, ⟨by linarith, by linarith⟩⟩
  rintro ⟨a, b⟩; linarith

/-- The Table III `k_t` column is reproduced (1101 of 1102 OCR-agreed entries,
0–86 km) by eq (53) with coefficient `c ≈ 2.65019 × 10⁻⁶` instead of
`2.64638 × 10⁻³`.  The two scale factors, as exact rationals: -/
theorem tableIII_kt_coefficient_ratio :
    (2650188 / 10 ^ 12 : ℚ) / (264638 / 10 ^ 8) * 1000 ∈
      Set.Ioo (1001438 / 10 ^ 6 : ℚ) (1001440 / 10 ^ 6) := by
  norm_num

/-! ## Eq (51), dynamic viscosity: the Sutherland constant

Table 2 and the text on p. 4 give `S = 110 K`; eq (51)'s text gives `110.4 K`.
The tables use 110.4: e.g. at sea level `μ₀ = 1.7894 × 10⁻⁵` (Tables III and 10).
With `S = 110` one gets `1.7911 × 10⁻⁵`. -/

/-- Eq (51) at `T₀ = 288.15 K` with Sutherland constant `S`. -/
noncomputable def mu51 (S : ℝ) : ℝ := 1.458e-6 * (288.15 * Real.sqrt 288.15) / (288.15 + S)

/-- With `S = 110` (Table 2, p. 4), eq (51) gives `μ₀ > 1.79115 × 10⁻⁵`, outside the
rounding interval of the tabulated `1.7894 × 10⁻⁵`. -/
theorem mu0_with_S110_disagrees : (178945 / 10 ^ 10 : ℝ) < mu51 110 := by
  obtain ⟨hs1, hs2⟩ := sqrt_288_15_bounds
  unfold mu51
  rw [lt_div_iff₀ (by norm_num)]; nlinarith

/-- With `S = 110.4` (eq (51) text), eq (51) reproduces the tabulated `1.7894 × 10⁻⁵`. -/
theorem mu0_with_S110_4_agrees :
    mu51 110.4 ∈ Set.Icc (178935 / 10 ^ 10 : ℝ) (178945 / 10 ^ 10) := by
  obtain ⟨hs1, hs2⟩ := sqrt_288_15_bounds
  unfold mu51
  constructor
  · rw [le_div_iff₀ (by norm_num)]; nlinarith
  · rw [div_le_iff₀ (by norm_num)]; nlinarith

end StandardsAudit.USSA1976
