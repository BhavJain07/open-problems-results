/-!
# Exact calendar for presidential-election deadlines (3 U.S.C. §§ 1, 5, 7 after ECRA 2022)

Dates are day numbers in the proleptic Gregorian calendar (`dayNum y m d`, consecutive integers).
`weekday` returns 0 = Monday, …, 6 = Sunday.

Main facts:
* `electorsMeet_eq` : for **every** year, the electors' meeting (first Tuesday after the second
  Wednesday in December, 3 U.S.C. § 7) is exactly 42 days after election day (Tuesday after the
  first Monday in November). Hence the certificate deadline of 3 U.S.C. § 5(a)(1) is always E+36,
  and the last day for court-ordered relief under § 5(c)(1)(B) is E+41.
* the concrete dates for 2024 (sanity check against the known 11 Dec 2024 deadline), 2028, 2032, 2036.
-/

namespace ElectionDeadlines

/-- Day number of the Gregorian date `y-m-d` (days since 1 March of year 0, shifted). -/
def dayNum (y m d : Nat) : Nat :=
  let y' := if m ≤ 2 then y - 1 else y
  let m' := if m ≤ 2 then m + 9 else m - 3
  365 * y' + y' / 4 - y' / 100 + y' / 400 + (153 * m' + 2) / 5 + d - 1

/-- 0 = Monday, …, 6 = Sunday. -/
def weekday (n : Nat) : Nat := (n + 2) % 7

/-- First day on or after `n` that falls on weekday `wd`. -/
def onOrAfter (n wd : Nat) : Nat := n + (wd + 7 - weekday n) % 7

/-- Election day: the Tuesday next after the first Monday in November (3 U.S.C. § 1; 2 U.S.C. § 7). -/
def electionDay (y : Nat) : Nat := onOrAfter (dayNum y 11 1) 0 + 1

/-- Meeting of the electors: first Tuesday after the second Wednesday in December (3 U.S.C. § 7). -/
def electorsMeet (y : Nat) : Nat := (onOrAfter (dayNum y 12 1) 2 + 7) + 6

/-- Certificate of ascertainment due: 6 days before the meeting (3 U.S.C. § 5(a)(1)). -/
def certDeadline (y : Nat) : Nat := electorsMeet y - 6

/-- Last day on which judicial relief is "granted prior to the date of the meeting" (§ 5(c)(1)(B)). -/
def reliefDeadline (y : Nat) : Nat := electorsMeet y - 1

-- calibration: 5 Nov 2024 was a Tuesday, 11 Dec 2024 was the 2024 certificate deadline.
example : weekday (dayNum 2024 11 5) = 1 := by decide
example : electionDay 2024 = dayNum 2024 11 5 := by decide
example : certDeadline 2024 = dayNum 2024 12 11 := by decide
example : electorsMeet 2024 = dayNum 2024 12 17 := by decide

theorem dec1_eq (y : Nat) : dayNum y 12 1 = dayNum y 11 1 + 30 := by
  simp [dayNum]

/-- For every year, the electors meet exactly 42 days after election day. -/
theorem electorsMeet_eq (y : Nat) : electorsMeet y = electionDay y + 42 := by
  simp only [electorsMeet, electionDay, onOrAfter, weekday, dec1_eq]
  omega

/-- Election day is always a Tuesday, so `E + k` falls on the same weekday in every year:
calendar-day offsets from election day never depend on the year (only holidays and
absolute-date deadlines do). -/
theorem weekday_electionDay (y : Nat) : weekday (electionDay y) = 1 := by
  simp only [electionDay, onOrAfter, weekday]; omega

theorem weekday_offset (y k : Nat) : weekday (electionDay y + k) = (1 + k) % 7 := by
  have h := weekday_electionDay y
  simp only [weekday] at *; omega

/-- The meeting of the electors is always a Tuesday and the day two days earlier (E+40) a Sunday. -/
theorem weekday_E40 (y : Nat) : weekday (electionDay y + 40) = 6 := by
  rw [weekday_offset]

theorem certDeadline_eq (y : Nat) : certDeadline y = electionDay y + 36 := by
  simp only [certDeadline, electorsMeet_eq]; omega

theorem reliefDeadline_eq (y : Nat) : reliefDeadline y = electionDay y + 41 := by
  simp only [reliefDeadline, electorsMeet_eq]; omega

theorem dates_2028 : electionDay 2028 = dayNum 2028 11 7 ∧ certDeadline 2028 = dayNum 2028 12 13 ∧
    reliefDeadline 2028 = dayNum 2028 12 18 ∧ electorsMeet 2028 = dayNum 2028 12 19 := by decide
theorem dates_2032 : electionDay 2032 = dayNum 2032 11 2 ∧ certDeadline 2032 = dayNum 2032 12 8 ∧
    reliefDeadline 2032 = dayNum 2032 12 13 ∧ electorsMeet 2032 = dayNum 2032 12 14 := by decide
theorem dates_2036 : electionDay 2036 = dayNum 2036 11 4 ∧ certDeadline 2036 = dayNum 2036 12 10 ∧
    reliefDeadline 2036 = dayNum 2036 12 15 ∧ electorsMeet 2036 = dayNum 2036 12 16 := by decide

end ElectionDeadlines
