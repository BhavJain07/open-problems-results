# Prior-art status check: do US RCV statutes determine a unique winner? (checked 2026-12-12)

**[V]** = checked directly (fetched the paper, repo or page). **[I]** = inferred, or only seen in search snippets.

## Bottom line

One recent paper does closely related work: **Horowitz, "Counting by the Book: Verifying Alaska's Ranked-Choice Elections"** (arXiv 2610.36494, 27 Oct 2026; Lean 4 repo `lucyhorowitz/FVDemocracy`). It is about Alaska only. On Alaska's statute it already covers:
- the overvote readings (Stop vs Truncate);
- the duplicate-ranking readings (Retain / Remove / Hybrid);
- the "stateless" re-evaluation reading.

Its future-work section names two things we do here: Maine's statute-versus-rule discrepancy, and "generate distinguishing examples ... identify when these differences can affect election outcomes". So our overvote witnesses for Maine and Alaska are **extensions of Horowitz's observations, not new observations**. We cite her for them.

What we found nowhere else, after the searches listed below:
1. **Winner-changing ballot profiles, proved in Lean,** across six jurisdictions' texts.
2. **Maine §723-A(2-A) against (1)(D).** The 2025 excluded-candidate clause contradicts the exhausted-ballot definition.
3. **Batch elimination definitions.** NYC, Hawaii, Minneapolis and former Maine define "mathematically impossible to be elected". Three problems:
   - The ballot-level reading of that definition is unsound once combined with Hawaii's and Minneapolis's clause (2).
   - The "not enough to surpass" wording (≤) eliminates candidates who can still win by lot.
   - The NYC Charter's batch predicate differs from RCTab's batch rule.
4. **Minneapolis.**
   - The literal "repeat candidate ranking" reading changes who wins.
   - Minneapolis's one-surplus-at-a-time STV (§167.70(c)(1)d) differs from simultaneous transfer. Portland and RCTab use simultaneous transfer, including RCTab's `2013_minneapolis_park` test configuration.
   - Minneapolis's batch rule can leave seats unfilled in a multi-seat count.
5. **Utah 20A-4-603.**
   - Multi-seat counting under (7)–(8): "restart" and "continue" readings elect different candidates.
   - The "more than 50% of the valid rankings counted" reading can leave no winner.
6. **Maine Rule ch. 535 §4.** The rule still cross-references statute paragraphs A and G (batch elimination / "mathematically impossible") that PL 2023 c. 304 repealed.

## 1. Closest prior work

- **Horowitz 2026, arXiv 2610.36494** [V] (full PDF read). Scope: Alaska AS 15.15.350 and 6 AAC 25.072.
  - She formalizes a "statutory model" and a "reproduction model" in Lean 4.
  - On 115 real contests she finds 75 ballot records counted differently, with **no winner changed**.
  - Taxonomy: Truncate vs Stop (overvotes); Retain / Remove / Hybrid (duplicates).
  - She discusses the stateless (re-evaluate every round) reading and rejects it for Alaska, because inactive ballots are "no longer tabulated".
  - Alaska only. No batch elimination, no multi-seat counting, no constructed winner-flipping profiles. Future work names Maine and the generation of distinguishing examples.
  - Repo `lucyhorowitz/FVDemocracy` (created 2026-10-18, last push 2026-11-02) [V] contains only Alaska modules.
- **Free & Fair `formal-rcv`** (Rocq/Coq, based on San Francisco's law) [I, via Horowitz §5 and search]. It flags an ambiguity in SF's overvote treatment and adopts an interpretation; its top-level correctness proof is incomplete.
- **Verified STV and IRV counting:**
  - Pattinson & Schürmann, "Vote counting as mathematical proof" (2015).
  - Ghale, Goré, Pattinson, "Modular formalisation and verification of STV algorithms" (E-Vote-ID 2018); Ghale, Pattinson, Kumar, Norrish, verified certificate checking in HOL4/CakeML.
  - Beckert, Goré, Schürmann et al., "Verifying voting schemes" (2014).
  - Dafny verification of IRV and STV (arXiv 2512.21084) [I, snippet].
  - All of these verify an implementation **against one fixed specification**. None compares several readings of a statute, or a statute against a tabulator configuration.
- **Lexifina (lean-us-law)** formalizes US federal statutes in Lean [V, via lean-frontiers/NONTECHNICAL.md]. It has no election-tabulation work.

## 2. Empirical and audit work

- **Alameda County / Oakland Unified District 4, November 2022** [V, news]:
  - The county's tally system was configured to treat a skipped ranking as suspending the ballot, instead of advancing to the next choice.
  - The certified winner was wrong. FairVote and the California RCV Coalition found the error; the county corrected the result in December 2022 and the dispute went to court.
  - McCune & Graham-Squire discuss Alameda's skip practice (arXiv 2303.05985) [I].
  - That was a configuration-versus-rule error on real ballots. Our Minneapolis/RCTab-configuration witness is the same *kind* of error, shown in the abstract.
- **Alaska 2022 analyses** [I]:
  - Graham-Squire & McCune: reproduced the special general and found a Condorcet failure and paradoxes.
  - Alvarez-Rivera (Fruits & Votes): identified the duplicate-ranking treatment needed to reproduce the published results.
  - Pacuit: overvote and skip treatment in the special election.
- **"Wack; Ornstein et al." RCV tabulation audits:** I could not identify these specific works from the brief. No paper by those names appeared in the searches, so they are not cited. **[unverified]**
- **Batch elimination is described as outcome-neutral** by FairVote's explainer and Multnomah County's July 2026 note. Multnomah's note also says batch elimination is used in all NYC RCV contests [V].
  - Both describe the strict bottom-block rule ("combined total less than the next candidate").
  - Neither discusses the statutory *definitions* of "mathematically impossible", which differ from that rule. A 2025 preprint on elimination procedures (Research Square rs-8049642) studies tie effects in general, not statutory batch rules [I].

## 3. Law-review and legal commentary

- Pildes & Parsons, "The Legality of Ranked-Choice Voting" (Cal. L. Rev.) [I]. On the majority denominator they recommend counting active votes in the final round when the text is ambiguous. That relates to our Utah denominator witness, but they do not analyze Utah's text.
- The University of Cincinnati Law Review article on RCV ballot errors [I] discusses exhaustion and overvotes at a policy level.
- I found **no** law-review article that constructs ballot profiles on which two readings of one statute give different winners.

## 4. Tabulator side (RCTab)

- RCTab source, `BrightSpots/rcv@0baae668`: `Tabulator.java` and `CastVoteRecord.java` read directly [V].
  - Exhaustion is sticky (`if (cvr.isExhausted()) continue`).
  - `exhaustImmediately` truncates at any rank holding two or more marks.
  - Batch elimination is strict and bottom-block (`runningTotal.compareTo(currentVoteTally) < 0`), applied only to blocks of two or more candidates.
  - Multi-winner surplus fraction and transfer values are truncated to `decimalPlacesForVoteArithmetic`.
- The repo's jurisdiction-named configurations are **test fixtures**, not certified jurisdiction configurations: `2018_maine_governor_primary`, `2024_alaska_dominion`, `2013_minneapolis_mayor`, `2013_minneapolis_park`, `2015_portland_mayor` (Portland, **Maine**) [V]. We say so wherever we use them.

## 5. Jurisdictions: what was retrieved

| Jurisdiction | Text used | Status |
|---|---|---|
| Maine | 21-A M.R.S. §723-A (current, incl. PL 2025 c. 363); 29-250 CMR ch. 535 §4 (LII copy; still cites repealed ¶¶A, G) | [V] |
| Alaska | AS 15.15.350 (akleg print view) | [V]. No batch elimination in the current text. The 2024 repeal measure failed [from memory, not re-verified]. I found no 2024–2026 amendment to the tabulation clauses. |
| Hawaii | HRS §11-100 [L 2022, c 47, §2] | [V] |
| NYC | Charter §1057-g, as approved Nov 2019 (2019 Charter Revision Commission final report) | [V]. amlegal blocks automated access, so later amendments are unchecked. |
| San Francisco | Charter §13.102 (2002 Prop A text, FairVote archive) | [V]. Current amlegal text unchecked. |
| Minneapolis | Code ch. 167 (copy hosted by Town of Amherst MA, through 2013-Or-055) | [V]. Matches Municode snippets [I]. |
| Utah | 20A-4-603, version effective 5/7/2025, "Sunsets 1/1/2026" | [V]. Whether SB 127 (2025) extended the pilot is unverified. |
| Portland OR | City Code 2.08 (Ord. 191973, eff. 2025-01-01) | [V] |
| Oakland / Berkeley (Alameda) | — | **Not retrieved** (amlegal blocked). Not analysed. |
