# STATUS_CHECK: prior work on the consistency of US nutrition-label rounding and compliance rules

Checked 2026-12-12 by web search and by reading the primary FDA documents. "Not found" does
not prove that nothing exists. In particular, internal FDA compliance memoranda and industry
labelling software are not public.

## Conclusion (honest positioning)

The basic phenomena are **known qualitatively**. FDA itself has said in writing that the
rounding rules of 21 CFR 101.9(c) and the compliance tests of 101.9(g) can conflict.
What I did **not** find is any of the following:

- a complete, exact map of the conflict set;
- a statement or proof of which consistency checks can and cannot be forced to fail;
- an exact bound on the 4-4-9 discrepancy that rounding alone permits;
- an audit of the sample labels printed in the CFR itself;
- any formal (proof-assistant or SMT) treatment of food-labelling rules.

The contribution of this project is therefore one of **completeness, exactness,
machine-checked proof, and a few concrete errors in FDA's own documents**. It is not the
discovery that rounding and tolerance interact.

## What is already known

### FDA's own documents
- **FDA, "FDA's Policy on Declaring Small Amounts of Nutrients and Dietary Ingredients on
  Nutrition Labels: Guidance for Industry", July 2016 (docket FDA-2015-D-1839).**
  https://www.fda.gov/media/98834/download (copy in `data/fdaguide/small.pdf`).
  - The guidance states that "certain small amounts of nutrients ... cannot be declared in
    accordance with both 21 CFR 101.9(c)(1)-(8) and the compliance requirements".
  - It gives two examples:
    - monounsaturated fat at 0.75-0.79 g, which (c) requires to be declared as 1 g and
      which then fails (g)(4)(ii);
    - saturated fat at 0.61-0.74 g and at 1.21-1.24 g, which fails (g)(5).
  - It announces enforcement discretion: follow (c).
  - It defines "the compliance requirements" as **(g)(4)(ii) and (g)(5) only**. Class I
    ((g)(4)(i)) is not mentioned.
  - It notes that fat amounts below 0.5 g "must be expressed as zero" but does not present
    this as a conflict.
  - **This is the closest prior art for Q1.** Our exact intervals reproduce both of FDA's
    examples.
- **FDA, "Guide for Developing and Using Data Bases for Nutrition Labeling" (1998; web page
  "content current as of 09/20/2018").**
  - It says that when sugars are at least 90% of total carbohydrate, FDA treats total
    carbohydrate as a Third Group nutrient "to prevent labeling anomalies due in part to
    rounding".
  - It says that compliance compares the unrounded laboratory value with the rounded label
    value, and that "error related to rounding is always a possibility".
  - It still uses a vitamin C RDI of 60 mg (now 90 mg).
  - On the live HTML page, the "<" characters of the rounding table are parsed as tags,
    so the text "express as 0" disappears (10 occurrences).
- **FDA, "Guidance for Industry: Food Labeling Guide", January 2013, Appendix H (rounding
  table).** This is the table most practitioners use.
  - The FDA web page says that Chapter 7 (nutrition labelling) "is currently under revision
    and does not reflect all of the most up-to-date labeling requirements".
  - Appendix H itself is not flagged. Its outdated entries are listed in RESULT.md §5.
- **FDA 2018 technical amendments (83 FR 65493)** corrected non-substantive errors in the
  sample labels. For example, the (e)(5) dual-column sample had omitted servings and serving
  size; FDA added them.
  - The corrected (e)(5) sample that is in the CFR today still shows "Sodium 375mg", which is
    off the (c)(4) grid.
  - I found no correction of that value, nor of the aggregate-display potassium %DVs.
- **2023 correction (FR Doc. 2023-10602, 2023-05-24)** fixed the abbreviation "Pot." to
  "Potas." in (j)(13)(ii)(B). This is unrelated to the numbers.

### "0 g trans fat" critiques
- A CDC-linked study in *Preventing Chronic Disease* (reported by Time and Fox News in 2014;
  4,340 top-selling packaged foods; I did not read the original) reported that 84% of products containing partially hydrogenated oil declared 0 g
  trans fat.
- NPR (2009, "Trans fat: when zero isn't really zero"), the Tufts Nutrition Letter, and Case
  Western's "Zero may not be so absolute" all make the per-serving argument: several
  servings of 0.49 g add up.
- Canada's rule (zero only at or below 0.049 g, or under specific trans and saturated fat
  conditions) is a known contrast.
- **None of these gives the exact per-container supremum as a function of the declared
  number of servings ((b)(8) rounding), nor the dual-column (b)(12) consequences.**

### Label accuracy (measurement, not rules)
- Jumpertz et al., *Obesity* 2013, "Food label accuracy of common snack foods": measured
  calories were higher than labelled but within FDA limits.
- Urban et al., *J. Am. Diet. Assoc.* 2010 (Tufts): restaurant and frozen foods.
- Other early studies report differences of about 25%.
- These papers are empirical. They do not analyse the rule system.

### "Why don't calories equal 4-4-9?" explanations
- ReciPal blog (Atwater factors), Vora blog ("Your food label is not a 4-4-9 equation"),
  CSPI "8 confusing examples", AgDaily, Quick and Dirty Tips.
- They explain qualitatively that rounding, fiber and sugar alcohols cause the gaps.
- **None gives the exact maximal discrepancy that rounding alone permits (13 kcal, with a
  13.5 kcal bound proved), nor the low-energy cases ("10 Calories" with 0/0/0 g).**

### Automated consistency checkers
- **Open Food Facts** flags "energy-value-in-kcal-does-not-match-value-computed-from-other-
  nutrients" when computed < 0.7E-5 or > 1.3E+5 (warning at 15%).
  - The computed value is 4(carb - polyols) + 2.4 polyols + 4 protein + 9 fat + 2 fiber, an
    EU convention.
  - The check only runs when either value exceeds 13 kcal.
  - Source: `lib/ProductOpener/DataQualityFood.pm` and `Nutrition.pm`, commit 80dd1a4d,
    copied to `data/off/`.
  - I found no published analysis of which legally compliant US labels this check flags.
- No published consumer app that checks label-internal consistency was found. AI
  photo-calorie apps (2025-26 studies) address a different problem.

### Other jurisdictions
- Canada (CFIA nutrition labelling compliance test) and the EU (2012 tolerance guidance)
  both note that rounding interacts with tolerances. Not analysed here.

### Formal methods for legal rules
- Catala (French tax code), "rules as code" projects, and formalisations of tax law exist.
- **I found no formalisation of food-labelling regulations** in Catala, Lean, Coq or SMT.

## Searches run
- Web searches:
  - "nutrition facts label rounding rules mathematical analysis inconsistency calories
    macronutrients 4-4-9"
  - "'0 g trans fat' rounding per serving loophole per container study"
  - "formal verification/formalization food labeling regulation rounding 21 CFR 101.9"
  - label-accuracy studies
  - "FDA Food Labeling Guide Appendix H rounding table cholesterol"
  - "rounding errors nutrition label sum of components exceed total"
  - "nutrition app detects inconsistent nutrition label calories macros"
  - "FDA compliance declared as zero ... third group"
  - "FDA's Policy on Declaring Small Amounts ..."
  - "FDA sample nutrition label error potassium 1% / 375mg"
  - "Catala / rules as code food labeling Lean/Coq/SMT"
- Primary documents downloaded: the CFR 2024 and 2025 XML and PDF of §101.9; the Food
  Labeling Guide PDF; the FDA small-amounts guidance PDF; the FDA database-guide HTML; the
  Open Food Facts source code.
