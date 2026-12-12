# STATUS_CHECK: prior art on geometric ambiguity of COLREGs navigation lights

Checked on 2026-12-12. Methods: web searches, the arXiv API (sorted by submission date), and
reading the primary documents in `dl/`. "Not found" does not prove that nothing exists.

Not available to me: Cockcroft & Lameijer, *A Guide to the Collision Avoidance Rules* (7th ed.,
2011) and Farwell's *Rules of the Nautical Road*. Paywalled Journal of Navigation papers were seen
only as abstracts. Treat everything below as a best-effort check, not an exhaustive survey.

## Conclusion (honest)

1. **The qualitative facts are known.** Seamen already know that the sidelight and sternlight
   arcs overlap by a few degrees at 22.5° abaft the beam. They also know the 1°–3° forward
   "toe-in" of sidelights.
   - D. Burch (blog, 2020) gives "± 5°" uncertainty for the aft boundary and "as much as 6°"
     for head-on.
   - IACS UI COLREG5 (2018) says the 1° toe-in exists so that others can recognise a head-on
     situation.
   - J. Austin (Professional Mariner, 2008), quoting Cahill and Cairns, warns that "yaw …
     variability on the sidelight's visible arc and range" near the green-sidelight cut-off may
     lead an overtaking OOW "to assume the privilege of a stand-on vessel".
   - Rule 13(c) and Rule 14(c), the doubt clauses, exist precisely because of this.
   - **None of these is new, and I do not claim them.**
2. **No exact formal analysis found.** I found no published exact, tolerance-aware
   characterisation of Part C / Annex I lights as an observation function. In particular I found
   none that:
   - enumerates every light pattern consistent with two rule situations;
   - checks whether the doubt clauses resolve each one;
   - treats the Annex I intensity profile (the 50 % edge allowance) and the Annex I visibility
     formula together.
   No formal-methods COLREGs paper found models Part C or Annex I at all. That literature covers
   temporal logic, constraint programming, ontologies plus ATP, and RL shields.
3. **Candidate new contributions.** These are the parts I did not find anywhere:
   - **(N1) Doubt-rule completeness.** In the binary (visible / may-be-visible) model, every
     overtaking/crossing confusion for a standard power-driven vessel is a pattern that triggers
     Rule 13(c). The rules are "complete" in that model.
   - **(N2) Intensity-range counterexample.** Annex I §8 and §9(a)(ii) together allow a compliant
     sternlight at 50 % of minimum at its sector edge, and a compliant sidelight that spills up
     to 5° past 112.5° at near-full intensity. For an explicit band of ranges, an overtaking
     observer then sees sidelight + masthead and no sternlight. That pattern is exactly a
     crossing pattern and gives no ground for doubt. Austin (2008) describes the hazard in words.
     I found no quantified, regulation-derived witness.
   - **(N3) All-round-white configurations.** These remove the sternlight:
     - International and Inland Rule 23(d): vessels under 12 m;
     - Inland Rule 23(e): Great Lakes all-round white in lieu of the after masthead light and
       sternlight.
     For them the overtaking boundary is signalled *only* by the sidelight cut-off, which may lie
     up to 5° inside the overtaking sector. This holds even in the binary model, with no range
     argument. I found no discussion of this.
   - **(N4) Rule 13(b) is not internally consistent.** Its geometric clause ("more than 22.5°
     abaft her beam") and its visual clause ("only the sternlight … neither of her sidelights")
     are joined by "that is". Under Annex I the two disagree on an exact set of bearings.
   - **(N5) Parameterised masthead "in a line" tolerance.** It uses Annex I §3(a) separations:
     International L/2 up to 100 m, Inland §84.03(a) L/4 up to 50 m, and the 10 m Western-Rivers
     case. The eye-resolution parameter is anchored to the regulation's own figure (Inland Annex
     Note to §84.15(b)(ii): 1.28 m at 1 nm). I found no such computation.
   - **(N6) Small, likely known items.** The Annex I §8 table rounds *down* at 3, 5 and 6 nm
     against its own formula. The Inland-only definition of "practical cut-off" (84.01(c),
     12.5 %) leaves residual light beyond the cut-off angle.
   - **(N7) Collision-course side lemma.** On a constant-bearing, closing course, the sign of
     each vessel's relative bearing of the other is opposite. Hence "see red, give way" in a
     crossing. This is folklore. A short algebraic proof is included for completeness and is not
     claimed as new.

## 1. Maritime practice literature

- **IACS UI COLREG5 (May 2018)**, interpreting Annex I §9(a)(i) (local copy
  `dl/iacs/ui_colreg5.txt`): "would require the full intensity of the side lights to be
  maintained in the forward direction of 1° outside the prescribed sector (one-degree toe-in
  sector) with the practical cut-off between 1° and 3°. This is needed to enable other vessels to
  determine a 'head-on-situation' as per COLREG rule 14." It cites MSC.1/Circ.1427 and
  MSC.1/Circ.1260/Rev.1. **So the forward overlap is intended by the regulator.**
- **D. Burch, "Introduction to Vessel Running Lights"**, blog post of 7 June 2020
  (davidburchnavigation.blogspot.com/2020/06):
  - "a head-on course could vary from reciprocal by as much as 6º";
  - the aft boundary "that separates the crossing and overtaking courses as determined by
    lights" has "an uncertainty of ± 5º".
  These are qualitative and correct in outline. There is no intensity or range analysis.
- **J. Austin, "Danger lurks to starboard II"**, Professional Mariner, 4 Apr 2008. It quotes
  R. A. Cahill and Sir David Cairns and describes the starboard-quarter trap in words. It gives
  no degrees, no Annex I intensities and no ranges.
- **R. A. Cahill, "Hazards of close overtaking"**, J. Navigation 35(2) (1982) 319–324. Only the
  abstract was seen. It concerns Rule 13(b)–(d) and close-quarters overtaking.
- **Cockcroft & Lameijer.** I could not access it. It very probably discusses the Rule 13(c)
  doubt in this sector and the yaw problem. I assume the qualitative points are in it.
- **Huang, Zheng, Wang, Wu, Tian, Tian**, "Nighttime Encounter Situation Recognition for Unmanned
  Surface Vessels Based on Images of Vessel Navigation Lights", JMSE 14(8):761 (21 Apr 2026),
  doi:10.3390/jmse14080761. It uses idealised arcs with no Annex I tolerances, and its thresholds
  are numerical. It reports that "all the recognition errors are found to belong to image frames
  near the decision boundaries" and appeals to the doubt principle. **This is the closest
  technical neighbour.** It is empirical, not exact, and it does not consider tolerances or
  intensity.

## 2. Formal COLREGs work (crowded for rule logic, empty for lights)

- Krasowski & Althoff, MTL formalisation (IV 2021, TUM mediaTUM 1613345). Its follow-up is
  arXiv:2402.08502 (provably rule-compliant RL), reused in arXiv:2510.06970.
- Torben et al. (2023), STL for automated testing. ESREL-SRA-E2025 P0393 gives STL for Rules 2,
  6, 8, 13–17.
- DLR, "Formal Specification of COLREG Steering and Sailing" (elib 226568).
- Constraint-programming verification of COLREG safety (Åbo Akademi).
- "'Rules of the Road' Navigation with Logic, Theorem Proving and a Large Ontology" (Springer
  chapter 978-3-032-28466-2_6, 2026). It is paywalled and only the abstract was seen: typed FOL
  plus ATP for decision support. I could not confirm whether it models lights. The abstract
  speaks of navigation decisions, not light geometry.
- **I found no Isabelle/HOL, Coq or Lean formalisation of COLREGs.** All the above model the
  situation from *known* kinematics, such as AIS or ground truth. None models the night-time
  observation channel (Part C / Annex I).
- arXiv API, abstracts matching COLREG*/"encounter situation"/"maritime collision", sorted by
  date: the newest relevant item is 2608.08281 (Aug 2026, LLM situational understanding).
  - Nothing in the last 30 days (12 Nov – 12 Dec 2026) concerns lights.
  - arXiv 2611.31925 (24 Nov 2026) is unrelated (human-robot teaming).

## 3. Accident reports

- **MAIB 7/2018** (*Huayang Endeavour* / *Seafrontier*, 1 July 2017, night, Dover Strait),
  `dl/maib0718/report.txt`:
  - "The stern light and the red sidelight were visible alternately", said of *Donau Express
    II*, a third vessel. This is an empirical instance of the 107.5°–117.5° band, with yaw.
  - In the collision itself, both vessels disagreed about the overtaking arrangement.
- **MAIB, *Hyundai Dominion* / *Sky Hope*** (21 June 2004, 0738, daylight). *Sky Hope* judged
  *Hyundai Dominion* to be overtaking; *Hyundai Dominion* judged herself a stand-on crossing
  vessel. This is the classic overtaking/crossing disagreement, but in daylight, not lights.
- NTSB: I did not find a report that attributes a collision to sector-edge light confusion
  specifically. My search of NTSB was shallow.

## 4. Official texts used (all free, official)

- **International.** COLREGs 1972 as amended, through the USCG *Navigation Rules and
  Regulations Handbook* (NAVCEN, corrected 12 Aug 2024; `dl/navcen/handbook.pdf`). It reproduces
  the International Rules and Annex I verbatim alongside the Inland Rules. IMO does not publish a
  free consolidated text.
- **Inland.** 33 CFR Part 83 (Rules) and Part 84 (Annex I) from the eCFR versioner API, point
  in time 2026-12-01 (`dl/ecfr/part83.xml`, `part84.xml`).

## Positioning

The work is written up as **an exact, machine-checked map of an already suspected ambiguity**.
The novelty claims are limited to N1–N5: a formal completeness result for the doubt clauses in the
binary model, a regulation-derived counterexample to that completeness once intensities and
range are modelled, the all-round-white configurations, the internal inconsistency of Rule 13(b),
and the parameterised in-line result.
