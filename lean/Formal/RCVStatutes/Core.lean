/-
# RCV statutes: a parameterised single-winner (IRV) tabulator

This file is a line-by-line transcription of `lean-frontiers/rcv-statutes/src/rcv.py`.
Each parameter is one contested clause of a US ranked-choice-voting statute; the witness
theorems in `Witnesses.lean` show that two readings of the same text (or a text and a
tabulator configuration) elect different candidates on a concrete ballot profile.

Conventions.
* Candidates are natural numbers (A = 0, B = 1, ...).  `999` is a sentinel for a
  "repeat candidate ranking" (Minneapolis), `8` is used for an excluded candidate (Maine).
* A rank is a list of candidates: `[]` blank, `[a]` a single mark, `[a, b]` an overvote.
* A profile is a list of (multiplicity, ballot).
* `winners r P cands` is the list of candidates (in the order of `cands`) that can win
  under rules `r` when every tie that the statute sends to "lot" may go either way.

Statute texts quoted in the witness file and in the paper; all definitions are computable
so that every witness theorem is proved by `decide`.
-/
namespace RCVStatutes

abbrev Cand := Nat
abbrev Rank := List Cand
abbrev Ballot := List Rank
abbrev Profile := List (Nat × Ballot)

/-- How a ballot is read in a round. -/
inductive Mode
  /-- statutory "exhausted/inactive ballot" definition, re-evaluated every round -/
  | state
  /-- same condition, but a ballot that is once inactive stays inactive -/
  | stop
  /-- an overvote invalidates its rank and every later rank (RCTab exhaustImmediately) -/
  | truncate
  /-- overvote exhausts only with two or more continuing candidates at that rank -/
  | multicont
  /-- overvoted ranks are passed over (Minneapolis 167.60(c)(2)) -/
  | skipov
  deriving DecidableEq

/-- Where batch elimination happens. -/
inductive BatchKind
  /-- NYC 1057-g(e)(2)(b): last place plus every 'impossible' candidate -/
  | withLast
  /-- Hawaii 11-100(d)(2): if two or more candidates are 'impossible', defeat them all -/
  | instead
  /-- Minneapolis 167.60(c)(1)b: defeat all 'impossible' candidates (one or more) -/
  | mpls
  deriving DecidableEq

inductive Batch
  | none
  /-- RCTab `runBatchElimination`: lowest block whose total is strictly below the next tally -/
  | rctab
  /-- 'mathematically impossible to be elected':
      `ballotLevel` = only ballots that rank the candidate count as transferable;
      `le` = "not enough to surpass" (≤) rather than "not enough to equal or surpass" (<);
      `clause2` = also defeat everyone below an impossible candidate;
      `proviso` = NYC: never leave only one continuing candidate. -/
  | imp (ballotLevel le clause2 proviso : Bool) (kind : BatchKind)
  deriving DecidableEq

structure Rules where
  mode : Mode
  maxskip : Option Nat := some 1
  ovAll : Bool := true
  dupAll : Bool := false
  excluded : List Cand := []
  rule2A : Bool := false
  batch : Batch := .none

def repeatMark : Cand := 999

/-- number of ranks of `b` containing `c` (counted with multiplicity across ranks) -/
def occ (c : Cand) (b : Ballot) : Nat := (b.map fun rk => rk.count c).foldl (· + ·) 0

/-- Minneapolis literal reading: every ranking of a repeatedly ranked candidate is a
"repeat candidate ranking" and is passed over. -/
def normDup (r : Rules) (b : Ballot) : Ballot :=
  if r.dupAll then
    b.map fun rk => match rk with
      | [c] => if occ c b > 1 then [repeatMark] else [c]
      | _ => rk
  else b

def tooMany (maxskip : Option Nat) (run : Nat) : Bool :=
  match maxskip with
  | none => false
  | some m => decide (run > m)

/-- index of the first rank containing a continuing candidate -/
def firstCont (cont : List Cand) : Ballot → Nat → Option Nat
  | [], _ => none
  | rk :: rest, i => if rk.any (fun c => cont.contains c) then some i else firstCont cont rest (i+1)

/-- does a run of more than `m` consecutive blank ranks occur in the list? -/
def skipViolation (maxskip : Option Nat) : Ballot → Nat → Bool
  | [], _ => false
  | rk :: rest, run =>
    if rk.isEmpty then (tooMany maxskip (run+1) || skipViolation maxskip rest (run+1))
    else skipViolation maxskip rest 0

def scan (r : Rules) (cont : List Cand) : Nat → Ballot → Option Cand × Bool
  | _, [] => (none, false)
  | run, rk :: rest =>
    if rk.isEmpty then scan r cont (run+1) rest
    else if tooMany r.maxskip run then (none, false)
    else if rk == [repeatMark] then scan r cont 0 rest
    else if rk.length > 1 then
      match r.mode with
      | .truncate => (none, false)
      | .multicont =>
        let cs := rk.filter (fun c => cont.contains c)
        if cs.length > 1 then (none, false)
        else match cs with
          | c :: _ => (some c, true)
          | [] => scan r cont 0 rest
      | _ => scan r cont 0 rest
    else match rk with
      | c :: _ => if cont.contains c then (some c, true) else scan r cont 0 rest
      | [] => scan r cont 0 rest

/-- Maine 21-A §723-A(2-A): count for the next-highest-ranked continuing candidate. -/
def rule2AScan (cont : List Cand) : Ballot → Option Cand
  | [] => none
  | rk :: rest =>
    if rk.length == 1 then
      match rk with
      | c :: _ => if cont.contains c then some c else rule2AScan cont rest
      | [] => rule2AScan cont rest
    else if rk.length > 1 && rk.any (fun c => cont.contains c) then none
    else rule2AScan cont rest

/-- Read ballot `b0` in a round with continuing candidates `cont`. -/
def readBallot (r : Rules) (cont : List Cand) (b0 : Ballot) (alive : Bool) : Option Cand × Bool :=
  if !alive then (none, false) else
  let b := normDup r b0
  let marked := b.filter (fun rk => !rk.isEmpty && rk != [repeatMark])
  let twoA : Option (Option Cand × Bool) :=
    if r.rule2A && !r.excluded.isEmpty then
      match marked with
      | [x] :: rest => if r.excluded.contains x then
          (match rule2AScan cont rest with
           | some c => some (some c, true)
           | none => some (none, false))
          else none
      | _ => none
    else none
  match twoA with
  | some res => res
  | none =>
    match r.mode with
    | .state | .stop =>
      match firstCont cont b 0 with
      | none => (none, false)
      | some h =>
        if skipViolation r.maxskip (b.take h) 0 then (none, false) else
        let rk := b.getD h []
        let over := if r.ovAll then decide (rk.length > 1)
                    else decide ((rk.filter (fun c => cont.contains c)).length > 1)
        if over then (none, r.mode == .state)
        else match rk.filter (fun c => cont.contains c) with
          | c :: _ => (some c, true)
          | [] => (none, false)
    | _ => scan r cont 0 b

def sticky (m : Mode) : Bool := m != .state

/-- One round: votes per continuing candidate, new liveness flags, current recipients. -/
def roundRead (r : Rules) (cont : List Cand) (P : Profile) (alive : List Bool) :
    List Bool × List (Option Cand) :=
  let rs := (P.zip alive).map fun ((_, b), a) => readBallot r cont b a
  (rs.map fun (c, a) => if sticky r.mode && c.isNone then false else a, rs.map Prod.fst)

def votes (P : Profile) (cur : List (Option Cand)) (c : Cand) : Nat :=
  ((P.zip cur).filter (fun ((_, _), x) => x == some c)).foldl (fun s ((n, _), _) => s + n) 0

def sumList (l : List Nat) : Nat := l.foldl (· + ·) 0

/-- RCTab `runBatchElimination` (strict, bottom block, only if more than one candidate). -/
def rctabBatch (cont : List Cand) (t : Cand → Nat) : List Cand :=
  let vals := cont.map t
  let ok (v : Nat) : Bool := decide (sumList ((cont.filter (fun c => t c < v)).map t) < v)
  let e := cont.filter (fun c => vals.any (fun v => decide (t c < v) && ok v))
  if e.length > 1 then e else []

/-- does ballot `b` rank `i` at a rank after the first rank containing `j`? -/
def ranksAfter (b : Ballot) (j i : Cand) : Bool :=
  match b.dropWhile (fun rk => !rk.contains j) with
  | [] => false
  | _ :: rest => rest.any (fun rk => rk.contains i)

def impossibleSet (P : Profile) (cur : List (Option Cand)) (cont : List Cand) (t : Cand → Nat)
    (ballotLevel le clause2 : Bool) : List Cand :=
  let imp1 := cont.filter fun i =>
    let higher := (cont.filter fun j => t j > t i).map t
    match higher.min? with
    | none => false
    | some nxt =>
      let low := cont.filter fun j => j != i && t j ≤ t i
      let pot := if ballotLevel then
          sumList ((P.zip cur).map fun ((n, b), x) =>
            match x with
            | some j => if low.contains j && ranksAfter b j i then n else 0
            | none => 0)
        else sumList (low.map t)
      if le then decide (t i + pot ≤ nxt) else decide (t i + pot < nxt)
  if clause2 then
    match (imp1.map t).max? with
    | none => imp1
    | some m => cont.filter fun j => imp1.contains j || t j < m
  else imp1

def minOf (l : List Nat) : Nat := (l.min?).getD 0
def maxOf (l : List Nat) : Nat := (l.max?).getD 0

def branches (r : Rules) (P : Profile) (cur : List (Option Cand)) (cont : List Cand)
    (t : Cand → Nat) : List (List Cand) :=
  let m := minOf (cont.map t)
  let lasts := cont.filter fun c => t c == m
  let regular := lasts.map fun c => [c]
  let rest (e : List Cand) := (cont.filter fun c => !e.contains c).length
  let bs : List (List Cand) :=
    match r.batch with
    | .none => []
    | .rctab =>
      let e := rctabBatch cont t
      if !e.isEmpty && rest e ≥ 1 then [e] else []
    | .imp bl le c2 prov kind =>
      let imp := impossibleSet P cur cont t bl le c2
      match kind with
      | .withLast => lasts.map fun l =>
          let e := cont.filter fun c => c == l || imp.contains c
          if prov && rest e < 2 then [l] else e
      | .instead => if imp.length ≥ 2 && rest imp ≥ 1 then [imp] else []
      | .mpls => if !imp.isEmpty && rest imp ≥ 1 then [imp] else []
  if bs.isEmpty then regular else bs

/-- All candidates that can be declared winner (lot branches explored). -/
def go (r : Rules) (P : Profile) : Nat → List Cand → List Bool → List Cand
  | 0, _, _ => []
  | fuel+1, cont, alive =>
    let (alive2, cur) := roundRead r cont P alive
    let t := votes P cur
    if cont.length ≤ 2 then
      let m := maxOf (cont.map t)
      cont.filter fun c => t c == m
    else
      (branches r P cur cont t).flatMap fun e =>
        go r P fuel (cont.filter fun c => !e.contains c) alive2

def winners (r : Rules) (P : Profile) (cands : List Cand) : List Cand :=
  let cont := cands.filter fun c => !r.excluded.contains c
  let ws := go r P (cands.length + 1) cont (P.map fun _ => true)
  cands.filter fun c => ws.contains c

end RCVStatutes
