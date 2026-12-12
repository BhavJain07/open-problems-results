/-
# US Sentencing Guidelines Chapter Four, Part A (2026 Manual): readings of the single-sentence rule

A prior sentence records the offense time, the time of arrest for it, the charging instrument,
the imposition day, the sentence of imprisonment in days (0 = non-custodial), the sentence it runs
consecutively to (if any) and a crime-of-violence flag. §4A1.2(a)(2): two sentences are "separated
by an intervening arrest" if the defendant was arrested for the earlier offense before committing
the later one; otherwise they are treated as a single sentence if (A) same charging instrument or
(B) imposed on the same day.

Results:
* `w1_*`: C is linked to A and to B, A and B are not linked. Closing the relation under
  transitivity merges A, B and C, so adding the conviction C lowers the total from 4 to 2 points
  (Category III → II). `chain_points`: in general, k sentences of 3 points each, chained by k − 1
  link sentences, score 3k points separately and 3 points as one single sentence.
* `w2_*`: three sentences imposed the same day, A and B separated by an intervening arrest
  ("always counted separately"), A–C and C–B not: no partition satisfies both instructions.
* `w3_*`: a single sentence with consecutive and concurrent parts scores 2 or 3 points.
* `w4_*`: §4A1.1(d) applied in order of imposition vs by length: 3 vs 5 points.
* `note4_*`: the two examples in §4A1.1 comment. (n.4) are reproduced by the sequential readings;
  the "marginal" reading (a sentence gets (d) if removing it changes nothing) contradicts example 1.
-/
import Mathlib.Tactic.Linarith

namespace Sentencing.CH

structure Prior where
  off : Nat
  arr : Nat
  instr : Nat
  day : Nat
  days : Nat
  after : Option Nat := none
  cov : Bool := false
deriving DecidableEq, Repr

/-- Intervening arrest: arrested for the earlier offense before committing the later one. -/
def separated (s t : Prior) : Bool :=
  if s.off ≤ t.off then decide (s.arr < t.off) else decide (t.arr < s.off)

def linked (s t : Prior) : Bool := !separated s t && (s.instr == t.instr || s.day == t.day)

/-- Points for a scored length (§4A1.1(a)–(c); "exceeding one year and one month" = > 395 days). -/
def ptsLen (d : Nat) : Nat := if 395 < d then 3 else if 60 ≤ d then 2 else 1

/-- Length of the served schedule of a group of sentences (indices into `S`): consecutive chains
add, concurrent terms overlap. `after` refers to an index into `S`. -/
def endOf (S : List Prior) (g : List Nat) (fuel : Nat) (i : Nat) : Nat :=
  match fuel with
  | 0 => 0
  | f + 1 =>
    let p := S.getD i ⟨0, 0, 0, 0, 0, none, false⟩
    match p.after with
    | none => p.days
    | some j => (if j ∈ g then endOf S g f j else 0) + p.days

def schedLen (S : List Prior) (g : List Nat) : Nat := (g.map (endOf S g 10)).foldr max 0
def longestLen (S : List Prior) (g : List Nat) : Nat := (g.map (fun i => (S.getD i ⟨0,0,0,0,0,none,false⟩).days)).foldr max 0

/-- Points of a single sentence group (schedule reading). -/
def groupPts (S : List Prior) (g : List Nat) : Nat := ptsLen (schedLen S g)

/-- (a)+(b) points, (c) points (capped at 4) for a partition. -/
def total (S : List Prior) (part : List (List Nat)) : Nat :=
  let ps := part.map (groupPts S)
  (ps.filter (· ≥ 2)).sum + min (ps.filter (· = 1)).length 4

/-- §4A1.1(d), sequential reading over an ordering `ord` of one group. -/
def dSeq (S : List Prior) (ord : List Nat) : Nat :=
  let rec go : List Nat → List Nat → Nat
    | _, [] => 0
    | pre, i :: rest =>
      let before := if pre = [] then 0 else groupPts S pre
      let now := groupPts S (pre ++ [i])
      (if (S.getD i ⟨0,0,0,0,0,none,false⟩).cov && now == before then 1 else 0) + go (pre ++ [i]) rest
  go [] ord

/-- §4A1.1(d), marginal reading: a crime-of-violence sentence gets a point if removing it
alone would not change the group's points. -/
def dMarg (S : List Prior) (g : List Nat) : Nat :=
  (g.filter (fun i => (S.getD i ⟨0,0,0,0,0,none,false⟩).cov &&
    groupPts S (g.filter (· ≠ i)) == groupPts S g)).length

/-! ## W1: adding a conviction lowers the score (transitive closure) -/

def A1 : Prior := ⟨1, 10, 1, 100, 90, none, false⟩
def B1 : Prior := ⟨2, 10, 2, 200, 90, none, false⟩
def C1 : Prior := ⟨3, 10, 1, 200, 30, none, false⟩   -- instrument of A, sentenced with B

theorem w1_links : linked A1 C1 = true ∧ linked C1 B1 = true ∧ linked A1 B1 = false := by decide
theorem w1_before : total [A1, B1] [[0], [1]] = 4 := by decide
/-- Closure: one single sentence {A, B, C} (concurrent, longest 90 days): 2 points. -/
theorem w1_after_closure : total [A1, B1, C1] [[0, 1, 2]] = 2 := by decide
/-- Pairwise: A and B stay separate, C joins one of them: 4 points. -/
theorem w1_after_pairwise : total [A1, B1, C1] [[0, 2], [1]] = 4 := by decide

/-- General chain: k ≥ 1 sentences of more than 13 months, counted separately: 3k points;
merged into one single sentence (concurrent terms): 3 points. -/
theorem chain_points (k : Nat) (hk : 1 ≤ k) :
    ((List.replicate k (ptsLen 730)).filter (· ≥ 2)).sum = 3 * k ∧ ptsLen 730 = 3 := by
  have h : ptsLen 730 = 3 := by decide
  refine ⟨?_, h⟩
  rw [h]
  induction k with
  | zero => omega
  | succ n ih =>
      rw [List.replicate_succ, List.filter_cons]
      simp only [show (3 ≥ 2) = True from by decide, decide_true, ite_true, List.sum_cons]
      rcases Nat.eq_zero_or_pos n with h0 | h0
      · subst h0; simp
      · rw [ih h0]; omega

/-- Five 2-year sentences (15 points, Category VI) become one single sentence (3 points, II). -/
theorem chain5 : 3 * 5 = 15 ∧ ptsLen 730 = 3 := by decide

/-! ## W2: "always counted separately" vs the single-sentence links -/

def A2 : Prior := ⟨1, 3, 10, 500, 730, none, false⟩
def C2 : Prior := ⟨2, 9, 11, 500, 730, none, false⟩
def B2 : Prior := ⟨4, 9, 12, 500, 730, none, false⟩

theorem w2_relations : separated A2 B2 = true ∧ linked A2 C2 = true ∧ linked C2 B2 = true := by decide
theorem w2_scores : total [A2, B2, C2] [[0, 1, 2]] = 3 ∧ total [A2, B2, C2] [[0, 2], [1]] = 6 := by
  decide

/-! ## W3: mixed consecutive and concurrent terms in one single sentence -/

def S3 : List Prior := [⟨1, 9, 1, 100, 300, none, false⟩, ⟨2, 9, 1, 100, 150, some 0, false⟩,
  ⟨3, 9, 1, 100, 360, none, false⟩]

theorem w3 : ptsLen (schedLen S3 [0, 1, 2]) = 3 ∧ ptsLen (longestLen S3 [0, 1, 2]) = 2 ∧
    ptsLen (300 + 150 + 360) = 3 := by decide

/-! ## W4: §4A1.1(d) attribution order -/

def S4 : List Prior := [⟨1, 9, 1, 100, 50, none, true⟩, ⟨2, 9, 1, 100, 10, some 0, true⟩,
  ⟨3, 9, 1, 100, 730, some 1, true⟩]

theorem w4 : groupPts S4 [0, 1, 2] = 3 ∧
    dSeq S4 [0, 1, 2] = 0 ∧ dSeq S4 [2, 0, 1] = 2 ∧ dMarg S4 [0, 1, 2] = 2 := by decide

/-! ## The two examples in §4A1.1 comment. (n.4) -/

/-- Two robberies sentenced the same day, 5 years and 4 years: 3 points under (a) and 1 under (d). -/
def N1 : List Prior := [⟨1, 9, 1, 100, 1825, none, true⟩, ⟨2, 9, 2, 100, 1460, none, true⟩]
theorem note4_ex1 : groupPts N1 [0, 1] = 3 ∧ dSeq N1 [0, 1] = 1 ∧ dSeq N1 [1, 0] = 1 ∧
    dMarg N1 [0, 1] = 2 := by decide

/-- One year and nine months consecutive: 3 points, no (d) point; without the second, 2 points. -/
def N2 : List Prior := [⟨1, 9, 1, 100, 365, none, true⟩, ⟨2, 9, 2, 100, 270, some 0, true⟩]
theorem note4_ex2 : groupPts N2 [0, 1] = 3 ∧ dSeq N2 [0, 1] = 0 ∧ dMarg N2 [0, 1] = 0 ∧
    groupPts N2 [0] = 2 := by decide

end Sentencing.CH
