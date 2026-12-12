# Can every state finish a presidential election before the federal deadlines? Worst-case results, December 2026

**Question.** Each state's own statutes allow some longest timeline for a presidential election: every optional recount and contest is used, and every step takes the maximum time the statute allows. Does that timeline end before the federal deadlines of 3 U.S.C. as amended by the Electoral Count Reform Act of 2022 (ECRA)?

**Scope.** We read the official statute texts for 16 states, cited section by section: AZ, CA, FL, GA, IL, MI, MN, NC, NH, NV, NY, OH, PA, TX, VA and WI. The other 34 states and DC come from secondary compilations (NCSL, NASS) with partial spot checks, and are reported separately at lower confidence. Election years covered: 2028, 2032 and 2036.

This is a descriptive, nonpartisan legal-timing analysis. It does not predict that any deadline will be missed. It does not say how a court would resolve a conflict, and it is not legal advice. Federal law has its own answers to several of these situations: the federal deadline binds regardless of state law, and court-ordered changes count only if relief is granted before the electors meet.

## 1. Federal deadlines (machine-checked)

| | 2028 | 2032 | 2036 |
|---|---|---|---|
| Election day E | Tue Nov 7 | Tue Nov 2 | Tue Nov 4 |
| Certificate of ascertainment due, 3 U.S.C. 5(a)(1) (E+36) | Wed Dec 13 | Wed Dec 8 | Wed Dec 10 |
| Last day for court-ordered relief, 5(c)(1)(B) (E+41) | Mon Dec 18 | Mon Dec 13 | Mon Dec 15 |
| Electors meet, 3 U.S.C. 7 (E+42) | Tue Dec 19 | Tue Dec 14 | Tue Dec 16 |

**Theorem (Lean, all years).** The electors always meet exactly 42 days after election day. Election day is always a Tuesday, so E+k falls on the same weekday every year; for example, E+40 is always a Sunday.

A deadline counted in calendar days from E therefore sits in the same place relative to the federal deadlines every year. Year-to-year differences come only from three sources:
- holidays (Thanksgiving is E+16 in 2028 but E+23 in 2032 and 2036, and Veterans Day moves);
- business-day counts;
- deadlines fixed to calendar dates, such as "first Monday in December".

## 2. Method (summary)

Each state's timeline is a set of events with dependencies and statutory deadlines: calendar or business-day offsets, fixed dates, "not less than k days after" delays, or no limit at all. Every deadline carries its citation and a verbatim quote. The quotes were checked by script against the saved official texts: **409 of 409** were found for the 16 full states, and 155 of 155 verified quotes for the sweep jurisdictions.

We compute the latest lawful date of every step in two ways:
- **G (provision by provision):** each step at its own maximum, given how late its predecessors can be.
- **L (all provisions at once):** the latest schedule that violates no provision.

We also use two assumptions about steps with no statutory limit:
- **MIN:** courts and officials act instantly.
- **MAX:** such steps are unbounded.

Two kinds of step are compared with the federal deadlines:
- **Certificate path (vs E+36):** steps the governor's certificate waits for, plus administrative steps.
- **Litigation that runs alongside the certificate (vs E+41).**

Classes:
- **A — always feasible:** the timeline fits even with every step at its statutory maximum.
- **C — feasible only if courts or officials move faster than the statute requires:** some step has no statutory limit.
- **K — conflict-dependent:** the provisions read one by one permit an overrun, but reading every provision together does not. The statutes are internally inconsistent, and the timeline fits only if a later cap is read to override earlier windows.
- **I — infeasible under state law:** even reading every provision together, with instant courts, finite statutory periods permit the step after the federal date. I? marks a result that rests on text we could not verify on an official site.

Deadlines that exist only in federal law (no state statute dates the governor's certificate) are **not** treated as state-law limits.

Verification:
- Python with exact `datetime` arithmetic and each state's holidays, plus the observed-day rules.
- An independent Z3 encoding of the same constraint system. It agrees for all 51 jurisdictions, every year and scenario (0 mismatches).
- Lean 4: 418 theorems (10 calendar theorems; 408 in 27 state files covering the 16 full states and the 11 sweep jurisdictions with findings), all checked with `decide` or `omega`.
  - The calendar theorems hold for all years.
  - For each state and year, Lean's evaluator reproduces the solver's G values.
  - Each **I** finding comes with an explicit schedule that satisfies *every* statutory constraint and has the step after the federal date.
  - Each conflict comes with a schedule that satisfies all constraints of the events the conflicted step depends on, while the step's own deadline falls before one of them.

## 3. Results: the 16 states read in full

Each cell gives the certificate level / litigation level, in the same order for 2028, 2032 and 2036.

| State | Certificate path | Litigation | Combined | What drives it (2028 dates) |
|---|---|---|---|---|
| **WI** | A A A | A A A | **Always feasible** | 2025 Wis. Act 214: every step is bounded. Recount appeals end by E+32/33; the Supreme Court's order counts only if issued by E+41. |
| **MI** | C C C | C C C | Courts/officials | ECRA timetable (2023 PA 269, 2024 PA 74). Unbounded items: AG quo warranto, mandamus against the Board, and the day-for-day UOCAVA extension (168.759a(16)). |
| **NV** | C C C | C C C | Courts/officials | Presidential schedule in NRS 293.424 (2023). The contest must be decided before the certificate deadline; only the appeal is unbounded. |
| **PA** | C C C | C C C | Courts/officials | No statutory deadline after the unofficial returns: county certification (5 days after an open-ended count, or after any recount), the Secretary's tabulation "forthwith", the governor's certificate, and contest decisions. |
| **NH** | C C C | C C C | Courts/officials | Confirmed: no recount-completion deadline (RSA 660:5 allows suspension "until the discrepancy is resolved"), no deadline for the Secretary's canvass, and no limit on Ballot Law Commission or Supreme Court decisions. |
| **VA** | C K C | C K C | Courts/officials; **conflict in 2032** | The State Board meets by the first Monday in December and may adjourn 3 days: E+30 in 2028/2036 but **E+37 in 2032** (Thu Dec 9 vs certificate deadline Wed Dec 8). Recounts and contests must finish by E+36, but a recount hearing can be at E+37 and a contest answer at E+40 (E+44 and E+47 in 2032). |
| **OH** | K K K | A A A | **Conflict** | A recount application by E+36 (5 days after an E+31 declaration) may start up to 10 days later (E+46). R.C. 3515.041 requires completion by E+36 and cites the repealed text of 3 U.S.C. 5. |
| **NY** | K K K | I I I | **Infeasible (litigation); conflict (certificate)** | The state board meets by E+34 and may adjourn up to 5 days (E+39), but 12-102 requires the lists, which include the board's determination, by E+36. A canvass challenge under 16-106 can be filed until E+66. The cure deadline for a UOCAVA ballot received at E+13 (E+27) falls after the county statements are due (E+25). |
| **NC** | I I I | A A A | **Infeasible (certificate)** | With the 10-day adjournment the state canvass ends E+31, and the State Board certificate issues 6 days later, at **E+37 (Thu Dec 14, 2028)**. The governor acts only on receipt, and state law requires receipt only "before the Electoral College meeting" (E+41). Votes may also be recast for 14 days after the canvass (E+45), which conflicts with the E+37 certificate. |
| **TX** | I I I | K K K | **Infeasible (recount)** | State canvass by E+33 (always a Sunday). Recount petition by the 3rd business day (E+36), approval E+40, recount held at least 7 days later, **E+47 at the earliest — after the electors meet**. No completion deadline, and a pending recount holds up the electors' certificates of election. The contest petition window runs to E+43, but the Governor must decide by E+35 (conflict). |
| **AZ** | C C C | I I I | **Infeasible (contest)** | Contest filed by E+25, hearing by E+40 (10 days plus a 5-day continuance), judgment within 5 days after submission: **E+45 (Fri Dec 22, 2028)**, after the electors meet. The automatic recount has no completion deadline. Provisional verification is due within 5 calendar days (16-584(D)), but ID may be supplied through the 5th business day (16-550(A)): E+8 in 2028/2036 because of Veterans Day, E+7 in 2032. |
| **GA** | C C C | I I I | **Infeasible (contest)** | The governor certifies by E+18, one of the earliest dates. The recount request comes after certification, with no completion deadline. Contest within 5 days of (re)certification; return day at least 5 days after service; hearing fixed within 20 days of the return day, so **E+51**. Appeal within 10 days (E+61). |
| **IL** | C C C | I I I | **Infeasible (contest)** | Board canvass E+31, Governor E+36: zero slack. Elector contests fall under the general article, filed within 30 days of the declaration (**E+61**), hearing at least 10 days after service. |
| **MN** | C C C | I I I* | **Infeasible (contest)*** | *Only if ch. 209 applies to electors; its text omits them. Contest notice by E+23, trial within 20 days (**E+43**), appeal 10 days. In 2028 the E+16 canvass day is Thanksgiving; with the holiday rule the board meets E+20. |
| **FL** | C C C | I? I? I? | Courts/officials; infeasible if the appellate rule is as quoted | Canvass E+14; contest by E+24 with no decision deadline; the 30-day appeal (Fla. R. App. P. 9.110(b), not retrieved) would run to E+54. The recount trigger is computed (E+4, E+9) before overseas presidential ballots stop arriving (E+10). |
| **CA** | I? I? I? | K K K | **Conflict (contest); infeasible (recount) on mirror text** | The SoS certifies electors at E+32 (always a Saturday). A voter recount may be requested E+31–E+35 and started up to 7 business days later (E+44), with no completion deadline. The contest window (10 days after declaration, E+42) closes after the §16003 final-judgment date (E+36). Code text is from california.public.law because leginfo blocks automated access. |

### Internal statutory conflicts proved in Lean (2028; the same in 2032 and 2036 unless noted)
1. **OH:** recount completion cap E+36 (R.C. 3515.041) precedes the latest lawful recount start, E+46 (3515.02, 3515.03, 3505.35).
2. **NY:** governor's lists due E+36 (12-102) precede the latest lawful state canvass, E+39 (9-216(2)). County elector statements due E+25 (9-214) precede the latest cure deadline, E+27 (9-209(3)(e)).
3. **NC:** State Board certificate (E+37, 163-182.15(b)) precedes the end of the vote-recasting window (E+45, 163-182.12).
4. **TX:** Governor's contest decision deadline E+35 (243.012) precedes the latest hearing permitted by the petition and answer periods (243.003, 243.005).
5. **VA:** recount completion (E+36, 24.2-801.1(E)) precedes the latest preliminary hearing (E+37; E+44 in 2032). Contest completion (E+36, 24.2-805) precedes the latest answer (E+40; E+47 in 2032).
6. **CA:** final judgment in elector contests (E+36, §16003) precedes the statutory hearing schedule (§§16401(c), 16500, 16600). Mirror text.
7. **MI:** expedited state canvass (E+13, 168.842(3)) precedes the default county deadline (E+14, 168.822(1)) unless the Secretary orders the optional 10th-day county deadline.
8. **AZ:** provisional verification (5 calendar days) precedes the ID-cure deadline (5th business day).

### Stale federal references (pre-ECRA text still in force)
- **OH** R.C. 3515.041: "As required by 3 U.S.C. 5".
- **VA** 24.2-801.1(E) and 24.2-805: "in accordance with the provisions of 3 U.S.C. § 5". Also 24.2-209.1 (the 2026 compact), which refers to the safe-harbor day.
- **NV** NRS 298.055 and 298.085: certificate "pursuant to 3 U.S.C. § 6" (now the Archivist section).
- **NC** 163-213: invokes 3 U.S.C. § 2 (repealed 2022) and "the date for settling controversies specified by 3 U.S.C. § 5". 163-211 still uses the pre-2022 "first Monday after the second Wednesday" meeting date, while 163-210 uses the Tuesday.
- **IL** 10 ILCS 5/21-3: certificate to "the Secretary of State of the United States".

In several of these (OH, VA) the 6-day figure happens to equal the new E+36 deadline, so the date still works even though the stated legal basis is obsolete.

### Year-specific effects
- **VA 2032:** State Board E+34 to E+37, after the E+36 deadline. 2028 and 2036 give E+27 to E+30.
- **NV:** contest filing E+23 in 2028 but E+27 in 2032/2036 (Thanksgiving and Family Day).
- **AZ:** cure E+8 (2028, 2036) vs E+7 (2032), because Veterans Day 2028 (a Saturday) is observed on Friday Nov 10.
- **MN 2028:** the fixed E+16 canvass day is Thanksgiving.
- **WI:** circuit appeal E+23 (2028) vs E+24 (2032/2036).

## 4. The other 34 states and DC (secondary sources, lower confidence)
**Screening only.** These 35 jurisdictions were encoded from NCSL/NASS compilations. Official statute text was then spot-checked for 28 of them, and every deadline marked verified was read in official text (155/155 quotes found by script). NM, IN, AL, MS, TN and HI could not be checked (403 errors, JavaScript-only or subscription sites, Cloudflare). AR, ID, IA, ME, MO, MT and SD rest on the compilations only. Every finding below needs confirmation before it is relied on. Full table: `out/summary.md` and `paper/table_sweep.tex`.

**Certificate path past E+36.** Each item is proved in Lean from the encoded data.
- **North Dakota (official text):**
  - a statewide recount can be fixed as late as E+38 (16.1-16-01);
  - a contest petition can be filed within 10 days of the proclamation, so E+40 (16.1-14-09), and heard within 15 days, so E+55 (16.1-14-10);
  - the governor transmits the certificate only after any contest is decided (16.1-14-03, -13).
- **Massachusetts (official text):** electors are "deemed to be elected" only "at the expiration of fourteen days from the date of such proclamation" (c. 54 §118). The proclamation follows the 15-day transmission and the 10-day examination, so this falls as late as E+39. Whether the federal certificate may issue before that is a reading question.
- **Nebraska (official text):** certificates of election are due "within forty days after the election" (E+40, §32-1040), and the state canvassing board may adjourn from day to day. It is not clear whether §32-1040 governs the certificate of ascertainment.
- **Oregon (official text):** a presidential recount demand may be filed until 5 business days after the declaration (ORS 258.161(9)), as late as E+43, after the electors meet. The recount has no completion deadline. ORS 248.370 (2024) requires the certificate by E+36.
- **West Virginia (I?):** county certificates are due 30 days after a recount, up to E+40 (§3-6-11). The governor's proclamation has no date.
- **South Carolina (conflict):** §7-19-70(D) (2023) requires the certificate at E+36. A protest can be filed at E+30 and heard as late as E+55, and the board sits "until a conclusion has been reached" (§§7-17-260, -270).

**Litigation past E+41:**
- **Delaware:** a special board by Dec 20 and certification by Jan 1 (tit. 15 §§5927-5928).
- **New Jersey:** trial 15-30 days after a petition filed as late as E+32, so E+62.
- **Utah:** a contest can be filed within 40 days after the canvass (E+60).
- **New Mexico (I?, not verified):** contest within 30 days after the certificate (E+61).

**Other observations:**
- **Wyoming:** §§22-19-104/106 still set the electors' meeting on the Monday after the second Wednesday, one day before the ECRA date.
- **Alaska:** §15.30.070 has the same stale Monday date, but a savings clause defers to Congress.
- **Arkansas (compilation only):** the county canvass (E+8) precedes the UOCAVA receipt deadline (E+10).
- **Colorado:** the 2024 law (§1-11-204) fits. Its recount provisions say the 24th day in one place and the 27th in another.
- **Remaining jurisdictions:** all are classed C. Their certificate depends on an undated governor's act or on steps with no statutory limit.

**Errors corrected in the compilations:**
- Oregon's state deadline is 37 days (not 30).
- Maryland's is 30 days (not 35).
- Rhode Island's recount window is 9 days (2026 amendment).
- One compilation cites Utah's recount provision as its contest statute.


## 5. Novelty (see STATUS_CHECK.md)
Since 2023 the advice to "work backwards" from the ECRA deadline has been widespread (Hamilton 2023; CLC/Protect Democracy/BPC 2024; ERN 2023; NCSL 2023). Individual issues were already known:
- New Hampshire's lack of a recount deadline;
- Pennsylvania's recount petitions and certification enforcement;
- Kansas and Colorado's post-ECRA fixes.

We found no prior state-by-state **worst-case chain** computation, no exact per-year date arithmetic, no machine-checked findings, and no catalogue of the specific internal conflicts above.

## 6. Caveats
- **Pennsylvania:** we read the static statute files on legis.state.pa.us because palegis.us was unavailable. 2023–2026 acts could not be checked.
- **Georgia:** we used the public-domain code release through the 2022 session, with the 2024 and 2026 acts overlaid.
- **New York:** the text is the Legislature's LRS site, current through 2026 ch. 416.
- **California:** the text is from a mirror (verified=false).
- **Court rules:** appeal windows that come from court rules are marked unverified, except California CRC 8.104.
- **Minnesota:** the contest findings assume ch. 209 reaches presidential electors, which its text does not clearly do.
- **What the model does not cover:**
  - Courts can shorten time by rule or order; Arizona and Pennsylvania did so for 2024 only.
  - Federal law independently binds.
  - The L reading assumes every optional proceeding is invoked.
- **Lean scope:** the theorems certify the date arithmetic and the logic of each finding given the encoded data. They do not certify the transcription of the statutes, which rests on the quotations.

## Files
- Data: `data/states/*.json`; sources: `sources/<STATE>/`; literature: `sources/lit/`.
- Code: `src/edcal.py` (calendar), `src/solve.py` (solver), `src/z3check.py`, `src/check_quotes.py`, `src/export_lean.py`, `src/report.py`, `src/run_all.sh`.
- Outputs: `out/results.json`, `out/summary.md`, `out/findings.md`, `out/year_effects.md`.
- Lean: `lean/Formal/ElectionDeadlines/{Calendar,Model,St*}.lean`.
- Paper: `paper/main.tex` and `paper/main.pdf`.
