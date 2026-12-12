# RESULT: are the FDA nutrition-label rounding and compliance rules mutually consistent?

This is an exact-arithmetic and Lean analysis of 21 CFR 101.9(c), (d)(7)(ii), (b)(8),
(b)(12) and (g).

- Text: CFR annual edition 2025, vol. 2, §101.9 (govinfo XML, `data/ecfr/`). The eCFR
  version list has no amendment after 2023-05-24.
- Code: `src/` (Python, `fractions.Fraction` only).
- Outputs: `work/*.json`.
- Lean: `lean/Formal/NutritionLabels/Rules.lean`, 33 theorems.
  The check `lake env lean` passes with no errors, no warnings and no `sorry`. The only
  axioms used are propext, Classical.choice and Quot.sound.

Model (stated, not hidden):
- A declaration is *permitted* for a true amount x if the text of (c) allows it.
- At an exact half-way point, both neighbours are allowed (variant `either`), or ties
  round up (variant `up`, as in the Food Labeling Guide, App. H). Every interval below is
  computed under both variants. The Lean definitions use the permissive `either` reading,
  so the impossibility theorems hold under any tie convention.
- Compliance (g) is taken literally, with the laboratory composite equal to the true
  amount. The analytical-variability provisos of (g)(4)(ii) and (g)(5) are set aside.
- "Less than 1 g" and omissions count as non-numeric. They are never tested by (g) and are
  never usable by a checker.

## Q1. Is there always a compliant label?

**It depends on what "compliant" includes. All three answers below are exact.**

**(a) Rounding (c) plus compliance (g): NO.**
- For each set below (the true amount equals the lab composite), *every* declaration that
  (c) permits fails (g). Source: `src/conflicts.py`, `work/conflicts.json`.

| nutrient (test) | true amounts with no compliant declaration |
|---|---|
| calories ((g)(5)) | (0, 2.5), (6, 7.5), (12, 12.5) kcal |
| total / saturated / *trans* fat ((g)(5)) | (0, 0.5), (0.6, 0.75), (1.2, 1.25) g |
| sodium ((g)(5)) | (0, 5), (6, 7.5), (12, 12.5) mg |
| cholesterol ((g)(5)) | (6, 7.5), (12, 12.5) mg; with the App. H table, also (0, 2) |
| total sugars; added sugars when they are the only sugars ((g)(5)) | (1.2, 1.5), (2.4, 2.5) g |
| protein / total carbohydrate / fiber, Class II ((g)(4)(ii)) | [1.5, 1.6) g |
| poly- / monounsaturated fat, Class II | [0.75, 0.8) g |
| vitamin / mineral %DV, Class II | [3, 3.2) % of RDI |
| protein / fiber, **Class I** ((g)(4)(i)) | [m-1/2, m) for **every** m ≥ 2 (half of all amounts ≥ 1.5 g) |
| vitamin / mineral %DV, **Class I** | [3,4), [5,6), [7,8), [9,10), [12.5,15), [17.5,20), ..., [55,60), ... (29 of the first 60 points) |

(Under the `either` tie variant, the left end of each `[` interval becomes open.)

- **Two-increment theorem.** For (g)(5) and (g)(4)(ii), conflicts occur only at the zero
  declaration and the first two increments of the grid. Beyond them there is no conflict.
  Lean: `no_third_conflict_beyond_two`, `no_classII_conflict_beyond_two`. For Class I, by
  contrast, every rounding up is a conflict.
- **Reproduction of FDA's examples.** FDA's 2016 small-amounts guidance gives two examples:
  saturated fat at 0.61-0.74 and 1.21-1.24 g, and monounsaturated fat at 0.75-0.79 g. Both
  are reproduced exactly as the rational intervals (0.6, 0.75), (1.2, 1.25) and
  [0.75, 0.8).
- **Beyond FDA's guidance:**
  1. The zero declarations that (c) *mandates* ("shall be expressed as zero": fat, saturated
     fat, *trans* fat when declared, sodium) conflict with (g)(5) for every positive amount
     below the threshold.
  2. The **Class I** test (g)(4)(i) conflicts with nearest-increment rounding on half of
     the line. The 2016 enforcement-discretion policy defines "the compliance
     requirements" as (g)(4)(ii) and (g)(5) only, so these Class I conflicts are **not
     covered** by it.
  3. Textual gap: soluble and insoluble fiber appear in the lead-in of (g)(4) but in
     neither (g)(4)(i) nor (g)(4)(ii). Sugar alcohols, and added sugars mixed with other
     sugars, have no numeric test at all.
- Lean: `fat_zero_conflict`, `fat_conflict_1`, `fat_conflict_2`, `sodium_conflict`,
  `calorie_conflict`, `sugar_conflict`, `classII_gram_conflict`, `classII_mono_conflict`,
  `classI_gram_conflict` (every m ≥ 2), `classI_vit_conflict`.

**(b) Rounding plus every nesting and %DV check: YES, always.**
- The nesting checks are sub-component ≤ parent: saturated, *trans*, poly and mono ≤ total
  fat; added sugars ≤ total sugars ≤ carbohydrate (this is also the explicit rule of
  (g)(10)(v)(B)); fiber ≤ carbohydrate.
- The %DV check is that the printed %DV agrees with the printed amount.
- A label satisfying all of these always exists:
  - the canonical rounding (nearest increment, ties up) is monotone;
  - (d)(7)(ii) allows the %DV to be computed from the declared amount.
- Lean: `rnd_mono`, `fatR_mono`, `fatR_sound`, `fat_nested`, `gram_nested`,
  `pct_declared_consistent`. Also checked numerically on [0, 300] in steps of 1/100
  (`src/forced.py`).
- The method choice of (c)(1)(i) never obstructs this, because calories are not nested
  with anything.

**(c) Rounding plus additive checks (sum of declared components ≤ declared total): NO.**
- Some compositions force every permitted label to fail:
  - saturated 0.76 g + *trans* 0.76 g, total fat 1.52 g → always reads 1 + 1 > 1.5
    (`forced_fat_sum`);
  - fiber 1.51 g + total sugars 1.51 g, carbohydrate 3.02 g → always reads 2 + 2 > 3
    (`forced_carb_sum`);
  - soluble + insoluble ≠ dietary fiber can also be forced (1.51 + 1.51 → 2 + 2 vs 3;
    1.02 + 1.49 → 1 + 1 vs 3).
- Largest forced excess:
  - fat components: **2 g**, forced at 4 × 5.51 g in 22.04 g (`forced_fat_excess_two`).
    No permitted label can exceed 2.5 g (`fat_excess_le`); the half-gram grid makes 2 g
    the maximum.
  - carbohydrate components: 1 g (dynamic-programming search, `work/forced.json`).

## Q2. Can two compliant labels of the same food disagree by a large amount?

**Yes, without bound, through the calorie method alone.**
- (c)(1)(i) permits both method (B) (4-4-9 on total carbohydrate) and method (C)
  (non-digestible carbohydrate: insoluble at 0 kcal/g, soluble at 2 kcal/g; sugar alcohols
  per (F)).
- A serving whose carbohydrate is 12 g of insoluble non-digestible carbohydrate *must* be
  declared **50 Calories** under (B) and *must* be declared **0 Calories** under (C)
  (`method_disagreement`).
- The gap grows linearly in the amount (`method_gap_unbounded`).
- Other examples: 30 g erythritol gives 120 vs 0 kcal; a bran-like serving (P 4, C 23
  with 9 g insoluble and 1 g soluble fiber, F 1) gives 120 vs 80 kcal.

**%DV basis ((d)(7)(ii): declared or actual amount).** Exact largest disagreement between
two permitted %DVs for the same food:

| population | largest disagreement (percentage points) |
|---|---|
| adults | 2 (saturated fat, fiber); 1 for the others |
| children 1-3 | 5 (saturated fat, DRV 10 g), 4 (fiber, protein), 2 (fat, added sugars) |
| infants | 5 (protein, whose %DV is mandatory for infant foods), 2 (fat) |

- Hence there are legal "zero grams, non-zero percent" lines:
  - "Saturated Fat 0g 5%" on a children's label (0.46 g; `zero_gram_five_percent`);
  - "Protein 0g 5%" on an infant label (0.496 g; `infant_protein_zero_five_percent`);
  - "Saturated Fat 0g 2%" and "Dietary Fiber 0g 2%" on adult labels.
- Smaller freedoms:
  - "0" or "5" Calories below 5 kcal;
  - "0 g", "<1 g" or "1 g";
  - "0 mg" vs "less than 5 mg" cholesterol;
  - ties.

## Q3. Can a food that "contains 0 g X" per serving have a large X per container?

**Yes, without bound, unless a per-container column is required.**
- Below the threshold z, the per-serving declaration "shall" (fat, saturated, *trans*,
  sodium) or "may" (sugars, calories, cholesterol) be zero.
- With S declared servings, (b)(8)(i) rounding allows up to S + 1/2 true servings
  (S + 1/4 when 2 ≤ S < 5).
- The supremum per container (not attained) is therefore z (S + 1/2).

| declared servings S | fat / sat / *trans* or sugars (g) | sodium (mg) |
|---|---|---|
| 2 | 1.125 | 11.25 |
| 3 | 1.625 | 16.25 |
| 10 | 5.25 | 52.5 |
| 64 (FDA's own oil sample: 1 tbsp, 64 servings) | **32.25** | 322.5 |

- Lean: `zero_per_serving_unbounded`.
- Packages of 200-300% of the RACC sold individually must carry a per-container column
  ((b)(12)(i), (e)(6)). The rules then legally produce:
  - "*Trans* Fat 0g | 1.5g" (0.49 g per serving, 3 servings; `dual_column_zero_vs_onehalf`);
  - "Calories 0 | 15";
  - "Sodium 0mg | 15mg";
  - "Total Sugars 0g | 1g";
  - "Cholesterol 0mg | 5mg".
- Containers under 200% of the RACC are single servings ((b)(6)), so nothing can hide there.

## Q4. Is the calorie-versus-macronutrient check guaranteed to fail for some compliant labels?

**Yes.** Let D = E_d - (4 P_d + 4 C_d + 9 F_d) on the *declared* values of a label that is
exactly conformant under method (B), the 4-4-9 method itself. Then (`src/calcheck.py`,
exact interval feasibility):
- For every declared energy from 70 to 300 kcal (the range computed), the minimum and
  maximum of D are exactly **-13 and +13 kcal**. D can be a half-integer, because fat
  below 5 g is declared in 0.5 g steps.
  - Lean proves |D| ≤ 13.5 for every permitted label (`atwater_gap_le`).
  - 13 is attained (`atwater_gap_13`): true 1.49 g / 1.49 g / 11.49 g gives "120 Calories,
    Protein 1g, Carbohydrate 1g, Fat 11g", while 4-4-9 on the label gives 107.
- At low energy the relative error is unbounded:
  - **"10 Calories, Total Fat 0g, Total Carbohydrate 0g, Protein 0g"** is *forced* for
    0.49 g of each (`ten_calories_zero_macros`);
  - "0 Calories, Protein 1g, Carbohydrate 1g" is permitted (`zero_calories_with_macros`).
- Consequence:
  - any check |D| ≤ a + r E_d with a + 10 r < 10 rejects a forced, exactly conformant label;
  - any purely absolute tolerance below 13 kcal rejects conformant labels at every declared
    energy from 70 to 300 kcal.

**Open Food Facts** (production check, commit 80dd1a4d, `data/off/`):
- On method-(B) labels that declare no fiber, it never raises its *error* ("does not
  match"), because its +5 kcal slack and its 13 kcal activation threshold absorb rounding.
- It does raise its 15% *warning* on 12 conformant label patterns, e.g. "10 Calories,
  1g/1g/1g" (computed 17) and "25 Calories, 4g carbohydrate" (computed 16).
- It *errors* on conformant labels whenever fiber or sugar alcohols matter, because it
  applies the EU convention (carbohydrate excludes fiber, plus 2 kcal/g of fiber) to US
  total carbohydrate:
  - method (B) with carbohydrate entirely fiber, from 8 g (label 30 kcal, computed 48);
  - method (C) with insoluble fiber, from 3 g (label 0 kcal, computed 18);
  - erythritol not itemised, from 4 g (label 0 kcal, computed 16);
  - the bran-like serving (label 80 kcal, computed 137).

## 5. Errors in FDA's own documents

**Sample labels printed in 21 CFR 101.9** (all 14 images; transcribed by hand; each value
checked by `src/samples.py`):
- There are 17 distinct label columns (identical repeats, such as the side-by-side
  display, are counted once).
  - 12 are fully consistent: every amount is on its grid, every %DV is reachable, calories
    are reachable by 4-4-9, and both dual-column pairs are jointly realisable.
  - 4 contain an impossible value (below).
  - 1 is undetermined because of the scan (below).
- **(e)(5) "dual columns, two forms", baked-portion column: "Sodium 375mg".** Above 140 mg,
  (c)(4) requires 10-mg increments, so no true sodium content is declared as 375 mg
  (`sodium_375_impossible`). This is the 2018-corrected version of the image.
- **(d)(13)(ii) aggregate display: potassium "4%" (125 mg), "1%" (25 mg), "1%" (30 mg).**
  - "1%" is not a permitted vitamin/mineral value for any amount; allowed values are 0
    and multiples of 2, 5 or 10 (`vit_pct_one_impossible`).
  - 125 mg is 2.6-2.7% of the current RDI of 4,700 mg, which (c)(8)(iii) rounds to 2%
    (`potassium_125_4pct`).
  - All three numbers are exactly what the **pre-2016 potassium DV of 3,500 mg** gives
    with whole-percent rounding (`potassium_old_dv`). The aggregate sample was not
    recomputed when potassium became a mandatory mineral with an RDI.
- Not determined: the iron row of the (j)(5)(iii) children's label is illegible in the CFR
  scan. If it reads 0.6 mg it is consistent (8.6% → 8%); if 0.8 mg it is not (11.4% → 10%).

**FDA Food Labeling Guide (Jan. 2013), Appendix H**, which is still the posted rounding
table:
- It lists "Calories from Fat" and "Other Carbohydrate". Both were removed in 2016 and are
  now not permitted on the label ((c) lead-in).
- It omits added sugars.
- It groups **potassium with sodium** (5-mg and 10-mg increments). Potassium is now a
  (c)(8) mineral, and the CFR's own (d)(8) example "Potassium 235 mg" violates the
  Appendix H rule for amounts above 140 mg.
- "Not a significant source" applies to "Vit A, C, calcium, iron" in Appendix H; it is now
  vitamin D, calcium, iron and potassium.
- Paragraph references are stale: Calories from saturated fat is now (c)(1)(ii); sugar
  alcohol is now (c)(6)(iv); (c)(5) is now fluoride.
- Cholesterol differs from the CFR:
  - Appendix H says 2-5 mg must be expressed as "less than 5 mg". The CFR says "may", and
    its nearest-5-mg rule yields "0 mg" for 2 to 2.5 mg. This changes the zero threshold
    for "0 mg" from 2 to 2.5 mg, and makes (0, 2) a (g)(5) conflict under Appendix H only.
  - Both texts, read inclusively, prescribe "less than 5 mg" for exactly 5 mg, which is a
    false statement.
- FDA's web page notes that Chapter 7 of the guide is "under revision". Appendix H is not
  flagged.

**FDA database guide** (1998; page dated 2018):
- It uses a vitamin C RDI of 60 mg (now 90 mg).
- Its HTML rendering loses the "express as 0" entries, because "<" is parsed as a tag.

## Transcription notes

The CFR images are 600-900 dpi 1-bit scans in the govinfo PDF of §101.9. The values were
read from crops in `data/img/`. Two rows were read at high magnification:
- the aggregate potassium row is legible ("125mg 4%", "25mg 1%", "30mg 1%");
- the (e)(5) "375mg" is crisp.
Every value used is listed in `src/samples.py`.

## Limitations

- The (g) analysis is literal. FDA applies analytical-variability provisos and, since
  2016, enforcement discretion for (g)(4)(ii) and (g)(5). The conflicts are conflicts of
  the text, not predictions of enforcement.
- Calorie methods (A), (D) and (E) (specific Atwater factors, approved factors, bomb
  calorimetry) are data-dependent and not modelled numerically. They can only widen Q2.
- The Open Food Facts emulation is restricted to the formula as coded. Whether a given US
  product's "carbohydrates" field holds total carbohydrate depends on the contributor; I
  assumed the label value is entered as printed.
- Physical plausibility is not modelled. Example: the (j)(13) "mint" sample declares 6%
  DV potassium in a 2 g serving, which requires at least 235 mg of potassium, about 12% of
  the mass.
