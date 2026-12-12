import Formal.ElectionDeadlines.Calendar

/-!
# State post-election timelines as temporal constraint systems

A state's timeline is a list of events. Event `i` (index `i+1`; index `0` is election day) has
predecessors (indices it must follow) and a statutory deadline `DL`, measured from an anchor event
or fixed in the calendar. A *schedule* assigns a day number to every index.

* `lawful ev y hols w` : the schedule `w` satisfies every dependency and every statutory deadline
  (steps without a statutory deadline are unconstrained). A lawful schedule in which some step
  falls after a federal date shows that the statutes **permit** that overrun.
* `conflictAt ev y hols w e p` : the schedule satisfies every constraint of the events that `e`
  depends on (its ancestors), yet `e`'s own deadline falls before predecessor `p`: the statute sets
  a deadline that can precede an event it depends on.
* `evalG` : the forward worst case (each step at its own maximum), used to cross-check the Python
  solver.
-/

namespace ElectionDeadlines

/-- Absolute day rules (mirrors `rule_struct` in `src/edcal.py`). -/
inductive DayRule where
  | E                              -- election day
  | fixed (m d : Nat)              -- m/d (months 1–5 are in the following year)
  | afterE (wd n : Nat)            -- n-th weekday `wd` strictly after election day
  | nthwd (m wd n : Nat)           -- n-th weekday `wd` of month m (n ≥ 1)
  | plus (r : DayRule) (k : Nat)
  | minus (r : DayRule) (k : Nat)
  | afterW2Dec (wd : Nat)          -- first weekday `wd` after the second Wednesday of December
  deriving Repr, DecidableEq

def DayRule.eval (y : Nat) : DayRule → Nat
  | .E => electionDay y
  | .fixed m d => if m < 6 then dayNum (y + 1) m d else dayNum y m d
  | .afterE wd n => onOrAfter (electionDay y + 1) wd + 7 * (n - 1)
  | .nthwd m wd n =>
      let y' := if m < 6 then y + 1 else y
      onOrAfter (dayNum y' m 1) wd + 7 * (n - 1)
  | .plus r k => r.eval y + k
  | .minus r k => r.eval y - k
  | .afterW2Dec wd =>
      let w2 := onOrAfter (dayNum y 12 1) 2 + 7
      w2 + (if (wd + 7 - 2) % 7 = 0 then 7 else (wd + 7 - 2) % 7)

/-- Holiday with observance flags: Sunday → Monday, Saturday → Friday, Saturday → Monday. -/
structure Holiday where
  rule : DayRule
  sunMon : Bool := false
  satFri : Bool := false
  satMon : Bool := false
  deriving Repr

def Holiday.days (y : Nat) (h : Holiday) : List Nat :=
  let d := h.rule.eval y
  let o := if weekday d = 6 ∧ h.sunMon then [d + 1]
    else if weekday d = 5 ∧ h.satFri then [d - 1]
    else if weekday d = 5 ∧ h.satMon then [d + 2] else []
  d :: o

def holidayDays (y : Nat) (hs : List Holiday) : List Nat := hs.flatMap (Holiday.days y)

def isBiz (hols : List Nat) (d : Nat) : Bool := decide (weekday d < 5) && !hols.contains d

def nextBiz (hols : List Nat) : Nat → Nat → Nat
  | 0, d => d
  | f + 1, d => if isBiz hols d then d else nextBiz hols f (d + 1)

def prevBiz (hols : List Nat) : Nat → Nat → Nat
  | 0, d => d
  | f + 1, d => if isBiz hols d then d else prevBiz hols f (d - 1)

/-- The `k`-th business day after `d` (day `d` excluded). -/
def addBiz (hols : List Nat) (d : Nat) : Nat → Nat
  | 0 => d
  | k + 1 => addBiz hols (nextBiz hols 40 (d + 1)) k

def subBiz (hols : List Nat) (d : Nat) : Nat → Nat
  | 0 => d
  | k + 1 => subBiz hols (prevBiz hols 40 (d - 1)) k

/-- Statutory deadlines. Anchors are schedule indices (0 = election day). -/
inductive DL where
  | off (a n : Nat)          -- within n calendar days after anchor a
  | biz (a n : Nat)          -- n business days after anchor a
  | before (a n : Nat)       -- n calendar days before anchor a
  | bizBefore (a n : Nat)    -- n business days before anchor a
  | abs (r : DayRule)        -- fixed calendar day
  | fed (k : Nat)            -- k days before the meeting of the electors (3 U.S.C. § 7)
  | none                     -- no statutory deadline
  | minOf (x y : DL)
  | maxOf (x y : DL)
  deriving Repr

/-- An event: predecessors, deadline, and minimum delays `(a, k)` meaning `t ≥ t_a + k`
(statutory "not before"/"not less than k days after" rules). -/
structure Ev where
  preds : List Nat
  dl : DL
  lb : List (Nat × Nat) := []
  deriving Repr

/-- All lower bounds of an event: predecessors with delay 0, then minimum delays. -/
def Ev.lbs (e : Ev) : List (Nat × Nat) := e.preds.map (fun p => (p, 0)) ++ e.lb

/-- `Option Nat` as a day bound: `none` = unbounded. -/
def omin : Option Nat → Option Nat → Option Nat
  | some a, some b => some (min a b)
  | some a, none => some a
  | none, b => b

def omax : Option Nat → Option Nat → Option Nat
  | some a, some b => some (max a b)
  | _, _ => none

/-- Upper bound given by a deadline, for schedule `w`; `nv` is the value used for `.none`
(`Option.none` = unbounded, the statutory reading). -/
def DL.bound (y : Nat) (hols : List Nat) (w : List Nat) (nv : Option Nat) : DL → Option Nat
  | .off a n => some (w.getD a 0 + n)
  | .biz a n => some (addBiz hols (w.getD a 0) n)
  | .before a n => some (w.getD a 0 - n)
  | .bizBefore a n => some (subBiz hols (w.getD a 0) n)
  | .abs r => some (r.eval y)
  | .fed k => some (electorsMeet y - k)
  | .none => nv
  | .minOf x z => omin (x.bound y hols w nv) (z.bound y hols w nv)
  | .maxOf x z => omax (x.bound y hols w nv) (z.bound y hols w nv)

def leB (b : Option Nat) (t : Nat) : Bool :=
  match b with
  | some x => decide (t ≤ x)
  | Option.none => true

/-- Constraints of event `i` (list position `i`, schedule index `i+1`). -/
def evOk (y : Nat) (hols : List Nat) (w : List Nat) (i : Nat) (e : Ev) : Bool :=
  let t := w.getD (i + 1) 0
  e.lbs.all (fun pk => decide (w.getD pk.1 0 + pk.2 ≤ t)) && leB (e.dl.bound y hols w Option.none) t

def lawfulB (evs : List Ev) (y : Nat) (hols : List Nat) (w : List Nat) : Bool :=
  decide (w.length = evs.length + 1) && decide (w.getD 0 0 = electionDay y) &&
  (List.range evs.length).all (fun i => evOk y hols w i (evs.getD i { preds := [], dl := .none }))

/-- Anchor indices of a deadline. -/
def DL.anchors : DL → List Nat
  | .off a _ | .biz a _ | .before a _ | .bizBefore a _ => [a]
  | .minOf x z | .maxOf x z => x.anchors ++ z.anchors
  | _ => []

/-- Direct parents (schedule indices) of schedule index `j ≥ 1`. -/
def parents (evs : List Ev) (j : Nat) : List Nat :=
  let e := evs.getD (j - 1) { preds := [], dl := .none }
  e.lbs.map Prod.fst ++ e.dl.anchors

/-- Ancestors of schedule index `j` (fuel-bounded closure; fuel = number of events suffices). -/
def ancestors (evs : List Ev) : Nat → List Nat → List Nat
  | 0, acc => acc
  | f + 1, acc =>
      let nxt := acc.flatMap (fun j => if j = 0 then [] else parents evs j)
      let acc' := (acc ++ nxt).eraseDups
      if acc'.length = acc.length then acc else ancestors evs f acc'

/-- `e` (schedule index) has a dependency conflict with predecessor `p` under schedule `w`:
all constraints of `e`'s strict ancestors hold, `p` is a predecessor of `e`, and `e`'s deadline
falls strictly before the day of `p` plus the required delay `k` (`k = 0` for a plain predecessor). -/
def conflictB (evs : List Ev) (y : Nat) (hols : List Nat) (w : List Nat) (e p k : Nat) : Bool :=
  let anc := (ancestors evs (evs.length + 1) (parents evs e)).filter (· ≠ 0)
  let ev := evs.getD (e - 1) { preds := [], dl := .none }
  decide (w.getD 0 0 = electionDay y) &&
  anc.all (fun j => evOk y hols w (j - 1) (evs.getD (j - 1) { preds := [], dl := .none })) &&
  ev.lbs.contains (p, k) &&
  (match ev.dl.bound y hols w Option.none with
   | some b => decide (b < w.getD p 0 + k)
   | Option.none => false)

/-- Forward worst case (G reading). `courtsInstant = true`: steps without a deadline take 0 days
(MIN scenario); otherwise they are unbounded (`none`). Mirrors `solve_G` in `src/solve.py`. -/
def evalG (evs : List Ev) (y : Nat) (hols : List Nat) (courtsInstant : Bool) : List (Option Nat) :=
  evs.foldl (fun acc e =>
    let w := acc.map (fun o => o.getD 0)
    let anyUnb := (e.lbs.map Prod.fst ++ e.dl.anchors).any (fun p => (acc.getD p (some 0)).isNone)
    let pm : Nat := e.lbs.foldl (fun m pk => max m ((acc.getD pk.1 (some 0)).getD 0 + pk.2)) 0
    let base := if e.lbs.isEmpty then electionDay y else pm
    let b := e.dl.bound y hols w (if courtsInstant then some base else Option.none)
    let r := if anyUnb then Option.none else if e.lbs.isEmpty then b else omax b (some pm)
    acc ++ [r]) [some (electionDay y)]

end ElectionDeadlines
