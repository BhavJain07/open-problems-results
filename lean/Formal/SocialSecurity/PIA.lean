/-
# The Social Security PIA computation, in exact natural-number arithmetic

A model of the post-1978 primary-insurance-amount (PIA) computation in 42 U.S.C. 415, together
with machine-checked certificates comparing it with what SSA publishes.

Units: money is in integer **cents**, **dimes** or **dollars**, as each statutory step says. Every
rounding is an explicit `Nat` division, so each certificate below is closed by `decide`, which runs
on the kernel's GMP-accelerated `Nat` operations.

Statutory steps modelled:
* 415(b)(3)(A): indexed earnings `e * AWI(E-2) / AWI(y)`, *exact* (the statute does not round);
* 415(b)(1), 415(e)(2): AIME is the total over `12 n` months, rounded down to the dollar;
* 415(a)(1)(A): 90/32/15 percent formula, rounded down to the dime (after 1982 formulas);
* 415(a)(1)(B): bend points `180, 1085 × AWI(E-2)/AWI(1977)`, rounded to the nearest dollar, half up;
* 415(i): COLAs, with the result rounded down to the dime;
  415(i)(1)(D),(G): the CPI increase percentage is the change in the *arithmetical mean* of the
  three monthly CPIs, rounded to the nearest 0.1 percent;
* 403(a)(1): family maximum 150/272/134/175 percent, rounded down to the dime;
* 402(q)(1),(8) and 415(g): actuarial reduction of 5/9 percent per month for the first 36 months
  and 5/12 percent per month after that; the reduction amount is rounded *up* to the dime and the
  benefit *down* to the dollar.

Regulation and operating-manual variants modelled for comparison:
* 20 CFR 404.275(a): each quarterly CPI mean is rounded to the published precision *before* the
  ratio is taken;
* 20 CFR 404.211(d)(3), POMS RS 00601.020B: each year's indexed earnings are rounded to the cent;
* POMS RS 00605.925: indexing factors are rounded to 7 decimals, and the product is truncated to
  3 decimals and then rounded half up to the cent.
-/
import Mathlib

namespace SocialSecurity

/-! ## Rounding helpers (all on ℕ) -/

/-- `⌊a/b + 1/2⌋`: round half up. -/
def rhu (a b : Nat) : Nat := (2 * a + b) / (2 * b)
/-- `⌈a/b⌉` -/
def cdiv (a b : Nat) : Nat := (a + b - 1) / b

/-! ## Bend points (415(a)(1)(B)) — AWI in cents -/

/-- A 1979 dollar amount `base` indexed to eligibility year `E`, rounded to the nearest dollar, with
exact halves rounded up (415(a)(1)(B)(iii)). -/
def indexAmount (base awiE2 awi1977 : Nat) : Nat := rhu (base * awiE2) awi1977

def awi1977 : Nat := 977944
def awi2025 : Nat := 7280033
def awi2024 : Nat := 6984657

/-- The 2027 bend points published at 91 FR 67383 ($1,340, $8,077) and the family-maximum bend
points ($1,712, $2,471, $3,223) follow from the 2025 AWI. -/
theorem bend2027 :
    indexAmount 180 awi2025 awi1977 = 1340 ∧ indexAmount 1085 awi2025 awi1977 = 8077 ∧
    indexAmount 230 awi2025 awi1977 = 1712 ∧ indexAmount 332 awi2025 awi1977 = 2471 ∧
    indexAmount 433 awi2025 awi1977 = 3223 := by decide

/-- 2026 bend points ($1,286, $7,749; 90 FR 49047) follow from the 2024 AWI. -/
theorem bend2026 :
    indexAmount 180 awi2024 awi1977 = 1286 ∧ indexAmount 1085 awi2024 awi1977 = 7749 := by decide

/-! ## PIA from AIME (415(a)(1)(A)), in dimes -/

/-- The formula sum in cents (AIME in dollars; percentages give cents). -/
def formulaCents (aime b1 b2 : Nat) : Nat :=
  90 * min aime b1 + 32 * (min aime b2 - b1) + 15 * (aime - b2)

/-- PIA in dimes: rounded down for post-1982 formulas, up for the 1979–82 formulas
(20 CFR 404.212(c)). -/
def piaDimes (aime b1 b2 : Nat) (roundUp : Bool) : Nat :=
  if roundUp then cdiv (formulaCents aime b1 b2) 10 else formulaCents aime b1 b2 / 10

/-- One COLA of `c` tenths of a percent on a PIA in dimes: rounded down after May 1982, up before. -/
def colaStep (roundUp : Bool) (p c : Nat) : Nat :=
  if roundUp then cdiv (p * (1000 + c)) 1000 else p * (1000 + c) / 1000

/-- 20 CFR 404.211–212 worked example (Ms. A, age 62 in 1979, AIME $903): PIA $432.40 for
June 1979. Recomputation with AIME $911: $396.00, then $435.30, $497.60 and $553.40 after the
June 1979, 1980 and 1981 COLAs. All reproduced. -/
theorem cfr_msA :
    colaStep true (piaDimes 903 180 1085 true) 99 = 4324 ∧
    piaDimes 911 180 1085 true = 3960 ∧
    colaStep true 3960 99 = 4353 ∧ colaStep true 4353 143 = 4976 ∧ colaStep true 4976 112 = 5534 := by
  decide


/-- 20 CFR 404.222/.284 example (Mr. B, old-law table PIA $390.50 in December 1978): $429.20, $490.60 and
$545.60 after the 1979–81 COLAs. The recomputed $407.70 becomes $569.60. -/
theorem cfr_mrB :
    colaStep true 3905 99 = 4292 ∧ colaStep true 4292 143 = 4906 ∧ colaStep true 4906 112 = 5456 ∧
    colaStep true (colaStep true (colaStep true 4077 99) 143) 112 = 5696 := by decide

/-! ## Family maximum (403(a)(1)), PIA and result in dimes, bend points in dollars -/

def familyMaxDimes (p f1 f2 f3 : Nat) : Nat :=
  (150 * min p (10 * f1) + 272 * (min p (10 * f2) - 10 * f1) +
    134 * (min p (10 * f3) - 10 * f2) + 175 * (p - 10 * f3)) / 100

/-- POMS RS 00605.910 ("Family Maximum Chart"), row for 1981: "508.10 or higher: 899.52 plus 175%
of excess of 508". With the 1981 bend points 270/390/508 the statutory formula at PIA = $508.00 is
$889.52, so the printed constant is $10 too high. -/
theorem poms910_1981_constant_wrong :
    (150 * 270 + 272 * (390 - 270) + 134 * (508 - 390) : Nat) = 88952 ∧
    (88952 : Nat) ≠ 89952 := by decide

/-- Consequence: for a 1981-eligible worker with PIA $600.00, the statute gives a family maximum of
$1,050.50; the chart's constant gives $1,060.50. -/
theorem poms910_1981_example :
    familyMaxDimes 6000 270 390 508 = 10505 ∧ (89952 + 175 * (60000 - 50800) / 100) / 10 = 10605 := by
  decide

/-! ## Actuarial reduction (402(q)) and dollar rounding (415(g)) -/

/-- Reduction amount in dimes, rounded up (402(q)(8)); `m` months before full retirement age. -/
def reductionDimes (p m : Nat) : Nat :=
  cdiv (p * (20 * min m 36 + 15 * (m - 36))) 3600

/-- Monthly benefit in whole dollars. -/
def reducedBenefit (p m : Nat) : Nat := (p - reductionDimes p m) / 10

/-- Retiring at 62 with an FRA of 67 (60 months early) pays exactly 70% before rounding. -/
theorem reduction_62_at_FRA67 : reducedBenefit 20000 60 = 1400 ∧ reducedBenefit 20005 60 = 1400 := by
  decide

/-! ## COLA percentages: statute (exact arithmetical mean) versus regulation (rounded mean) -/

/-- CPI increase in tenths of a percent from quarterly *sums* `s0, s1` (units of 0.001 index point,
three months each), rounded half up; zero if no increase. Since the ratio of the sums equals the
ratio of the means, this is 415(i)(1)(D),(G) with the exact arithmetical mean. -/
def colaStatute (s0 s1 : Nat) : Nat :=
  if s1 ≤ s0 then 0 else rhu (1000 * (s1 - s0)) s0

/-- 20 CFR 404.275(a): each quarterly mean is first rounded (half up) to the published precision
`u` (100 = 0.1 index point before 2007, 1 = 0.001 since), then the ratio is taken. -/
def roundedMean (s u : Nat) : Nat := rhu s (3 * u) * u

def colaRegulation (s0 s1 u : Nat) : Nat :=
  let m0 := roundedMean s0 u
  let m1 := roundedMean s1 u
  if m1 ≤ m0 then 0 else rhu (1000 * (m1 - m0)) m0

/-- (year, Σ base-quarter CPI-W, Σ computation-quarter CPI-W, rounding unit, published COLA in
tenths of a percent). CPI-W from BLS series CWUR0000AA0 (1967=100) through 1987 and CWUR0000SA0
(1982-84=100) from 1988; the values for 1995-2026 are those quoted in SSA's Federal Register
notices. Base quarters: Q2 1974 for 1975; Q1 to Q1 for 1976-1983; then Q3 of the last year with a
COLA to Q3. -/
def colaData : List (Nat × Nat × Nat × Nat × Nat) := [
  (1975, 436300, 471100, 100, 80), (1976, 471100, 501300, 100, 64), (1977, 501300, 530600, 100, 59),
  (1978, 530600, 565200, 100, 65), (1979, 565200, 621100, 100, 99), (1980, 621100, 709700, 100, 143),
  (1981, 709700, 789400, 100, 112), (1982, 789400, 847500, 100, 74), (1983, 847500, 877400, 100, 35),
  (1984, 898500, 929900, 100, 35), (1985, 929900, 959200, 100, 31), (1986, 959200, 971200, 100, 13),
  (1987, 971200, 1012100, 100, 42), (1988, 339800, 353400, 100, 40), (1989, 353400, 370000, 100, 47),
  (1990, 370000, 389700, 100, 54), (1991, 389700, 404100, 100, 37), (1992, 404100, 416300, 100, 30),
  (1993, 416300, 427100, 100, 26), (1994, 427100, 439200, 100, 28), (1995, 439200, 450700, 100, 26),
  (1996, 450700, 463900, 100, 29), (1997, 463900, 473600, 100, 21), (1998, 473600, 480000, 100, 13),
  (1999, 480000, 491800, 100, 24), (2000, 491800, 509100, 100, 35), (2001, 509100, 522400, 100, 26),
  (2002, 522400, 529700, 100, 14), (2003, 529700, 540900, 100, 21), (2004, 540900, 555300, 100, 27),
  (2005, 555300, 578100, 100, 41), (2006, 578100, 597200, 100, 33), (2007, 597200, 610788, 1, 23),
  (2008, 610788, 646486, 1, 58), (2009, 646486, 633004, 1, 0), (2010, 646486, 642409, 1, 0),
  (2011, 646486, 669700, 1, 36), (2012, 669700, 680808, 1, 17), (2013, 680808, 690980, 1, 15),
  (2014, 690980, 702725, 1, 17), (2015, 702725, 699833, 1, 0), (2016, 702725, 705170, 1, 3),
  (2017, 705170, 719004, 1, 20), (2018, 719004, 739056, 1, 28), (2019, 739056, 750599, 1, 16),
  (2020, 750599, 760237, 1, 13), (2021, 760237, 805262, 1, 59), (2022, 805262, 875702, 1, 87),
  (2023, 875702, 903707, 1, 32), (2024, 903707, 926187, 1, 25), (2025, 926187, 951794, 1, 28),
  (2026, 951794, 986239, 1, 36)]

/-- The regulation's procedure reproduces every published COLA, 1975–2026 (52 determinations). -/
theorem regulation_reproduces_all_published :
    colaData.all (fun ⟨_, s0, s1, u, pub⟩ => colaRegulation s0 s1 u == pub) = true := by decide

/-- The statute's exact arithmetical mean gives a different COLA in exactly five of the 52 years. -/
theorem statute_differs_exactly :
    (colaData.filter (fun ⟨_, s0, s1, _, pub⟩ => colaStatute s0 s1 != pub)).map
      (fun ⟨y, s0, s1, _, pub⟩ => (y, pub, colaStatute s0 s1)) =
    [(1977, 59, 58), (1985, 31, 32), (1990, 54, 53), (1998, 13, 14), (1999, 24, 25)] := by decide

/-- December 1998 in detail. CPI-W Q3 1997: 157.5, 157.8, 158.3 (mean 157.8666…); Q3 1998: 159.8,
160.0, 160.2 (mean 160.0). The exact increase is 1.3514 percent, which the statute rounds to 1.4;
rounding the 1997 mean to 157.9 first gives 1.3299 percent, so 1.3. SSA paid 1.3
(63 FR 58446). -/
theorem cola1998 :
    colaStatute 473600 480000 = 14 ∧ colaRegulation 473600 480000 100 = 13 ∧
    roundedMean 473600 100 = 157900 := by decide

/-- How close it was: 1000·(s1−s0)/s0 lies in [13.5, 13.6), so the exact increase is just above
1.35 percent. -/
theorem cola1998_margin :
    13500 * 473600 ≤ 1000000 * (480000 - 473600) ∧ 1000000 * (480000 - 473600) < 13600 * 473600 := by
  decide

/-! ## Effect of the 1998 rounding on a benefit -/

/-- Published COLAs (tenths of a percent), December 1998 – December 2026, with December 1999 at its
corrected 2.5 percent (restored in July 2001, RS 00601.122). -/
def colas1998to2026 : List Nat :=
  [13, 25, 35, 26, 14, 21, 27, 41, 33, 23, 58, 0, 0, 36, 17, 15, 17, 0, 3, 20, 28, 16, 13, 59, 87,
    32, 25, 28, 36]

def applyColas (p : Nat) (cs : List Nat) : Nat := cs.foldl (colaStep false) p

/-- A worker whose PIA was $1,000.00 in November 1998: $2,081.30 in December 2026 under the
published COLAs, $2,083.10 if December 1998 had been the statutory 1.4 percent. -/
theorem pia1000_trajectory :
    applyColas 10000 colas1998to2026 = 20813 ∧ applyColas 10000 (14 :: colas1998to2026.tail) = 20831 := by
  decide

/-! ## Indexed earnings: statute (exact) versus cent rounding (CFR / POMS)

A row `(e, a)` is the earnings `e` (whole dollars, under the taxable maximum) for a year whose AWI is `a`
cents. The indexing AWI is `awiIdx` (AWI 2024 for eligibility in 2026). Earnings after the indexing
year count at face value. -/

def awiIdx : Nat := 6984657

/-- Common denominator: the product of the AWIs. -/
def denom (rows : List (Nat × Nat)) : Nat := rows.foldl (fun d r => d * r.2) 1

/-- Statute: the total of indexed earnings, times `denom rows`, computed exactly. -/
def statScaled (rows : List (Nat × Nat)) (face : Nat) : Nat :=
  rows.foldl (fun acc r => acc + r.1 * awiIdx * (denom rows / r.2)) 0 + face * denom rows

/-- Statutory AIME (415(b)(1), (e)(2)) with `n` computation years. -/
def aimeStatute (rows : List (Nat × Nat)) (face n : Nat) : Nat :=
  statScaled rows face / (denom rows * (12 * n))

/-- 20 CFR 404.211(d)(3): each year's indexed earnings rounded to the nearer cent. -/
def aimeCFR (rows : List (Nat × Nat)) (face n : Nat) : Nat :=
  (rows.foldl (fun acc r => acc + rhu (100 * r.1 * awiIdx) r.2) 0 + 100 * face) / (100 * (12 * n))

/-- POMS RS 00605.925: factor rounded to 7 decimals; product truncated after the third decimal, then
rounded half up to the cent. -/
def aimePOMS (rows : List (Nat × Nat)) (face n : Nat) : Nat :=
  (rows.foldl (fun acc r => acc + rhu ((r.1 * rhu (10000000 * awiIdx) r.2) / 10000) 10) 0
    + 100 * face) / (100 * (12 * n))

/-- Worker A: born mid-1964 (eligible 2026, 35 computation years). Earnings in 34 years from 1986 to
2024 plus $1,184 in 2025; five zero years. -/
def exA : List (Nat × Nat) := [(9454, 1732182), (11429, 1842651), (13740, 2009955), (11869, 2102798), (13581, 2293542), (15329, 2375353), (17337, 2470566), (15387, 2591390), (19281, 2742600), (17824, 2886144), (17551, 3215482), (23096, 3292192), (22666, 3325209), (21347, 3564855), (23608, 3695294), (20691, 3865141), (24193, 4040548), (22241, 4133497), (23008, 4071161), (23082, 4167383), (29791, 4297961), (29266, 4432167), (29084, 4488816), (28799, 4648152), (25624, 4809863), (34354, 4864215), (30721, 5032189), (36484, 5214580), (29261, 5409999), (33150, 5562860), (41785, 6057507), (38118, 6379513), (43526, 6662180), (38005, 6984657)]
/-- Worker B: same eligibility; earnings in 34 years from 1988 to 2024 plus $1,163 in 2025. -/
def exB : List (Nat × Nat) := [(12443, 1933404), (13111, 2181160), (12239, 2293542), (13368, 2313267), (14798, 2470566), (17787, 2591390), (15366, 2742600), (19002, 2886144), (16478, 3046984), (20522, 3215482), (22508, 3292192), (18173, 3325209), (20470, 3406495), (20209, 3564855), (25781, 3695294), (26733, 3865141), (28612, 4040548), (23628, 4133497), (25013, 4071161), (29168, 4167383), (28669, 4297961), (23716, 4432167), (27718, 4488816), (30769, 4648152), (29387, 4809863), (29312, 4864215), (34943, 5032189), (34354, 5214580), (29308, 5409999), (38927, 5562860), (37566, 6057507), (37058, 6379513), (42027, 6662180), (43685, 6984657)]

/-- Worker A. The statute gives AIME $3,498 and PIA $1,865.20. Rounding each indexed year to the cent
(both the CFR rule and the POMS manual procedure) gives AIME $3,497 and PIA $1,864.90. The unreduced
monthly benefit is $1,865 under the statute and $1,864 under the rounding rule, so the
rounding underpays by $1 a month. -/
theorem workerA :
    aimeStatute exA 1184 35 = 3498 ∧ aimeCFR exA 1184 35 = 3497 ∧ aimePOMS exA 1184 35 = 3497 ∧
    piaDimes 3498 1286 7749 false = 18652 ∧ piaDimes 3497 1286 7749 false = 18649 ∧
    18652 / 10 = 1865 ∧ 18649 / 10 = 1864 := by decide

/-- Worker B: the opposite direction. The statute gives AIME $3,522 and PIA $1,872.90; the rounding
gives $3,523 and $1,873.20, an overpayment of $0.30 of PIA. -/
theorem workerB :
    aimeStatute exB 1163 35 = 3522 ∧ aimeCFR exB 1163 35 = 3523 ∧ aimePOMS exB 1163 35 = 3523 ∧
    piaDimes 3522 1286 7749 false = 18729 ∧ piaDimes 3523 1286 7749 false = 18732 := by decide

/-! ## Published tables: errors found and certified -/

/-- POMS RS 00640.075, December 2008 / December 2009 special-minimum table. There was no COLA for
December 2009 (0 percent), so each December 2009 entry must equal its December 2008 entry. The
family-maximum column prints 56.20 (11 years of coverage) and 151.00 (19 years) for December 2009,
against 56.10 and 515.00 for December 2008. -/
theorem poms640_dec2009_max :
    colaStep false 561 0 = 561 ∧ colaStep false 5150 0 = 5150 ∧ (561 : Nat) ≠ 562 ∧ (5150 : Nat) ≠ 1510 := by
  decide

/-- The December 2011 entries (58.10 and 533.50) follow from the *December 2008* values through the 3.6
percent COLA of December 2011, so the December 2009 cells are typographical errors. -/
theorem poms640_dec2011_consistent : colaStep false 561 36 = 581 ∧ colaStep false 5150 36 = 5335 := by
  decide

/-- Federal Register notice 2010-26983 (75 FR 65696, Oct. 26 2010) announced 2011 bend points $753 and
$4,542 from a 2009 AWI of $40,934.93. The correction notice 2010-30019 (Nov. 30 2010) restated the AWI
as $40,711.61, which gives $749 and $4,517. -/
theorem fr2010_superseded :
    indexAmount 180 4093493 awi1977 = 753 ∧ indexAmount 1085 4093493 awi1977 = 4542 ∧
    indexAmount 180 4071161 awi1977 = 749 ∧ indexAmount 1085 4071161 awi1977 = 4517 := by decide

/-- Likewise notice 2017-23522 (Oct. 30 2017), which used AWI 2016 = $48,664.73 and gave $896/$5,399,
was replaced by 2017-27105 (Dec. 15 2017): AWI $48,642.15, bend points $895/$5,397. -/
theorem fr2017_superseded :
    indexAmount 180 4866473 awi1977 = 896 ∧ indexAmount 1085 4866473 awi1977 = 5399 ∧
    indexAmount 180 4864215 awi1977 = 895 ∧ indexAmount 1085 4864215 awi1977 = 5397 := by decide

/-- 1981–82 rounding direction. Pub. L. 97-35 §2206(c) makes the downward PIA rounding apply to
calculations "attributable to periods after August 1981". 20 CFR 404.212(c) instead rounds *up* every
PIA computed with the 1979–1982 formulas. For a 1982-eligible worker with AIME $1,001, first entitled
in (say) October 1982, the statute gives $453.70 and the regulation's text gives $453.80. (POMS RS
00601.020 rounds down from June 1982, which agrees with the statute here.) -/
theorem cfr404_212c_1982 :
    piaDimes 1001 230 1388 false = 4537 ∧ piaDimes 1001 230 1388 true = 4538 := by decide


end SocialSecurity
