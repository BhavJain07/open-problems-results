import Mathlib

/-!
# Is the building code satisfiable?  Certified conflicts and ambiguities in the
# 2010 ADA Standards for Accessible Design

All lengths are in inches.  Each theorem cites the section(s) of the 2010 Standards it
encodes; the quoted text is in `lean-frontiers/code-sat/data/ada_sections.md`.  The search
that found these statements was done with z3 (`lean-frontiers/code-sat/src/`); this file
re-proves every claim with exact arithmetic (`norm_num`, `linarith`, case splits).

Physical fixture sizes (water-closet bowl, lavatory) are NOT set by the Standards.  Where a
theorem needs one it appears as an explicit hypothesis.
-/

namespace CodeSat

/-! ## Table 404.2.4.1 (maneuvering clearances at manual swinging doors) -/

/-- The seven rows of Table 404.2.4.1. -/
inductive Row
  | frontPull | frontPush | hingePull60 | hingePull54 | hingePush | latchPull | latchPush
  deriving DecidableEq

/-- `true` = push side. -/
def Row.push : Row → Bool
  | .frontPush | .hingePush | .latchPush => true
  | _ => false

/-- Minimum perpendicular dimension; `cl` = closer provided, `lt` = latch provided. -/
def Row.perp (cl lt : Bool) : Row → ℚ
  | .frontPull => 60
  | .frontPush => 48
  | .hingePull60 => 60
  | .hingePull54 => 54
  | .hingePush => if cl && lt then 48 else 42
  | .latchPull => if cl then 54 else 48
  | .latchPush => if cl then 48 else 42

/-- Minimum parallel dimension beyond the latch (or, for `hingePush`, hinge) side. -/
def Row.par (cl lt : Bool) : Row → ℚ
  | .frontPull => 18
  | .frontPush => if cl && lt then 12 else 0
  | .hingePull60 => 36
  | .hingePull54 => 42
  | .hingePush => 22
  | .latchPull => 24
  | .latchPush => 24

/-! ## F1. Ambulatory accessible compartment (604.8.2) -/

/-- Every row, with a closer and a latch, needs at least 12 in beyond the doorway. -/
theorem par_ge_12 (r : Row) : 12 ≤ r.par true true := by
  cases r <;> norm_num [Row.par]

/-- Every row (any hardware) needs at least 42 in perpendicular to the doorway. -/
theorem perp_ge_42 (r : Row) (cl lt : Bool) : 42 ≤ r.perp cl lt := by
  cases r <;> cases cl <;> cases lt <;> norm_num [Row.perp]

/-- 604.8.2.1 (width 35–37), 404.2.3 (clear width 32 min), 604.8.2.2 (self-closing door,
pull "near the latch"), Table 404.2.4.1: a door in the end partition cannot have its interior
maneuvering clearance inside the compartment, whatever row is used. -/
theorem ambulatory_end_door (r : Row) (Wc w : ℚ) (hW : Wc ≤ 37) (hw : 32 ≤ w)
    (hfit : w + r.par true true ≤ Wc) : False := by
  have := par_ge_12 r; linarith

/-- Same compartment, door in a 60-in side partition: the clearance's perpendicular depth
(42 min for every row) exceeds the 37-in maximum width. -/
theorem ambulatory_side_door (r : Row) (cl lt : Bool) (Wc : ℚ) (hW : Wc ≤ 37)
    (hfit : r.perp cl lt ≤ Wc) : False := by
  have := perp_ge_42 r cl lt; linarith

/-- Without the closer-and-latch adders, the only row whose parallel dimension fits in the
≤ 5 in left over by a 32-in door in a ≤ 37-in compartment is "front approach, push". -/
theorem ambulatory_only_front_push (r : Row) (cl lt : Bool) (h : r.par cl lt ≤ 5) :
    r = .frontPush ∧ r.perp cl lt = 48 := by
  cases r <;> cases cl <;> cases lt <;> simp_all [Row.par, Row.perp] <;> norm_num at h

/-- ... and that clearance (48 deep, across the doorway) must clear the water closet, whose
centerline is 17–19 in from a side wall (604.2).  Hence the bowl may project at most
`Dc - 48` in from the rear wall: 12 in for the 60-in minimum depth of 604.8.2.1. -/
theorem ambulatory_wc_projection (Wc Dc o w c a p : ℚ) (hW : Wc ≤ 37) (hw : 32 ≤ w)
    (ho : 0 ≤ o) (hoW : o + w ≤ Wc) (hc1 : 17 ≤ c) (hc2 : c ≤ 19) (ha : 0 ≤ a)
    (hdisj : o + w ≤ c - a ∨ c + a ≤ o ∨ p ≤ Dc - 48) : p ≤ Dc - 48 := by
  rcases hdisj with h | h | h
  · linarith
  · linarith
  · exact h

theorem ambulatory_min_depth (p : ℚ) (hp : p ≤ 60 - 48) : p ≤ 12 := by linarith

/-! ## F2. Wheelchair accessible compartment at its minimum width (604.8.1) -/

/-- 604.8.1.1 (60 wide), 604.8.1.2 (door in the front partition, opening 4 max from the side
wall farthest from the WC, self-closing), 604.2 (WC centerline 16–18), Table 404.2.4.1 push
side with closer and latch (perpendicular ≥ 48, parallel ≥ 12).  `low = true` means the extra
parallel clearance lies on the water-closet side of the doorway.  If the bowl projects more
than `Dc - 48` from the rear wall, no interior clearance exists. -/
theorem wheelchair_front_door (Dc o w c a p P B : ℚ) (low : Bool)
    (hw : 32 ≤ w) (ho : 0 ≤ o) (hoW : o + w ≤ 60) (hedge : 60 - (o + w) ≤ 4)
    (hP : 48 ≤ P) (hB : 12 ≤ B) (hc1 : 16 ≤ c) (hc2 : c ≤ 18) (ha : 0 < a)
    (hp : Dc - 48 < p)
    (t0 t1 : ℚ) (ht0 : t0 = if low then o - B else o) (ht1 : t1 = if low then o + w else o + w + B)
    (hin0 : 0 ≤ t0) (hin1 : t1 ≤ 60)
    (hdisj : t1 ≤ c - a ∨ c + a ≤ t0 ∨ p ≤ Dc - P) : False := by
  cases low <;> simp at ht0 ht1 <;> subst ht0 ht1 <;> rcases hdisj with h | h | h <;> linarith

/-- Door in the side partition farthest from the WC (x = 60), opening 4 max from the front
partition.  Threshold: bowl projection more than `Dc - 44`. -/
theorem wheelchair_side_door (Dc o w c a p P B : ℚ) (low : Bool) (hD : 56 ≤ Dc)
    (hw : 32 ≤ w) (ho : 0 ≤ o) (hoD : o + w ≤ Dc) (hedge : Dc - (o + w) ≤ 4)
    (hP : 48 ≤ P) (hB : 12 ≤ B) (hc1 : 16 ≤ c) (ha : 0 < a)
    (hp : Dc - 44 < p)
    (t0 t1 : ℚ) (ht0 : t0 = if low then o - B else o) (ht1 : t1 = if low then o + w else o + w + B)
    (hin0 : 0 ≤ t0) (hin1 : t1 ≤ Dc)
    (hdisj : c + a ≤ 60 - P ∨ t1 ≤ 0 ∨ p ≤ t0) : False := by
  cases low <;> simp at ht0 ht1 <;> subst ht0 ht1 <;> rcases hdisj with h | h | h <;> linarith

/-- The three push-side rows with closer and latch all have perpendicular ≥ 48 and
parallel ≥ 12, so the two theorems above cover every row. -/
theorem push_rows (r : Row) (h : r.push = true) : 48 ≤ r.perp true true ∧ 12 ≤ r.par true true := by
  cases r <;> simp_all [Row.push, Row.perp, Row.par] <;> norm_num

/-- Instances: floor-mounted WC (59-in compartment): projections above 11 (front door) and
15 (side door) in are infeasible; a real floor-mounted bowl projects about 28 in. -/
example : (59 : ℚ) - 48 = 11 ∧ (59 : ℚ) - 44 = 15 ∧ (56 : ℚ) - 48 = 8 ∧ (56 : ℚ) - 44 = 12 := by
  norm_num

/-! ## F3. Stair bottom handrail extension (505.10.3) vs. handrail height (505.4) -/

/-- Literal reading of 505.4: over the bottom extension the "walking surface" below the rail is
the landing.  At horizontal distance `x` past the last nosing the rail is `h + R - (R/T)x`
above the landing.  If that must stay within 34–38 for every `x ∈ (0, T]`, then (with
504.2 risers 4–7, treads 11 min) the riser must be exactly 4 and the rail exactly 34. -/
theorem stair_extension_range (R T h : ℝ) (hR : 4 ≤ R) (hT : 11 ≤ T) (hh : 34 ≤ h)
    (H : ∀ x, 0 < x → x ≤ T → h + R - R / T * x ≤ 38) : R = 4 ∧ h = 34 := by
  have hTpos : 0 < T := by linarith
  have hRpos : 0 < R := by linarith
  have hhi : h ≤ 38 := by
    have := H T hTpos le_rfl
    rw [div_mul_cancel₀ R (ne_of_gt hTpos)] at this; linarith
  -- h + R ≤ 38: otherwise take x = ε T / (2R) with ε = h + R - 38 ∈ (0, R]
  have key : h + R ≤ 38 := by
    by_contra hc
    have hc : 38 < h + R := not_le.mp hc
    set ε := h + R - 38 with hε
    have hε0 : 0 < ε := by linarith
    have hεR : ε ≤ R := by linarith
    have hx0 : 0 < ε * T / (2 * R) := by positivity
    have hxT : ε * T / (2 * R) ≤ T := by
      rw [div_le_iff₀ (by positivity)]; nlinarith
    have := H _ hx0 hxT
    have e : R / T * (ε * T / (2 * R)) = ε / 2 := by field_simp
    rw [e] at this; linarith
  constructor <;> linarith

/-- The same literal reading with 505.4's "consistent height": the rail height above the
landing would have to be the same at `x = T/2` and `x = T`, forcing `R = 0`, contradicting
504.2 (risers 4 min).  So under this reading no stair complies. -/
theorem stair_extension_consistent (R T h : ℝ) (hR : 4 ≤ R) (hT : 11 ≤ T)
    (H : ∀ x, 0 < x → x ≤ T → h + R - R / T * x = h) : False := by
  have hTpos : 0 < T := by linarith
  have h1 := H (T / 2) (by positivity) (by linarith)
  have e : R / T * (T / 2) = R / 2 := by field_simp
  rw [e] at h1; linarith

/-- Nosing-line reading (Access Board Guide, Figure 505.4(a)): rail height is measured to the
stair's nosing line extended; a 7/11 stair with a 36-in rail complies everywhere. -/
theorem stair_extension_nosing_line : ∀ x : ℚ, 0 ≤ x → x ≤ 11 →
    let rail := 36 + 7 - 7 / 11 * x; let nosingLine := 7 - 7 / 11 * x
    34 ≤ rail - nosingLine ∧ rail - nosingLine ≤ 38 := by
  intro x _ _; simp only; constructor <;> linarith

/-- The two readings disagree on the concrete stair R = 7, T = 11, h = 36: just past the last
nosing (x = 1/10) the rail is 43 - 7/110 > 42.9 in above the landing, over the 38 maximum. -/
theorem stair_witness : (36 : ℚ) + 7 - 7 / 11 * (1 / 10) > 38 := by norm_num

/-! ## F4. Single-user toilet room: may door maneuvering clearance overlap the WC clearance? -/

/-- Axis-parallel rectangle `[x0,x1] × [y0,y1]`. -/
structure Rect where
  x0 : ℚ
  x1 : ℚ
  y0 : ℚ
  y1 : ℚ

def Rect.disj (r s : Rect) : Prop := r.x1 ≤ s.x0 ∨ s.x1 ≤ r.x0 ∨ r.y1 ≤ s.y0 ∨ s.y1 ≤ r.y0

def Rect.inside (r : Rect) (W D : ℚ) : Prop := 0 ≤ r.x0 ∧ r.x1 ≤ W ∧ 0 ≤ r.y0 ∧ r.y1 ≤ D

/-- Under the strict ("expressio unius") reading the door's maneuvering clearance may not
overlap the 60 × 56 WC clearance (604.3.1) anchored in the WC corner.  Any maneuvering
clearance is at least 32 (door) by 42 (Table 404.2.4.1).  Then the DOJ's 2008 "minimum"
7'-0" × 5'-0" plan has no compliant layout, in either orientation, whatever the fixtures. -/
theorem strict_84x60 (M : Rect) (hin : M.inside 84 60)
    (hdim : (32 ≤ M.x1 - M.x0 ∧ 42 ≤ M.y1 - M.y0) ∨ (42 ≤ M.x1 - M.x0 ∧ 32 ≤ M.y1 - M.y0))
    (hd : M.disj ⟨0, 60, 0, 56⟩) : False := by
  obtain ⟨a, b, c, d⟩ := hin
  rcases hdim with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;>
    rcases hd with h | h | h | h <;> simp at h <;> linarith

theorem strict_60x84 (M : Rect) (hin : M.inside 60 84)
    (hdim : (32 ≤ M.x1 - M.x0 ∧ 42 ≤ M.y1 - M.y0) ∨ (42 ≤ M.x1 - M.x0 ∧ 32 ≤ M.y1 - M.y0))
    (hd : M.disj ⟨0, 60, 0, 56⟩) : False := by
  obtain ⟨a, b, c, d⟩ := hin
  rcases hdim with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;>
    rcases hd with h | h | h | h <;> simp at h <;> linarith

/-- Witness layout found by z3 (83 × 60, out-swinging 32-in door, front approach push side,
no closer).  WC centerline 16 in; bowl 14 × 28 (assumption); wall-hung lavatory 20 × 20 on the
right wall (assumption), knee/toe space 20 deep under it. -/
def room : Rect := ⟨0, 83, 0, 60⟩
def wcBowl : Rect := ⟨9, 23, 0, 28⟩
def wcClear : Rect := ⟨0, 60, 0, 56⟩
def lav : Rect := ⟨63, 83, 22, 42⟩
def lavCFS : Rect := ⟨35, 83, 17, 47⟩       -- 48 deep (from the wall) × 30 wide, 305.3
def door : Rect := ⟨31, 63, 60, 60⟩         -- opening in the wall y = 60, 32 clear (404.2.3)
def maneuver : Rect := ⟨31, 63, 12, 60⟩     -- 48 perpendicular, 0 beyond latch (Table 404.2.4.1)
def turnC : ℚ × ℚ := (53, 30)               -- 60-in circle (304.3.1)

/-- Squared distance from a point to a rectangle (exact). -/
def dist2 (p : ℚ × ℚ) (r : Rect) : ℚ :=
  (max (max (r.x0 - p.1) 0) (p.1 - r.x1)) ^ 2 + (max (max (r.y0 - p.2) 0) (p.2 - r.y1)) ^ 2

theorem witness_permissive :
    -- dimensions
    lavCFS.x1 - lavCFS.x0 = 48 ∧ lavCFS.y1 - lavCFS.y0 = 30 ∧
    maneuver.y1 - maneuver.y0 = 48 ∧ maneuver.x1 - maneuver.x0 = door.x1 - door.x0 ∧
    door.x1 - door.x0 = 32 ∧
    -- everything inside the room
    wcClear.inside 83 60 ∧ lav.inside 83 60 ∧ lavCFS.inside 83 60 ∧ maneuver.inside 83 60 ∧
    -- 604.3.2: no other fixture in the WC clearance
    lav.disj wcClear ∧
    -- clear floor space and maneuvering clearance are clear of fixtures (no element may
    -- overlap door maneuvering clearance, Access Board Guide ch. 6)
    lavCFS.disj wcBowl ∧ maneuver.disj wcBowl ∧ maneuver.disj lav ∧
    -- turning circle: inside the room and clear of the WC (lavatory knee/toe space allowed)
    30 ≤ turnC.1 ∧ turnC.1 + 30 ≤ 83 ∧ 30 ≤ turnC.2 ∧ turnC.2 + 30 ≤ 60 ∧
    30 ^ 2 ≤ dist2 turnC wcBowl ∧
    -- lavatory CFS overlaps under the lavatory by 20 ≤ 25 (306.2.2), ≥ 17 (306.2.3)
    lavCFS.x0 = lav.x0 - 28 ∧ lav.x1 - lavCFS.x0 - 48 = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    norm_num [lavCFS, maneuver, door, wcClear, lav, wcBowl, turnC, dist2, Rect.inside, Rect.disj]

/-- ... but the same layout violates the strict reading: the maneuvering clearance overlaps
the WC clearance (and the lavatory clear floor space). -/
theorem witness_strict_fails : ¬ maneuver.disj wcClear ∧ ¬ maneuver.disj lavCFS := by
  constructor <;> norm_num [maneuver, wcClear, lavCFS, Rect.disj]

/-! ## F5. Toilet-paper dispenser above the grab bar (604.7, 609.3, 609.4) — known; sanity check -/

/-- Bar top `g ∈ [33,36]` (609.4); dispenser bottom `b ≥ g + 12` (609.3); outlet `e ≥ b`,
`e ≤ 48` (604.7).  Then `e ∈ [45,48]`, and a 36-in bar forces `e = 48` exactly (the Access
Board Guide states this). -/
theorem dispenser (g b e : ℚ) (hg1 : 33 ≤ g) (hg2 : g ≤ 36) (hb : g + 12 ≤ b) (he : b ≤ e)
    (he2 : e ≤ 48) : 45 ≤ e ∧ (g = 36 → e = 48) := by
  constructor
  · linarith
  · intro h; subst h; linarith

/-! ## F6. Change in level of exactly 1/4 in (303.2 vs 303.3) -/

/-- 303.2: "Changes in level of 1/4 inch high maximum shall be permitted to be vertical."
303.3: "Changes in level between 1/4 inch high minimum and 1/2 inch high maximum shall be
beveled with a slope not steeper than 1:2."  A vertical lip of exactly 1/4 in is in both. -/
theorem quarter_inch_both : ((1 : ℚ) / 4 ≤ 1 / 4) ∧ ((1 : ℚ) / 4 ≤ 1 / 4 ∧ (1 : ℚ) / 4 ≤ 1 / 2) := by
  norm_num

/-! ## F7. Doors in series (404.2.6): "width of doors" = leaf width or clear width? -/

/-- A 36-in leaf with 33 1/2 in clear width, swinging into an 82-in vestibule: complies if the
"width of the door" is the clear width (82 ≥ 48 + 33.5) but not if it is the leaf width
(82 < 48 + 36); physically the swept leaf leaves only 46 in before the second door. -/
theorem doors_in_series :
    (82 : ℚ) ≥ 48 + 67 / 2 ∧ (82 : ℚ) < 48 + 36 ∧ (82 : ℚ) - 36 = 46 := by norm_num

end CodeSat
