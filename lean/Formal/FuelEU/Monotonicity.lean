/-
# FuelEU Maritime: monotonicity of the Annex I intensity and the Annex IV balance and penalty

Scalar model (all values in the Regulation's units):
* `N`: numerator of Eq. (1), WtT + TtW mass [gCO2eq];
* `D`: reward-weighted energy Σ M·LCV·RWD + Σ E_k [MJ];
* `E`: unweighted energy Σ M·LCV + Σ E_k [MJ] (Annex IV);
* GHGIE = f_wind · N / D;  CB = (T − GHGIE) · E;
* penalty = |CB| / (GHGIE · 41 000) · 2 400.

Without RWD (D = E) and without wind (f = 1), CB = T·E − N. The balance is then linear in
every fuel's energy, with marginal value T − (WtW intensity of that fuel).

Results proved here:
* M1 (OPS substitution): replacing x MJ of fuel with intensity a by η·x MJ of shore electricity
  (counted at zero, Annex I) changes CB by x·(a − T(1−η)). It worsens the balance iff
  a < T(1−η), and raises GHGIE iff a < GHGIE·(1−η).
* M2: burning y more MJ of any fuel below the limit raises CB by y·(T − a).
* M3 (RWD): an RFNBO can beat a fuel with strictly lower life-cycle intensity, and GHGIE can
  fall below the intensity of every fuel on board.
* M4 (negative intensity): f_wind < 1 and RWD > 1 *raise* GHGIE and *lower* CB when N < 0.
* M5: wind propulsion that saves fuel can lower a surplus; a numeric witness is given.
* M6: the literal Annex I wording applies f_wind twice.
* M7: the penalty is increasing in GHGIE at fixed energy, but the price per tonne of excess
  CO2e is decreasing in GHGIE.
* Positive results: the slip term is monotone, and without RWD GHGIE is monotone in each
  fuel's intensity.
-/
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Algebra.Order.Field.Rat

namespace FuelEU.Mono

/-- Annex IV compliance balance with intensity `A` and energy `E`. -/
def cb (T A E : ℚ) : ℚ := (T - A) * E

/-- 2025 limit: 91.16 × (1 − 2 %). -/
def T2025 : ℚ := 9116 / 100 * (98 / 100)
theorem T2025_val : T2025 = 111671 / 1250 := by norm_num [T2025]

/-! ## M1. OPS substitution -/

/-- Balance with no RWD and no wind: CB = (T − N/E)·E = T·E − N. -/
theorem cb_linear (T N E : ℚ) (hE : E ≠ 0) : cb T (N / E) E = T * E - N := by
  unfold cb; field_simp

/-- Change in CB when x MJ of fuel (intensity a) are replaced by η·x MJ of OPS electricity. -/
theorem ops_delta (T N E a x η : ℚ) (hE : E ≠ 0) (hE' : E - x + η * x ≠ 0) :
    cb T ((N - a * x) / (E - x + η * x)) (E - x + η * x) - cb T (N / E) E
      = x * (a - T * (1 - η)) := by
  rw [cb_linear _ _ _ hE, cb_linear _ _ _ hE']; ring

/-- OPS worsens the compliance balance iff the displaced fuel is cleaner than T·(1−η). -/
theorem ops_worsens_iff (T N E a x η : ℚ) (hE : E ≠ 0) (hE' : E - x + η * x ≠ 0) (hx : 0 < x) :
    cb T ((N - a * x) / (E - x + η * x)) (E - x + η * x) < cb T (N / E) E
      ↔ a < T * (1 - η) := by
  have h := ops_delta T N E a x η hE hE'
  constructor
  · intro hlt
    have : x * (a - T * (1 - η)) < 0 := by linarith
    by_contra hc; have hc := not_lt.mp hc
    have : 0 ≤ x * (a - T * (1 - η)) := mul_nonneg hx.le (by linarith)
    linarith
  · intro ha
    have : x * (a - T * (1 - η)) < 0 := mul_neg_of_pos_of_neg hx (by linarith)
    linarith

/-- OPS raises the computed GHG intensity iff a < (N/E)(1 − η). -/
theorem ops_raises_intensity_iff (N E a x η : ℚ) (hE : 0 < E) (hE' : 0 < E - x + η * x)
    (hx : 0 < x) :
    N / E < (N - a * x) / (E - x + η * x) ↔ a < N / E * (1 - η) := by
  rw [div_lt_div_iff₀ hE hE', div_mul_eq_mul_div, lt_div_iff₀ hE]
  constructor
  · intro h; nlinarith
  · intro h; nlinarith

/-- Worked example (2025 limit; genset efficiency η = 0.45). 1 000 MWh of OPS replaces auxiliary
generation on HVO with WtW intensity 15 gCO2e/MJ, i.e. x = 3.6·10⁶/0.45 = 8·10⁶ MJ of fuel.
The balance falls by 273 081 920 g ≈ 273 t CO2e, whatever the rest of the ship burns. -/
theorem ops_example (N E : ℚ) (hE : E ≠ 0) (hE' : E - 8000000 + 9 / 20 * 8000000 ≠ 0) :
    cb T2025 ((N - 15 * 8000000) / (E - 8000000 + 9 / 20 * 8000000))
        (E - 8000000 + 9 / 20 * 8000000) - cb T2025 (N / E) E = -273081920 := by
  rw [ops_delta _ _ _ _ _ _ hE hE']; norm_num [T2025]

/-! ## M2. Burning more below-target fuel raises the balance -/

theorem burn_more (T N E a y : ℚ) (hE : E ≠ 0) (hE' : E + y ≠ 0) :
    cb T ((N + a * y) / (E + y)) (E + y) - cb T (N / E) E = y * (T - a) := by
  rw [cb_linear _ _ _ hE, cb_linear _ _ _ hE']; ring

theorem burn_more_pos (T N E a y : ℚ) (hE : E ≠ 0) (hE' : E + y ≠ 0) (hy : 0 < y)
    (ha : a < T) : cb T (N / E) E < cb T ((N + a * y) / (E + y)) (E + y) := by
  have := burn_more T N E a y hE hE'
  have : 0 < y * (T - a) := mul_pos hy (by linarith)
  linarith

/-! ## M3. RFNBO reward factor: the order of fuels by life-cycle intensity is not preserved -/

/-- Intensity of a ship running on a single fuel of WtW intensity `w`, reward factor `rwd`. -/
def single (w rwd m : ℚ) : ℚ := (w * m) / (rwd * m)

/-- e-methanol at 20 gCO2e/MJ with RWD = 2 is computed at 10; bio-methanol at 15 (RWD = 1)
at 15. Switching to the fuel with strictly lower life-cycle GHG raises the computed intensity. -/
theorem rwd_reverses_order (m : ℚ) (hm : 0 < m) :
    (15 : ℚ) < 20 ∧ single 20 2 m < single 15 1 m := by
  refine ⟨by norm_num, ?_⟩
  unfold single
  rw [div_lt_div_iff₀ (by positivity) (by positivity)]; nlinarith

/-- The computed intensity can be below the intensity of every fuel used. -/
theorem rwd_below_min (m : ℚ) (hm : 0 < m) : single 20 2 m < 20 := by
  unfold single
  rw [div_lt_iff₀ (by positivity)]; nlinarith

/-! ## M4. Reward factors reverse sign when the intensity is negative -/

/-- Wind factor: if WtT + TtW < 0 (e.g. manure bio-LNG, RED II default E = −100 g/MJ), then
f_wind < 1 *raises* the computed intensity. -/
theorem wind_negative_raises (A f : ℚ) (hA : A < 0) (hf : f < 1) : A < f * A := by nlinarith

/-- … and lowers the compliance balance. -/
theorem wind_negative_lowers_cb (T A f E : ℚ) (hA : A < 0) (hf : f < 1) (hE : 0 < E) :
    cb T (f * A) E < cb T A E := by
  unfold cb; nlinarith [wind_negative_raises A f hA hf]

/-- RWD: a negative numerator divided by a larger reward-weighted denominator moves towards
zero, so applying RWD to an RFNBO in a net-negative mix raises the intensity. -/
theorem rwd_negative_raises (N D e : ℚ) (hN : N < 0) (hD : 0 < D) (he : 0 < e) :
    N / D < N / (D + e) := by
  rw [div_lt_div_iff₀ hD (by linarith)]; nlinarith

/-- Numeric witness from Annex II and RED II: bio-LNG (E = −100, LCV 0.050, Cf 2.750,
Cf_N2O 0.00011, GWP 25/298) in an LNG-Diesel engine (Cslip 0.2 %) has GHGIE = −98.4557112 g/MJ.
With f_wind = 0.95 this becomes −93.5329 g/MJ, a loss of 4.92 gCO2e of balance per MJ. -/
def bioLNG_A : ℚ :=
  (-100 - 2750 / 1000 / (50 / 1000)) +
  ((1 - 2 / 1000) * (2750 / 1000 + 11 / 100000 * 298) + 2 / 1000 * 25) / (50 / 1000)

theorem bioLNG_A_val : bioLNG_A = -123069639 / 1250000 := by norm_num [bioLNG_A]

theorem bioLNG_wind_loss :
    cb T2025 bioLNG_A 1 - cb T2025 (95 / 100 * bioLNG_A) 1 = 123069639 / 25000000 := by
  norm_num [cb, bioLNG_A, T2025]

/-! ## M5. Wind propulsion that saves fuel can lower a surplus -/

/-- With a WtW intensity of 50 g/MJ, Pwind/Pprop = 0.10 (f = 0.97) and a 10 % saving in fuel
energy, the 2025 balance per MJ of baseline energy falls from 39.3368 to 36.75312. -/
theorem wind_saving_lowers_surplus :
    cb T2025 (97 / 100 * 50) (9 / 10) < cb T2025 50 1 := by
  norm_num [cb, T2025]

/-- General condition: with saving s and factor f, wind lowers CB iff
(T − f·A)(1 − s) < T − A. -/
theorem wind_cb_iff (T A f s E : ℚ) (hE : 0 < E) :
    cb T (f * A) ((1 - s) * E) < cb T A E ↔ (T - f * A) * (1 - s) < T - A := by
  unfold cb
  constructor
  · intro h; nlinarith
  · intro h; nlinarith

/-! ## M6. Literal double application of f_wind -/

/-- Equation (1) is "f_wind × (WtT + TtW)"; the following sentence multiplies "the result of
Equation (1) by the reward factor" again. Read literally, the factor is f². For f = 0.95 that
is 0.9025 instead of 0.95. -/
theorem fwind_twice (X : ℚ) (hX : X ≠ 0) : (95 / 100 : ℚ) * ((95 / 100) * X) ≠ 95 / 100 * X := by
  intro h
  have : (95 / 100 : ℚ) * (95 / 100) = 95 / 100 := by
    have := mul_right_cancel₀ hX (by linarith [h] : (95 / 100 : ℚ) * (95 / 100) * X = 95 / 100 * X)
    exact this
  norm_num at this

/-! ## M7. Penalty -/

/-- Annex IV.B penalty for a deficit: (A − T)·E / (A·41 000)·2 400. -/
def penalty (T A E : ℚ) : ℚ := (A - T) * E / (A * 41000) * 2400

/-- Monotone in the actual intensity at fixed energy (no paradox here). -/
theorem penalty_mono (T A₁ A₂ E : ℚ) (hT : 0 < T) (h1 : T ≤ A₁) (h12 : A₁ < A₂) (hE : 0 < E) :
    penalty T A₁ E < penalty T A₂ E := by
  unfold penalty
  have hA1 : 0 < A₁ := by linarith
  have hA2 : 0 < A₂ := by linarith
  have key : (A₁ - T) * E / (A₁ * 41000) < (A₂ - T) * E / (A₂ * 41000) := by
    rw [div_lt_div_iff₀ (by positivity) (by positivity)]
    nlinarith [mul_pos hT hE, mul_pos (mul_pos hT hE) (sub_pos.mpr h12)]
  linarith

/-- But the price per gram of excess CO2e, 2 400/(A·41 000), *falls* as A rises. At the 2025
limit it is about EUR 655/t; at 100 g/MJ it is EUR 585/t. -/
theorem penalty_rate_decreasing (A₁ A₂ : ℚ) (h1 : 0 < A₁) (h12 : A₁ < A₂) :
    2400 / (A₂ * 41000) < 2400 / (A₁ * 41000) := by
  apply div_lt_div_of_pos_left (by norm_num) (by positivity); nlinarith

/-! ## Positive results -/

/-- Slip is monotone: per gram of LNG, (1 − s/100)·c + (s/100)·g is increasing in s whenever
the slipped-gas factor g (GWP_CH4 = 25) exceeds the combustion factor c (2.750 + 0.00011·298). -/
theorem slip_mono (s₁ s₂ : ℚ) (h : s₁ < s₂) :
    (1 - s₁ / 100) * (2750 / 1000 + 11 / 100000 * 298) + s₁ / 100 * 25 <
    (1 - s₂ / 100) * (2750 / 1000 + 11 / 100000 * 298) + s₂ / 100 * 25 := by
  nlinarith

/-- Without RWD, raising one fuel's WtW intensity (energy fixed) raises GHGIE. -/
theorem intensity_mono (N E e a₁ a₂ : ℚ) (hD : 0 < E + e) (he : 0 < e) (h : a₁ < a₂) :
    (N + a₁ * e) / (E + e) < (N + a₂ * e) / (E + e) := by
  apply div_lt_div_of_pos_right _ hD; nlinarith

/-- Adding OPS electricity *without* removing fuel always lowers a positive intensity. -/
theorem ops_addition_lowers (N E k : ℚ) (hN : 0 < N) (hE : 0 < E) (hk : 0 < k) :
    N / (E + k) < N / E := by
  apply div_lt_div_of_pos_left hN hE; linarith

end FuelEU.Mono
