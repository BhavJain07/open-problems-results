# RESULT: are the COLREGs navigation lights geometrically unambiguous?

Run on 2026-12-12.

**Sources.** International COLREGs and Annex I as reproduced in the USCG Navigation Rules
Handbook (NAVCEN, corrected 12 Aug 2024). US Inland Rules from 33 CFR 83 and Inland Annex I from
33 CFR 84 (eCFR, 2026-12-01). Local copies are in `dl/`.

**Code.** Python standard library only:

- `src/sectors.py`: exact Fraction sector model → `work/sectors.txt`;
- `src/intensity.py`: Annex I §8 range model → `work/intensity.txt`;
- `src/inline.py`: masthead geometry and parallax → `work/inline.txt`.

**Lean.** `lean/Formal/COLREGs/{Sectors,Roles,Intensity,Masthead}.lean`
contain 42 theorems/lemmas with no `sorry`. Each file was checked on its own with
`lake env lean`.

**Prior art.** See `STATUS_CHECK.md`. The *existence* of a few degrees of overlap at both sector
boundaries is known to seamen (Burch: ±5° aft and up to 6° head-on; IACS UI COLREG5: the 1°
toe-in; Austin 2008: the starboard-quarter trap, described in words). What is new here is the
exact map, the completeness/incompleteness results for the doubt clauses, and the two
counterexample families below.

## Answer in one paragraph

In the plain on/off sector model with the Annex I tolerances, the lights are **not** unambiguous.
There are exactly two ambiguity zones on each side:

- a 2° forward band, part of the 6°-wide zone in which both sidelights may show;
- a 10° band around 22.5° abaft the beam (107.5°–117.5°).

For a power-driven vessel lit under Rule 23(a), **every** overtaking/crossing confusion shows the
sternlight. Rule 13(c) therefore always resolves it, and on the safe side. The price is a 5° band
in which a stand-on crossing vessel must instead give way. This is a positive, machine-checked
result.

Two things break it:

1. **Rule 23(d) and Inland 23(e) vessels.** These are vessels under 12 m with an all-round white
   light, and Great Lakes vessels with an all-round white light in lieu of the sternlight. They
   have no sternlight, so up to 5° of each overtaking quarter shows exactly the pattern of an
   ordinary crossing. Both vessels may then stand on. No lights-only reading can be both safe and
   useful.
2. **The Annex I intensity profile, even for standard vessels.** A compliant sternlight may be at
   50 % of its minimum at its sector edge, while a compliant sidelight may spill past 112.5° at
   full strength. At ranges of about 2.3–3.0 nm for a ≥ 50 m ship with *minimum* lights, an
   overtaking observer then sees masthead lights + green and no sternlight. Nothing signals
   doubt, so Rule 13(c) is never engaged.

## Findings, strongest first

### F1. Without a sternlight there is a genuinely unresolved overtaking band (binary model, Lean)

Affected configurations:

- International Rule 23(d)(i) and Inland 23(d): power-driven vessels under 12 m, all-round white
  light + sidelights;
- Inland Rule 23(e): Great Lakes, all-round white light in lieu of the after masthead light **and**
  the sternlight.

For every bearing θ' in (112.5°, 117.5°), which is overtaking, and every bearing θ in [3°, 112.5°],
which is a crossing in which the observer on the starboard side is stand-on, there is a compliant
lantern that shows the identical pattern (`Sectors.noStern_same_pattern`):

- white + green for 23(d);
- masthead + white + green for 23(e).

Consequences:

- **The plain reading is unsafe.** "Green only ⇒ crossing, I stand on" fails at 115°
  (`ar12_naive_unsafe`, `gl_naive_unsafe`). The observer stands on. The target knows by bearing
  that it is being overtaken, so it also stands on (Rule 17(a)(i)). The required actions are
  opposite, and no doubt is signalled.
- **Any safe policy is useless here.** Every lights-only policy that never lets an overtaking
  vessel stand on must give way against such a vessel at every bearing in [3°, 112.5°]
  (`noStern_safe_policy_never_stands`). That is 109.5° of the 112.5° green arc. Exact Python
  enumeration (`work/sectors.txt`) gives a forced-give-way arc of 111.5° once the 1°–3° toe-in
  cells are included.
- **The unsafe band.** It lies only on the green side and is up to 5° wide per vessel
  (`work/sectors.txt`, "UNSAFE 5 deg"). On the red side both readings say "give way", which is
  benign.
- **The visual clause of Rule 13(b) can never hold.** "Only the sternlight … neither of her
  sidelights" requires a sternlight, so for these vessels it is never met
  (`rule13b_visual_never`).
- **Real-world relevance.** Vessels under 12 m are the most numerous powered craft, and the
  Great Lakes option is open to every power-driven vessel there, lake freighters included. I did
  not survey how widely it is used. The danger case is a faster vessel coming up on
  the starboard quarter, which is exactly Austin's "danger lurks to starboard" scenario.

### F2. The 50 % edge allowance defeats Rule 13(c) for standard vessels (intensity model, Lean witness)

The Annex I §8 visibility criterion is used: visible iff I ≥ 0.686·D²·(5/4)^D cd.

**Witness for a vessel ≥ 50 m** (`Intensity.witness_50m`):

- the lights are piecewise linear: side/stern 13 cd (minimum 12), masthead 100 cd (minimum 94);
- they meet §9(a)(ii) exactly, as formalised (`sideP_compliant`, `sternP_compliant`);
- from 112.6° at 3 nm the observer sees masthead + green (12.74 cd ≥ 12.0586 cd) and **no
  sternlight** (6.63 cd);
- that is the same pattern as from 60°.

**Witness for a vessel of 12–50 m** with *table-minimum* 4.3 cd lights, at exactly its Rule 22
range of 2 nm, from 112.51° (`witness_12_50m`).

**Range windows with minimum-intensity lights** (`work/intensity.txt`; the bisection is not
machine-checked):

| Vessel | Window | Width |
|---|---|---|
| ≥ 50 m | 2.29–2.99 nm | 0.70 nm |
| 12–50 m | 1.50–2.00 nm | 0.50 nm |
| < 12 m (minimum lights) | empty | — |

For vessels under 12 m the window is empty with minimum lights, but opens beyond 1.50 nm for any
sidelight brighter than 2.15 cd.

**Width of the unsafe θ-band** for a ≥ 50 m ship with linear profiles:

| Sidelight intensity | 2.5 nm | 2.75 nm | 3 nm | 4 nm |
|---|---|---|---|---|
| Minimum (12 cd) | 1.24° | 1.01° | — | — |
| 50 cd | — | — | 3.79° | 2.32° |

The 50 cd sidelight is compliant, because Annex I sets no maximum intensity. These ranges are
exactly where crossing/overtaking judgements are made; Austin's case had first sighting at about
3 nm.

**The 50 % allowance is the cause.** If the sternlight kept its full minimum up to its limit, it
would be seen wherever its minimum reaches (`full_edge_restores_doubt`).

**The reverse error is only conservative.** A crossing observer in (107.5°, 112.5°] may see
sternlight and no sidelight. It then gives way, which is safe.

### F3. Positive result: for Rule 23(a) vessels the doubt clause is complete in the binary model (Lean)

- **Overtaking always shows the sternlight.** In the overtaking sector every compliant lantern
  shows the sternlight (`stern_in_overtaking`). So "sternlight seen ⇒ overtaking/doubt ⇒ give
  way" is never unsafe (`std_policy_safe`).
- **The price is exactly (107.5°, 112.5°].** In this band a compliant sternlight may be seen by a
  stand-on crossing vessel, which then gives way (`std_conservative_exact`). On [3°, 107.5°] the
  pattern is the plain crossing pattern for every lantern (`std_crossing_exact`).
- **Doubt band.** In (112.5°, 117.5°) both the sidelight and the sternlight may be seen
  (`std_doubt_band`). At 117.5° and beyond the sidelight is dark (`green_dark_beyond`).
- **Same for pushed tows.** International 24(c) and Inland 24(c)+(f) give the same structure. The
  Inland towing lights have the sternlight arc. The special flashing light (arc 180°–225°) adds no
  ambiguity (Python).

### F4. Rule 13(b) is internally inconsistent under Annex I (Lean)

The geometric clause ("more than 22.5° abaft her beam") and the visual clause ("only the
sternlight … neither of her sidelights") are joined by "that is". They disagree:

- at 115° a compliant green sidelight is visible (`rule13b_clauses_disagree`);
- in the intensity model, the converse also occurs in (107.5°, 112.5°].

Rule 13(c) is what repairs this for standard vessels.

### F5. Head-on band: ambiguous but benign (Lean)

Both sidelights are certain for |θ| < 1° (`headon_band_certain`). They are possible for
1° ≤ |θ| < 3° (`headon_band_maybe`). The far sidelight is dark from 3° (`red_dark_beyond`).

The crossing/head-on readings in this band are compatible:

- by the side lemma (`Roles.side_opposite`), on a collision course O is on T's starboard side iff
  T is on O's port side;
- a lights-based observer on the port half never stands on (`port_never_stand`);
- so two lights-based observers never both stand on (`never_both_stand_by_lights`);
- and nobody is told to turn to port.

Rule 14(c) covers the rest. **Classification: benign.**

### F6. Masthead lights "in a line": parameterised result (Lean identity, Python table)

**Model.** The exact subtended angle satisfies

> sin α = s|sin θ| / √(R² + s² + 2Rs cos θ)

(`cross_identity`). "In a line" is taken to mean α ≤ ε, a stated assumption. Two values of ε are
used:

- ε = 1′;
- ε_reg = 1.28 m / 1852 m = 2.38′. This is the regulation's own "appear as one light" figure,
  from the Inland Annex Note to 84.15(b)(ii).

**Half-width θ\* of the in-line cone, using ε_reg:**

| Separation s | 1 nm | 3 nm | 6 nm |
|---|---|---|---|
| International ≥ 200 m ship (s = 100 m) | 0.77° | 2.24° | 4.44° |
| International 50 m (s = 25 m) | 2.97° | 8.9° | 17.9° |
| Inland 50 m (s = L/4 = 12.5 m) | 5.9° | 17.9° | **37.9°** |
| Inland Western Rivers 50–60 m (s = 10 m) | 7.4° | 22.6° | 50.2° |

With ε = 1′ divide roughly by 2.4 (`work/inline.txt`).

**Inland vs International.** The criterion depends only on R/s (`inline_scale`). Inland's minimum
separation (L/4, cap 50 m) at range R is therefore International's (L/2, cap 100 m) at 2R. The
in-line cone roughly doubles under Inland rules.

**Lean witnesses** (rational coordinates):

- a 50 m Inland vessel 36.87° off her bow at 6.0 nm is "in a line" (`inland50_inline_37deg`);
- a 200 m International ship 1.15° off at 1 nm is not (`intl200_not_inline`).

**Meaning.** Under Rule 14(b)'s "and/or", head-on may be deemed from masthead alignment alone far
outside the sidelight band. By F5 the consequences are benign (alter to starboard), but the
criterion carries almost no heading information at range for small separations.

### F7. Minor items (honest: small or likely known)

- **Rounding of the Annex I §8(b) table.** The table rounds 3, 5 and 6 nm *down* (12 < 12.0586;
  52 < 52.34; 94 < 94.21 cd; `table_vs_formula`). A light at exactly the tabulated minimum reaches
  2.994 / 4.990 / 5.996 nm. This is trivial in practice.
- **Inland practical cut-off.** Inland 84.01(c) defines "practical cut-off" (vessels ≥ 20 m) as
  12.5 % of the minimum intensity. International Annex I does not define it. Under the Inland
  definition a ≥ 50 m sidelight may remain visible up to 1.28 nm beyond its 5° cut-off angle, and
  the Annex is silent on intensity further round. This matters only for no-sternlight vessels
  (F1). For standard vessels the sternlight is then also visible, so Rule 13(c) applies.
- **Parallax** (Python only, not Lean). Sector limits are per lantern, so separated lights see
  the observer at different bearings.
  - Dead ahead, a ship of beam B shows *neither* sidelight inside R = (B/2)/tan c. For a ULCV
    (B = 61.5 m) that is 0.32 nm guaranteed and 0.95 nm possible.
  - At the aft boundary a sidelight 250 m forward of the sternlight sees a 1 nm observer 6.8°
    further aft. This opens a dark gap rather than an overlap, which is conservative (no aspect
    ⇒ doubt).
  - The reference point for "22.5° abaft her beam" is undefined for long ships at close range.
- **Blind sectors.** International all-round lights may have blind sectors of up to 6° (Annex I
  §9(b)(i)). Inland exempts the 23(e) Great Lakes light. A < 12 m vessel's single all-round light
  may therefore be invisible from a 6° sector anywhere, including dead astern.
- **Yaw.** Yaw of amplitude ψ widens every band by ψ on each side. MAIB 7/2018 records "the stern
  light and the red sidelight were visible alternately".

## Classification table (starboard half; port is the mirror with green and red swapped)

| Region (θ from target's bow) | Patterns in conflict | Standard 23(a) | 23(d) / Inland 23(e) | Class |
|---|---|---|---|---|
| 0 ≤ θ < 1 | both sidelights certain | head-on | head-on | deemed head-on (14(b)) |
| 1 ≤ θ < 3 | both / green only | head-on or stand-on | same | **benign** (14(c); compatible) |
| 107.5 < θ ≤ 112.5 | sternlight may show | give way although stand-on | — | **resolved by 13(c)**, conservative |
| 112.5 < θ < 117.5 | green may show | sternlight always shows ⇒ 13(c) | white + green = crossing pattern | std: **resolved by 13(c)**; no-stern: **UNSAFE, opposite actions** |
| 112.5 < θ < ~117, D ≈ 2.3–3 nm (≥ 50 m) | stern below threshold | green, no sternlight | — | **UNSAFE** (intensity model) |
| red side, all bands | — | give way under both readings | same | benign |

## Limitations

- **Binary visibility is an idealisation.** Colour recognition, background lights, atmospheric
  K ≠ 0.8 and observer acuity are not modelled. The intensity layer uses the Annex's own
  threshold model only.
- **"Nearly ahead / nearly reciprocal" (Rule 14) is undefined in the Rules.** Head-on is therefore
  treated through what the lights show.
- **The target's knowledge of θ is idealised.** The target is assumed to know θ from its own
  bearing. Bearing error adds a band of the same width.
- **The coordination failure in F1 and F2 is a lights-only result.** Radar/ARPA or AIS course
  data resolve it, and good seamanship (Rules 7, 8, 13(c) applied on *any* uncertainty) is the
  real-world mitigation. The finding is that the light signal alone does not trigger the doubt
  clause in these cases.
- **Cockcroft & Lameijer could not be consulted.** Its commentary may already state F1 or F2
  qualitatively.
