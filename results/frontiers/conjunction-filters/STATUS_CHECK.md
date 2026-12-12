# Novelty check: are the standard conjunction pre-filters sound?

Date: 2026-12-11/12. Method: a web literature and GitHub search (delegated search plus my own spot checks of the two closest repositories via `gh api`).

## What is already known

### Filter definitions
- **Hoots, Crawford & Roehrich (1984), Celest. Mech. 33.** Defines three filters:
  - Apogee/perigee: let q be the larger of the two perigee radii and Q the smaller of the two apogee radii; reject the pair if q − Q > D.
  - Orbit path: the minimum distance between the two orbits, seeded at the relative nodes.
  - Time filter: node-crossing windows.
  - HCR projected apogee and perigee over the window using ṅ.
- **Smart sieve** (Alarcón-Rodríguez, Martínez-Fadrique & Klinkrad 2004; ESA CRASS / GMV CLOSEAP): sieves on distance and velocity.

### Known false negatives (not certified)
- **Woodburn, Coppola & Stoner (2009), AAS 09-372.** Two real TLE pairs on the Feb 2009 catalog that the filters wrongly reject at a 5 km threshold:
  - 17191/26281: apogee/perigee filter fed with osculating elements.
  - 00130/10730: orbit-path filter.
  - They recommend "approximately 30 km per satellite" as a pad and warn that failures remain possible. STK CAT/AdvCAT uses 30 km pads by default.
- **Alfano & Finkleman (2014), Acta Astronautica 99.** Empirical operating-characteristic study on 8 catalogs, 3-day spans.
  - Chosen pads: 20 km (apogee/perigee) and 20 km (time).
  - The orbit-path filter was never fully safe at large thresholds.
- **Rivero, Bombardelli & Vazquez (arXiv 2309.02379, 2023–24), "Space Occupancy" filter.** The apogee/perigee filter needs a buffer above ~6–11 km against numerical truth. Their own filter's radial bounds come from first-order frozen-orbit theory, with no guarantee claimed.
- **Srinivas et al. (arXiv 2610.11645, Oct 2026).** SGP4 envelope sampled every 30 min, plus a fixed 5 km apsis pad. No guarantee.
- **MDPI Aerospace 10:543 (2023).** Smart-sieve misses at a 1-minute step.

### Closest prior or concurrent work (both on GitHub, both very recent)
- **`exaspec/leanexe`, `Demos/Screening`, Lean 4, pushed 2026-12-10.**
  - Proves the apogee/perigee filter, a branch-and-bound orbit-path filter and time isolation sound for **Kepler** orbits, with a caller-supplied pad P.
  - Its README states: "no theorem bounds the distance of an SGP4 trajectory or a true orbit from its Kepler trajectory". SGP4 is listed as a later iteration.
  - It also has a Lean interval enclosure of near-Earth SGP4 (`Demos/Sgp4`, `sgp4Box_sound`), not connected to the filters.
- **`Kyrtap1309/keepout`, Python, created 2026-11-27.**
  - `_sgp4_radius.py` derives closed-form bounds on SGP4's radius from SGP4's own equations: the drag polynomial, the J3 `aycof` term and the J2 short-period radius term.
  - Validated empirically only; nothing is proved. Floating-point effects are handled by a 1e-9 relative widening.
  - Its docstring reports, uncertified, that 186 of 267 SOCRATES approaches would be dropped by an unpadded Kepler path filter.

## What is NOT found anywhere (the gap this project fills)
1. **A machine-checked (Lean) bound on how far SGP4's radius can leave the filter's radius band**, quantified over *all* angle values. Because of that quantifier, the bound is independent of the Kepler solver, and it yields a **provably sound apogee/perigee filter for SGP4** with no empirical pad. Proving this is exactly the gap `leanexe` names. `keepout` contains the same algebra, but unproved.
2. **Interval-certified real-catalog counterexamples** against named, published pad values: 5 km (Srinivas), 20 km (Alfano–Finkleman) and 30 km (Woodburn / STK default). Each certificate pairs:
   - a rigorous interval enclosure of the SGP4 miss distance (< 5 km);
   - an exact or interval proof that the filter rejects the pair.
   Woodburn's 2009 examples are sampled, on a 2009 catalog, and are not checked against these pads.
3. **A Lean proof that the pad δ₁+δ₂ is exactly sharp.** No smaller pad is sound for the bounded-radial-perturbation model.
4. **A demonstration that the proved-sound filter prunes more pairs than the unsound 20/30 km-padded classical filter** on today's catalog.

## Verdict and pivot
- That the filters miss real conjunctions without pads is known. Novelty for that claim alone: about 5%.
- The closed-form SGP4 radius envelope as an idea is in `keepout`, unproved and unpublished. Novelty: about 25%.
- Novel here, about 60–70%:
  - the Lean-proved SGP4 envelope, the resulting sound filter, and the sharpness proof;
  - certified counterexamples beating each published pad on the 2026 catalog;
  - the finding that the sound filter is *more* selective than the padded unsound one.
- Race risk is high: `leanexe` lists exactly this as its next iteration.

Pivot taken: the "are filters sound?" question is only partly open. I focused on:
- (a) the proved SGP4 apogee/perigee envelope and the sound filter;
- (b) certified counterexamples showing that every published fixed pad is unsound for SGP4 on the current catalog.

The orbit-path filter is surveyed, with certified counterexamples where obtained. The time filter is out of scope; see RESULT.md.
