/-
Income Tax Act, s. 212(1)(r) (Part XIII withholding tax, 25%, on payments to non-residents).
Justice Laws consolidated XML, 2026.

  EN: "(r) a payment that is (i) required by paragraph 56(1)(q) to be included in computing the
       non-resident person's income under Part I for a taxation year, and (ii) not required to
       be included in computing the non-resident person's taxable income or taxable income
       earned in Canada for the year;"
  FR: "r) d'un paiement qui : (i) est à inclure en application de l'alinéa 56(1)g) dans le
       calcul du revenu de la personne non-résidente en vertu de la partie I pour une année
       d'imposition, (ii) n'est pas à inclure dans le calcul du revenu imposable ..."

ITA 56(1)(q) (both versions): amounts in respect of a registered education savings plan
(RESP) required by s. 146.1 to be included in income.
ITA 56(1)(g) (both versions): amounts received from a trustee under a supplementary
unemployment benefit (SUB) plan as provided by s. 145.
(SUB-plan payments to non-residents are separately covered by s. 212(1)(k) in both versions.)

Model: a payment is classified by the paragraph of s. 56(1) that requires its inclusion.
Condition (ii) is taken as satisfied (non-resident with no taxable income earned in Canada).
-/
namespace CanadaBilingual.ITA_212_1_r

/-- The paragraph of s. 56(1) under which an amount is included in income. -/
inductive Inclusion56
  | g_SUBPlan      -- 56(1)(g): supplementary unemployment benefit plan
  | q_RESP         -- 56(1)(q): registered education savings plan (e.g. an EAP)
  | other
  deriving DecidableEq, Repr

structure Payment where
  inclusion : Inclusion56
  notInTaxableIncomeEarnedInCanada : Bool   -- condition (ii)
  deriving DecidableEq, Repr

/-- English text of 212(1)(r): cross-reference to 56(1)(q). -/
def caughtEN (p : Payment) : Bool :=
  p.inclusion == .q_RESP && p.notInTaxableIncomeEarnedInCanada
/-- French text of 212(1)(r): cross-reference to 56(1)g). -/
def caughtFR (p : Payment) : Bool :=
  p.inclusion == .g_SUBPlan && p.notInTaxableIncomeEarnedInCanada

/-- Rate under s. 212(1), in percent. -/
def rate : Nat := 25

/-- Part XIII tax under paragraph (r) alone on a payment of `amt` dollars. -/
def taxUnderR (caught : Payment → Bool) (p : Payment) (amt : Nat) : Nat :=
  if caught p then amt * rate / 100 else 0

/-- An educational assistance payment of $10,000 out of an RESP to a non-resident student. -/
def respEAP : Payment := { inclusion := .q_RESP, notInTaxableIncomeEarnedInCanada := true }

theorem en_taxes_resp : taxUnderR caughtEN respEAP 10000 = 2500 := by decide
theorem fr_does_not_tax_resp : taxUnderR caughtFR respEAP 10000 = 0 := by decide

theorem versions_disagree :
    taxUnderR caughtEN respEAP 10000 ≠ taxUnderR caughtFR respEAP 10000 := by decide

/-- The two versions catch disjoint sets of payments: no payment is caught by both. -/
theorem disjoint (p : Payment) : ¬ (caughtEN p = true ∧ caughtFR p = true) := by
  rcases p with ⟨i, b⟩
  cases i <;> cases b <;> decide

end CanadaBilingual.ITA_212_1_r
