# RESULT: certified audit of the FuelEU Maritime formulas and default tables

Instruments: Reg. (EU) 2023/1805 (OJ L 234, 22.9.2023), all 24 language versions. Comparison
instruments:

- MRV/ETS: Reg. 2015/757 as amended by Reg. 2023/957 and Delegated Reg. 2023/2776;
- IMO 2024 LCA Guidelines, MEPC.391(81) Appendix 2;
- RED II, Directive 2018/2001 (Annexes III, V, VI);
- the pending proposal COM(2026) 620.

Run on 2026-12-12.

Files:

- Code (Python standard library only): `src/`. Exact recomputation: `src/exact.py` writes
  `work/exact_results.txt`.
- Lean: `lean/Formal/FuelEU/{Units,Stoichiometry,Monotonicity,Tables}.lean`.
  The four files hold 58 theorems with no `sorry`. Each file was checked on its own with
  `lake env lean`.
- Prior art: `STATUS_CHECK.md`.

**Bottom line.** Every Annex I/IV/V formula is dimensionally consistent. This is shown by a
typed-units encoding in which each formula type-checks. Apart from the policy-intended RFNBO
multiplier, the formulas are monotone in the obvious directions. The problems found are:

1. **One structural paradox that cannot be opted out of (M1):** replacing a low-carbon fuel by
   shore power lowers a ship's compliance balance.
2. **Two optional-factor sign reversals (M4):** the wind factor and the RFNBO multiplier both
   worsen the result for net-negative fuel mixes.
3. **Several stoichiometric anomalies in the Cf column:**
   - the methanol, ethanol, propane and butane values are off beyond the printed precision;
   - the propane and butane rows contradict each other for any admissible atomic weights;
   - the "N/A" fallback assigns methane to ammonia.
4. **Two numeric divergences between language versions in Annex II:** Dutch (NH3 WtT missing)
   and Lithuanian (NH3 CH4 = 0).
5. **Systematic cross-instrument differences for the same physical fuel:**
   - GWP CH4 25 / 28 / 28;
   - VLSFO energy 41 000 / 40 500 / 40 200 MJ/t;
   - LNG slip 3.1 vs 3.5 %;
   - LNG LCV 49.1 vs 48.0 MJ/kg.
6. **A unit inconsistency in COM(2026) 620**, which redefines energy in GJ while the Annexes
   stay in MJ.

The money involved is modest for the Cf items (about 0.1–0.3 % of CO2 for the fuels concerned).
It is material for M1: about 273 t CO2e per GWh of shore power on an HVO-fuelled ship.

---

## C. Chemistry: Annex II defaults vs stoichiometry and standard references

Atomic weights are the IUPAC conventional values (C 12.011, H 1.008, O 15.999, N 14.007). The
table prints Cf to 3 decimals, so a printed value is "stoichiometric" only if it is within
0.0005 of the true value.

| Row(s) | Table Cf | Pure compound, IUPAC | Integer masses | Off beyond rounding? | Lean |
|---|---|---|---|---|---|
| Methanol (fossil, bio-, e-) | 1.375 | 1.37348 | 1.37500 (=44/32) | **yes** (+0.0015) | `Stoich.methanol_off` |
| Ethanol | 1.913 | 1.91057 | 1.91304 (=88/46) | **yes** (+0.0024) | `ethanol_off` |
| LPG propane | 3.000 | 2.99401 | 3.00000 (=132/44) | **yes** (+0.0060) | `propane_off` |
| LPG butane | 3.030 | 3.02863 | 3.03448 | **yes** (+0.0014; also off under integer masses) | `butane_off`, `butane_integer_off` |
| bio-LNG, e-LNG (CH4) | 2.750 | 2.74319 | 2.75000 (=44/16) | **yes** for pure methane (+0.0068) | `methane_off` |
| Ethane (new row in COM(2026)620) | 2.927 | 2.92710 | 2.93333 | no (IUPAC-consistent) | `ethane_ok` |
| H2, NH3 | 0 | 0 | 0 | no | n/a |

- **C1. Methanol, ethanol, propane: integer-mass values.** These rows reproduce C=12, H=1,
  O=16 exactly, not the real atomic weights. They differ from the pure compound beyond the
  printed precision.
  - Methanol is a single defined molecule (IMPCA/ISO 6583 purity ≥ 99.85 %), and its
    impurities lower Cf. So 1.375 overstates the CO2 yield of any specification-grade
    methanol by 0.11 %.
  - The same values appear in the MRV/ETS table (Del. Reg. 2023/2776) and in IMO MEPC.391(81),
    because all three descend from the EEDI guidelines (MEPC.364(79)).
- **C2. The LPG rows contradict each other for any atomic weights** (`lpg_rows_no_admissible_weights`).
  - Let r = M(H)/M(C). If propane rounds to 3.000 and butane to 3.030, then
    r ∈ [348/5131, 372/5069] ≈ [0.0678, 0.0734].
  - The CIAAW interval is r ∈ [0.08391, 0.08394]. Integer masses give 1/12 = 0.0833.
  - So no convention makes both rows stoichiometric. Commercial LPG mixtures (propylene,
    butylene) could explain the values, but the rows are labelled "Propane" and "Butane".
- **C3. bio-LNG and e-LNG at 2.750.** Methane mixed with any non-hydrocarbon diluent (CO2, N2,
  O2, H2, H2O) has Cf ≤ 2.7432 < 2.7495 (`methane_mixture_bound`).
  - So 2.750 is unreachable for upgraded biomethane or Sabatier e-methane unless heavier
    hydrocarbons are present.
  - For fossil LNG, which does contain ethane and propane, 2.750 is plausible and is **not**
    flagged.
  - For bio-LNG the Cf error largely cancels in FuelEU, because WtT = E − Cf/LCV. It does not
    cancel in the MRV/ETS CO2 figure for e-LNG.
- **C4. Ammonia is assigned a methane emission factor**
  (`nh3_fallback_violates_carbon_balance`).
  - Annex II prints "N/A" for NH3 Cf_CH4 and says "Where a cell indicates either TBM or N/A ...
    the highest default value of the fuel class in the same column shall be used".
  - The highest value in the Fossil class CH4 column is 0.00005 gCH4/g (HFO/LFO/MGO). The
    e-fuel class gives the same through e-diesel.
  - NH3 contains no carbon, so any positive CH4 factor breaks carbon conservation. The MRV/ETS
    table (2023/2776) has the same "N/A" and the same rule.
  - The size is negligible (about 0.07 gCO2e/MJ), but the value is physically impossible. The
    Lithuanian version prints 0, the physically correct value (L2).
- **C5. The same molecule gets two LCVs in one table.**
  - CH4: 0.0491 MJ/g (LNG, e-LNG) vs 0.050 (bio-LNG, through RED Annex III "biogas ... 50").
  - CH3OH: 0.0199 (fossil methanol, e-methanol) vs 0.020 (bio-methanol, through RED Annex III).
  - (`Tables.same_molecule_two_lcv`)
- **C6. VLSFO energy content** (`Tables.vlsfo_three_values`).
  - Annex IV converts the penalty at 41 000 MJ per tonne of VLSFO.
  - Annex II's own HFO row (ISO 8217 RME–RMK, which covers RMG VLSFO) gives 40 500 MJ/t, and
    IMO gives 40 200.
  - Using the Annex II value would raise every penalty by 1.23 %.
- **C7. Literal double counting of RFNBO combustion CO2 (text gap, known).**
  - Column 4(a) tells biofuels to subtract Cf/LCV from E "to avoid double counting". Column
    4(b), for RFNBO, gives no such instruction, although E from the RFNBO delegated act
    includes the emissions of combustion.
  - The ESSF guidance applies the deduction anyway. COM(2026) 620 writes "E − Eu" explicitly.
- **Not flagged.**
  - The LCVs of H2 (120), NH3 (18.6), methanol (19.9) and MGO (42.7) agree with standard
    values.
  - The LNG and ethane LCVs depend on the reference state (gas at 25 °C vs cryogenic liquid,
    which differ by about 0.5–0.8 MJ/kg). They cannot be called wrong without a stated
    convention, and the Regulation states none.
  - HFO, LFO and MGO Cf values depend on composition and cannot be checked from the text.

## M. Monotonicity (Annex I and IV)

The model has no RWD and no wind unless stated. GHGIE = N/E and CB = (T − N/E)·E = T·E − N
(`Mono.cb_linear`). So CB is linear in each fuel's energy, and its marginal value is
T − (WtW intensity).

- **M1. Shore power can worsen compliance.** This holds as the Regulation is written and is
  not optional. (`ops_delta`, `ops_worsens_iff`, `ops_raises_intensity_iff`, `ops_example`)
  - Replacing x MJ of fuel (WtW intensity a) by η·x MJ of OPS electricity changes CB by
    **x·(a − T(1−η))**. Annex I counts the electricity at zero WtT and zero TtW, but at
    delivered MJ.
  - So OPS lowers the compliance balance iff a < T(1−η). It raises GHGIE iff
    a < GHGIE·(1−η).
  - With genset efficiency η = 0.45 the 2025 threshold is a < 49.1 g/MJ, and the 2030
    threshold is a < 47.1. Most biofuels, bio-LNG and e-fuels are below it.
  - Example: 1 GWh of OPS replacing auxiliary generation on HVO (15 g/MJ) lowers CB by
    **273.08 t CO2e** (exact, `ops_example`).
  - Article 6 makes OPS mandatory for container and passenger ships from 2030, and the GHG
    balance penalises the same act for ships on green fuel.
  - The ESSF examples keep energy demand fixed (η = 1), so they do not show the effect.
- **M2. Burning more below-target fuel earns surplus** (`burn_more`, `burn_more_pos`).
  - The change in CB is y·(T − a), which is positive for any a < T. Every efficiency gain on a
    green ship therefore lowers its bankable or poolable surplus.
  - The Commission Q&A (4.3) and ESSF (wind examples) note the wind/efficiency special case
    qualitatively.
- **M3. The RFNBO multiplier reverses the order of fuels** (`rwd_reverses_order`,
  `rwd_below_min`).
  - A ship fully on e-methanol at 20 g/MJ is computed at 10. On bio-methanol at 15 g/MJ it is
    computed at 15.
  - Switching to the fuel with strictly lower life-cycle GHG therefore raises the computed
    intensity, and GHGIE falls below the intensity of every fuel on board.
  - This is intended policy (Art. 5(1)), stated as a formal fact.
- **M4. The reward factors reverse sign for net-negative mixes** (`wind_negative_raises`,
  `wind_negative_lowers_cb`, `rwd_negative_raises`, `bioLNG_wind_loss`).
  - Bio-LNG from wet manure uses the RED II Annex VI default E = −100 g/MJ ("close digestate,
    off-gas combustion"). In an LNG-Diesel engine it gives GHGIE = −98.4557 g/MJ.
  - Applying f_wind = 0.95 gives −93.5329, so the ship loses 4.9228 gCO2e of balance per MJ.
  - In the same way, RWD > 1 moves a negative intensity towards zero.
  - Both factors are optional ("can be applied"), so a well-advised operator can decline them.
    The formula itself is not monotone.
- **M5. Wind that saves fuel can lower a surplus** (`wind_saving_lowers_surplus`,
  `wind_cb_iff`).
  - Wind lowers CB iff (T − fA)(1 − s) < T − A, where s is the fraction of energy saved.
  - Example: A = 50, f = 0.97, s = 10 %. CB per MJ of baseline energy falls from 39.34 to
    36.75. (ESSF notes this qualitatively.)
- **M6. Wind table defects.** (`Mono.fwind_twice`, `Tables.fwind_gap_literal`,
  `fwind_readings_differ`)
  - Equation (1) already contains f_wind. The next sentence ("calculated by multiplying the
    result of Equation (1) by the reward factor") would, read literally, give f² (0.9025
    instead of 0.95).
  - The table defines f only at P_wind/P_prop = 0.05 and 0.1 and for values ≥ 0.15. It is
    silent below 0.05 and between the points.
  - At a ratio of 0.07, the ESSF step reading gives 0.99 and linear interpolation gives 0.982.
  - The Commission Q&A diagram says "f_wind is calculated as P_wind/P_prop", which taken
    literally would multiply the intensity by 0.05.
- **M6b. Wording of RWD.** Annex I defines RWD_i for a fuel "of non-biological origin", but
  Art. 5(1) refers to RFNBO. Read literally, the Annex wording also covers fossil fuels, and a
  factor of 2 on HFO would halve its counted intensity. The ESSF draft reads it as
  RFNBO-related and refers low-carbon and recycled-carbon fuels to its Chapter 3. This is a
  drafting point only.
- **M7. Penalty** (`penalty_mono`, `penalty_rate_decreasing`).
  - At fixed energy the penalty is increasing in GHGIE_actual, so there is no paradox.
  - The implied price per tonne of excess CO2e, 2400·10⁶/(41000·A), *falls* with A: EUR 655/t
    at the 2025 limit and EUR 585/t at 100 g/MJ. (Known; Comillas IIT-26-113WP.)
- **Monotone where expected** (`slip_mono`, `intensity_mono`, `ops_addition_lowers`).
  - Higher Cslip always raises TtW, because GWP_CH4 = 25 > 2.783.
  - Without RWD, GHGIE is monotone in each fuel's intensity.
  - Pure addition of OPS energy lowers a positive intensity.
- **Pooling (Art. 21(4)).**
  - Validity needs "total pooled compliance ... positive", so a total of exactly 0 is invalid.
  - Allocation constraints are monotone.
  - No paradox was found beyond the M2 incentive, which pooling turns into money.

## D. Dimensional analysis (Units.lean)

- **Formulas that type-check.** Every formula below type-checks with seven base dimensions
  (MJ, gFuel, gCO2eq, gCO2, gCH4, gN2O, EUR), with each needed identity proved by `decide`:
  - Eq. (1) (WtT + TtW over the RWD-weighted energy, times f_wind);
  - Eq. (2) and the slip factor;
  - the compliance balance;
  - both penalties;
  - CB_RFNBO;
  - the Annex V ice formulas.
- **Defects, which are not dimension errors:**
  - Annex IV RFNBO penalty: it is consistent only if Pd is in EUR per tonne of
    VLSFO-equivalent. The Regulation never states Pd's unit; Art. 5(6) calls it a "factor of
    price difference".
  - CB_RFNBO = 0.02·ΣM·LCV − Σ_RFNBO M·LCV is positive for a *deficit*, which is opposite to
    the GHG balance and to the definition of "compliance surplus" in Art. 3(36).
  - Annex V: "E_voyages,total = M_i,voyages,total × LCV_i" has a free index i (Σ_i missing),
    and so does E_voyages,ice conditions.
  - Eq. (2) indexes Cf by j only, while the left side carries i,j.
  - "Csf_CH4 = 1" for every fuel means all slip is methane (known; ESSF). The table gives no
    H2 slip, so there is no effect today.
- **COM(2026) 620, at proposal stage.**
  - It defines 'energy used on board' in **GJ** (Art. 3(17) FuelEU and Art. 3(aa) MRV).
  - Art. 3(19) ("per MJ of energy used on board") stays, and so do Annex I (LCV MJ/g,
    gCO2eq/MJ) and Annex IV (41 000 MJ).
  - Inserting a GJ figure into Annex IV understates CB and the penalty by a factor of 1 000
    (`gj_mj_slip`).
  - Typo in the proposed MRV Art. 5(1): "Annex I to Regulation (EU) 2023/1085" for 2023/1805.
  - The proposed table takes MRV GWPs (AR5, 28/265) while FuelEU Annex I keeps RED (AR4,
    25/298). After the move, the same table is read with two GWP sets.

## X. Cross-regulation: same physical fuel, different numbers

| Quantity | FuelEU 2023/1805 | MRV/ETS (2023/2776) | IMO LCA 2024 (MEPC.391(81)) | Reason stated? |
|---|---|---|---|---|
| GWP100 CH4 / N2O | 25 / 298 (RED Annex V, AR4) | 28 / 265 (Del. Reg. 2020/1044, AR5) | 28 / 265 (AR5) | no |
| Slipped CH4 per g LNG, Otto MS | 3.1 % × 25 = 0.775 gCO2e | 3.1 % × 28 = 0.868 | 3.5 % × 28 = 0.980 | no |
| Cslip LNG Diesel / steam turbines and boilers | 0.2 / none | 0.2 / none (EMSA: use 0) | 0.15 / 0.01 | no |
| LCV HFO / LFO / MGO [MJ/kg] | 40.5 / 41.0 / 42.7 | (none) | 40.2 / 41.2 / 42.7 | no |
| LCV LNG / LPG | 49.1 / 46.0 | (none) | 48.0 / 46.3 (propane), 45.7 (butane) | no |
| WtT HFO / MGO [g/MJ] | 13.5 / 14.4 | (none) | 16.8 (VLSFO), 14.1 (HSHFO) / 17.7 | no |
| VLSFO energy per tonne | 41 000 MJ (Annex IV) vs 40 500 (Annex II) | (none) | 40 200 | no |
| OPS electricity WtT | "EU energy mix" in Annex II, but set to 0 in Annex I | COM(2026)620: "national energy mix" | (none) | partly (Q&A: "policy measure") |
| Cf CO2 (all fuels) | identical across the three instruments | identical (LPG printed 3.03/3.00) | identical | n/a |

- Through the MRV/ETS GWP, one gram of slipped methane costs 12 % more in ETS allowances than
  it counts in FuelEU.
- Note on the original MRV text: Reg. 2015/757 as first adopted had **no** Cf table (it
  pointed to IPCC values through Reg. 601/2012). FuelEU Annex II column 6 nevertheless says
  "Emission factors values as specified in Regulation (EU) 2015/757 shall be used". The
  reference only became meaningful with Del. Reg. 2023/2776 (Dec 2023).

## L. Language versions (24 versions, line-aligned numeric diff + visual formula check)

Method: the same one used in `canada-bilingual`.

- The Cellar XHTML of each version gives 725 aligned text blocks.
- The numbers on each block are normalised (decimal comma, thousands spaces) and compared with
  English as a multiset (`src/numdiff.py`).
- The 42 formula images are stacked across versions and inspected visually
  (`src/sheet_lang.py`).

Annex hits, all reviewed by hand:

- **L1 (NL, substantive).** Annex II, NH3 (aardgas): the WtT cell reads "," where all other
  versions read **121**. Under the Dutch text, fossil ammonia has no WtT default.
- **L2 (LT, substantive).**
  - NH3 (gamtinės dujos), both the fuel-cell and the ICE rows: Cf_CH4 = **0** where EN has
    N/A, and Cslip = **TBM** where EN has N/A.
  - Under the fallback rule, EN gives 0.00005 gCH4/g and LT gives 0 (C4). The two versions
    produce different legal values.
- **L3 (SK, clerical).** The Annex IV definition of CB_RFNBO carries a fragment of the English
  text: "…článku 5 ods. 3lance in MJ of RFNBO subtarget referred to in Article 5(3)".
- **L4 (formula images, clerical).**
  - MT Eq. (2): "CO_eq TtW,slip", with the 2 of CO2 missing.
  - IT Eq. (2): "RRWD_i".
  - NL Eq. (2): an em dash for the minus sign.
  - RO: "|Compliance Balance|" is text, not an image.
  - Every other formula is identical in all versions.
- **L5 (cross-references outside the tables).**
  - Art. 15(1)(b): EN cites "Article 6(9), point (a)", FR and ES cite 6(8). Art. 6(9) is the paragraph about confirmation, so the EN reference is the correct one.
  - Annex III, last paragraph: EN cites "Article 6(6) ... 6(7)", DE cites "Absatz 5 ...
    Absatz 6".
- **Positive control (missed).** The French Art. 6(4) negation error, corrected by
  32023R1805R(01), is a negation, not a number. The numeric diff cannot see it.

Nothing else was found:

- the Annex I wind table, the Annex IV constants (2 400, 41 000, 0,02) and the Annex V
  constants (0,05; 1,3) are identical in all 24 versions;
- every other Annex II number is identical;
- the remaining hits are article-number styles, written-out numbers and footnote dates.

## Novelty

See STATUS_CHECK.md.

**Known or intended:**

- the RFNBO multiplier (M3);
- all slip counted as methane;
- surplus lost through wind-related fuel savings (ESSF);
- penalty non-linearity (M7);
- the slip-default debate;
- RFNBO WtT double-count (fixed in ESSF practice and in COM(2026)620).

**Apparently new:** C1–C5 as stoichiometric facts, the general M1 OPS theorem, M4, M6
(literal f² reading and the Q&A mislabel), L1–L3, and the GJ/MJ issue in COM(2026)620.
