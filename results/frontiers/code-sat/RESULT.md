# Is the building code satisfiable? Results (2010 ADA Standards)

Date: 2026-12-12. Units are inches.

**Where things are**
- Code: `src/` (z3 5.5, run with `.venv/bin/python`).
- Data and logs: `data/`.
- Quoted provisions: `data/ada_sections.md`.
- Drawings: `figs/*.svg`.
- Lean: `formal/Formal/CodeSat/ADA.lean`. It has 22 theorems, no `sorry`, and checks cleanly with `lake env lean`.
- Paper: `paper/main.tex` and `paper/main.pdf`.

**Physical assumptions.** Fixture sizes are not set by the Standards. Where a result needs one, it says so:
- WC bowl 14 in wide, projecting 28 in (floor-mounted) or 24 in (wall-hung) from the rear wall;
- wall-hung lavatory 20 × 20 in, with compliant knee and toe space under its full depth.

**How to read the status labels**
- **Known**: the Access Board Guide or ICC A117.1 already says it.
- **Known by implication**: another standard added an exception, but nobody published the analysis.
- **New**: we found nothing in print (see STATUS_CHECK.md).

## Findings

### F1. Ambulatory accessible compartment: unsatisfiable as written (§604.8.2, §404.2.4.1)

The provisions involved:
- §604.8.2.2: compartment doors "shall comply with 404".
- §404.2.4 requires maneuvering clearance on both sides of the door.
- The Access Board Guide confirms this for ambulatory compartments: "All other applicable door criteria, including maneuvering clearances, must be met".
- §604.8.2.1 caps the width at 37 in.
- The door is self-closing and has a latch (§604.8.2.2: "near the latch").

Under these provisions:
- **Door in the end partition.** Every row of Table 404.2.4.1 needs at least 12 in beyond the door opening. With a 32-in opening that is 44 in, more than the 37-in maximum. Lean: `ambulatory_end_door`.
- **Door in a side partition.** Every row needs at least 42 in perpendicular to the door, more than 37 in. Lean: `ambulatory_side_door`.
- So **no compartment of any depth complies**, for every door position, hinge side and swing direction (z3: 0 feasible configurations).

The Guide's rescue is that gravity and spring hinges are "not closers", which removes the +12. Even then:
- the only row that fits is front approach, push side: 48 in deep across the doorway (Lean: `ambulatory_only_front_push`);
- that clearance must clear the WC (centerline 17–19 in);
- so the bowl may project at most depth − 48 (Lean: `ambulatory_wc_projection`);
- at the **60-in minimum depth** of §604.8.2.1 and Figure 604.8.2, that is a 12-in bowl, and no real WC is that short.

**Status:** known by implication. ICC A117.1-2017 §604.10.3 Exc. 2 exempts the interior of ambulatory compartments from §404, and the 2010 ADA has no such exception. I found no published proof of unsatisfiability, and no note that the Guide's own reading still fails at 60 in.

**Practical relevance: real.**
- Ambulatory compartments are mandatory under §213.3.1 wherever there are 6 or more compartments, or 6 or more water closets plus urinals.
- The 2010 ADA text, which is the federal standard, cannot be met literally.

Drawing: `figs/f1_ambulatory.svg`.

### F2. Minimum wheelchair compartment with a closer and latch (§604.8.1, §404.2.4.1)

Setup: a 60 × 59 compartment (floor-mounted WC) or 60 × 56 (wall-hung). The door is in the front partition within 4 in of the far wall, or in the far side wall within 4 in of the front partition. At the minimum size the door must swing out, so the inside is the push side. Every push row needs ≥ 48 perpendicular and ≥ 12 beyond the opening.

Result: **no interior clearance exists** once the WC bowl projects more than:
- Dc − 48 (11 in at 59, 8 in at 56) with a front-partition door (Lean: `wheelchair_front_door`);
- Dc − 44 (15 in at 59, 12 in at 56) with a side door (Lean: `wheelchair_side_door`).

This holds for every WC width a > 0 and every row (Lean: `push_rows`).

Without the closer/latch adder (gravity hinges, per the Guide), front approach push side does fit at 60 × 59. So the verdict on the standard figure-604.8.1.2 compartment depends on whether its self-closing hinge counts as a "closer".

With a true closer, the smallest compartment that complies literally (z3, floor-mounted WC 28 × 15) is **68 × 59**: 4012 in² against 3540 in², or +13%.

**Status:** new in this form. It is defused in practice by the Guide's hinge interpretation. Drawing: `figs/f2_wheelchair.svg`.

### F3. Stair bottom handrail extension (§505.10.3 vs §505.4, §504.2)

§505.10.3 says the bottom extension runs "at the slope of the stair flight" for one tread depth beyond the last riser nosing. §505.4 says the rail is 34–38 in "vertically above walking surfaces, stair nosings, and ramp surfaces", at a "consistent height".

Over the extension, the walking surface directly below is the landing. A distance x past the last nosing, the rail stands h + R − (R/T)x above the landing.

**Literal reading** (height measured above the landing):
- The 34–38 range forces R = 4 and h = 34 exactly (Lean: `stair_extension_range`). §104.1.1 allows no tolerance on a min–max range.
- "Consistent height" forces R = 0, contradicting §504.2's 4-in minimum riser. So **no stair complies** (Lean: `stair_extension_consistent`).

**Nosing-line reading** (Guide Figure 505.4(a): "above nosing"): every stair is fine (Lean: `stair_extension_nosing_line`).

Concrete witness: R = 7, T = 11, h = 36 gives a rail 42.9 in above the landing just past the nosing (Lean: `stair_witness`).

**Status:** new, as far as I found. **Practical relevance: artificial.** Everyone uses the nosing-line reading, but the text itself does not say so, and §104.3 makes figures informational only. Drawing: `figs/f3_stair.svg`.

### F4. Single-user toilet room: may door maneuvering clearance overlap the WC clearance? (§603.2.2, §604.3.2, §404.2.4)

The text does not say. §603.2.2 and §604.3.2 list what may overlap, and door maneuvering clearance is in neither list. Advisory 604.3.2 forbids only the WC *fixture* inside the clearance. The Guide, ch. 3, allows clear floor spaces to overlap door clearances. That gives two readings:
- **perm**: overlap allowed;
- **strict**: expressio unius, no overlap.

Smallest rectangular room for each reading (z3 exact search over integer room sizes). Setup: 60-in circular turning space, out-swinging 32-in door, WC centerline 16/17/18, fixture assumptions above. Floor-mounted and wall-hung WCs give the same numbers.

| reading | no closer | closer + latch (latch required by §213.2.1) |
|---|---|---|
| perm | 83 × 60 = 34.6 ft² | 87 × 60 = 36.3 ft² |
| strict | 62 × 104 = 44.8 ft² | 74 × 104 = 53.4 ft² |

So the reading changes the legal minimum room by **+30% (no closer) or +47% (closer)**.

**DOJ 2008 "minimum" Plan 1B** (7'0" × 5'0", out-swing):
- It complies only under perm, and only without a closer (z3, both WC sizes).
- Under strict it is impossible in either orientation, **for any fixtures at all**. Any maneuvering clearance is at least 32 × 42 and cannot fit outside the 60 × 56 WC clearance (Lean: `strict_84x60`, `strict_60x84`).

**Plan 2B** (7'0" × 6'6", in-swing under §603.2.3 Exc. 2): z3 finds it compliant under perm and non-compliant under strict.

Concrete witness for the disagreement (83 × 60; Lean: `witness_permissive`, `witness_strict_fails`):
- WC at x ∈ [9, 23], with clearance [0, 60] × [0, 56];
- lavatory on the right wall;
- door in the front wall at x ∈ [31, 63], push-side clearance [31, 63] × [12, 60];
- turning circle centred at (53, 30).

**Status:** new as a quantified, machine-checked statement. The ambiguity itself is a known gray area, and the Guide leans toward perm. **Practical relevance: real.** The DOJ's own minimum plans, and the market's 5'×7' rooms, depend silently on the permissive reading. Drawings: `figs/f4_room_permissive.svg`, `figs/f4_room_strict.svg`.

### F5. Toilet-paper dispenser above the side grab bar (§604.7, §609.3, §609.4)

The outlet must lie in [45, 48], and a 36-in bar forces exactly 48 (Lean: `dispenser`). **Status: known** (the Guide says the same). This is a sanity check.

### F6. Change in level of exactly 1/4 in (§303.2 vs §303.3)

A vertical 1/4-in lip is "permitted to be vertical" under §303.2 but "shall be beveled" under §303.3. The verdict depends on which provision governs at the boundary (Lean: `quarter_inch_both`). **Status:** new, but trivial; tolerances make it moot.

### F7. Doors in series (§404.2.6): "width of doors" means leaf width or clear width?

Example: a 36-in leaf with 33.5-in clear width, in an 82-in vestibule.
- Clear-width reading: it complies (82 ≥ 48 + 33.5).
- Leaf-width reading: it does not (82 < 48 + 36).
- Physically, the swinging leaf leaves only 46 in before the second door.

Lean: `doors_in_series`. **Status:** open in the guidance I found. **Practical relevance: small.**

## Examined, no conflict found (not machine-checked)

- §405 ramps with §505 handrails: landings, change-of-direction 60 × 60, extensions, and the §405.7.5 door overlap. These are mutually consistent; the switchback minimum footprint follows by formula.
- §604.5.1: 12 + 42 = 54 exactly, so it is consistent.
- §306.3.3/§306.3.4: the knee-clearance taper is exactly consistent, 11 − 18/6 = 8.

## Limitations

- **Turning space.** Only the circular turning space was searched. A T-shaped space (§304.3.2) could shrink the rooms in F4, so those minima are upper bounds over T-turn designs, and exact only for circle designs under the fixture assumptions.
- **F4 strict-reading infeasibility.** Proved in Lean only for 84 × 60 and 60 × 84. The other minimality claims are z3 results.
- **In-swing minimum-room search** was not completed: nonlinear door arcs were too slow. Only the DOJ sizes were checked.
- **Secondary codes** (HUD FHAG, A117.1, state codes) were not formalised; we only record divergences.
- **Searches were web-only.** Several prior-art items are from memory (marked in STATUS_CHECK.md).
