/-
  Certified cliff atlas — executable model of 2026 US tax + benefit rules.

  Everything is a computable function over exact rationals (`Rat`), with annual
  earnings `e : Nat` in whole dollars. Every parameter is quoted with its primary
  source; see lean-frontiers/cliff-atlas/SOURCES.md for URLs and quotations.

  Net resources (annual, dollars):
     net = e − employee FICA − federal income tax (after CTC/ACTC/EITC)
           − state income tax (PA; after forgiveness and WPTC) + 12·SNAP
           − health cost
  where health cost = what the household pays to cover EVERY member with
  benchmark-equivalent coverage (Medicaid: $0; CHIP: state fee/premium;
  Marketplace: second-lowest-cost silver premium − §36B credit; no subsidy
  available: full benchmark premium).  This is a modelling convention, stated
  as an assumption in RESULT.md.
-/

namespace CliffAtlas

/-! ## Poverty guidelines -/

/-- 2025 HHS poverty guidelines, 48 states + DC: $15,650 + $5,500 per extra person
(90 FR 5917, Jan 17 2025). Used for the 2026 §36B credit (26 CFR 1.36B-1(h): guidelines
in effect on the first day of open enrollment, Nov 1 2025) and for SNAP FY2026. -/
def fpl25 (n : Nat) : Rat := 15650 + 5500 * ((n : Rat) - 1)

/-- 2026 HHS poverty guidelines, 48 states + DC: $15,960 + $5,680 per extra person
(91 FR 1797, Jan 15 2026). Used for Medicaid/CHIP (TX from Apr 1 2026, PA CHIP from
Mar 1 2026; we apply them all year — simplification S4). -/
def fpl26 (n : Nat) : Rat := 15960 + 5680 * ((n : Rat) - 1)

/-! ## Household description -/

inductive Filing | single | hoh | mfj
  deriving DecidableEq, Repr

inductive State | TX | PA
  deriving DecidableEq, Repr

structure Household where
  filing  : Filing
  adults  : List Nat   -- ages
  kids    : List Nat   -- ages (all qualifying children for EITC/CTC, all < 17)
  married : Bool
  deriving Repr

def Household.size (h : Household) : Nat := h.adults.length + h.kids.length
def Household.nk (h : Household) : Nat := h.kids.length

/-! ## Federal income tax, tax year 2026 (Rev. Proc. 2025-32) -/

/-- §63(c), Rev. Proc. 2025-32 §4.14(1): $16,100 single, $24,150 HoH, $32,200 MFJ. -/
def stdDed : Filing → Rat
  | .single => 16100 | .hoh => 24150 | .mfj => 32200

/-- §1(j)(2) rate schedules, Rev. Proc. 2025-32 §4.01 Tables 1–3 (brackets up to 32%,
enough for e ≤ $150,000).  Pairs (lower threshold, rate). -/
def brackets : Filing → List (Rat × Rat)
  | .single => [(0, 10/100), (12400, 12/100), (50400, 22/100), (105700, 24/100), (201775, 32/100)]
  | .hoh    => [(0, 10/100), (17700, 12/100), (67450, 22/100), (105700, 24/100), (201750, 32/100)]
  | .mfj    => [(0, 10/100), (24800, 12/100), (100800, 22/100), (211400, 24/100), (403550, 32/100)]

def bracketTaxAux : List (Rat × Rat) → Rat → Rat
  | [], _ => 0
  | [(lo, r)], ti => if ti > lo then r * (ti - lo) else 0
  | (lo, r) :: (hi, r') :: rest, ti =>
      (if ti > lo then r * (min ti hi - lo) else 0) + bracketTaxAux ((hi, r') :: rest) ti

def regularTax (f : Filing) (e : Rat) : Rat :=
  bracketTaxAux (brackets f) (max 0 (e - stdDed f))

/-- EITC parameters (§32(b), Rev. Proc. 2025-32 §4.06(1)):
(credit %, max credit, phase-out %, threshold other, threshold MFJ). -/
def eitcParams : Nat → Rat × Rat × Rat × Rat × Rat
  | 0 => (765/10000, 664, 765/10000, 10860, 18140)
  | 1 => (34/100, 4427, 1598/10000, 23890, 31160)
  | 2 => (40/100, 7316, 2106/10000, 23890, 31160)
  | _ => (45/100, 8231, 2106/10000, 23890, 31160)

/-- §32(a): credit% × earned income up to the earned-income amount (capped at the max
credit), minus phase-out% × (AGI − threshold).  AGI = earned income here. -/
def eitc (f : Filing) (k : Nat) (e : Rat) : Rat :=
  let (cr, mx, pr, th, thj) := eitcParams k
  let t := if f = .mfj then thj else th
  max 0 (min (cr * e) mx - pr * max 0 (e - t))

/-- §24 as amended by Pub. L. 119-21: $2,200 per child (Rev. Proc. 2025-32 §4.05(1));
refundable portion ≤ $1,700 per child (§4.05(2)) and ≤ 15% of earned income over $2,500
(§24(d)(1)(B)(i), §24(h)(6)).  Phase-out (>$200k/$400k) is irrelevant on [0, 150k]. -/
def ctcTotal (f : Filing) (k : Nat) (e : Rat) : Rat :=
  let tax := regularTax f e
  let ctc : Rat := 2200 * k
  let nonref := min ctc tax
  let actc := min (ctc - nonref) (min (1700 * (k : Rat)) ((15/100) * max 0 (e - 2500)))
  nonref + actc

/-- Federal income tax after all credits (negative = net refund). -/
def fedTax (f : Filing) (k : Nat) (e : Rat) : Rat :=
  regularTax f e - ctcTotal f k e - eitc f k e

/-- Employee FICA, 26 USC 3101(a),(b): 6.2% + 1.45% (wage base $184,500 > $150k). -/
def fica (e : Rat) : Rat := (765/10000) * e

/-! ## Pennsylvania personal income tax -/

/-- 72 P.S. §7302: 3.07% of taxable compensation (no standard deduction/exemption).
Tax forgiveness (72 P.S. §7304, Schedule SP): 100% up to $6,500 (unmarried) / $13,000
(married) + $9,500 per dependent; each further $250 (or part) of eligibility income cuts
forgiveness by 10 points.  Working Pennsylvanians Tax Credit (Act 45 of 2025):
refundable, 10% of the federal EITC. -/
def paTax (h : Household) (e : Nat) : Rat :=
  let base : Nat := (if h.married then 13000 else 6500) + 9500 * h.nk
  let steps : Nat := if e ≤ base then 0 else (e - base + 249) / 250
  let lost : Nat := min 10 steps            -- tenths of forgiveness lost
  ((307/10000) * (e : Rat)) * ((lost : Rat) / 10) - eitc h.filing h.nk e / 10

/-! ## SNAP, FY2026 (Oct 1 2025 – Sep 30 2026), 48 states + DC -/

/-- FNS FY2026 COLA tables: maximum allotments. -/
def snapMax : Nat → Rat
  | 1 => 298 | 2 => 546 | 3 => 785 | _ => 994
/-- FNS FY2026: standard deductions (7 USC 2014(e)(1)). -/
def snapStd : Nat → Rat
  | 4 => 223 | _ => 209
/-- BBCE gross income limits (FNS BBCE chart: TX 165%, PA 200% FPG); FY2026 monthly
dollar tables (FNS Table 3 for 165%; 200% = 2 × FNS 100% table). -/
def snapGross : State → Nat → Rat
  | .TX, 1 => 2152 | .TX, 2 => 2909 | .TX, 3 => 3665 | .TX, _ => 4421
  | .PA, 1 => 2610 | .PA, 2 => 3526 | .PA, 3 => 4442 | .PA, _ => 5360
/-- FY2026 heating/cooling standard utility allowance (FNS SUA table): TX $445, PA $857. -/
def snapSUA : State → Rat
  | .TX => 445 | .PA => 857
/-- Assumption A3: rent $1,000/month, heating/cooling billed separately. -/
def rent : Rat := 1000
/-- FY2026 excess-shelter cap $744 (FNS Table 3). -/
def shelterCap : Rat := 744

/-- Monthly SNAP benefit (7 CFR 273.9(d), 273.10(e)), no rounding (simplification S6).
BBCE households: only the BBCE gross test (7 CFR 273.9(a) exempts categorically eligible
households from the federal gross and net tests). -/
def snapMonthly (s : State) (n : Nat) (e : Rat) : Rat :=
  let g := e / 12
  if g > snapGross s n then 0 else
  let adj := max 0 (g - g / 5 - snapStd n)                 -- 20% earned income + standard
  let exs := min shelterCap (max 0 (rent + snapSUA s - adj / 2))
  let netInc := max 0 (adj - exs)
  let ben := snapMax n - (3/10) * netInc
  if n ≤ 2 then max ben 24 else max ben 0                 -- $24 minimum for 1–2 persons

/-! ## ACA premium tax credit, 26 USC 36B, tax year 2026 -/

/-- Rev. Proc. 2025-25 §3.01 applicable percentage table; §36B(b)(3)(A)(i) linear
interpolation within bands.  `x` = household income / poverty line. -/
def appPct (x : Rat) : Rat :=
  if x < 133/100 then 210/10000
  else if x < 150/100 then 314/10000 + (105/10000) * (x - 133/100) / (17/100)
  else if x < 2 then 419/10000 + (241/10000) * (x - 150/100) / (50/100)
  else if x < 250/100 then 660/10000 + (184/10000) * (x - 2) / (50/100)
  else if x < 3 then 844/10000 + (152/10000) * (x - 250/100) / (50/100)
  else 996/10000

/-- §36B(b)(3)(A)(iii) as in force 2021–2025 (ARPA/IRA "enhanced" table, expired). -/
def appPctEnhanced (x : Rat) : Rat :=
  if x < 150/100 then 0
  else if x < 2 then (2/100) * (x - 150/100) / (50/100)
  else if x < 250/100 then 2/100 + (2/100) * (x - 2) / (50/100)
  else if x < 3 then 4/100 + (2/100) * (x - 250/100) / (50/100)
  else if x < 4 then 6/100 + (25/1000) * (x - 3)
  else 85/1000

/-- 2026 credit: §36B(c)(1)(A) requires 100% ≤ income/FPL ≤ 400%;
credit = benchmark − applicable% × household income, not below 0 (§36B(b)(2)). -/
def ptc (n : Nat) (e bench : Rat) : Rat :=
  let x := e / fpl25 n
  if x < 1 ∨ x > 4 then 0 else max 0 (bench - appPct x * e)

/-- Credit under the expired 2021–2025 rules (no 400% cap). -/
def ptcEnhanced (n : Nat) (e bench : Rat) : Rat :=
  let x := e / fpl25 n
  if x < 1 then 0 else max 0 (bench - appPctEnhanced x * e)

/-- Federal default age curve (CMS; TX and PA use it): factors for the ages we use. -/
def ageFactor : Nat → Rat
  | 30 => 1135/1000 | 35 => 1222/1000 | 40 => 1278/1000 | 60 => 2714/1000
  | a => if a ≤ 14 then 765/1000 else 1   -- only ages above occur

/-- KFF 2026 average benchmark (SLCSP) premium for a 40-year-old, $/month:
TX $661, PA $572. -/
def bench40 : State → Rat
  | .TX => 661 | .PA => 572

/-- Annual benchmark premium for one person of age `a`. -/
def premium (s : State) (a : Nat) : Rat := 12 * bench40 s * ageFactor a / ageFactor 40

/-! ## Medicaid / CHIP (MAGI, 2026 FPL, +5-point disregard 42 CFR 435.603(d)(4)) -/

/-- Children's Medicaid limits, % FPL before disregard (MACPAC Exh. 35; TX TWH C-131.1):
TX 144% (1–5), 133% (6–18); PA 157% (1–5), 133% (6–18). -/
def kidMedicaidPct : State → Nat → Rat
  | .TX, a => if a < 6 then 144 else 133
  | .PA, a => if a < 6 then 157 else 133

/-- Separate CHIP upper limit: TX 201%, PA 314%. -/
def chipPct : State → Rat
  | .TX => 201 | .PA => 314

/-- TX parent/caretaker Medicaid (TP 08) monthly limits, fixed dollars (TWH C-131.2):
size 2 → $196, size 3 → $230, size 4 → $277 (one parent) / $285 (two parents). -/
def txParentLimit (n : Nat) (married : Bool) : Rat :=
  match n with
  | 2 => 196 | 3 => 230 | _ => if married then 285 else 277

/-- Annual cost of covering every member with benchmark-equivalent coverage. -/
def healthCost (s : State) (h : Household) (e : Rat) : Rat :=
  let n := h.size
  let mon := e / 12
  let fm := fpl26 n / 12
  let pct := mon / fm * 100
  let adultMcaid : Bool :=
    match s with
    | .PA => decide (pct ≤ 138)                                  -- expansion 133% + 5
    | .TX => !h.kids.isEmpty && decide (mon ≤ txParentLimit n h.married + fm * 5 / 100)
  let cfAdults := if adultMcaid then [] else h.adults
  let chipKids := h.kids.filter fun a =>
    decide (pct > kidMedicaidPct s a + 5) && decide (pct ≤ chipPct s + 5)
  let mktKids := h.kids.filter fun _ => decide (pct > chipPct s + 5)
  let chipCost : Rat :=
    if chipKids.isEmpty then 0 else
    match s with
    | .TX => if pct ≤ 151 then 0 else if pct ≤ 186 then 35 else 50   -- per household/yr
    | .PA => 12 * (chipKids.length : Rat) *
              (if pct ≤ 208 then 0 else if pct ≤ 262 then 65 else if pct ≤ 288 then 91 else 104)
  let mkt (members : List Nat) : Rat :=
    let b := (members.map (premium s)).foldl (· + ·) 0
    b - ptc n e b
  let opt1 := mkt (cfAdults ++ mktKids)
  match s with
  | .PA => if mktKids.isEmpty then chipCost + opt1
           else chipCost + min opt1 (mkt cfAdults + 12 * 281 * (mktKids.length : Rat))
  | .TX => chipCost + opt1

/-! ## Net resources -/

def net (s : State) (h : Household) (e : Nat) : Rat :=
  let er : Rat := e
  let k := h.nk
  let base := er - fica er - fedTax h.filing k er + 12 * snapMonthly s h.size er - healthCost s h er
  match s with
  | .TX => base
  | .PA => base - paTax h e

/-! ## Household types -/

def single40 : Household := ⟨.single, [40], [], false⟩
def single60 : Household := ⟨.single, [60], [], false⟩
def parent1  : Household := ⟨.hoh, [30], [4], false⟩
def parent2  : Household := ⟨.hoh, [30], [4, 8], false⟩
def couple2  : Household := ⟨.mfj, [35, 35], [4, 8], true⟩

end CliffAtlas
