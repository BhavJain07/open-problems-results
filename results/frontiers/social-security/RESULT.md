# Does SSA compute benefits exactly as the statute says? Results (2026-12-12)

**Short answer.** Almost everywhere, yes. Thousands of published numbers recompute exactly from the
statute. There are two systematic departures, both written into SSA's own regulations, plus a handful of
table errors in the operations manual (POMS):

1. **COLA rounding (regulation vs. statute; arguably a statutory ambiguity).** 42 U.S.C. 415(i)(1)(G)
   defines the quarterly CPI as the *arithmetical mean* of the three monthly CPIs. 20 CFR 404.275(a) rounds
   that mean to the published precision (0.1 index point until 2007) before the ratio is taken. Over all 52
   COLA determinations from 1975 to 2026, the regulation's procedure reproduces every published COLA
   (Lean: `regulation_reproduces_all_published`). The exact mean gives a different COLA in exactly five
   years (Lean: `statute_differs_exactly`):

   | COLA | published | exact mean | direction for beneficiaries |
   |---|---|---|---|
   | June 1977 | 5.9 % | 5.8 % | overpaid (+0.1) |
   | Dec 1985 | 3.1 % | 3.2 % | underpaid (−0.1) (1967=100 index, the only one that existed in 1985) |
   | Dec 1990 | 5.4 % | 5.3 % | overpaid (+0.1) |
   | **Dec 1998** | **1.3 %** | **1.4 %** | **underpaid (−0.1); never remedied** |
   | Dec 1999 | 2.4 % | 2.5 % | underpaid; remedied in July 2001 for an unrelated reason (a BLS CPI software error), RS 00601.122 |

   Dec 1998 in detail: the Q3 1997 CPI-W values are 157.5, 157.8 and 158.3 (mean 157.8666…, rounded to
   157.9). Q3 1998 is 159.8, 160.0 and 160.2 (mean 160.0). The exact increase is 1.3514 %, which rounds
   to 1.4 %. The rounded mean gives 1.3299 %, which rounds to 1.3 % (63 FR 58446). Lean: `cola1998`,
   `cola1998_margin`.

   **Dollar impact** (src/cola_impact.py, out/cola_impact.txt). The calculation assumes an unreduced
   benefit followed month by month to Dec 2026, and treats the 1999 shortfall as remedied:
   - Workers first eligible 1991–1998 have every benefit since Dec 1998 about 0.1 % too low. For a
     benefit now about $2,000/month, that is −$2/month and about −$530 cumulative to Dec 2026. Over PIAs
     at eligibility of $300–$3,000, the Dec 2026 shortfall averages $3.39 (1998 cohort) to $4.12 (1991
     cohort) per month. It is positive for 98–99 % of PIA levels, with a maximum of $8/month.
   - Workers first eligible 1979–1985 are also −0.1 % net: 1985 and 1998 against them, 1990 in their
     favour. That is about −$2/month and about −$482 cumulative.
   - Eligibility 1986–1990: net about 0 (+1990 and −1998 cancel), with small cumulative effects (+$73 to
     +$84 statute-minus-paid).
   - Eligibility ≤1976: net 0 today (1977 in their favour offsets the rest); −$154 cumulative in the
     *statute's* disfavour (i.e. they were overpaid).
   - Auxiliary and survivor benefits on these records inherit the same factor.
   - SSI: the four permanent flips nearly cancel in the product of COLA factors (≈ +0.006 %), so the 2027
     federal benefit rate ($1,029) is unchanged.
   - Number of people affected: not obtained (ssa.gov is blocked). The groups are retired workers now
     aged about 90–97, former disabled workers with onset 1991–1998, and surviving spouses of workers
     with those eligibility years.

2. **Indexed earnings rounded to the cent (regulation/manual vs. statute; de minimis).** 415(b)(3)(A)
   specifies the exact product `earnings × AWI(E−2)/AWI(y)`. 20 CFR 404.211(d)(3) and POMS RS 00601.020B
   round each year's product to the cent. POMS RS 00605.925 (the manual procedure) also rounds the
   factor to 7 decimals and uses truncate-then-round. Over generated histories (src/difftest.py, seed 11,
   20,000 histories with taxable-maximum, gap-year and 1st/2nd-of-month birthdays), the total differs by
   at most 6.4 cents. The analytic AIME-flip rate is 3.4×10⁻⁵ per record (≈ 1 in 30,000), in both
   directions, and each flip moves the PIA by $0.15–$0.90. We constructed and certified two concrete
   workers eligible in 2026 (Lean `workerA`, `workerB`). Worker A: statute AIME $3,498 (PIA $1,865.20);
   cent rounding gives $3,497 (PIA $1,864.90), so $1/month less. Worker B: the opposite direction,
   $0.30 PIA more. Note: this assumes SSA's production system rounds as its regulation and POMS say.
   That is not verifiable without the ANYPIA source.

3. **Rounding direction for 1981–82 (regulation text vs. statute; historical).** P.L. 97-35 §2206(c)
   makes downward dime rounding apply to calculations "attributable to periods after August 1981".
   20 CFR 404.212(c) (and App. II) instead round *up* every PIA from the 1979–1982 formulas. POMS RS
   00601.020 A.3 states openly that SSA administratively kept rounding up until May 1982. Effect ≤ $0.10
   of PIA (Lean `cfr404_212c_1982`: AIME $1,001 in 1982 gives $453.70 under the statute and $453.80
   under the CFR text).

4. **Table errors in POMS (operational manual).** All are certified or recomputed exactly:
   - RS 00605.910 Family Maximum Chart, 1981 row: "899.52 plus 175% of excess of 508" should be
     **889.52**. The family maximum for 1981 eligibles with PIA > $508 is overstated by $10.
     Lean `poms910_1981_constant_wrong`, `poms910_1981_example`.
   - RS 00640.075 special-minimum table, Dec 2009 family-maximum column: 11 years "56.20" should be 56.10,
     and 19 years "**151.00**" should be **515.00**. There was no 2009 COLA. The Dec 2011 values follow
     from the correct ones. Lean `poms640_dec2009_max`, `poms640_dec2011_consistent`.
   - Typographical: RS 00605.905 2017 row ("90% or AIME", "8865,336", "15% or excess"), 2023 row
     ("1.116"); RS 00605.910 1984 ("175 of excess"), 2017 ("1,63310", missing hyphens). Overlapping band
     ends: 1999 ("1,214.00 or higher"), 2013 ("1,903.10" upper bound). These are harmless by continuity.
     RS 00605.926–.949 AWI 2012 printed "$44,321,.67" in ten charts (2015–2024); the factors are right.
   - RS 00640.075 June 1980/June 1981 family-maximum cells: 10 cells are $0.10 above the COLA chain. This
     is unexplained, pre-1982 and beneficiary-favourable, and probably a different pre-1982 derivation.
     Not classed as an error.

5. **Federal Register notices superseded by SSA's own corrections** (already known; reproduced). The
   2011 notice (AWI 2009 $40,934.93, giving bend points $753/$4,542) was corrected to $40,711.61
   ($749/$4,517). The 2018 notice (AWI 2016 $48,664.73, giving $896/$5,399) was corrected to $48,642.15
   ($895/$5,397). Lean `fr2010_superseded`, `fr2017_superseded`.

## What matched exactly (positive findings)
- 501 stated arithmetic results ("produces $X") in 35 FR notices (1995–2026): all equal to exact
  recomputation, rounded half up to the cent. (src/fr_arith.py)
- AWI 1951–2025 is consistent across CFR App. I, 35 FR notices and 46 POMS indexing charts, apart from the
  two superseded notices above. (src/awi_check.py)
- 2,233 POMS indexing factors: every one equals AWI(E−2)/AWI(y) rounded half up to 7 decimals.
- Bend points, family-maximum bend points and the chart constants for 1979–2027 (POMS .905/.910, CFR App.
  II, FR notices); the OASDI base, old-law base and quarter of coverage 1995–2027, including the freezes
  in 2010, 2011 and 2016 after no-COLA years: 906 checks, with only the errors listed in §4–5.
  (src/derived_check.py)
- Special-minimum PIA chain 1979–2026: all 949 PIA cells follow the COLA chain with statutory rounding,
  including the July 2001 1999-correction. FR tables (440 cells) agree with POMS. (src/specmin_chain.py)
- POMS RS 00615.105 reduction percentages: all 565 cells equal 100 − (5/9 % × first 36 months +
  5/12 % × further months), rounded to 0.1. (src/reduction_chart.py)
- The SSI unrounded-amount chain in the FR notices (306 checks) is consistent; the only break is the
  explained 2001 correction. (src/ssi_chain.py)
- CFR 404.211/.212/.284 worked examples (Ms. A: AIME $903, $432.40; recomputation $911, $396.00,
  $435.30, $497.60, $553.40; Mr. B chain) are reproduced exactly (Lean `cfr_msA`, `cfr_mrB`). 2026/2027 bend points
  are certified (Lean `bend2026`, `bend2027`).
- WEP/GPO: the 2024 U.S. Code edition no longer contains 415(a)(7), and POMS RS 00605.360/.369/.370
  implement the SSFA. No numeric discrepancy is possible to test without the software.

## Not done / limits
- **ANYPIA (SSA's C++ calculator) was not tested.** www.ssa.gov returns HTTP 403 to automated clients,
  and the archive copy was not used. A human download of https://www.ssa.gov/oact/anypia/source.html
  would allow the differential harness (src/difftest.py) to be pointed at it directly. Per SSA's own
  description page (seen only in a search snippet), the calculator does not implement the SSFA.
- No beneficiary counts by eligibility year (Annual Statistical Supplement is on ssa.gov).
- The pre-1983 COLA measuring quarters and the 1967-vs-1982-84 CPI base were inferred. They are the
  unique choices that reproduce every published COLA.

## Classification summary
| Item | Class |
|---|---|
| CPI-mean rounding, 1977/85/90/98/99 COLAs | regulation vs. statute (or statutory ambiguity) |
| Indexed earnings rounded to cent | regulation/manual vs. statute (de minimis) |
| 1981–82 rounding direction | regulation text vs. statute (historical; SSA acknowledges administrative choice) |
| POMS .910 1981 constant; .075 Dec 2009 cells; typos | table error |
| FR 2010/2017 AWI | table error, already corrected by SSA |
| No software bug was found | ANYPIA source not accessible |

## Files
- `src/` (all scripts; exact `fractions` arithmetic), `data/` (parsed AWI, factors, special minimum, CPI
  inputs), `out/` (logs), `dl/` (official downloads: FR, eCFR, US Code, POMS, BLS).
- Lean: `lean/Formal/SocialSecurity/PIA.lean`, checked with `lake env lean`.
  It has no `sorry`, and the main theorems use no axioms (checked with `#print axioms`).
- Paper: `paper/main.tex` and `main.pdf`; a copy is in `~/Downloads/New results (drafts)/`.
- Disclosure draft (NOT sent): `DISCLOSURE.md`.
