# STATUS_CHECK: determinacy and consistency of the US Sentencing Guidelines calculation rules

Date: 2026-12-12. The check was done before any computation and updated once the results were in.

## 0. What changed while we were looking

The **2026 Guidelines Manual took effect on 1 November 2026, six weeks ago**, and it rewrote the
multiple-count rules. Amendment 840 deleted §§3D1.2–3D1.5 (grouping into Groups of Closely Related
Counts, the Unit table) and replaced them with a single §3D1.1. That section has three parts:
- (a) aggregation for a listed set of guidelines;
- (b) an add-by-count table for a second listed set (2 counts +2, 3 +3, 4–5 +4, 6+ +5);
- (c)/(d) "highest offense level" for everything else.

Amendment 838 adjusted every monetary table for inflation (×1.36). It changed the §2B1.1 loss table
from $6,500/$15,000/… to $9,000/$20,000/…. Amendment 839 added "fentanyl-related substances".
Chapter 4 (criminal history) did not change between 2025 and 2026. A diff of our extracted text
confirms this.

The 2025 unit system is still live law in two ways:
- **Ex post facto use.** Under §1B1.11 and *Peugh v. United States* (2013), a defendant whose
  offense predates 1 Nov 2026 must be sentenced under the 2025 Manual if the 2026 Manual gives a
  higher range.
- **Past sentences.** It governs every sentence already imposed (appeals, §2255, and §3582(c)(2)
  motions).

The research question therefore has two versions: 2025 and 2026. We audit both, and we audit how
the two relate to each other.

Sources: the official PDFs from ussc.gov were extracted with `pdftotext -layout` into `dl/`
(8.8 MB in total). They are:
- 2026: Chapters 1, 2A–C, 2D, 3, 4, 5, the Sentencing Table, and the Supplement to Appendix C
  (amendments 837–843);
- 2025: Chapters 2D, 3, 4 and 5, and the Sentencing Table;
- 2018: Chapter 2D (history check only);
- the 2026 Amendments-in-Brief on multiple counts.

## 1. Prior formalisations and "rules as code"

| Work | Scope | Overlap with us |
|---|---|---|
| Catala (Merigoux, Chataing, Protzenko 2021, arXiv 2103.03198); Lawsky's formalisations of IRC §121 etc.; CUTECat (arXiv 2410.18212) | tax and benefits law, default logic, a verified compiler | none on sentencing |
| "Law and Order: Tax Law Autoformalization" (arXiv 2610.02792, Oct 2026) | Lean, tax | none on sentencing |
| Korean sentencing-guideline neuro-symbolic system (arXiv 2607.19740, 2026) | Z3 ranges for Korean traffic offences | different jurisdiction; no audit of the rules |
| Lexifina "US law in Lean, 2,365 logic errors" (press, Dec 2026) | USC, CFR, Constitution | the Guidelines Manual is not in the USC/CFR, and the article does not mention it |
| "Closing the loop: formally verified law as reward signal" (arXiv 2606.23913) | LLM training | none |
| USSC Guideline Range Calculator, Drug Conversion Calculator, Interactive Sentencing Calculator; commercial calculators (federallawyers.com grouping/criminal-history estimators) | implement one reading of the rules | no consistency or determinacy analysis; not formal |

We found **no prior machine-checked formalisation of the US Sentencing Guidelines**. We also found
no systematic determinacy search over its calculation rules.

## 2. What is already known (we do not claim it)

- **Unit-system "cliffs".** The 2025 §3D1.4 Background states that Groups 9 or more levels below
  add nothing, so additional counts can add zero levels. It calls this a design choice and leaves
  the slack to the court's choice within the range. Commission training materials (2015–2023 slides)
  describe the mechanics. "Additional counts can add nothing" is known. We found no statement that
  the unit system is **non-monotone**, that is, that adding a count or raising one count's level can
  *lower* the combined level, nor any bound on how much it can lower it. Search terms tried:
  "combined offense level" anomaly, "perverse" multiple counts, "lower" combined offense level
  units.
- **Overlapping ranges and the 25%/6-month rule.** The table was built to satisfy 28 U.S.C. §
  994(b)(2), and overlapping adjacent ranges are a documented design feature. Our check that
  confirms both is a re-derivation, not a discovery.
- **The crack ratio 3,571.** The Commission's 2010–2011 FSA materials state that 1 g crack = 3,571
  g marihuana was "derived by dividing 100,000 by 28". That rounding is therefore documented.
  We found no source that observes its consequence: crack quantities at a Drug Quantity Table
  threshold fall *below* the converted-drug-weight threshold. Adding a second drug can then lower
  the base offense level.
- **Single-sentence rule.** The 2007 amendment (709), the 2015 amendment (795), and splits on
  whether a citation or summons is an "intervening arrest" (9th vs 3rd Cir.) are known. The
  Eighth Circuit's handling of how points are attributed within a single sentence, which Amendment
  795 resolved for predicates, is known. **Chains** (A linked to C, C linked to B, A not linked to
  B) and the conflict with "always counted separately" were not found in case law or Commission
  materials. Our search was web-only and not exhaustive of Westlaw/Lexis, so this item may have
  been litigated somewhere.
- **2026 multiple-count amendment.** The Commission estimates that 93% of the 10,807 FY2024
  multiple-count cases are unchanged and that the mean sentence moves from 99.5 to 98.9 months.
  It gives no worst-case figures. Its own deleted 2025 example 1 is not recomputed under the new
  rule in any Commission document we found.

## 3. Last-30-days scan (arXiv, SSRN, GitHub, news; Nov 12 – Dec 12, 2026)

- arXiv: no US-sentencing formalisation. The new Lean/tax and Korean-sentencing papers are listed
  above.
- SSRN and web: commentary on the 2026 amendments (simplification, multiple counts, inflation) is
  descriptive. We found no audit.
- GitHub: no open-source formal Guidelines calculator surfaced.

## 4. Pivot and what is new

The following are new, to the best of our search:
1. **Exact non-monotonicity bounds for the 2025 unit system** (Lean, general theorems):
   - adding a Group can lower the combined level by at most 2 levels, and 2 is attained;
   - raising one Group's level can lower it by at most 4 levels, and 4 is attained;
   - a concrete ten-bank-robbery witness in dollars: taking $6,000 more lowers the minimum by 60
     months.
2. **Proof that the 2026 rule is monotone**, plus the exact envelope of the change between 2025 and
   2026, −5..+5 levels by case class. The Commission's own flagship example moves 31 → 32.
3. **A drug-combination non-monotonicity.** It occurs at all 13 crack thresholds and at 312
   flunitrazepam units: adding a second drug lowers the base offense level by 2. At 25.2 kg of
   crack plus 1 g of heroin the minimum falls by up to 68 months.
4. **The hashish and hashish-oil level-16 thresholds** are inconsistent with the 1:5 and 1:50
   equivalencies. This is in 2018, 2025 and 2026.
5. **Note 8(C)(iv)** applies the Schedule IV/V caps differently from the provisos it illustrates,
   and the two readings differ by 2 levels on other facts.
6. **Determinacy witnesses in Chapter 4** (chain closure, the conflict with "always separate",
   mixed consecutive/concurrent sentences, §4A1.1(d) attribution order) and in the new §3D1.1(b)(2)
   (which counts are counted).
7. **Negative and confirmatory results with proofs**: the Sentencing Table, the zones, the pipeline
   monotonicity, the §3E1.1 order of operations, and the status points.

The inflation rounding audit (one $200→$300 discrepancy) is minor, and we report it as such.
