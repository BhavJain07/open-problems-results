/-
21 CFR 101.9 (Nutrition labeling of food), CFR 2025 edition: exact encoding of the
rounding rules of paragraph (c) and the compliance tests of paragraph (g), and proofs
of the results reported in lean-frontiers/nutrition-labels/RESULT.md.

Modelling choices (stated, not hidden):
* amounts are rationals; a declaration is "permitted" for a true amount x if the text
  of (c) allows it.  Ties ("nearest increment" at an exact half-way point) are resolved
  in BOTH directions (`IsNearest` uses `≤ h/2`): this is the most permissive reading,
  so every impossibility proved below also holds for any tie-breaking convention;
* only numeric declarations are modelled ("less than 1 gram" and omissions are not);
* the compliance tests of (g)(4)(i), (g)(4)(ii), (g)(5) are taken literally, without
  the analytical-variability proviso (which the text attaches to (g)(4)(ii) and (g)(5)).
-/
import Mathlib.Tactic
import Mathlib.Algebra.Order.Floor.Ring

namespace NutritionLabels

/-- `d` is a nearest multiple of `h` to `x` (ties allowed both ways). -/
def IsNearest (h x d : ℚ) : Prop := ∃ k : ℤ, d = h * k ∧ |x - d| ≤ h / 2

/-- (c)(1) calories: nearest 5 kcal up to and including 50, nearest 10 above 50;
amounts less than 5 kcal may be expressed as zero. -/
def CalDecl (x d : ℚ) : Prop :=
  (x ≤ 50 ∧ IsNearest 5 x d) ∨ (50 < x ∧ IsNearest 10 x d) ∨ (x < 5 ∧ d = 0)

/-- (c)(2), (2)(i)-(iv) total, saturated, trans, poly- and monounsaturated fat:
less than 0.5 g shall be zero; nearest 0.5 g below 5 g; nearest gram above 5 g
(at exactly 5 g both readings give 5). -/
def FatDecl (x d : ℚ) : Prop :=
  (x < 1/2 ∧ d = 0) ∨ (1/2 ≤ x ∧ x < 5 ∧ IsNearest (1/2) x d) ∨ (5 ≤ x ∧ IsNearest 1 x d)

/-- (c)(4) sodium: zero below 5 mg, nearest 5 mg from 5 to 140 mg, nearest 10 mg above. -/
def SodiumDecl (x d : ℚ) : Prop :=
  (x < 5 ∧ d = 0) ∨ (5 ≤ x ∧ x ≤ 140 ∧ IsNearest 5 x d) ∨ (140 < x ∧ IsNearest 10 x d)

/-- (c)(6), (6)(i)-(iv), (7) carbohydrate, fiber, sugars, added sugars, sugar alcohol,
protein (numeric declarations): nearest gram; below 0.5 g may be zero. -/
def GramDecl (x d : ℚ) : Prop := IsNearest 1 x d ∨ (x < 1/2 ∧ d = 0)

/-- (c)(8)(iii) vitamins and minerals, percent of RDI `p`: nearest 2 % up to and including
10 %, nearest 5 % up to and including 50 %, nearest 10 % above; below 2 % may be zero. -/
def VitPctDecl (p d : ℚ) : Prop :=
  (p ≤ 10 ∧ IsNearest 2 p d) ∨ (10 < p ∧ p ≤ 50 ∧ IsNearest 5 p d) ∨ (50 < p ∧ IsNearest 10 p d)
    ∨ (p < 2 ∧ d = 0)

/-- (g)(5): misbranded if the composite exceeds the declared value by more than 20 %. -/
def ThirdOK (x d : ℚ) : Prop := x ≤ 6/5 * d
/-- (g)(4)(ii) Class II: composite at least 80 % of the declared value. -/
def ClassIIOK (x d : ℚ) : Prop := 4/5 * d ≤ x
/-- (g)(4)(i) Class I: composite at least equal to the declared value. -/
def ClassIOK (x d : ℚ) : Prop := d ≤ x

/-- (d)(7)(ii) percent Daily Value of a macronutrient, nearest whole percent of the
declared or of the actual amount. -/
def PctDecl (actual declared drv d : ℚ) : Prop :=
  IsNearest 1 (100 * actual / drv) d ∨ IsNearest 1 (100 * declared / drv) d

/-! ### Helper: pinning the integer in `IsNearest` -/

lemma IsNearest.bounds {h x d : ℚ} (H : IsNearest h x d) : x - h/2 ≤ d ∧ d ≤ x + h/2 := by
  obtain ⟨_, _, habs⟩ := H
  constructor <;> linarith [abs_le.mp habs]

/-- If `d = h k` lies strictly between `h (m - 1)` and `h (m + 1)` then `d = h m`. -/
lemma pin {h x d : ℚ} (hh : 0 < h) (m : ℤ) (H : IsNearest h x d)
    (lo : h * (m - 1) < x - h / 2) (hi : x + h / 2 < h * (m + 1)) : d = h * m := by
  obtain ⟨k, rfl, habs⟩ := H
  have h1 := abs_le.mp habs
  have a : (h * (m - 1) : ℚ) < h * k := by linarith
  have b : (h * k : ℚ) < h * (m + 1) := by linarith
  have a' : ((m : ℚ) - 1) < k := lt_of_mul_lt_mul_left a hh.le
  have b' : (k : ℚ) < m + 1 := lt_of_mul_lt_mul_left b hh.le
  have a'' : m - 1 < k := by exact_mod_cast a'
  have b'' : k < m + 1 := by exact_mod_cast b'
  have : k = m := by omega
  subst this; rfl

/-! ## Q1(a): (c) versus (g) -- amounts for which no permitted declaration complies -/

/-- Saturated/trans/total fat strictly between 0 and 0.5 g: (c)(2) forces "0 g",
and (g)(5) then fails for every positive composite. -/
theorem fat_zero_conflict (x : ℚ) (hx0 : 0 < x) (hx : x < 1/2) (d : ℚ) (hd : FatDecl x d) :
    ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with ⟨_, rfl⟩ | ⟨h1, _, _⟩ | ⟨h1, _⟩ <;> [linarith; linarith; linarith]

/-- FDA's own Example 2 (2016 guidance), proved for every rational in (0.6, 0.75). -/
theorem fat_conflict_1 (x : ℚ) (h1 : 3/5 < x) (h2 : x < 3/4) (d : ℚ) (hd : FatDecl x d) :
    ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
  · linarith
  · have := pin (by norm_num) 1 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith

theorem fat_conflict_2 (x : ℚ) (h1 : 6/5 < x) (h2 : x < 5/4) (d : ℚ) (hd : FatDecl x d) :
    ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
  · linarith
  · have := pin (by norm_num) 2 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith

/-- Sodium strictly between 0 and 5 mg ("shall" be zero) and between 6 and 7.5 mg. -/
theorem sodium_conflict (x : ℚ) (hx : (0 < x ∧ x < 5) ∨ (6 < x ∧ x < 15/2)) (d : ℚ)
    (hd : SodiumDecl x d) : ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with ⟨h, rfl⟩ | ⟨h5, h140, hn⟩ | ⟨h, _⟩
  · rcases hx with hx | hx <;> linarith
  · rcases hx with hx | hx
    · linarith
    · have := pin (by norm_num) 1 hn (by norm_num; linarith) (by norm_num; linarith)
      subst this; norm_num; linarith
  · rcases hx with hx | hx <;> linarith

/-- Calories between 6 and 7.5 kcal: the only permitted declaration is 5. -/
theorem calorie_conflict (x : ℚ) (h1 : 6 < x) (h2 : x < 15/2) (d : ℚ) (hd : CalDecl x d) :
    ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with ⟨_, hn⟩ | ⟨h, _⟩ | ⟨h, _⟩
  · have := pin (by norm_num) 1 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith
  · linarith

/-- Total sugars / added sugars (third group) between 1.2 and 1.5 g. -/
theorem sugar_conflict (x : ℚ) (h1 : 6/5 < x) (h2 : x < 3/2) (d : ℚ) (hd : GramDecl x d) :
    ¬ ThirdOK x d := by
  unfold ThirdOK
  rcases hd with hn | ⟨h, _⟩
  · have := pin (by norm_num) 1 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith

/-- Class II protein / carbohydrate / fiber in [1.5, 1.6): every numeric declaration is 2 g
(or, at the tie 1.5, also 1 g -- which then complies; hence the open interval). -/
theorem classII_gram_conflict (x : ℚ) (h1 : 3/2 < x) (h2 : x < 8/5) (d : ℚ) (hd : GramDecl x d) :
    ¬ ClassIIOK x d := by
  unfold ClassIIOK
  rcases hd with hn | ⟨h, _⟩
  · have := pin (by norm_num) 2 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith

/-- FDA's own Example 1 (monounsaturated fat), for every rational in (0.75, 0.8). -/
theorem classII_mono_conflict (x : ℚ) (h1 : 3/4 < x) (h2 : x < 4/5) (d : ℚ) (hd : FatDecl x d) :
    ¬ ClassIIOK x d := by
  unfold ClassIIOK
  rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
  · linarith
  · have := pin (by norm_num) 2 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith

/-- Class I (added protein or fiber): for EVERY whole number `m ≥ 2`, a true amount strictly
between `m - 1/2` and `m` must be declared as `m` grams and then fails (g)(4)(i).
FDA's 2016 enforcement-discretion guidance covers only (g)(4)(ii) and (g)(5). -/
theorem classI_gram_conflict (m : ℤ) (hm : 2 ≤ m) (x : ℚ) (h1 : (m : ℚ) - 1/2 < x)
    (h2 : x < m) (d : ℚ) (hd : GramDecl x d) : ¬ ClassIOK x d := by
  unfold ClassIOK
  have hm' : (2 : ℚ) ≤ m := by exact_mod_cast hm
  rcases hd with hn | ⟨h, _⟩
  · have := pin (by norm_num) m hn (by linarith) (by linarith)
    subst this; linarith
  · linarith

/-- Class I vitamins/minerals: a true 9 % < p < 10 % of the RDI must be declared as 10 %. -/
theorem classI_vit_conflict (p : ℚ) (h1 : 9 < p) (h2 : p < 10) (d : ℚ) (hd : VitPctDecl p d) :
    ¬ ClassIOK p d := by
  unfold ClassIOK
  rcases hd with ⟨_, hn⟩ | ⟨h, _⟩ | ⟨h, _⟩ | ⟨h, _⟩
  · have := pin (by norm_num) 5 hn (by norm_num; linarith) (by norm_num; linarith)
    subst this; norm_num; linarith
  · linarith
  · linarith
  · linarith

/-- Conversely, beyond the second increment there is no (g)(5) conflict: if `d = h k` with
`k ≥ 3` is a nearest multiple of `h` to `x`, then `x ≤ 1.2 d`. -/
theorem no_third_conflict_beyond_two (h x : ℚ) (k : ℤ) (hh : 0 < h) (hk : 3 ≤ k)
    (hn : |x - h * k| ≤ h / 2) : ThirdOK x (h * k) := by
  unfold ThirdOK
  have hk' : (3 : ℚ) ≤ k := by exact_mod_cast hk
  have := (abs_le.mp hn).2
  nlinarith

/-- ... and no (g)(4)(ii) conflict either. -/
theorem no_classII_conflict_beyond_two (h x : ℚ) (k : ℤ) (hh : 0 < h) (hk : 3 ≤ k)
    (hn : |x - h * k| ≤ h / 2) : ClassIIOK x (h * k) := by
  unfold ClassIIOK
  have hk' : (3 : ℚ) ≤ k := by exact_mod_cast hk
  have := (abs_le.mp hn).1
  nlinarith

/-! ## Q1(b): a label satisfying every rounding rule and every nesting check always exists -/

/-- Canonical rounding to the nearest multiple of `h`, ties up (FDA Food Labeling Guide,
Appendix H). -/
noncomputable def rnd (h x : ℚ) : ℚ := h * ⌊x / h + 1/2⌋

lemma rnd_mono {h : ℚ} (hh : 0 < h) : Monotone (rnd h) := by
  intro x y hxy
  unfold rnd
  have : x / h ≤ y / h := div_le_div_of_nonneg_right hxy hh.le
  have hf : ⌊x / h + 1/2⌋ ≤ ⌊y / h + 1/2⌋ := Int.floor_mono (by linarith)
  have hf' : (⌊x / h + 1/2⌋ : ℚ) ≤ ⌊y / h + 1/2⌋ := by exact_mod_cast hf
  exact mul_le_mul_of_nonneg_left hf' hh.le

lemma rnd_nearest {h : ℚ} (hh : 0 < h) (x : ℚ) : IsNearest h x (rnd h x) := by
  refine ⟨⌊x / h + 1/2⌋, rfl, ?_⟩
  show |x - h * (⌊x / h + 1/2⌋ : ℚ)| ≤ h / 2
  have h1 := Int.floor_le (x / h + 1/2)
  have h2 := Int.lt_floor_add_one (x / h + 1/2)
  set t := x / h with ht
  set k : ℚ := (⌊t + 1/2⌋ : ℚ) with hk
  have hx : x = h * t := by rw [ht]; field_simp
  have e1 : h * (t - k) ≤ h * (1/2) := mul_le_mul_of_nonneg_left (by linarith) hh.le
  have e2 : h * (-(1/2)) ≤ h * (t - k) := mul_le_mul_of_nonneg_left (by linarith) hh.le
  have hxk : x - h * k = h * (t - k) := by rw [hx]; ring
  rw [abs_le, hxk]
  constructor <;> linarith

lemma rnd_nonneg {h x : ℚ} (hh : 0 < h) (hx : 0 ≤ x) : 0 ≤ rnd h x := by
  unfold rnd
  have : (0 : ℤ) ≤ ⌊x / h + 1/2⌋ := Int.floor_nonneg.mpr (by positivity)
  have : (0 : ℚ) ≤ ⌊x / h + 1/2⌋ := by exact_mod_cast this
  positivity

/-- The canonical (c)(2) fat declaration. -/
noncomputable def fatR (x : ℚ) : ℚ := if x < 1/2 then 0 else if x < 5 then rnd (1/2) x else rnd 1 x

lemma fatR_sound (x : ℚ) : FatDecl x (fatR x) := by
  unfold fatR
  split_ifs with h1 h2
  · exact Or.inl ⟨h1, rfl⟩
  · exact Or.inr (Or.inl ⟨le_of_not_gt h1, h2, rnd_nearest (by norm_num) x⟩)
  · exact Or.inr (Or.inr ⟨le_of_not_gt h2, rnd_nearest (by norm_num) x⟩)

lemma fatR_mono : Monotone fatR := by
  intro x y hxy
  unfold fatR
  have r_le5 : ∀ z : ℚ, z < 5 → rnd (1/2) z ≤ 5 := by
    intro z hz
    unfold rnd
    have : ⌊z / (1/2) + 1/2⌋ < 11 := Int.floor_lt.mpr (by push_cast; linarith [show z / (1/2) = 2 * z by ring])
    have : (⌊z / (1/2) + 1/2⌋ : ℚ) ≤ 10 := by exact_mod_cast (by omega : ⌊z / (1/2) + 1/2⌋ ≤ 10)
    linarith
  have r_ge5 : ∀ z : ℚ, 5 ≤ z → 5 ≤ rnd 1 z := by
    intro z hz
    unfold rnd
    have : (5 : ℤ) ≤ ⌊z / 1 + 1/2⌋ := Int.le_floor.mpr (by push_cast; linarith [show z / 1 = z by ring])
    have : (5 : ℚ) ≤ ⌊z / 1 + 1/2⌋ := by exact_mod_cast this
    linarith
  split_ifs with h1 h2 h3 h4 h5 h6 h7 <;> first
    | exact le_refl _
    | exact rnd_nonneg (by norm_num) (by linarith)
    | exact rnd_mono (by norm_num) hxy
    | linarith [r_le5 x (by assumption), r_ge5 y (by linarith)]
    | (exfalso; linarith)

/-- Existence (nesting): for any true saturated (or trans, poly, mono) fat `s ≤ f`, the
canonical declarations are permitted and nested.  The same holds for added sugars ≤ total
sugars ≤ total carbohydrate and fiber ≤ carbohydrate with `rnd 1` (`gram_nested`). -/
theorem fat_nested (s f : ℚ) (hsf : s ≤ f) :
    FatDecl s (fatR s) ∧ FatDecl f (fatR f) ∧ fatR s ≤ fatR f :=
  ⟨fatR_sound s, fatR_sound f, fatR_mono hsf⟩

theorem gram_nested (a b : ℚ) (hab : a ≤ b) :
    GramDecl a (rnd 1 a) ∧ GramDecl b (rnd 1 b) ∧ rnd 1 a ≤ rnd 1 b :=
  ⟨Or.inl (rnd_nearest (by norm_num) a), Or.inl (rnd_nearest (by norm_num) b),
    rnd_mono (by norm_num) hab⟩

/-- %DV computed from the declared amount is always consistent with the declared amount. -/
theorem pct_declared_consistent (actual declared drv : ℚ) :
    PctDecl actual declared drv (rnd 1 (100 * declared / drv)) :=
  Or.inr (rnd_nearest (by norm_num) _)

/-! ## Q1(c): additive checks that every permitted label is FORCED to fail -/

/-- Saturated 0.76 g + trans 0.76 g with total fat 1.52 g: every permitted label reads
1 g + 1 g > 1.5 g. -/
theorem forced_fat_sum (ds dt df : ℚ) (hs : FatDecl (19/25) ds) (ht : FatDecl (19/25) dt)
    (hf : FatDecl (38/25) df) : df < ds + dt := by
  have pin1 : ∀ d, FatDecl (19/25) d → d = 1 := by
    intro d hd
    rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
    · norm_num at h
    · have := pin (by norm_num) 2 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
  have pin2 : ∀ d, FatDecl (38/25) d → d = 3/2 := by
    intro d hd
    rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
    · norm_num at h
    · have := pin (by norm_num) 3 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
  rw [pin1 ds hs, pin1 dt ht, pin2 df hf]; norm_num

/-- Fiber 1.51 g + total sugars 1.51 g with total carbohydrate 3.02 g: 2 + 2 > 3. -/
theorem forced_carb_sum (da db dc : ℚ) (ha : GramDecl (151/100) da) (hb : GramDecl (151/100) db)
    (hc : GramDecl (151/50) dc) : dc < da + db := by
  have p1 : ∀ d, GramDecl (151/100) d → d = 2 := by
    intro d hd
    rcases hd with hn | ⟨h, _⟩
    · have := pin (by norm_num) 2 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
  have p2 : ∀ d, GramDecl (151/50) d → d = 3 := by
    intro d hd
    rcases hd with hn | ⟨h, _⟩
    · have := pin (by norm_num) 3 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
  rw [p1 da ha, p1 db hb, p2 dc hc]; norm_num

lemma FatDecl.bounds {x d : ℚ} (hx : 0 ≤ x) (H : FatDecl x d) : x - 1/2 ≤ d ∧ d ≤ x + 1/2 := by
  rcases H with ⟨h, rfl⟩ | ⟨_, _, hn⟩ | ⟨_, hn⟩
  · constructor <;> linarith
  · have := hn.bounds; constructor <;> linarith
  · have := hn.bounds; constructor <;> linarith

/-- Largest possible excess of four declared fat components over declared total fat is
at most 2.5 g for every permitted label ... -/
theorem fat_excess_le (c₁ c₂ c₃ c₄ f d₁ d₂ d₃ d₄ df : ℚ) (h₁ : 0 ≤ c₁) (h₂ : 0 ≤ c₂) (h₃ : 0 ≤ c₃)
    (h₄ : 0 ≤ c₄) (hsum : c₁ + c₂ + c₃ + c₄ ≤ f) (H₁ : FatDecl c₁ d₁) (H₂ : FatDecl c₂ d₂)
    (H₃ : FatDecl c₃ d₃) (H₄ : FatDecl c₄ d₄) (Hf : FatDecl f df) :
    d₁ + d₂ + d₃ + d₄ - df ≤ 5/2 := by
  have := H₁.bounds h₁; have := H₂.bounds h₂; have := H₃.bounds h₃; have := H₄.bounds h₄
  have := Hf.bounds (by linarith)
  linarith

/-- ... and an excess of 2 g is forced: four components of 5.51 g in 22.04 g of fat. -/
theorem forced_fat_excess_two (d₁ d₂ d₃ d₄ df : ℚ) (H₁ : FatDecl (551/100) d₁)
    (H₂ : FatDecl (551/100) d₂) (H₃ : FatDecl (551/100) d₃) (H₄ : FatDecl (551/100) d₄)
    (Hf : FatDecl (2204/100) df) : d₁ + d₂ + d₃ + d₄ - df = 2 := by
  have p1 : ∀ d, FatDecl (551/100) d → d = 6 := by
    intro d hd
    rcases hd with ⟨h, _⟩ | ⟨_, h, _⟩ | ⟨_, hn⟩
    · norm_num at h
    · norm_num at h
    · have := pin (by norm_num) 6 hn (by norm_num) (by norm_num); rw [this]; norm_num
  have p2 : ∀ d, FatDecl (2204/100) d → d = 22 := by
    intro d hd
    rcases hd with ⟨h, _⟩ | ⟨_, h, _⟩ | ⟨_, hn⟩
    · norm_num at h
    · norm_num at h
    · have := pin (by norm_num) 22 hn (by norm_num) (by norm_num); rw [this]; norm_num
  rw [p1 _ H₁, p1 _ H₂, p1 _ H₃, p1 _ H₄, p2 _ Hf]; norm_num

/-! ## Q2: two permitted labels of the same food that disagree -/

/-- (c)(1)(i)(B): general factors 4, 4, 9 applied to protein, total carbohydrate, fat. -/
def energyB (P C F : ℚ) : ℚ := 4 * P + 4 * C + 9 * F
/-- (c)(1)(i)(C): as (B) but carbohydrate less non-digestible carbohydrate, soluble
non-digestible carbohydrate at 2 kcal/g (insoluble at 0); no sugar alcohols here. -/
def energyC (P C F ndcSol ndcInsol : ℚ) : ℚ :=
  4 * P + 4 * (C - ndcSol - ndcInsol) + 2 * ndcSol + 9 * F

/-- A serving whose carbohydrate is 12 g of insoluble non-digestible carbohydrate: method (B)
forces the declaration 50 kcal, method (C) forces 0 kcal.  Both methods are permitted. -/
theorem method_disagreement :
    (∀ d, CalDecl (energyB 0 12 0) d → d = 50) ∧ (∀ d, CalDecl (energyC 0 12 0 0 12) d → d = 0) := by
  unfold energyB energyC
  constructor
  · intro d hd
    rcases hd with ⟨_, hn⟩ | ⟨h, _⟩ | ⟨h, _⟩
    · have := pin (by norm_num) 10 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
    · norm_num at h
  · intro d hd
    rcases hd with ⟨_, hn⟩ | ⟨h, _⟩ | ⟨_, h⟩
    · have := pin (by norm_num) 0 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h
    · exact h

/-- The calorie disagreement between two permitted methods is unbounded. -/
theorem method_gap_unbounded (M : ℚ) : ∃ g : ℚ, 0 ≤ g ∧ energyB 0 g 0 - energyC 0 g 0 0 g > M := by
  refine ⟨max 0 M + 1, by positivity, ?_⟩
  unfold energyB energyC
  have := le_max_right 0 M; have := le_max_left 0 M
  linarith

/-- "Saturated Fat 0 g ... 5 %" on a label for children 1-3 years (DRV 10 g): 0.46 g of
saturated fat must be declared 0 g, and the actual-basis %DV is 5 %. -/
theorem zero_gram_five_percent :
    (∀ d, FatDecl (23/50) d → d = 0) ∧ PctDecl (23/50) 0 10 5 := by
  constructor
  · intro d hd
    rcases hd with ⟨_, h⟩ | ⟨h, _, _⟩ | ⟨h, _⟩
    · exact h
    · norm_num at h
    · norm_num at h
  · left; exact ⟨5, by norm_num, by rw [abs_le]; constructor <;> norm_num⟩

/-- "Protein 0 g ... 5 %" on an infant label (protein RDI 11 g; %DV mandatory for infant
foods by (c)(7)(i)): 0.496 g may be declared 0 g, the actual-basis %DV is 5 %. -/
theorem infant_protein_zero_five_percent : GramDecl (62/125) 0 ∧ PctDecl (62/125) 0 11 5 := by
  refine ⟨Or.inr ⟨by norm_num, rfl⟩, Or.inl ⟨5, by norm_num, ?_⟩⟩
  rw [abs_le]; constructor <;> norm_num

/-! ## Q3: "0 g" per serving and the amount per container -/

/-- Dual-column label ((b)(12)(i), container = 3 servings): 0.49 g of trans fat per serving
must read "0 g", and the per-container column must read "1.5 g". -/
theorem dual_column_zero_vs_onehalf :
    (∀ d, FatDecl (49/100) d → d = 0) ∧ (∀ d, FatDecl (3 * (49/100)) d → d = 3/2) := by
  constructor
  · intro d hd
    rcases hd with ⟨_, h⟩ | ⟨h, _, _⟩ | ⟨h, _⟩
    · exact h
    · norm_num at h
    · norm_num at h
  · intro d hd
    rcases hd with ⟨h, _⟩ | ⟨_, _, hn⟩ | ⟨h, _⟩
    · norm_num at h
    · have := pin (by norm_num) 3 hn (by norm_num) (by norm_num); rw [this]; norm_num
    · norm_num at h

/-- Without a per-container column, the hidden amount grows without bound: a container of
`n` declared servings, each truthfully labelled "0 g", holds `0.49 n` g. -/
theorem zero_per_serving_unbounded (M : ℚ) :
    ∃ n : ℕ, (∀ d, FatDecl (49/100) d → d = 0) ∧ (49/100 : ℚ) * n > M := by
  obtain ⟨n, hn⟩ := exists_nat_gt (100 / 49 * M)
  refine ⟨n, dual_column_zero_vs_onehalf.1, ?_⟩
  nlinarith

/-! ## Q4: the calorie-versus-macronutrient check -/

/-- Rounding alone bounds the 4-4-9 discrepancy of any permitted label by 13.5 kcal ... -/
theorem atwater_gap_le (P C F Pd Cd Fd Ed : ℚ) (hP : 0 ≤ P) (hC : 0 ≤ C) (hF : 0 ≤ F)
    (HP : GramDecl P Pd) (HC : GramDecl C Cd) (HF : FatDecl F Fd) (HE : CalDecl (energyB P C F) Ed) :
    |Ed - energyB Pd Cd Fd| ≤ 27/2 := by
  have gb : ∀ x d, 0 ≤ x → GramDecl x d → x - 1/2 ≤ d ∧ d ≤ x + 1/2 := by
    intro x d hx H
    rcases H with hn | ⟨h, rfl⟩
    · exact ⟨hn.bounds.1, hn.bounds.2⟩
    · constructor <;> linarith
  have eb : energyB P C F - 5 ≤ Ed ∧ Ed ≤ energyB P C F + 5 := by
    have : 0 ≤ energyB P C F := by unfold energyB; positivity
    rcases HE with ⟨_, hn⟩ | ⟨_, hn⟩ | ⟨h, rfl⟩
    · have := hn.bounds; constructor <;> linarith
    · have := hn.bounds; constructor <;> linarith
    · constructor <;> linarith
  have := gb P Pd hP HP; have := gb C Cd hC HC; have := HF.bounds hF
  unfold energyB at *
  rw [abs_le]; constructor <;> linarith

/-- ... and 13 kcal is attained: true (1.49 g, 1.49 g, 11.49 g) gives the permitted label
"120 Calories, Protein 1 g, Total Carbohydrate 1 g, Total Fat 11 g" (4-4-9: 107 kcal). -/
theorem atwater_gap_13 :
    GramDecl (149/100) 1 ∧ FatDecl (1149/100) 11 ∧ CalDecl (energyB (149/100) (149/100) (1149/100)) 120
      ∧ 120 - energyB 1 1 11 = 13 := by
  refine ⟨Or.inl ⟨1, by norm_num, ?_⟩, Or.inr (Or.inr ⟨by norm_num, 11, by norm_num, ?_⟩),
    Or.inr (Or.inl ⟨by unfold energyB; norm_num, 12, by norm_num, ?_⟩), by unfold energyB; norm_num⟩
  all_goals (rw [abs_le]; constructor <;> norm_num [energyB])

/-- "10 Calories" with 0 g protein, 0 g carbohydrate and 0 g fat: forced for 0.49 g of each. -/
theorem ten_calories_zero_macros :
    (∀ d, CalDecl (energyB (49/100) (49/100) (49/100)) d → d = 10) ∧
    (∀ d, FatDecl (49/100) d → d = 0) ∧ GramDecl (49/100) 0 := by
  refine ⟨?_, dual_column_zero_vs_onehalf.1, Or.inr ⟨by norm_num, rfl⟩⟩
  intro d hd
  unfold energyB at hd
  rcases hd with ⟨_, hn⟩ | ⟨h, _⟩ | ⟨h, _⟩
  · have := pin (by norm_num) 2 hn (by norm_num) (by norm_num); rw [this]; norm_num
  · norm_num at h
  · norm_num at h

/-- "0 Calories" with 1 g protein and 1 g carbohydrate (true 0.51 g each, no fat). -/
theorem zero_calories_with_macros :
    GramDecl (51/100) 1 ∧ CalDecl (energyB (51/100) (51/100) 0) 0 ∧ energyB 1 1 0 = 8 := by
  refine ⟨Or.inl ⟨1, by norm_num, ?_⟩, Or.inr (Or.inr ⟨by unfold energyB; norm_num, rfl⟩),
    by unfold energyB; norm_num⟩
  rw [abs_le]; constructor <;> norm_num

/-! ## FDA's own sample labels (21 CFR 101.9(e)(5) and (d)(13)(ii)) -/

/-- (e)(5) sample, "baked portion" column: "Sodium 375mg" is not a declaration that (c)(4)
permits for any true sodium content. -/
theorem sodium_375_impossible (x : ℚ) : ¬ SodiumDecl x 375 := by
  rintro (⟨_, h⟩ | ⟨_, h140, k, hk, habs⟩ | ⟨_, k, hk, _⟩)
  · norm_num at h
  · have := (abs_le.mp habs).1; linarith
  · have : (k : ℚ) * 10 = 375 := by linarith
    have : k * 10 = 375 := by exact_mod_cast this
    omega

/-- (d)(13)(ii) aggregate sample: "Potassium ... 1%" is not a permitted vitamin/mineral %DV
for any true amount (permitted values are 0 or multiples of 2, 5 or 10). -/
theorem vit_pct_one_impossible (p : ℚ) : ¬ VitPctDecl p 1 := by
  rintro (⟨_, k, hk, _⟩ | ⟨_, _, k, hk, _⟩ | ⟨_, k, hk, _⟩ | ⟨_, h⟩)
  · have : (2 : ℚ) * k = 1 := by linarith
    have : 2 * k = 1 := by exact_mod_cast this
    omega
  · have : (5 : ℚ) * k = 1 := by linarith
    have : 5 * k = 1 := by exact_mod_cast this
    omega
  · have : (10 : ℚ) * k = 1 := by linarith
    have : 10 * k = 1 := by exact_mod_cast this
    omega
  · norm_num at h

/-- (d)(13)(ii) aggregate sample, wheat squares: "Potassium 125mg 4%" is impossible with the
current RDI of 4,700 mg for any true amount within 2.5 mg of 125 mg ... -/
theorem potassium_125_4pct (x : ℚ) (h1 : 245/2 ≤ x) (h2 : x ≤ 255/2) :
    ¬ VitPctDecl (100 * x / 4700) 4 := by
  rintro (⟨_, hn⟩ | ⟨h, _⟩ | ⟨h, _⟩ | ⟨h, _⟩)
  · have := hn.bounds; linarith
  · linarith
  · linarith
  · linarith

/-- ... but 4 % and 1 % are exactly what the pre-2016 potassium DV of 3,500 mg gives
(nearest whole percent, as for DRV nutrients under the former rule). -/
theorem potassium_old_dv :
    IsNearest 1 (100 * 125 / 3500) 4 ∧ IsNearest 1 (100 * 25 / 3500) 1 ∧ IsNearest 1 (100 * 30 / 3500) 1 := by
  refine ⟨⟨4, by norm_num, ?_⟩, ⟨1, by norm_num, ?_⟩, ⟨1, by norm_num, ?_⟩⟩ <;>
    (rw [abs_le]; constructor <;> norm_num)

end NutritionLabels

#print axioms NutritionLabels.fat_zero_conflict
#print axioms NutritionLabels.fat_conflict_1
#print axioms NutritionLabels.fat_conflict_2
#print axioms NutritionLabels.sodium_conflict
#print axioms NutritionLabels.calorie_conflict
#print axioms NutritionLabels.sugar_conflict
#print axioms NutritionLabels.classII_gram_conflict
#print axioms NutritionLabels.classII_mono_conflict
#print axioms NutritionLabels.classI_gram_conflict
#print axioms NutritionLabels.classI_vit_conflict
#print axioms NutritionLabels.no_third_conflict_beyond_two
#print axioms NutritionLabels.no_classII_conflict_beyond_two
#print axioms NutritionLabels.fat_nested
#print axioms NutritionLabels.gram_nested
#print axioms NutritionLabels.pct_declared_consistent
#print axioms NutritionLabels.forced_fat_sum
#print axioms NutritionLabels.forced_carb_sum
#print axioms NutritionLabels.fat_excess_le
#print axioms NutritionLabels.forced_fat_excess_two
#print axioms NutritionLabels.method_disagreement
#print axioms NutritionLabels.method_gap_unbounded
#print axioms NutritionLabels.zero_gram_five_percent
#print axioms NutritionLabels.infant_protein_zero_five_percent
#print axioms NutritionLabels.dual_column_zero_vs_onehalf
#print axioms NutritionLabels.zero_per_serving_unbounded
#print axioms NutritionLabels.atwater_gap_le
#print axioms NutritionLabels.atwater_gap_13
#print axioms NutritionLabels.ten_calories_zero_macros
#print axioms NutritionLabels.zero_calories_with_macros
#print axioms NutritionLabels.sodium_375_impossible
#print axioms NutritionLabels.vit_pct_one_impossible
#print axioms NutritionLabels.potassium_125_4pct
#print axioms NutritionLabels.potassium_old_dv
