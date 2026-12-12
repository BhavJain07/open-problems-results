/-
# RCV statutes: multi-seat counts (Utah 20A-4-603, Minneapolis 167.70, Portland/RCTab STV)

Transcriptions of `lean-frontiers/rcv-statutes/src/utah.py` and `src/stv.py`.
-/
import Formal.RCVStatutes.Core

namespace RCVStatutes.MultiSeat
open RCVStatutes

/-- remove duplicate outcomes produced by different lot branches -/
def dedup {α : Type} [BEq α] : List α → List α
  | [] => []
  | x :: xs => if xs.contains x then dedup xs else x :: dedup xs

def A : Cand := 0
def B : Cand := 1
def C : Cand := 2
def D : Cand := 3
def E : Cand := 4

/-! ## Utah Code 20A-4-603 (version effective 5/7/2025)

(1)(c): "... continuing the process described in Subsection (1)(b) until a candidate
receives more than 50% of the valid rankings counted".  (2): "The election officer shall
declare elected the first candidate who receives more than 50% of the valid rankings
counted".  (7)(b): "repeating the process described in Subsection (7)(a) for all candidates
that are not declared elected until another candidate is declared elected".  (8): "add to
the ranking totals the next valid preference vote of each voter whose ranking was counted
for a candidate already declared elected."  Ballot validity (3)-(4): two or more consecutive
skipped numbers, or an equal rank for two candidates, end the ballot (`Mode.truncate`). -/

def utahRules : Rules := { mode := .truncate }

def tallyU (P : Profile) (cont : List Cand) (c : Cand) : Nat :=
  votes P (P.map fun (_, b) => (readBallot utahRules cont b true).1) c

/-- One IRV pass; returns (winner or `none` = no candidate ever exceeds 50%, remaining
continuing candidates at that moment).  `allDen` = the denominator is every valid
ranking counted so far (all ballots with a valid first preference). -/
def pass (P : Profile) (allDen : Bool) (totalFirst : Nat) : Nat → List Cand → List (Option Cand × List Cand)
  | 0, _ => []
  | f+1, cont =>
    let t := tallyU P cont
    let tot := if allDen then totalFirst else sumList (cont.map t)
    match cont.find? (fun c => decide (2 * t c > tot)) with
    | some w => [(some w, cont)]
    | none =>
      if cont.length ≤ 1 then [(none, cont)] else
      let m := minOf (cont.map t)
      (cont.filter fun c => t c == m).flatMap fun c => pass P allDen totalFirst f (cont.filter (· != c))

/-- Sequence(s) of declared winners; `none` marks a pass that declares nobody. -/
def utahMulti (P : Profile) (cands : List Cand) (seats : Nat) (restart allDen : Bool) :
    Nat → List Cand → List Cand → List (List (Option Cand))
  | 0, _, _ => []
  | f+1, elected, cont =>
    if elected.length == seats then [elected.map some] else
    let cont' := if restart then cands.filter (fun c => !elected.contains c) else cont
    if cont'.isEmpty then [elected.map some ++ [none]] else
    let tf := sumList (cands.map (tallyU P cands))
    (pass P allDen tf (cands.length + 1) cont').flatMap fun (w, rem) =>
      match w with
      | none => [elected.map some ++ [none]]
      | some w => utahMulti P cands seats restart allDen f (elected ++ [w]) (rem.filter (· != w))

def utah (P : Profile) (cands : List Cand) (seats : Nat) (restart allDen : Bool) :=
  dedup (utahMulti P cands seats restart allDen (2 * cands.length + 2) [] cands)

def PU : Profile := [(2, [[B], [A]]), (2, [[C], [A], [B]]), (1, [[A], [C]])]

/-- Fresh IRV among all not-yet-elected candidates (RCTab `multiPassIrv`): C then A. -/
theorem utah_restart_elects_C_then_A : utah PU [A, B, C, D] 2 true false = [[some C, some A]] := by decide
/-- Continue from the state at which C was elected: C then B. -/
theorem utah_continue_elects_C_then_B : utah PU [A, B, C, D] 2 false false = [[some C, some B]] := by decide

def PUD : Profile := [(4, [[A]]), (3, [[B]]), (2, [[C]])]

theorem utah_continuing_denominator_elects_A : utah PUD [A, B, C] 1 true false = [[some A]] := by decide
/-- With "valid rankings counted" = all ballots, no candidate is ever declared elected. -/
theorem utah_all_denominator_elects_nobody : utah PUD [A, B, C] 1 true true = [[none]] := by decide

/-! ## Fractional STV with four-decimal truncation

Minneapolis §167.20: "The surplus fraction is calculated by dividing the surplus by the
total votes cast for the elected candidate, calculated to four (4) decimal places, ignoring
any remainder."  "The transfer value of a vote cast for an elected candidate is calculated by
multiplying the surplus fraction by its current value, calculated to four (4) decimal places,
ignoring any remainder."  Portland City Code 2.08.030(C)(2)(b)(1) has the same arithmetic.
Values are stored in units of 1/10000.

* `simul` — Portland 2.08.030(C)(2)(b): every active candidate at or above the threshold is
  elected; "If two or more candidates have more votes than the election threshold for the
  contest in the same round, their surpluses are transferred simultaneously."  RCTab
  `multiWinnerAllowMultipleWinnersPerRound` (configuration `2013_minneapolis_park`).
* `one` — Minneapolis §167.70(c)(1)d: "The candidate with the largest surplus is declared
  elected and that candidate's surplus is transferred."
* `mpls` — `one` preceded by §167.70(c)(1)c: "all candidates for whom it is mathematically
  impossible to be elected must be defeated simultaneously", where (§167.20) a candidate is
  mathematically impossible to be elected if "his or her current vote total plus all votes
  that could possibly be transferred to him or her in future rounds (from candidates with
  fewer votes, tied candidates, surplus votes, and from undeclared write-in candidates)
  would not be enough to equal or surpass the candidate with the next higher current vote
  total", or "(2) The candidate has a lower current vote total than a candidate who is
  described by (1)." -/

inductive StvMode | one | simul | mpls
  deriving DecidableEq

def SCALE : Nat := 10000

structure G where
  n : Nat
  b : Ballot
  v : Nat
  c : Option Cand

def nxt (b : Ballot) (active : List Cand) : Option Cand :=
  match b.find? (fun rk => match rk with | [c] => active.contains c | _ => false) with
  | some (c :: _) => some c
  | _ => none

def tal (gs : List G) (c : Cand) : Nat :=
  sumList (gs.map fun g => if g.c == some c then g.n * g.v else 0)

def canon (cands elected : List Cand) : List Cand := cands.filter elected.contains

def moveFrom (gs : List G) (xs na : List Cand) : List G :=
  gs.map fun g => match g.c with
    | some x => if xs.contains x then { g with c := nxt g.b na } else g
    | none => g

def transfer (gs : List G) (t : Cand → Nat) (T : Nat) (xs na : List Cand) : List G :=
  gs.map fun g => match g.c with
    | some x =>
      if xs.contains x then
        let V := t x
        let f := ((V - T) * SCALE) / V
        { g with v := g.v * f / SCALE, c := nxt g.b na }
      else g
    | none => g

def mplsImp (active : List Cand) (t : Cand → Nat) (surplus : Nat) : List Cand :=
  let imp1 := active.filter fun i =>
    let hi := (active.filter fun j => t j > t i).map t
    match hi.min? with
    | none => false
    | some h => decide (t i + sumList ((active.filter fun j => j != i && t j ≤ t i).map t) + surplus < h)
  match (imp1.map t).max? with
  | none => []
  | some m => active.filter fun j => imp1.contains j || t j < m

def stvGo (mode : StvMode) (cands : List Cand) (seats T : Nat) :
    Nat → List G → List Cand → List Cand → List (List Cand × Bool)
  | 0, _, _, _ => []
  | f+1, gs, active, elected =>
    if elected.length == seats then [(canon cands elected, false)] else
    if elected.length + active.length ≤ seats then [(canon cands (elected ++ active), false)] else
    let t := tal gs
    let over := active.filter fun c => decide (t c ≥ T)
    let elimLowest : List (List Cand × Bool) :=
      let m := minOf (active.map t)
      (active.filter fun c => t c == m).flatMap fun x =>
        let na := active.filter (· != x)
        stvGo mode cands seats T f (moveFrom gs [x] na) na elected
    let oneStep : List (List Cand × Bool) :=
      if over.isEmpty then elimLowest
      else if over.length + elected.length == seats then [(canon cands (elected ++ over), false)]
      else
        let m := maxOf (over.map fun c => t c - T)
        (over.filter fun c => t c - T == m).flatMap fun x =>
          let na := active.filter (· != x)
          stvGo mode cands seats T f (transfer gs t T [x] na) na (elected ++ [x])
    match mode with
    | .simul =>
      if over.isEmpty then elimLowest
      else
        let na := active.filter fun c => !over.contains c
        stvGo mode cands seats T f (transfer gs t T over na) na (elected ++ over)
    | .one => oneStep
    | .mpls =>
      if over.length + elected.length == seats then [(canon cands (elected ++ over), false)] else
      let imp := mplsImp active t (sumList (over.map fun c => t c - T))
      if imp.isEmpty then oneStep
      else
        let na := active.filter fun c => !imp.contains c
        if elected.length + na.length < seats then [(canon cands (elected ++ na), true)]
        else stvGo mode cands seats T f (moveFrom gs imp na) na elected

/-- Result: list of (winner set in candidate order, `true` if seats were left unfilled). -/
def stv (mode : StvMode) (P : Profile) (cands : List Cand) (seats : Nat) : List (List Cand × Bool) :=
  let gs := P.map fun (n, b) => ({ n := n, b := b, v := SCALE, c := nxt b cands } : G)
  let total := sumList ((gs.filter fun g => g.c.isSome).map G.n)
  let T := (total / (seats + 1) + 1) * SCALE
  dedup (stvGo mode cands seats T (2 * cands.length + 2) gs cands [])

def PS : Profile := [(4, [[D], [E], [C]]), (1, [[C], [E], [B]]), (2, [[A], [D], [B]]),
                     (3, [[E], [A], [D]]), (1, [[C], [D], [E]])]

theorem minneapolis_ordinance_elects_ADE : stv .mpls PS [A, B, C, D, E] 3 = [([A, D, E], false)] := by decide
theorem simultaneous_surplus_elects_CDE : stv .simul PS [A, B, C, D, E] 3 = [([C, D, E], false)] := by decide

def PF : Profile := [(2, [[E], [C], [D]]), (3, [[C], [E], [B]])]

/-- Minneapolis batch elimination leaves two candidates for three seats. -/
theorem minneapolis_batch_underfills : stv .mpls PF [A, B, C, D, E] 3 = [([C, E], true)] := by decide
theorem minneapolis_without_batch_elects_CDE : stv .one PF [A, B, C, D, E] 3 = [([C, D, E], false)] := by decide
theorem simultaneous_elects_BCE : stv .simul PF [A, B, C, D, E] 3 = [([B, C, E], false)] := by decide

end RCVStatutes.MultiSeat
