# Status check: worst-case state election timelines vs. ECRA deadlines

Date: 2026-12-12. Searches were run on the web (December 2026). Local copies of the texts are in `sources/lit/`.

## Summary verdict

The general point is well known. Under the Electoral Count Reform Act of 2022 (ECRA), a state's canvass, recounts and contests for presidential electors must finish before the governor's certificate is due, six days before the electors meet. Since 2023 several organisations have told states to "work backwards" from that deadline. Only a few states were named as problems, using headline deadlines.

We found no published work that does any of the following:
- computes, state by state, the latest completion date that each state's own statutes permit in the worst case, chaining canvass, recount, recount appeal, contest and appeal with each step at its statutory maximum;
- does so with exact calendar and business-day arithmetic for 2028, 2032 and 2036;
- classifies states three ways (always feasible / feasible only if courts move faster than the statute allows / statute permits an overrun);
- lists specific internal statutory conflicts.

We also found no formalisation of state election deadlines in a proof assistant or solver. Our angle is therefore open. The facts that individual states have late deadlines, and that some states changed their law after ECRA, are **not** new and must be credited.

## What is already mapped

| Source | Date | Coverage | Worst-case chains? | States flagged |
|---|---|---|---|---|
| K. Hamilton, "State Implementation of the Electoral Count Reform Act and the Mitigation of Election Subversion Risk in 2024 and Beyond", *Yale L.J. Forum* (CLC fellow) | 22 Nov 2023 | Qualitative. Recommends states run the backwards-timeline analysis; gives examples, not a survey. | No | NH (no recount-completion deadline); KS (contest could run past the deadline, fixed by H.B. 2087); CO (recounts shortened); WI (2020 history); HI (1960 history). VA cited as compliant. |
| Campaign Legal Center, Protect Democracy and Bipartisan Policy Center, "Electing the President: From Election Day to the Joint Session" | Sep 2024 | National explainer of the ECRA timeline. | No | None (no state table) |
| Campaign Legal Center, "FAQs on State Implementation of the ECRA" and blog "States Enact Important Legislation..." | 2024 | Advice to work backwards from Dec 11, 2024; list of enacted changes. | No | Changes noted: AZ (recount/canvass/certification timelines), CO (recount), KS (contests), NV and MI (contest and recount procedures) |
| Election Reformers Network, "Helping States Comply with the Electoral Count Reform Act" | Aug 2023 | Six recommendations, including "check post-election deadlines" and "review contest and litigation procedures". | No | General |
| NCSL (W. Underhill), "What the Electoral Count Reform Act Means for States" | 16 Jan 2023 | Overview; links NCSL certification-steps page; says dates "vary widely". | No | None named |
| NASS, "Summary: State Election Canvassing Timeframes and Recount Thresholds" | Oct 2024 | All states: county and state canvass deadlines, automatic-recount thresholds (headline). | No (no contests, no recount-completion chains) | None flagged |
| EAC, "Guide to Election Certification" | n.d. (2023-24) | General guide; says any recount "would need to be resolved" before the certificate deadline. | No | None |
| Bipartisan Policy Center, "2024 Election: Key Dates Beyond Election Day" | Jan 2024 (mod. Feb 2026) | National dates only. | No | None |
| Ballotpedia, "Election results certification dates, 2024"; "Election recount laws and procedures in the 50 states" | 2024 | Headline certification dates and recount rules. | No | None |
| D. Clinger (State Democracy Research Initiative, Univ. of Wisconsin), "How State Supreme Courts Can Prevent Prolonged Election Contests" | 18 May 2026 | Survey of contest filing/decision/appeal deadlines **for non-presidential races**. It explicitly *excludes* presidential contests "because ... ECRA requires states to resolve such contests by a uniform deadline". Describes AZ Admin. Order 2024-199, PA Supreme Court's temporary 2024 expedited appeal rules, and CO's 2024 law (contests over presidential electors resolved by the state supreme court within 24 days of the election). | No | Notes that "few impose deadlines for resolving" contests (non-presidential) |
| Votebeat / Spotlight PA (C. Walker), "Can Pennsylvania meet the new tighter federal deadline..." | 28 Mar 2024 | PA: county certification deadline not enforced; precinct recount petitions delayed 2022 certification to Dec 22. | No | PA |
| Election Law Blog posts (2022) on ECRA timing ("There's plenty of time for litigation under the ECRA"; "State legislatures should examine their election codes...") | 2022 | Commentary; recommends backwards analysis and expedited state procedures. | No | General |

## States previously flagged as at risk, and why
- **Pennsylvania**: precinct-level recount petitions and the lack of a mechanism to force county certification (Votebeat 2024).
- **New Hampshire**: no statutory deadline for completing recounts (Hamilton 2023).
- **Kansas**: contest procedure could formerly run past the deadline. Fixed by H.B. 2087, which ties contests to 3 U.S.C. § 5 (Hamilton 2023).
- **Colorado**: recount timeline shortened in 2023, and a 2024 statute requires presidential-elector contests to be resolved by the state supreme court within 24 days (Hamilton 2023; Clinger 2026).
- **Arizona, Nevada, Michigan**: changed their timelines after ECRA (CLC). Arizona's Supreme Court also issued AO 2024-199 for the 2024 cycle only.
- **Wisconsin**: the 2020 recount-appeal litigation ran past the old safe-harbor date (historical). 2025 AB 374 proposes completing canvass, recount and pre-certification steps within 36 days (bill analysis, docs.legis.wisconsin.gov/2025/related/proposals/ab374.pdf).

## Post-2022 state changes found (secondary sources; checked against statutes in the state files)
AZ (2024: canvass, recount and certification dates moved), CO (2023 recount; 2024 contest), KS (H.B. 2087), MI (2023), NV (2023), CA (presidential-elector canvass at 28 days and Secretary of State certification at 32 days, per NASS Oct 2024), WI (2025 AB 374, a proposal). Pennsylvania Supreme Court expedited-appeal rules and Arizona AO 2024-199 were **court orders for 2024**, not statutes.

## Prior formal or computational work
A web search found no proof-assistant or constraint-solver formalisation of election-law calendars. A 2016 thesis applies formal methods to vote casting and counting, not to legal deadlines. Catala and similar projects formalise tax and benefits law, not election calendars.

## Gap and our angle
1. **Worst-case chains.** No existing table chains recount → recount appeal → contest → appeal at their statutory maxima and compares the result with E+36 (certificate deadline) and E+41 (last day for court-ordered revisions under 3 U.S.C. § 5(c)(1)(B)).
2. **Exact arithmetic per year.** Business-day counts, state holidays (Veterans Day, Thanksgiving, the day after Thanksgiving) and weekend roll-over rules make the answer depend on the year. A useful structural fact, proved in this project: the meeting of the electors always falls exactly 42 days after election day, so calendar-day offsets are year-invariant and only business-day and holiday effects vary.
3. **Statute-cited, machine-checked.** Every deadline carries a citation and a verbatim quote, and each infeasibility or conflict is a Lean theorem checked by `decide`.
4. **Conflicts.** Internal inconsistencies (a deadline before the event it depends on; two statutes setting different dates; stale references to the repealed "safe harbor" text of 3 U.S.C. § 5) have not been catalogued.

The novelty claim must be modest: the method and the complete worst-case table are new. The broad concern, and several individual state issues, were already known.

## Sources
- https://yalelawjournal.org/article/state-implementation-of-the-electoral-count-reform-act-and-the-mitigation-of-election-subversion-risk-in-2024-and-beyond
- https://campaignlegal.org/sites/default/files/2024-09/ElectingthePresident_FromElectionDaytotheJointSession.pdf (text: sources/lit/clc.txt)
- https://campaignlegal.org/sites/default/files/2024-09/ECRA%20State%20Implementation%20FAQs.pdf
- https://campaignlegal.org/update/states-enact-important-legislation-update-election-laws-ahead-presidential-election
- https://www.electionreformers.org/articles/helping-states-comply-with-the-electoral-count-reform-act
- https://www.ncsl.org/resources/details/what-the-electoral-count-reform-act-means-for-states
- https://www.nass.org/sites/default/files/reports/summary-canvass-certification-laws-oct2024.pdf (text: sources/lit/nass_canvass_oct2024.txt)
- https://www.eac.gov/sites/default/files/electionofficials/postelection/Guide_to_Election_Certification_EAC.pdf (text: sources/lit/eac_cert_guide.txt)
- https://bipartisanpolicy.org/blog/2024-election-key-dates-beyond-election-day
- https://statedemocracy.law.wisc.edu/assets/files/Report_How-State-Supreme-Courts-Can-Prevent-Prolonged-Election-Contests.pdf (text: sources/lit/sdri_contests.txt)
- https://www.votebeat.org/pennsylvania/2024/03/28/federal-ecra-deadline-certification-election-results-recount-petitions
- https://electionlawblog.org/2022/theres-plenty-of-time-for-litigation-under-the-electoral-count-reform-act/
- https://ballotpedia.org/Election_results_certification_dates,_2024
- https://docs.legis.wisconsin.gov/2025/related/proposals/ab374.pdf
