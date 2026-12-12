# RESULT: US ranked-choice statutes do not always determine a unique winner (2026-12-12)

## Headline

We formalized the tabulation clauses of US ranked-choice-voting laws, each contested clause as a parameter, in Python and in Lean 4. For **every jurisdiction whose text we could retrieve except San Francisco and Portland**, we found a small ballot profile on which two readings of the same text elect different candidates. The same holds where the text differs from the RCTab tabulator's behavior or configuration. Each witness is a `decide`-proved Lean theorem; the only axiom used is `propext`.

- Lean: `formal/Formal/RCVStatutes/{Core,Witnesses,MultiSeat}.lean`. Checked file by file with `lake env lean`; there are 37 theorems.
- Python: `src/rcv.py` (single-winner engine), `src/utah.py`, `src/stv.py`, `src/search.py`, `src/stv_search.py`, `src/witnesses.py`.
- Every witness, with round-by-round traces: `out/witnesses.txt` and `out/witnesses.json`.
- Prior art and positioning: `STATUS_CHECK.md`. The nearest work is Horowitz, arXiv 2610.36494 (Alaska only, Lean). We credit her Stop/Truncate distinction.

Candidates are A–E. `A > {B,C} > D` means A first, B and C both marked second (an overvote), D third. `_` is a blank rank.

## Witnesses

| # | Jurisdiction / clause | Reading 1 → winner | Reading 2 → winner | Ballots | Lean theorem(s) |
|---|---|---|---|---|---|
| 1 | **Maine** §723-A(1)(D),(E) vs **Rule 29-250 CMR 535 §4(2)(B)(1)** (and RCTab `exhaustImmediately`, used in RCTab's Maine and Alaska test configs) | statute: overvote only at the *highest continuing ranking* → **D** | rule: "an overvote invalidates ... all subsequent rankings" → **E** | 10 | `maine_statute_elects_D`, `maine_rule_elects_E` |
| 1′ | **Alaska** AS 15.15.350(e)(1),(g)(2) (Horowitz's Stop vs Truncate) | Stop → **D** | Truncate (published-report behavior; RCTab `2024_alaska_dominion` test config) → **E** | 10 (same profile) | `alaska_stop_elects_D` |
| 2 | **Hawaii** §11-100(b)(2) / **Maine** §723-A(2): "In each round ... each continuing ballot counts" | stateless (definition re-evaluated each round; `{C,D} > B` revives) → **B** | once inactive, always inactive → **A** | 8 | `stateless_elects_B`, `stop_elects_A` |
| 3 | ME/AK/HI "overvote" = "ranked more than one candidate at the same ranking" | literal (defeated marks count) → **D** | only continuing marks count (RCTab `exhaustIfMultipleContinuing`) → **B** | 9 | `overvote_all_marks_elects_D`, `overvote_continuing_marks_elects_B` |
| 4 | **Maine** §723-A(2-A) (PL 2025 c. 363) vs (1)(D) | (2-A): ballot `X > _ > _ > B` with X excluded is "counted for the next-highest-ranked continuing candidate" → **B** | (1)(D): two sequential skips → exhausted (RCTab behaves this way too) → **A** | 5 | `maine_2A_elects_B`, `maine_D_elects_A` |
| 5 | **Minneapolis** §167.20 "repeat candidate ranking" + §167.60(c)(2) | only later repeats are passed over → **B** | every ranking of a repeated candidate is a "repeat candidate ranking" → **C** | 3 | `mpls_later_repeats_elects_B`, `mpls_all_repeats_elects_C` |
| 6 | **Minneapolis** §167.60(c)(2) vs RCTab test config `2013_minneapolis_mayor` (`exhaustImmediately`, `maxSkippedRanksAllowed=1`) | ordinance (overvotes passed over) → **B** | config → **A** | 5 | `mpls_ordinance_elects_B`, `mpls_rctab_test_config_elects_A` |
| 7 | **NYC** Charter §1057-g(a) "all votes that could possibly be transferred to such candidate" | ballot-level (only ballots that rank the candidate) → **D** | aggregate (all lower vote totals) → **E** | 8 | `nyc_ballot_level_elects_D`, `nyc_aggregate_elects_E` |
| 7′ | **Hawaii** §11-100(d)(2),(e): batch elimination is optional ("may") | batch, ballot-level reading + clause (2) → **D** | one at a time → **E** | 8 (same profile) | `hawaii_batch_elects_D`, `hawaii_sequential_elects_E` |
| 8 | **Minneapolis** §167.20 "mathematically impossible" + §167.60(c)(1)b | ballot-level + clause (2) → **E** | aggregate → **A** | 9 | `mpls_ballot_level_elects_E`, `mpls_aggregate_elects_A` |
| 9 | **NYC** Charter batch predicate ("not enough to **surpass**", i.e. ≤) vs **RCTab** `runBatchElimination` (strict <, bottom block) | Charter → **{B}** (determinate) | RCTab: three-way tie, then random → **{B, E}** | 6 | `nyc_charter_determines_B`, `rctab_lot_allows_E` |
| 10 | **Hawaii** batch ("not enough to surpass") vs one at a time | batch → **{D}** | one at a time with lot → **{B, D}**: B, declared "mathematically impossible", can win by lot | 4 | `hawaii_batch_only_D`, `hawaii_sequential_B_or_D` |
| 11 | **Utah** 20A-4-603(7)–(8), 2 seats | restart: fresh IRV among non-elected (RCTab `multiPassIrv`) → **C, A** | continue: excluded candidates stay excluded → **C, B** | 5 | `utah_restart_elects_C_then_A`, `utah_continue_elects_C_then_B` |
| 12 | **Utah** 20A-4-603(1)–(2) "more than 50% of the valid rankings counted" | continuing ballots → **A** | all rankings counted → **no candidate is ever elected** | 9 (4A, 3B, 2C) | `utah_continuing_denominator_elects_A`, `utah_all_denominator_elects_nobody` |
| 13 | **Minneapolis** §167.70(c)(1)d (one surplus at a time, largest first) vs simultaneous transfer (Portland 2.08.030(C); RCTab `multiWinnerAllowMultipleWinnersPerRound`, as in test config `2013_minneapolis_park`), 3 seats | ordinance → **A, D, E** | simultaneous → **C, D, E** | 11 | `minneapolis_ordinance_elects_ADE`, `simultaneous_surplus_elects_CDE` |
| 14 | **Minneapolis** §167.70(c)(1)c batch elimination in a 3-seat count | literal ordinance: B, D and A are all "mathematically impossible" (the definition compares to the *next higher* candidate, which suits one seat only) → **only C and E elected; one seat unfilled** | without batch → **C, D, E**; simultaneous → **B, C, E** | 5 | `minneapolis_batch_underfills`, `minneapolis_without_batch_elects_CDE`, `simultaneous_elects_BCE` |
| 15 | **Batch elimination under the Stop reading** (Alaska-style inactivity; Hawaii *permits* batch, §11-100(d)(2)). The strict, safe bottom-block rule is used. | Stop + batch {A,B,C} → **E** | Stop, one at a time (`A > {B,C} > E` dies while B continues) → **D** | 18 | `stop_with_batch_elects_E`, `stop_without_batch_elects_D` |
| 16 | **RCTab internal:** `overvoteRule = exhaustIfMultipleContinuing` with `batchElimination` on vs off | batch on → **B** | batch off → **D** | 18 | `rctab_multicont_batch_elects_B`, `rctab_multicont_no_batch_elects_D` |

Notes on the table:
- Witnesses 1–8, 11 and 13 are **tie-free**: no lot is drawn on any branch, so the two winner sets are disjoint singletons.
- Witnesses 9 and 10 rest on the "≤ versus <" difference. That difference shows up only when a tie, and hence a lot, is reachable. The statute's batch rule removes a candidate who can still win by lot.
- **Minimality.** Profiles for 1, 2, 3 (with bullet votes plus one overvote ballot type), 4 and 6 are minimal by total ballot count. This was checked by exhaustive search over every multiset of N ballots drawn from the stated universe, requiring tie-free witnesses.
  - Witness 5 was found by the same search at 3 ballots; a 1-ballot witness exists if ties are allowed.
  - Witnesses 7–14 come from random search followed by greedy shrinking; 15 and 16 were built by hand (16 was first found by random search at the same size). None of these is proven minimal.
- STV values are in units of 1/10000, with truncation exactly as both texts prescribe. Witnesses 13 and 14 have the same outcome under exact rational arithmetic, so they do not depend on rounding.

## What is and is not claimed

- These results concern **readings of the text**. We do not claim any official ever counted a real election the "other" way.
  - Two exceptions are documented elsewhere. Alaska's published results follow Truncate (Horowitz). Alameda County's 2022 misconfiguration did change a winner.
- The RCTab configurations used in 6 and 13 are **fixtures in RCTab's test suite** named after jurisdictions, not certified jurisdiction configurations. Witness 9 compares the Charter with RCTab's *code*. NYC uses RCTab with batch elimination [I: Multnomah County note, RCTab docs].
- **Readings vary in plausibility.**
  - 2, 3, 4, 7 and 11: both readings are defensible.
  - 1: the text (statute vs rule) conflicts outright.
  - 5 and 12: literal readings most officials would reject. They still show that the words fail to fix the result.
  - 14: the literal ordinance under-fills seats.
- **Negative results.**
  - San Francisco §13.102: its batch rule is the strict bottom block (sound). We found no winner-changing ambiguity in our parameter space; ties go to state law.
  - Portland 2.08: the IRV and STV arithmetic is fully specified (threshold, 4-decimal truncation, simultaneous surpluses, elimination by lot). It matches RCTab's arithmetic as read from `Tabulator.java` / `CastVoteRecord.java`, so we found no ambiguity affecting winners.
  - Strict-"<" aggregate batch rules with only a bottom block (SF, RCTab, Multnomah's description) never change the winner **when ballots are read without memory** (stateless, Truncate, skip-overvote readings; paper Prop. 4.1). Witnesses 15 and 16 show that this condition is necessary.
- **Not analyzed:** Oakland and Berkeley (Alameda) texts could not be retrieved. Alaska's current text has no batch elimination.
- **Version caveats:**
  - Utah's pilot text carries "Sunsets 1/1/2026", and its later status is unverified.
  - The NYC and SF texts are the as-enacted versions.
  - The Maine rule is the LII copy, which still cites repealed statute paragraphs.

## Fixes suggested by the witnesses (for NOTIFY.md)

- Say whether an inactive ballot can become active again (Maine, Hawaii).
- Align Maine Rule 535 §4(2)(B)(1) with §723-A(1)(D), and remove the rule's references to repealed ¶¶A and G.
- Say whether §723-A(2-A) overrides the skipped-ranking clause in (1)(D).
- Write "would not be enough to **equal or** surpass" (as Minneapolis does) and define "votes that could possibly be transferred" as whole vote totals (NYC, Hawaii). Restrict batch elimination to the lowest-ranked block.
- Minneapolis multi-seat: compare with the lowest candidate who would still be elected, not with the next-higher candidate. Never batch below the number of open seats.
- Utah: specify restart or continue for at-large seats, and the denominator.

## Reproduce

```
cd lean-frontiers/rcv-statutes/src
python3 witnesses.py                      # re-checks all witnesses, writes ../out/
RCV_L=1 python3 search.py ME_overvote_rule_vs_statute 10   # exhaustive minimality (example)
cd ./formal
lake env lean -o .lake/build/lib/lean/Formal/RCVStatutes/Core.olean Formal/RCVStatutes/Core.lean
lake env lean Formal/RCVStatutes/Witnesses.lean
lake env lean Formal/RCVStatutes/MultiSeat.lean
```
