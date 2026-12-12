/-
# Witness profiles: one statute text (or a text and a tabulator), two winners

Every theorem below evaluates the tabulator of `Core.lean` under two readings on one small
ballot profile and checks the winner sets by `decide`.  Candidates: A = 0, B = 1, C = 2,
D = 3, E = 4; X = 8 is an excluded candidate.  `[[a], [b, c], [d]]` is the ballot
"a first, b and c both second (overvote), d third".  Profiles were found by exhaustive /
random search in `lean-frontiers/rcv-statutes/src/` and are listed in `out/witnesses.txt`.
-/
import Formal.RCVStatutes.Core

namespace RCVStatutes.Witnesses
open RCVStatutes

def A : Cand := 0
def B : Cand := 1
def C : Cand := 2
def D : Cand := 3
def E : Cand := 4
def X : Cand := 8

/-! ## 1. Maine: statute vs. Secretary of State rule (and RCTab), overvotes

21-A M.R.S. §723-A(1)(D): "'Exhausted ballot' means a ballot that does not rank any
continuing candidate, contains an overvote at the highest continuing ranking or contains 2
or more sequential skipped rankings before its highest continuing ranking."
§723-A(1)(E): "'Highest continuing ranking' means the highest ranking on a voter's ballot for
a continuing candidate."

29-250 C.M.R. ch. 535 §4(2)(B)(1): "An overvote invalidates the overvoted rankings and all
subsequent rankings marked for that contest on the ballot."  RCTab's
`overvoteRule = exhaustImmediately` (used in its Maine configuration) does the same.

The same pair of rules is Horowitz's Stop vs Truncate for Alaska, AS 15.15.350(e)(1),(g)(2). -/

def statuteME : Rules := { mode := .state }
def ruleME : Rules := { mode := .truncate }
def stopAK : Rules := { mode := .stop }

def P1 : Profile := [(4, [[E]]), (3, [[D]]), (2, [[A], [B, C], [D]]), (1, [[B]])]

theorem maine_statute_elects_D : winners statuteME P1 [A, B, C, D, E] = [D] := by decide
theorem maine_rule_elects_E : winners ruleME P1 [A, B, C, D, E] = [E] := by decide
theorem alaska_stop_elects_D : winners stopAK P1 [A, B, C, D, E] = [D] := by decide

/-! ## 2. Maine / Hawaii: is an exhausted ballot exhausted for good?

HRS §11-100(b)(2): "In each round, the number of votes for each continuing candidate shall
be counted, with each continuing ballot counting as one vote for its highest-ranked
continuing candidate for that round" (Maine §723-A(2) has the same sentence).  Read as a
from-scratch count each round, the definition of inactive/exhausted ballot is re-evaluated,
so a ballot `{C,D} > B` is inactive while C or D continues and counts for B afterwards.
Read with "once exhausted, always exhausted" (Stop), it never counts. -/

def P2 : Profile := [(3, [[A]]), (2, [[B]]), (2, [[C, D], [B]]), (1, [[C]])]

theorem stateless_elects_B : winners statuteME P2 [A, B, C, D] = [B] := by decide
theorem stop_elects_A : winners stopAK P2 [A, B, C, D] = [A] := by decide

/-! ## 3. Is a rank holding a defeated candidate and a continuing one an "overvote"?

§723-A(1)(H): "'Overvote' means a circumstance in which a voter has ranked more than one
candidate at the same ranking."  Literal: yes (RCTab exhaustImmediately).  Alternative:
only continuing candidates count (RCTab exhaustIfMultipleContinuing). -/

def stopCont : Rules := { mode := .stop, ovAll := false }
def P3 : Profile := [(4, [[D]]), (3, [[B]]), (2, [[A], [B, C], [D]])]

theorem overvote_all_marks_elects_D : winners stopAK P3 [A, B, C, D] = [D] := by decide
theorem overvote_continuing_marks_elects_B : winners stopCont P3 [A, B, C, D] = [B] := by decide

/-! ## 4. Maine §723-A(2-A) (PL 2025 c. 363) against the definition in (1)(D)

(2-A): "In any round of the ranked-choice voting count, a ballot on which an excluded
candidate is the highest-ranked candidate must be counted for the next-highest-ranked
continuing candidate."  (1)(D): a ballot with "2 or more sequential skipped rankings before
its highest continuing ranking" is exhausted.  Ballot `X > _ > _ > B` (X excluded). RCTab
treats excluded candidates as never continuing and applies its skipped-rank limit, i.e. (1)(D). -/

def me2A : Rules := { mode := .state, excluded := [X], rule2A := true }
def meD : Rules := { mode := .state, excluded := [X] }
def P4 : Profile := [(2, [[A]]), (2, [[X], [], [], [B]]), (1, [[B]])]

theorem maine_2A_elects_B : winners me2A P4 [A, B, C, X] = [B] := by decide
theorem maine_D_elects_A : winners meD P4 [A, B, C, X] = [A] := by decide

/-! ## 5. Minneapolis: "repeat candidate ranking"

Minneapolis Code §167.20: "Repeat candidate ranking occurs when a voter ranks the same
candidate at multiple rankings for the office being counted."  §167.60(c)(2): "When a
skipped ranking, overvote or repeat candidate ranking is encountered on a ballot, that
ballot shall count towards the highest continuing ranking that is not a skipped ranking,
an overvote or repeat candidate ranking."  If every ranking of the repeated candidate is a
"repeat candidate ranking", the ballot `B > B > C` never counts for B. -/

def mplsFirst : Rules := { mode := .skipov, maxskip := none }
def mplsAll : Rules := { mode := .skipov, maxskip := none, dupAll := true }
def P5 : Profile := [(2, [[B], [B], [C]]), (1, [[A]])]

theorem mpls_later_repeats_elects_B : winners mplsFirst P5 [A, B, C] = [B] := by decide
theorem mpls_all_repeats_elects_C : winners mplsAll P5 [A, B, C] = [C] := by decide

/-! ## 6. Minneapolis ordinance vs. RCTab's `2013_minneapolis_mayor` test configuration

§167.60(c)(2) passes over overvotes and imposes no skipped-ranking limit; the configuration
in RCTab's test suite sets `overvoteRule = exhaustImmediately`, `maxSkippedRanksAllowed = 1`. -/

def rctabMplsCfg : Rules := { mode := .truncate, maxskip := some 1 }
def P6 : Profile := [(2, [[A]]), (2, [[A, C], [B]]), (1, [[B]])]

theorem mpls_ordinance_elects_B : winners mplsFirst P6 [A, B, C] = [B] := by decide
theorem mpls_rctab_test_config_elects_A : winners rctabMplsCfg P6 [A, B, C] = [A] := by decide

/-! ## 7. 'Mathematically impossible to be elected': ballot-level vs aggregate reading

NYC Charter §1057-g(a): "The term 'election is mathematically impossible' applies to a
candidate who cannot be elected because such candidate's vote total in a round, plus all
votes that could possibly be transferred to such candidate in future rounds from candidates
who received a fewer or an equal number of votes, would not be enough to surpass that of
the candidate with the next highest vote total in such round."  §1057-g(e)(2)(b): the last
place candidate is eliminated and "batch elimination shall occur at the same time ...
unless such batch elimination would result in only one continuing candidate".
HRS §11-100(e) has the same definition plus "(2) The candidate has a lower vote total than a
candidate described in paragraph (1)"; Minneapolis §167.20 likewise, with "equal or
surpass".  A vote for a candidate whose ballot does not rank X "could not possibly be
transferred" to X (ballot-level reading); the conventional reading adds whole vote totals. -/

def nycP : Rules := { mode := .truncate, maxskip := none, batch := .imp true true false true .withLast }
def nycL : Rules := { mode := .truncate, maxskip := none, batch := .imp false true false true .withLast }
def P7 : Profile := [(2, [[D], [C], [E]]), (3, [[E], [C], [A]]), (1, [[B], [A]]), (2, [[A], [D]])]

theorem nyc_ballot_level_elects_D : winners nycP P7 [A, B, C, D, E] = [D] := by decide
theorem nyc_aggregate_elects_E : winners nycL P7 [A, B, C, D, E] = [E] := by decide

/-- Hawaii permits batch elimination ("may", §11-100(d)(2)); with the ballot-level reading
and clause (2) it changes the winner relative to one-at-a-time elimination. -/
def hiBatchP : Rules := { mode := .state, batch := .imp true true true false .instead }
def hiPlain : Rules := { mode := .state }

theorem hawaii_batch_elects_D : winners hiBatchP P7 [A, B, C, D, E] = [D] := by decide
theorem hawaii_sequential_elects_E : winners hiPlain P7 [A, B, C, D, E] = [E] := by decide

def mplsP : Rules := { mode := .skipov, maxskip := none, batch := .imp true false true false .mpls }
def mplsL : Rules := { mode := .skipov, maxskip := none, batch := .imp false false true false .mpls }
def P9 : Profile := [(1, [[A], [D]]), (1, [[D], [C], [E]]), (2, [[E], [A], [D]]),
                     (2, [[C], [E], [B]]), (3, [[A], [C]])]

theorem mpls_ballot_level_elects_E : winners mplsP P9 [A, B, C, D, E] = [E] := by decide
theorem mpls_aggregate_elects_A : winners mplsL P9 [A, B, C, D, E] = [A] := by decide

/-! ## 8. "Not enough to surpass" (≤) versus RCTab's strict test, and ties

Under the Charter text a candidate who can at best TIE the next candidate is 'impossible'
and is batch-eliminated.  RCTab eliminates a block only when its total is strictly below
the next tally, so the same profile goes to a three-way tie and a random draw. -/

def nycCharter : Rules := { mode := .truncate, maxskip := none, batch := .imp false true false true .withLast }
def rctabNYC : Rules := { mode := .truncate, maxskip := none, batch := .rctab }
def P10 : Profile := [(1, [[A], [C]]), (2, [[B], [E]]), (2, [[E], [B], [C]]), (1, [[C], [B], [A]])]

theorem nyc_charter_determines_B : winners nycCharter P10 [A, B, C, D, E] = [B] := by decide
theorem rctab_lot_allows_E : winners rctabNYC P10 [A, B, C, D, E] = [B, E] := by decide

/-- Hawaii: a candidate who can still win by lot is declared 'mathematically impossible'. -/
def hiBatchL : Rules := { mode := .state, batch := .imp false true true false .instead }
def P11 : Profile := [(2, [[D], [B], [C]]), (1, [[B], [D], [C]]), (1, [[C], [B], [D]])]

theorem hawaii_batch_only_D : winners hiBatchL P11 [A, B, C, D] = [D] := by decide
theorem hawaii_sequential_B_or_D : winners hiPlain P11 [A, B, C, D] = [B, D] := by decide

/-! ## 9. Even the safe batch rule is not outcome-neutral for history-dependent readings

RCTab's strict bottom-block batch rule never changes the winner when a ballot's status
depends only on the current continuing set (stateless or Truncate reading).  It does change
the winner under Stop (a ballot that met the inactivity condition stays inactive) and under
RCTab's own `exhaustIfMultipleContinuing`: eliminating A alone, while B and E (or B and C)
still continue, kills `A > {B,E} > D`; eliminating A and E together lets it count for B. -/

def stopBatch : Rules := { mode := .stop, batch := .rctab }
def P15 : Profile := [(2, [[A], [B, C], [E]]), (3, [[B]]), (7, [[D]]), (6, [[E]])]

theorem stop_with_batch_elects_E : winners stopBatch P15 [A, B, C, D, E] = [E] := by decide
theorem stop_without_batch_elects_D : winners stopAK P15 [A, B, C, D, E] = [D] := by decide
theorem stateless_batch_irrelevant :
    winners { mode := .state, batch := .rctab } P15 [A, B, C, D, E] = [E] ∧
    winners statuteME P15 [A, B, C, D, E] = [E] := by decide

def rctabMC (batch : Bool) : Rules :=
  { mode := .multicont, maxskip := none, batch := if batch then .rctab else .none }
def P16 : Profile := [(2, [[A], [B, E], [D]]), (3, [[E]]), (6, [[B]]), (7, [[D]])]

theorem rctab_multicont_batch_elects_B : winners (rctabMC true) P16 [A, B, C, D, E] = [B] := by decide
theorem rctab_multicont_no_batch_elects_D : winners (rctabMC false) P16 [A, B, C, D, E] = [D] := by decide

end RCVStatutes.Witnesses
