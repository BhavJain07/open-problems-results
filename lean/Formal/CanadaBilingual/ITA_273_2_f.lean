/-
Income Tax Act, s. 273(2)(f) (Part XIX, Common Reporting Standard: curing indicia for
preexisting lower value individual accounts). Justice Laws consolidated XML, 2026.

  EN: "... a reporting financial institution is not required to treat an account holder as a
       resident of a reportable jurisdiction if
       (i) both (A) the account holder information contains (I) a current mailing or residence
           address ..., (II) one or more telephone numbers ..., or (III) standing instructions
           ..., and (B) the [RFI] obtains ... (I) a self-certification ..., and (II)
           documentary evidence ..., or
       (ii) both (A) the account holder information contains a currently effective power of
           attorney or signatory authority ..., and (B) the [RFI] obtains ... (I) a
           self-certification ..., or (II) documentary evidence ...."
  FR: "... n'est pas tenue de considérer un titulaire de compte comme un résident d'une
       juridiction soumise à déclaration donnée si, à la fois :
       (i) les deux énoncés ci-après se vérifient : (A) ... l'un des éléments suivants : (I)
           ..., (II) ..., (III) ...; (B) ... obtient ... les documents ci-après ...: (I) une
           autocertification ..., (II) une preuve documentaire ...;
       (ii) les deux énoncés ci-après se vérifient : (A) ... une procuration ou une délégation
           de signature ..., (B) ... obtient ... l'un des documents ci-après ...: (I) ...,
           (II) ...."

The inner connectives agree (EN "(I), (II), or (III)" = FR "l'un des éléments suivants";
EN "(I) and (II)" = FR "les documents ci-après"; EN "(I) or (II)" = FR "l'un des documents").
The ONLY difference is the top-level connective: EN "(i) ... or (ii)" versus
FR "si, à la fois : (i) ... (ii)" (= and).  The OECD CRS (Section III.B.6) treats the two
cures as alternatives, i.e. it matches the English text.
-/
namespace CanadaBilingual.ITA_273_2_f

/-- The facts that clauses (i) and (ii) test. -/
structure Facts where
  addressInJurisdiction : Bool   -- (i)(A)(I)
  phoneInJurisdiction   : Bool   -- (i)(A)(II)
  standingInstructions  : Bool   -- (i)(A)(III)
  powerOfAttorney       : Bool   -- (ii)(A)
  selfCertification     : Bool   -- (i)(B)(I), (ii)(B)(I)
  documentaryEvidence   : Bool   -- (i)(B)(II), (ii)(B)(II)
  deriving DecidableEq, Repr

def clauseI (f : Facts) : Bool :=
  (f.addressInJurisdiction || f.phoneInJurisdiction || f.standingInstructions) &&
  (f.selfCertification && f.documentaryEvidence)

def clauseII (f : Facts) : Bool :=
  f.powerOfAttorney && (f.selfCertification || f.documentaryEvidence)

/-- English: (i) or (ii). -/
def curedEN (f : Facts) : Bool := clauseI f || clauseII f
/-- French: « à la fois » (i) et (ii). -/
def curedFR (f : Facts) : Bool := clauseI f && clauseII f

/-- Consequence in each version: must the institution treat the holder as a resident
of the reportable jurisdiction (given that indicia were discovered under para. (b))? -/
def mustTreatAsResidentEN (f : Facts) : Bool := !curedEN f
def mustTreatAsResidentFR (f : Facts) : Bool := !curedFR f

/-- A typical account: mailing address in the reportable jurisdiction (the most common
indicium), the RFI holds a self-certification and documentary evidence of non-reportable
status, and there is no power of attorney. -/
def typicalAccount : Facts :=
  { addressInJurisdiction := true, phoneInJurisdiction := false,
    standingInstructions := false, powerOfAttorney := false,
    selfCertification := true, documentaryEvidence := true }

theorem en_cured : curedEN typicalAccount = true := by decide
theorem fr_not_cured : curedFR typicalAccount = false := by decide

/-- Same facts, opposite reporting obligation. -/
theorem versions_disagree :
    mustTreatAsResidentEN typicalAccount = false ∧
    mustTreatAsResidentFR typicalAccount = true := by decide

/-- Characterisation of every case of disagreement: the versions disagree exactly when one
cure is available and the other is not.  (The French cure is always the stricter one.) -/
theorem disagree_iff (f : Facts) :
    curedEN f ≠ curedFR f ↔ (clauseI f ≠ clauseII f) := by
  unfold curedEN curedFR
  cases clauseI f <;> cases clauseII f <;> decide

theorem fr_implies_en (f : Facts) : curedFR f = true → curedEN f = true := by
  unfold curedEN curedFR
  cases clauseI f <;> cases clauseII f <;> decide

/-- Exhaustive count over all 64 fact patterns: the versions disagree on 24 of them. -/
def allFacts : List Facts := Id.run do
  let bs := [false, true]
  let mut out : List Facts := []
  for a in bs do for p in bs do for s in bs do for w in bs do for c in bs do for d in bs do
    out := { addressInJurisdiction := a, phoneInJurisdiction := p, standingInstructions := s,
             powerOfAttorney := w, selfCertification := c, documentaryEvidence := d } :: out
  return out

theorem count_disagreements :
    (allFacts.filter (fun f => curedEN f != curedFR f)).length = 24 := by decide

end CanadaBilingual.ITA_273_2_f
