/-
# COLREGs Part C / Annex I: exact binary sector model and ambiguity regions

Angles are exact rationals in degrees. `θ` is the relative bearing of the OBSERVER `O` as seen
from the TARGET `T`, measured clockwise from `T`'s bow. We work on the starboard half
`0 ≤ θ ≤ 180`; the port half is the mirror image with the colours swapped (`obsPort`).

A *lantern* is a choice of the Annex I §9(a) tolerances (International text; 33 CFR 84.15(a)
is identical):
* `c ∈ [1,3]`: the forward cut-off of the port sidelight beyond right ahead (the "toe-in"), §9(a)(i);
* `a ∈ [0,5]`: the spill of the starboard sidelight beyond 22.5° abaft the beam, §9(a)(ii);
* `b ∈ [0,5]`: the spill of the sternlight forward of its limit, §9(a)(ii);
* `m ∈ [0,5]`: the spill of the masthead light(s) beyond their limit, §9(a)(ii).
In-sector lights are visible (binary model); at the cut-off and beyond, they are dark.

Configurations:
* `STD`: masthead light(s), sidelights, sternlight (Rule 23(a));
* `AR12`: all-round white + sidelights (International 23(d)(i), Inland 23(d); < 12 m);
* `GL`: forward masthead + all-round white in lieu of after masthead AND sternlight
  (Inland Rule 23(e), Great Lakes).

Results:
* `std_policy_safe`: for STD, "sternlight seen ⇒ overtaking (Rule 13(b),(c))" never makes an
  overtaking observer stand on. Rule 13(c) resolves every overtaking/crossing confusion.
* `std_conservative_exact`: the cost is exactly the band (107.5°, 112.5°], where a crossing
  observer may see the sternlight and must give way although it is the stand-on vessel.
* `std_doubt_band`: in (112.5°, 117.5°) the sidelight and sternlight may both be seen.
* `headon_band`: both sidelights are certainly seen for |θ| < 1°, possibly for 1° ≤ |θ| < 3°.
* `noStern_same_pattern`, `noStern_safe_policy_never_stands`, `ar12_naive_unsafe`: without a
  sternlight, every bearing in (112.5°, 117.5°) (overtaking) can show exactly the pattern of
  every bearing in [3°, 112.5°] (crossing, observer stand-on). Any lights-only policy that never
  lets an overtaking vessel stand on can therefore never let the observer stand on against such
  a vessel showing green.
* `rule13b_clauses_disagree`: the geometric clause and the visual clause of Rule 13(b) disagree.
* `port_never_stand`, `never_both_stand_by_lights`: a lights-based observer on the port half
  never stands on, so (with the side lemma `COLREGs.Roles.side_lemma`) two observers using
  lights alone never both stand on.
-/
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Algebra.Order.Field.Rat

namespace COLREGs.Sectors

/-- 112.5 degrees, i.e. 22.5° abaft the beam. -/
def H : ℚ := 225 / 2

structure Lantern where
  c : ℚ
  a : ℚ
  b : ℚ
  m : ℚ

/-- Annex I §9(a) tolerances. -/
def Lantern.Compliant (L : Lantern) : Prop :=
  1 ≤ L.c ∧ L.c ≤ 3 ∧ 0 ≤ L.a ∧ L.a ≤ 5 ∧ 0 ≤ L.b ∧ L.b ≤ 5 ∧ 0 ≤ L.m ∧ L.m ≤ 5

/-- Starboard (green) sidelight, starboard half. -/
def greenVis (L : Lantern) (θ : ℚ) : Bool := decide (θ ≤ H) || decide (θ < H + L.a)
/-- Port (red) sidelight seen from the starboard half: only through the toe-in. -/
def redVis (L : Lantern) (θ : ℚ) : Bool := decide (θ < L.c)
/-- Sternlight (135°, 67.5° each side of right aft). -/
def sternVis (L : Lantern) (θ : ℚ) : Bool := decide (H ≤ θ) || decide (H - L.b < θ)
/-- Masthead light (225°). -/
def mastVis (L : Lantern) (θ : ℚ) : Bool := decide (θ ≤ H) || decide (θ < H + L.m)

structure Config where
  hasMast : Bool
  hasStern : Bool
  hasAllround : Bool

def STD : Config := ⟨true, true, false⟩
def AR12 : Config := ⟨false, false, true⟩
def GL : Config := ⟨true, false, true⟩

structure Obs where
  mast : Bool
  green : Bool
  red : Bool
  stern : Bool
  allround : Bool
deriving DecidableEq

def obs (cfg : Config) (L : Lantern) (θ : ℚ) : Obs :=
  ⟨cfg.hasMast && mastVis L θ, greenVis L θ, redVis L θ, cfg.hasStern && sternVis L θ,
    cfg.hasAllround⟩

/-- What the observer is required to do. `give`: keep out of the way; `stand`: stand on;
`headon`: alter to starboard (Rule 14). -/
inductive Act
  | give
  | stand
  | headon
deriving DecidableEq

/-- Lights-only policy with the doubt clauses: sternlight seen ⇒ overtaking (13(b), 13(c) if a
sidelight is also seen); both sidelights ⇒ head-on (14(b),(c)); green only ⇒ stand on; red or no
aspect ⇒ give way. -/
def policy (o : Obs) : Act :=
  if o.stern then .give else if o.green && o.red then .headon else if o.green then .stand
  else .give

/-- The Rule role of `O` on the starboard half (collision course; `T` not overtaking `O`). -/
def role (θ : ℚ) : Act := if H < θ then .give else if θ = 0 then .headon else .stand

lemma H_val : H = 225 / 2 := rfl

lemma greenVis_t (L : Lantern) (θ : ℚ) : greenVis L θ = true ↔ (θ ≤ H ∨ θ < H + L.a) := by
  simp [greenVis]
lemma greenVis_f (L : Lantern) (θ : ℚ) : greenVis L θ = false ↔ (H < θ ∧ H + L.a ≤ θ) := by
  simp [greenVis]
lemma redVis_t (L : Lantern) (θ : ℚ) : redVis L θ = true ↔ θ < L.c := by simp [redVis]
lemma redVis_f (L : Lantern) (θ : ℚ) : redVis L θ = false ↔ L.c ≤ θ := by simp [redVis]
lemma sternVis_t (L : Lantern) (θ : ℚ) : sternVis L θ = true ↔ (H ≤ θ ∨ H - L.b < θ) := by
  simp [sternVis]
lemma sternVis_f (L : Lantern) (θ : ℚ) : sternVis L θ = false ↔ (θ < H ∧ θ ≤ H - L.b) := by
  simp [sternVis]
lemma mastVis_t (L : Lantern) (θ : ℚ) : mastVis L θ = true ↔ (θ ≤ H ∨ θ < H + L.m) := by
  simp [mastVis]

/-! ### Standard configuration -/

theorem stern_in_overtaking (L : Lantern) (θ : ℚ) (h : H < θ) : sternVis L θ = true := by
  simp [sternVis, le_of_lt h]

theorem no_stern_below (L : Lantern) (hL : L.Compliant) (θ : ℚ) (h : θ ≤ 215 / 2) :
    sternVis L θ = false := by
  obtain ⟨-, -, -, -, -, hb5, -, -⟩ := hL
  rw [sternVis_f, H_val]
  constructor <;> linarith

theorem std_policy_safe (L : Lantern) (θ : ℚ) (h : role θ = .give) :
    policy (obs STD L θ) = .give := by
  have hθ : H < θ := by
    unfold role at h
    by_contra hc
    rw [ite_eq_right_iff.mpr (fun h' => absurd h' hc)] at h
    split_ifs at h
  simp [policy, obs, STD, stern_in_overtaking L θ hθ]

/-- In (107.5°, 112.5°] a compliant sternlight may be seen by a stand-on crossing observer. -/
theorem std_conservative_exact (θ : ℚ) (h1 : 215 / 2 < θ) (h2 : θ ≤ H) :
    ∃ L : Lantern, L.Compliant ∧ policy (obs STD L θ) = .give ∧ role θ = .stand := by
  refine ⟨⟨1, 0, 5, 0⟩, by norm_num [Lantern.Compliant], ?_, ?_⟩
  · have : sternVis ⟨1, 0, 5, 0⟩ θ = true := by
      rw [sternVis_t, H_val]
      right; rw [H_val] at h2; show (225:ℚ) / 2 - 5 < θ; linarith
    simp [policy, obs, STD, this]
  · have hθ0 : θ ≠ 0 := by intro h0; rw [h0] at h1; norm_num at h1
    simp [role, not_lt.mpr h2, hθ0]

/-- On [3°, 107.5°] every compliant lantern gives the plain crossing pattern. -/
theorem std_crossing_exact (L : Lantern) (hL : L.Compliant) (θ : ℚ) (h1 : 3 ≤ θ)
    (h2 : θ ≤ 215 / 2) : policy (obs STD L θ) = .stand ∧ role θ = .stand := by
  have hs := no_stern_below L hL θ h2
  obtain ⟨-, hc3, -, -, -, -, -, -⟩ := hL
  have hg : greenVis L θ = true := by
    rw [greenVis_t, H_val]; left; linarith
  have hr : redVis L θ = false := by
    rw [redVis_f]; linarith
  have hθ0 : θ ≠ 0 := by intro h0; rw [h0] at h1; norm_num at h1
  have hθH : ¬ H < θ := by rw [H_val]; intro h; linarith
  refine ⟨?_, ?_⟩
  · simp [policy, obs, STD, hs, hg, hr]
  · simp [role, hθH, hθ0]

/-- In (112.5°, 117.5°) the sidelight and sternlight may both be seen (the Rule 13(c) band);
at or beyond 117.5° the sidelight is dark for every compliant lantern. -/
theorem std_doubt_band (θ : ℚ) (h1 : H < θ) (h2 : θ < H + 5) :
    ∃ L : Lantern, L.Compliant ∧ greenVis L θ = true ∧ sternVis L θ = true := by
  refine ⟨⟨1, 5, 0, 0⟩, by norm_num [Lantern.Compliant], ?_, stern_in_overtaking _ θ h1⟩
  rw [greenVis_t]; right; exact h2

theorem green_dark_beyond (L : Lantern) (hL : L.Compliant) (θ : ℚ) (h : H + 5 ≤ θ) :
    greenVis L θ = false := by
  obtain ⟨-, -, -, ha5, -, -, -, -⟩ := hL
  rw [greenVis_f]
  constructor <;> linarith

/-! ### Head-on band -/

theorem headon_band_certain (L : Lantern) (hL : L.Compliant) (θ : ℚ) (_h0 : 0 ≤ θ) (h1 : θ < 1) :
    greenVis L θ = true ∧ redVis L θ = true := by
  obtain ⟨hc1, -, -, -, -, -, -, -⟩ := hL
  constructor
  · rw [greenVis_t, H_val]; left; linarith
  · rw [redVis_t]; linarith

theorem headon_band_maybe (θ : ℚ) (h1 : 1 ≤ θ) (h3 : θ < 3) :
    (∃ L : Lantern, L.Compliant ∧ redVis L θ = true) ∧
    (∃ L : Lantern, L.Compliant ∧ redVis L θ = false) := by
  refine ⟨⟨⟨3, 0, 0, 0⟩, by norm_num [Lantern.Compliant], ?_⟩,
    ⟨⟨1, 0, 0, 0⟩, by norm_num [Lantern.Compliant], ?_⟩⟩
  · simp [redVis, h3]
  · simp [redVis, h1]

theorem red_dark_beyond (L : Lantern) (hL : L.Compliant) (θ : ℚ) (h : 3 ≤ θ) :
    redVis L θ = false := by
  obtain ⟨-, hc3, -, -, -, -, -, -⟩ := hL
  rw [redVis_f]; linarith

/-! ### Configurations without a sternlight -/

/-- Every bearing in (112.5°, 117.5°) (overtaking) can show exactly the pattern of any bearing
in [3°, 112.5°] (crossing). -/
theorem noStern_same_pattern (cfg : Config) (hs : cfg.hasStern = false) (L : Lantern)
    (hL : L.Compliant) (θ θ' : ℚ) (h1 : 3 ≤ θ) (h2 : θ ≤ H) (h3 : H < θ') (h4 : θ' < H + 5) :
    ∃ L' : Lantern, L'.Compliant ∧ obs cfg L' θ' = obs cfg L θ := by
  obtain ⟨hc1, hc3, -, -, -, -, -, -⟩ := hL
  refine ⟨⟨L.c, 5, 0, 5⟩, ⟨hc1, hc3, by norm_num⟩, ?_⟩
  have hHv : H = 225 / 2 := rfl
  have e1 : mastVis ⟨L.c, 5, 0, 5⟩ θ' = true := by
    rw [mastVis_t]; right; exact h4
  have e2 : mastVis L θ = true := by
    rw [mastVis_t]; left; exact h2
  have e3 : greenVis ⟨L.c, 5, 0, 5⟩ θ' = true := by
    rw [greenVis_t]; right; exact h4
  have e4 : greenVis L θ = true := by
    rw [greenVis_t]; left; exact h2
  have e5 : redVis ⟨L.c, 5, 0, 5⟩ θ' = false := by
    rw [redVis_f]; rw [hHv] at h3; show L.c ≤ θ'; linarith
  have e6 : redVis L θ = false := by
    rw [redVis_f]; linarith
  simp [obs, hs, e1, e2, e3, e4, e5, e6]

/-- A lights-only policy that never lets an overtaking observer stand on can never let the
observer stand on against a no-sternlight vessel seen on [3°, 112.5°]. -/
theorem noStern_safe_policy_never_stands (cfg : Config) (hs : cfg.hasStern = false)
    (D : Obs → Act)
    (hsafe : ∀ L : Lantern, L.Compliant → ∀ θ : ℚ, role θ = .give → D (obs cfg L θ) ≠ .stand)
    (L : Lantern) (hL : L.Compliant) (θ : ℚ) (h1 : 3 ≤ θ) (h2 : θ ≤ H) :
    D (obs cfg L θ) ≠ .stand := by
  have h3 : H < H + 1 := by linarith
  have h4 : H + 1 < H + 5 := by linarith
  obtain ⟨L', hL', he⟩ := noStern_same_pattern cfg hs L hL θ (H + 1) h1 h2 h3 h4
  rw [← he]
  apply hsafe L' hL'
  simp [role, h3]

/-- The plain lights-only reading is unsafe for AR12 (and GL) vessels: at 115° the overtaking
observer sees white + green, no sternlight exists, and the policy says stand on. -/
theorem ar12_naive_unsafe :
    ∃ L : Lantern, L.Compliant ∧ policy (obs AR12 L 115) = .stand ∧ role 115 = .give := by
  refine ⟨⟨1, 5, 0, 0⟩, by norm_num [Lantern.Compliant], ?_, ?_⟩
  · simp [policy, obs, AR12, greenVis, redVis, H]; norm_num
  · simp [role, H]; norm_num

theorem gl_naive_unsafe :
    ∃ L : Lantern, L.Compliant ∧ policy (obs GL L 115) = .stand ∧ role 115 = .give := by
  refine ⟨⟨1, 5, 0, 5⟩, by norm_num [Lantern.Compliant], ?_, ?_⟩
  · simp [policy, obs, GL, greenVis, redVis, mastVis, H]; norm_num
  · simp [role, H]; norm_num

/-- Measure of the forced-conservative arc: for AR12/GL a safe lights-only policy gives way
on all of [3°, 112.5°], i.e. on 109.5° of the 112.5° green crossing arc (plus the toe-in band). -/
theorem noStern_forced_arc_width : H - 3 = 219 / 2 := by norm_num [H]

/-! ### Rule 13(b): the geometric clause and the visual clause disagree -/

/-- "more than 22.5° abaft her beam" holds at 115°, yet a compliant green sidelight is seen there,
so "she would be able to see … neither of her sidelights" fails. -/
theorem rule13b_clauses_disagree :
    ∃ L : Lantern, L.Compliant ∧ H < 115 ∧ greenVis L 115 = true := by
  refine ⟨⟨1, 5, 0, 0⟩, by norm_num [Lantern.Compliant], by norm_num [H], ?_⟩
  simp [greenVis, H]; norm_num

/-- For a vessel without a sternlight the visual clause ("only the sternlight") is never met. -/
theorem rule13b_visual_never (cfg : Config) (hs : cfg.hasStern = false) (L : Lantern) (θ : ℚ) :
    (obs cfg L θ).stern = false := by
  simp [obs, hs]

/-! ### Port half and pairs -/

/-- Observation of a target seen on its port half at bearing `φ < 0`: mirror image. -/
def obsPort (cfg : Config) (L : Lantern) (φ : ℚ) : Obs :=
  let o := obs cfg L (-φ)
  ⟨o.mast, o.red, o.green, o.stern, o.allround⟩

/-- A lights-based observer on the target's port half never stands on. -/
theorem port_never_stand (cfg : Config) (L : Lantern) (hL : L.Compliant) (φ : ℚ) (_h : φ < 0) :
    policy (obsPort cfg L φ) ≠ .stand := by
  obtain ⟨-, hc3, -, ha5, -, -, -, -⟩ := hL
  intro hst
  cases hr : redVis L (-φ) <;> cases hg : greenVis L (-φ) <;>
    simp [policy, obsPort, obs, hr, hg] at hst
  · rw [redVis_t] at hr
    rw [greenVis_f, H_val] at hg
    linarith [hg.1]
  · split_ifs at hst

/-- Two observers using lights alone, on opposite halves (as forced by the side lemma for a
collision course), never both stand on. -/
theorem never_both_stand_by_lights (cfg₁ cfg₂ : Config) (L₁ L₂ : Lantern) (hL₂ : L₂.Compliant)
    (θ φ : ℚ) (hφ : φ < 0) :
    ¬ (policy (obs cfg₁ L₁ θ) = .stand ∧ policy (obsPort cfg₂ L₂ φ) = .stand) := by
  rintro ⟨-, h⟩
  exact port_never_stand cfg₂ L₂ hL₂ φ hφ h

end COLREGs.Sectors
