# RESULT: Are the US Sentencing Guidelines' calculation rules determinate and consistent?

These are claims about the **text** of the Guidelines Manual: the 2026 edition, in force since
1 Nov 2026, and the 2025 edition, which is still applied for ex post facto reasons and to past
sentences. They are not claims about any case. Every number below is exact integer arithmetic
(`src/*.py`) and, where marked [Lean], a theorem checked by Lean 4 + Mathlib. The Lean development
is 4 files and 82 theorems, with no `sorry`, no `native_decide`, and no new axioms. Files:
`lean/Formal/Sentencing/{Grouping,Drugs,CriminalHistory,Table}.lean`.

## Short answer

- **Determinate where it is mechanical.** The Sentencing Table, the zones, the §3E1.1 order of
  operations and the status-point rule are determinate and well-formed. The full
  level/points → range pipeline is monotone [Lean].
- **Not determinate in four places.** These are the single-sentence rule (chains, and mixed
  consecutive/concurrent terms), §4A1.1(d) attribution, the new §3D1.1(b)(2) count, and the
  Schedule IV/V caps. Each has a minimal witness with a difference of 1–2 levels or 2–3 criminal
  history points.
- **Not monotone in two places of real consequence.** These are the 2025 unit system and §2D1.1
  drug combination. The 2026 multiple-count rule is monotone [Lean].

## Strongest findings (ranked by consequence)

### 1. 2025 multiple-count rules: a more serious case can get a lower range [Lean, general theorems]
Under §3D1.4 (2025 Manual):
- **Adding a Group** can lower the combined offense level, by **at most 2 levels**, and 2 is
  attained (`old_add_drop_le_two`, `old_add_drop_two`).
- **Raising one Group's offense level** can lower the combined level, by **at most 4 levels**, and
  4 is attained (`old_raise_drop_le_four`, `old_raise_drop_four`).

The mechanism is that Groups 8 levels below the top count ½ Unit each, but count nothing once the
top rises by one level.

Witness in dollars (§2B3.1, 2025 loss table): ten robberies of ten different banks, each its own
Group.
- Nine robberies are at level 22 (20 + 2 financial institution).
- The tenth is at level 30 (+5 brandished firearm, +2 bodily injury, +1 loss over $20,000), with
  $90,000 taken.
- 5½ Units give +5, so the combined level is **35** (CHC I 168–210 months).
- If the tenth robbery took **$96,000** instead, the +1 for loss becomes +2 and that Group is at 31.
  The other nine are now 9 levels below and count nothing, so the combined level is **31** (CHC I
  108–135).
- Taking $6,000 more lowers the guideline minimum by **60 months** (CHC I) to **104 months**
  (CHC VI).
- Adding an eleventh robbery at level 31 instead lowers 35 to **33** (−33 months at CHC I).
- The smallest witnesses are {30, 22, 22, 22, 22, 22} + a count at 31 (34 → 33) and
  {30, 26, 22} raised to {31, 26, 22} (33 → 32).

Relevance: the 2025 rules still control every defendant whose offense predates 1 Nov 2026 and for
whom the 2026 Manual would be harsher (§1B1.11; *Peugh*). They also control all sentences already
imposed. The Commission's estimate is that multiple-count rules apply in 18% of cases (10,807 in
FY2024).

### 2. The 2026 rule is monotone, and its departure from 2025 is bounded [Lean]
- `new_add_mono` and `new_raise_mono`: under the new §3D1.1, adding a count or raising a count's
  level never lowers the result.
- For counts under one §3D1.1(b)-listed guideline:
  - 2025 ≤ 2026 ≤ 2025 + 5 (`old_le_new`, `new_le_old_add_five`);
  - they are equal whenever every count is within 4 levels of the highest
    (`old_eq_new_of_close`);
  - every gap 0..5 is attained.
- For counts under different guidelines (2026 (c)/(d): highest level only), 2026 is up to 5 levels
  *lower*.
- Worst cases at CHC I:
  - harsher in 2026: {30, 21×5} gives 30 → 35, minimum +71 months;
  - more lenient in 2026: six level-22 counts under different guidelines give 27 → 22, minimum −29
    months.
- The Commission's own 2025 worked example 1 (four bank robberies at 22, 22, 22, 28) gives **31**
  under the 2025 rules and **32** under the 2026 rule (CHC I 108–135 → 121–151).
- Verified exactly: the new §3D1.1(a) list is identical to the old §3D1.2(d) list (35 guidelines),
  as the Reason for Amendment states.
- 17 guidelines that the old (d) list excluded (e.g., §§2B2.3, 2P1.1, 2L2.2, 2M3.1) are not in the
  new (b) list. Different-victim counts under them therefore lose the multi-count increment.

### 3. §2D1.1: adding a second drug can lower the base offense level by 2 [Lean]
- Crack converts at 3,571 g per gram. The Drug Quantity Table's crack thresholds are exactly the
  converted-drug-weight (CDW) thresholds × 28/100,000 (`crack_exact_ratio`). Since
  3,571 < 100,000/28 = 3,571.43, at **every one of the 13 crack thresholds** (2.8 g … 25.2 kg) the
  crack converts to less than the CDW threshold of its own level (`crack_short`).
- Note 8(B) requires that differing substances be converted and added. So crack at a threshold
  together with a small amount of any other drug falls two levels (`crack_combination_lowers`).
- 25.2 kg crack alone is level **38**. Adding 1 g heroin gives 89,990.2 kg CDW, level **36**
  (`crack_25kg`). The minimum falls by 47 months at CHC I and by up to 68 months at CHC V.
- 28 g crack is level 24. Adding 10 g marihuana gives level 22.
- The affected crack window is narrow (e.g., 25,200–25,203.0 g). But stipulations of "at least 28
  grams / 280 grams" land exactly on it. The added drug can be sizeable: up to 10.8 kg CDW at
  25.2 kg crack, i.e., 10.8 g heroin or 54 g cocaine.
- Statutory minimums can mask the effect at low thresholds (§5G1.1). At 25.2 kg the 120-month
  minimum is below both ranges.
- The same defect exists for **flunitrazepam**: 312 units is level 12 alone, and 312 units plus
  100 Schedule IV tablets is level 10 (`fluni_312`).
- **Hashish and hashish oil**: the level-16 lower bound is 5 kg / 500 g. The 1:5 and 1:50
  equivalencies require 4 kg / 400 g (`hashish_mismatch`). 4.5 kg of hashish alone is level 14,
  but the same hashish in any combination is level 16. Present in the 2018, 2025 and 2026 Manuals.
- No other drug or level is inconsistent. All 24 substance columns tile [0, ∞) with no gaps or
  overlaps.

### 4. Determinacy witnesses (two textually defensible readings, different results)
| # | Provision | Witness | Readings → result |
|---|---|---|---|
| D1 | §4A1.2(a)(2) single sentence, chains | A (90 d) and B (90 d) are separate. Add C: same instrument as A, sentenced the same day as B, no intervening arrests | transitive closure: **2 pts**; pairwise: 4 pts; before C: 4 pts. Under closure, **adding a conviction lowers the score** (III → II). Five 2-year sentences chained by four links: 15 pts (VI) → 3 (II) [Lean `w1_*`, `chain_points`] |
| D2 | same rule, "always counted separately" | A, B, C imposed the same day; arrested for A before B; A–C and C–B not separated | no partition satisfies both instructions: 3 or 6 pts [Lean `w2_*`] |
| D3 | single sentence, mixed terms | 300 d + 150 d consecutive, 360 d concurrent | served schedule (450 d): 3 pts; "longest": 2 pts [Lean `w3`] |
| D4 | §4A1.1(d) attribution | consecutive crime-of-violence terms of 50 d, 10 d, 730 d | sequential by imposition: +0; by length or marginal: +2 (3 vs 5 pts) [Lean `w4`]. The marginal reading contradicts Note 4 example 1 (gives 5, not 4) [Lean `note4_ex1`] |
| D5 | new §3D1.1(b)(2) "number of counts covered by the guidelines listed in paragraph (1)" | 2 robberies at 22 and 2 assaults at 14, all different victims | per-guideline set: **24**; all (b) counts: **26** (−12 months at CHC I). Example B excludes only the broadest reading [Lean `b2_readings`] |
| D6 | new §3D1.1(b)(1)(C) | robbery V1, conspiracy V1 (same occasion), robbery V2, all at 22 | count 3: 25; count distinct victim-occasions: 24 |
| D7 | §2D1.1 caps (Schedule IV+V ≤ 9.99 kg) vs Note 8(C)(iv) (IV ≤ 9.99, V ≤ 2.49 added) | 160,000 IV units + 400,000 V units | text: 9.99 kg → **12**; example's method: 12.48 kg → **14**. With 50,000 III units: 18 vs 20. The example prints 88.48 kg where the proviso gives 85.99 kg (same final 79.99) [Lean `caps_readings`, `example_iv`] |

### 5. Checked and found determinate or consistent (negative results, also useful)
- **Sentencing Table** [Lean]: all 258 cells meet 28 U.S.C. §994(b)(2) (46 cells with a minimum
  of at least 24 months meet it with equality, e.g., 324–405). Minima and maxima are monotone in
  level and category. Adjacent levels overlap. Every minimum lies in a defined zone (0; 1–9; 10 or
  12; ≥15), so no range has a minimum of 11, 13 or 14 months.
- **Pipeline monotonicity** [Lean `pipeline_mono`]: §3E1.1 (−2/−3 with the level-16 test), then
  §4C1.1 (−2 at 0 points), clamping to 1–43, the category cut points and the table. More levels or
  more points never lower the minimum. The only effect is the 15/16 plateau (both end at 13).
- **Order of operations**: §1B1.1(a)(4)–(6) fixes Part D → §3E1.1 → Chapter 4 (incl. §4C1.1).
  The level-16 test applies to the combined offense level. Reversing §4C1.1 and §3E1.1 would matter
  (level 17: 12 vs 13), but the text does not permit it.
- **Status points** (§4A1.1(e)): it counts "points under subsections (a) through (d)", which are
  computed after the single-sentence rule. This is determinate.
- **§3D1.4 Unit table**: it covers every half-integer ≥ 1, so the ½-unit rounding is determinate.
- **Loss and tax tables** (2025 and 2026): "more than $X … apply the greatest" partitions the line,
  with no gaps or overlaps.
- **Worked examples recomputed**:
  - multiple counts: 2025 Examples 1 and 2 (the 151 kg CDW arithmetic), the §3D1.4 Background
    15/10/10 → 17, and the 2026 Notes 3(A)–(C);
  - criminal history: §4A1.1 Note 4 (both examples), §4A1.2 Notes 3 and 11;
  - drugs: Note 8(A) oxymorphone and Note 8(C)(i)–(iv).
  All agree, except the intermediate figure in 8(C)(iv) (D7). The 2025 Example 2 bribery level of
  20 is stated and cannot be recomputed from the facts given.

### 6. Minor (reported for completeness; essentially trivia)
The Amendment 838 inflation adjustment (×1.36, with the stated rounding bands) reproduces 44 of 45
distinct old → new dollar pairs. The exception is **$200 → $300** (in §2T3.1 and §5E1.2(c)(3)
level ≤3), where the stated rule ("≤ $1,000 → nearest $50") gives $250. A nearest-$100 rule
reproduces all 45. Ten entries depend on whether the band is chosen by the inflated or the original
amount; the published values use the inflated amount. No multiplier in [1.20, 1.50] reproduces all
45 pairs under the stated rule.

## Novelty (honest)
- We found no prior formal or machine-checked treatment of the Guidelines (see STATUS_CHECK.md).
- That additional counts can add *nothing* under §3D1.4 is documented by the Commission. The
  **non-monotonicity and its exact bounds** we did not find stated anywhere.
- The 3,571 rounding is documented. Its **combination non-monotonicity**, the hashish threshold
  mismatch and the Note 8(C)(iv) cap inconsistency we did not find.
- The single-sentence chain problem may have been litigated somewhere we could not search (we had
  no Westlaw/Lexis).
- The 2026 rule is six weeks old. Its monotonicity, its envelope against 2025 and the (b)(2)
  ambiguity are new analyses of new text.
- The Sentencing Table checks confirm known design properties.

## Limitations
- Offense levels are taken as inputs. Chapter 2 is modelled only for §2D1.1 (fully, for the
  quantity tables), §2B1.1 and §2B3.1 (dollar tables).
- Chapter 4 recency, juvenile and excluded-offense rules are encoded in prose in `src/chist.py`;
  they were not searched exhaustively.
- §5G1.2 multi-count statutory interactions are discussed, not encoded.
- The criminal-history search space is small (≤ 3 priors, 4 lengths), and only the witnesses are
  proved in Lean.
- Readings are labelled "textually defensible" by us. Courts may already have settled some of them
  in particular circuits.

## Files
- `src/dqt.py`, `src/tables.py`, `src/grouping.py`, `src/chist.py`, `src/witnesses.py`: parsers,
  audits and searches.
- `work/*.log` and `work/witnesses.json`: outputs.
- `dl/`: official texts (2025, 2026; 2018 Chapter 2D).
- Lean: `lean/Formal/Sentencing/*.lean`.
- Paper: `paper/main.tex` and `paper/main.pdf`. Draft notice to the Commission: `NOTIFY.md` (not
  sent).
