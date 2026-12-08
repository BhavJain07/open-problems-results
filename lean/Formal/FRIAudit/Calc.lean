import Mathlib

/-!
# Exact soundness-error calculator for FRI / STIR / WHIR

Every quantity is an exact rational. The proximity-gap theorems themselves are **not**
formalized: they enter as the published formulas below (explicit, labelled hypotheses).
What Lean checks is the arithmetic and the composition (union bound / round-by-round minimum,
grinding, folding schedule), and that each rational stand-in for an irrational quantity
errs on the conservative side (`sqrtLB_le`, `le_sqrtUB`).

Regimes (rate ρ = 2⁻ᵇ, n = dim·2ᵇ, |F| = field size):
* `udr n0` BCHKS25 (ePrint 2025/2055) Cor. 1.4 / Thm 4.1: one proximity θ₀ = δ/2 − 3/(δn₀),
          δ = 1−ρ, n₀ the initial domain size; list size 1; line error (θ₀n+1)/|F|, curve error
          M(θ₀n+1)/|F| where Cor. 1.4's range condition holds for the round's code, otherwise
          BCIKS20 Thm 4.1 (valid for every θ < δ/2): line n/|F|, curve Mn/|F|.
* `jbr η` BCHKS25 Thm 1.5 / Thm 4.2: θ = 1 − √ρ − η, m = max(⌈√ρ/(2η)⌉, 3),
          line error [ (2(m+½)⁵ + 3(m+½)θρ)/(3ρ^{3/2})·n + (m+½)/√ρ ] / |F|,
          list size 1/(2η√ρ) (Johnson bound).
* `jbr20 η` BCIKS20 Thm 5.1 (the older n² bound): line error (m+½)⁷/(3ρ^{3/2})·n²/|F|.
* `jbrDefault` the gap η = max(ρ/20, √ρ/100) (√ρ/100 if |F| > 2¹⁵⁰) used by EF soundcalc,
  recomputed per code.

Irrational √ρ (odd b) is replaced by the enclosure `sqrtLB b ≤ √ρ ≤ sqrtUB b`; θ uses the
upper enclosure (so θ is *smaller* than 1−√ρ−η and the true gap is at least η), m and the
list size use bounds that make them larger, denominators use the lower enclosure. Hence each
reported error is ≥ the published formula's value, and each bit count is ≤ what the formula
certifies.
-/

namespace FRIAudit

/-! ## √2 enclosure and √ρ for ρ = 2⁻ᵇ -/

def s2LB : ℚ := 1414213562373095048 / 10 ^ 18
def s2UB : ℚ := 1414213562373095049 / 10 ^ 18

theorem s2LB_sq : s2LB ^ 2 ≤ 2 := by unfold s2LB; norm_num
theorem s2UB_sq : 2 ≤ s2UB ^ 2 := by unfold s2UB; norm_num

def rate (b : ℕ) : ℚ := 1 / 2 ^ b

def sqrtLB (b : ℕ) : ℚ := if b % 2 = 0 then 1 / 2 ^ (b / 2) else s2LB / 2 ^ ((b + 1) / 2)
def sqrtUB (b : ℕ) : ℚ := if b % 2 = 0 then 1 / 2 ^ (b / 2) else s2UB / 2 ^ ((b + 1) / 2)

theorem sqrtLB_nonneg (b : ℕ) : 0 ≤ sqrtLB b := by
  unfold sqrtLB s2LB; split_ifs <;> positivity

theorem sqrtUB_nonneg (b : ℕ) : 0 ≤ sqrtUB b := by
  unfold sqrtUB s2UB; split_ifs <;> positivity

/-- Squares of the enclosures bracket ρ. -/
theorem sqrtLB_sq (b : ℕ) : sqrtLB b ^ 2 ≤ rate b := by
  unfold sqrtLB rate
  split_ifs with h
  · have hb : b = 2 * (b / 2) := by omega
    rw [div_pow, one_pow, ← pow_mul, mul_comm, ← hb]
  · have he : ((2:ℚ) ^ ((b + 1) / 2)) ^ 2 = 2 ^ b * 2 := by
      rw [← pow_mul, ← pow_succ]; congr 1; omega
    have h2 : (0:ℚ) < 2 ^ b := by positivity
    rw [div_pow, he, div_le_div_iff₀ (by positivity) h2]
    nlinarith [s2LB_sq, h2]

theorem sqrtUB_sq (b : ℕ) : rate b ≤ sqrtUB b ^ 2 := by
  unfold sqrtUB rate
  split_ifs with h
  · have hb : b = 2 * (b / 2) := by omega
    rw [div_pow, one_pow, ← pow_mul, mul_comm, ← hb]
  · have he : ((2:ℚ) ^ ((b + 1) / 2)) ^ 2 = 2 ^ b * 2 := by
      rw [← pow_mul, ← pow_succ]; congr 1; omega
    have h2 : (0:ℚ) < 2 ^ b := by positivity
    rw [div_pow, he, div_le_div_iff₀ h2 (by positivity)]
    nlinarith [s2UB_sq, h2]

/-- The rational enclosures really bracket the real square root of the rate. -/
theorem sqrtLB_le (b : ℕ) : (sqrtLB b : ℝ) ≤ Real.sqrt (rate b) := by
  apply Real.le_sqrt_of_sq_le
  exact_mod_cast sqrtLB_sq b

theorem le_sqrtUB (b : ℕ) : Real.sqrt (rate b) ≤ (sqrtUB b : ℝ) := by
  rw [Real.sqrt_le_left (by exact_mod_cast sqrtUB_nonneg b)]
  exact_mod_cast sqrtUB_sq b

/-! ## Bits of security -/

/-- `secBits ε` = ⌊log₂(1/ε)⌋ for 0 < ε < 1, i.e. the largest k with ε ≤ 2⁻ᵏ; 0 otherwise. -/
def secBits (ε : ℚ) : ℕ :=
  if ε ≤ 0 then 0 else if 1 ≤ ε then 0 else Nat.log2 (⌊1 / ε⌋).toNat

theorem le_secBits_iff {ε : ℚ} (h0 : 0 < ε) (h1 : ε < 1) (k : ℕ) :
    k ≤ secBits ε ↔ ε ≤ 1 / 2 ^ k := by
  have hne : ¬ ε ≤ 0 := not_le.mpr h0
  have hne1 : ¬ 1 ≤ ε := not_le.mpr h1
  simp only [secBits, hne, hne1, ite_false]
  have hinv : 1 < 1 / ε := by rw [lt_div_iff₀ h0]; linarith
  have hfl : 1 ≤ ⌊1 / ε⌋ := by
    rw [Int.le_floor]; push_cast; linarith
  have hpos : (⌊1 / ε⌋).toNat ≠ 0 := by omega
  rw [Nat.le_log2 hpos]
  have h2k : (0:ℚ) < 2 ^ k := by positivity
  have key : 2 ^ k ≤ (⌊1 / ε⌋).toNat ↔ (((2 ^ k : ℕ) : ℤ) ≤ ⌊1 / ε⌋) := by
    generalize 2 ^ k = N; omega
  rw [key, Int.le_floor]
  push_cast
  rw [le_div_iff₀ h0, le_div_iff₀ h2k]
  constructor <;> intro h <;> linarith

/-- Grinding / proof-of-work of `g` bits divides an error by 2ᵍ. -/
def grind (ε : ℚ) (g : ℕ) : ℚ := ε / 2 ^ g

/-! ## Proximity-gap regimes -/

inductive Regime
  | udr (n0 : ℕ)         -- BCHKS25 UDR with one global θ₀ fixed by the initial domain size n0
                         -- (n0 = 0: per-code θ, the EF-soundcalc-compatible mode)
  | jbr (η : ℚ)          -- BCHKS25 with fixed gap η to the Johnson radius
  | jbrDefault           -- BCHKS25 with soundcalc's default gap (recomputed per rate)
  | jbr20 (η : ℚ)        -- BCIKS20 n² bound (comparison only)
  deriving Repr

/-- The gap η actually used (for `udr` this value is irrelevant). -/
def Regime.eta (r : Regime) (b : ℕ) (F : ℕ) : ℚ :=
  match r with
  | .udr _ => 0
  | .jbr η => η
  | .jbr20 η => η
  | .jbrDefault =>
      if (2:ℚ) ^ 150 < F then sqrtLB b / 100 else max (rate b / 20) (sqrtLB b / 100)

/-- Proximity parameter θ for a code of rate 2⁻ᵇ and dimension `dim`. -/
def theta (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) : ℚ :=
  match r with
  | .udr n0 =>
      let δ := 1 - rate b
      let nn : ℚ := if n0 = 0 then dim * 2 ^ b else n0
      δ / 2 - 3 / (δ * nn)
  | _ => 1 - sqrtUB b - r.eta b F

/-- Lower bound on the true gap 1 − √ρ − θ (equals η by construction). -/
def etaLB (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) : ℚ := 1 - sqrtUB b - theta r b dim F

def listSize (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) : ℚ :=
  match r with
  | .udr _ => 1
  | _ => 1 / (2 * etaLB r b dim F * sqrtLB b)

def mParam (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) : ℕ :=
  max (⌈sqrtUB b / (2 * etaLB r b dim F)⌉).toNat 3

/-- Upper bound on the correlated-agreement error for a line u₀ + z·u₁. -/
def linErr (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) : ℚ :=
  let ρ := rate b
  let n := dim * 2 ^ b
  let θ := theta r b dim F
  let mh : ℚ := (mParam r b dim F : ℚ) + 1 / 2
  let sl := sqrtLB b
  match r with
  | .udr n0 =>
      let δ := 1 - ρ
      -- BCHKS25 Cor 1.4 / Thm 4.1 when its range condition holds, else BCIKS20 Thm 4.1 (a > n)
      if n0 = 0 ∨ (18 ≤ δ * δ * n ∧ θ ≤ δ / 2 - 3 / (δ * n)) then (θ * n + 1) / F else n / F
  | .jbr20 _ => mh ^ 7 / (3 * ρ * sl) * n * n / F
  | _ => ((2 * mh ^ 5 + 3 * mh * θ * ρ) / (3 * ρ * sl) * n + mh / sl) / F

/-- Curve batching u₀ + z u₁ + … + z^M u_M with `k = M + 1` functions. -/
def powErr (r : Regime) (b : ℕ) (dim : ℚ) (F : ℕ) (k : ℕ) : ℚ :=
  linErr r b dim F * ((k : ℚ) - 1)

/-! ## FRI with optional DEEP-ALI terms -/

structure FRIConfig where
  F : ℕ                 -- size of the field the verifier's challenges come from
  b : ℕ                 -- log₂ of the blowup (ρ = 2⁻ᵇ)
  traceLen : ℕ          -- dimension of the committed code
  queries : ℕ
  folding : List ℕ      -- folding factor per commit round
  batch : ℕ := 1
  powerBatching : Bool := true
  gQuery : ℕ := 0
  gCommit : ℕ := 0
  gBatch : ℕ := 0
  deepAli : Option (ℕ × ℕ × ℕ) := none   -- (num constraints, AIR max degree, max combo)
  gDeep : ℕ := 0

/-- Commit-phase errors: round i folds by `f` the code of dimension traceLen/(f₁⋯fᵢ). -/
def commitErrs (c : FRIConfig) (r : Regime) : List ℚ :=
  let rec go : List ℕ → ℚ → List ℚ
    | [], _ => []
    | f :: fs, acc =>
        let acc' := acc * f
        grind (powErr r c.b (c.traceLen / acc') c.F f) c.gCommit :: go fs acc'
  go c.folding 1

def queryErr (c : FRIConfig) (r : Regime) : ℚ :=
  grind ((1 - theta r c.b c.traceLen c.F) ^ c.queries) c.gQuery

def batchErr (c : FRIConfig) (r : Regime) : List ℚ :=
  if c.batch ≤ 1 then [] else
    [grind (if c.powerBatching then powErr r c.b c.traceLen c.F c.batch
            else linErr r c.b c.traceLen c.F) c.gBatch]

def deepAliErrs (c : FRIConfig) (r : Regime) : List ℚ :=
  match c.deepAli with
  | none => []
  | some (C, d, mx) =>
      let T : ℚ := c.traceLen
      let n : ℚ := T * 2 ^ c.b
      let L := listSize r c.b T c.F
      [L * C / c.F, grind (L * (d * (T + mx - 1) + (T - 1)) / (c.F - T - n)) c.gDeep]

def friErrs (c : FRIConfig) (r : Regime) : List ℚ :=
  batchErr c r ++ commitErrs c r ++ [queryErr c r] ++ deepAliErrs c r

/-- Round-by-round security: minimum of per-round bits (EF soundcalc convention). -/
def minBits (l : List ℚ) : ℕ := (l.map secBits).foldr min 1000

/-- Union-bound security: bits of the summed error. -/
def sumBits (l : List ℚ) : ℕ := secBits l.sum

/-- The pre-Nov-2025 "ethSTARK conjecture" accounting used by vendors: s·log₂(1/ρ) + g. -/
def conjBits (c : FRIConfig) : ℕ := c.queries * c.b + c.gQuery

/-- Query-phase bits under the (open) Crites–Stewart *revised* conjecture: proximity up to
list-decoding capacity, θ = 1 − ρ − 1/⌊log₂|F|⌋ (using H_q(δ) ≤ δ + 1/log₂ q). -/
def ldcQueryBits (c : FRIConfig) : ℕ :=
  let θ := 1 - rate c.b - 1 / (Nat.log2 c.F : ℚ)
  secBits (grind ((1 - θ) ^ c.queries) c.gQuery)

/-- Ceiling for ANY Johnson-regime analysis: the per-query error is at least √ρ. -/
def johnsonCeilingBits (c : FRIConfig) : ℕ :=
  secBits (grind (sqrtLB c.b ^ c.queries) c.gQuery)

/-! ## STIR (ACFY24, Lemma 5.4 decomposition) -/

structure STIRConfig where
  F : ℕ
  logDeg : ℕ
  b : ℕ
  folding : List ℕ          -- k_i (log₂ folding) per iteration
  queries : List ℕ          -- t_i per iteration
  ood : List ℕ              -- s_i for i = 1..M-1
  batch : ℕ := 1
  powerBatching : Bool := true
  gBatch : ℕ := 0
  gFold : ℕ := 0
  gQueries : List ℕ := []
  gOod : List ℕ := []

def STIRConfig.M (c : STIRConfig) : ℕ := c.folding.length
def STIRConfig.k (c : STIRConfig) (i : ℕ) : ℕ := c.folding.getD i 0
def STIRConfig.logDegAt (c : STIRConfig) (i : ℕ) : ℕ := c.logDeg - ((c.folding.take i).sum)
def STIRConfig.bAt (c : STIRConfig) (i : ℕ) : ℕ := c.b + ((c.folding.take i).map (· - 1)).sum
def STIRConfig.gq (c : STIRConfig) (i : ℕ) : ℕ := c.gQueries.getD i 0
def STIRConfig.go (c : STIRConfig) (i : ℕ) : ℕ := c.gOod.getD i 0

def stirDim (c : STIRConfig) (i : ℕ) (folded : Bool) : ℚ :=
  (2 : ℚ) ^ (c.logDegAt i - (if folded then c.k i else 0))

def stirDelta (c : STIRConfig) (r : Regime) (i : ℕ) : ℚ :=
  min (theta r (c.bAt i) (stirDim c i false) c.F) (theta r (c.bAt i) (stirDim c i true) c.F)

def stirFold (c : STIRConfig) (r : Regime) (i : ℕ) : ℚ :=
  powErr r (c.bAt i) (stirDim c i true) c.F (2 ^ c.k i)

def stirErrs (c : STIRConfig) (r : Regime) : List ℚ :=
  let M := c.M
  let batching := if c.batch ≤ 1 then [] else
    [grind (if c.powerBatching then powErr r c.b (stirDim c 0 false) c.F c.batch
            else linErr r c.b (stirDim c 0 false) c.F) c.gBatch]
  let iter := (List.range (M - 1)).flatMap fun j =>
    let i := j + 1
    let d := stirDim c i false
    let bi := c.bAt i
    let L := listSize r bi d c.F
    let s := c.ood.getD j 0
    let nd := d * 2 ^ bi
    let t := c.queries.getD j 0
    [grind (L * L / 2 * (d / (c.F - nd)) ^ s) (c.go j),
     grind ((1 - stirDelta c r j) ^ t + powErr r bi d c.F (t + s) + stirFold c r i) (c.gq j)]
  batching ++ [grind (stirFold c r 0) c.gFold] ++ iter ++
    [grind ((1 - stirDelta c r (M - 1)) ^ c.queries.getD (M - 1) 0) (c.gq (M - 1))]

/-! ## WHIR (ACFY25, Theorem 5.2 decomposition) -/

structure WHIRConfig where
  F : ℕ
  logDeg : ℕ
  b : ℕ
  folding : List ℕ
  queries : List ℕ
  ood : List ℕ
  constraintDeg : ℕ := 3
  batch : ℕ := 1
  powerBatching : Bool := true
  gBatch : ℕ := 0
  gFold : List (List ℕ) := []
  gQueries : List ℕ := []
  gOod : List ℕ := []

def WHIRConfig.k (c : WHIRConfig) (i : ℕ) : ℕ := c.folding.getD i 0
def WHIRConfig.logDegAt (c : WHIRConfig) (i : ℕ) : ℕ := c.logDeg - ((c.folding.take i).sum)
def WHIRConfig.bAt (c : WHIRConfig) (i : ℕ) : ℕ := c.b + ((c.folding.take i).map (· - 1)).sum

def whirDim (c : WHIRConfig) (i s : ℕ) : ℚ := (2 : ℚ) ^ (c.logDegAt i - s)

def whirDelta (c : WHIRConfig) (r : Regime) (i : ℕ) : ℚ :=
  ((List.range (c.k i + 1)).map fun s => theta r (c.bAt i) (whirDim c i s) c.F).foldr min 1

def whirFold (c : WHIRConfig) (r : Regime) (i s : ℕ) : ℚ :=
  let bi := c.bAt i
  let d := whirDim c i s
  grind (c.constraintDeg * listSize r bi d c.F / c.F + powErr r bi d c.F 2)
    ((c.gFold.getD i []).getD (s - 1) 0)

def whirErrs (c : WHIRConfig) (r : Regime) : List ℚ :=
  let M := c.folding.length
  let batching := if c.batch ≤ 1 then [] else
    [grind (if c.powerBatching then powErr r c.b (whirDim c 0 0) c.F c.batch
            else linErr r c.b (whirDim c 0 0) c.F) c.gBatch]
  let folds (i : ℕ) := (List.range (c.k i)).map fun s => whirFold c r i (s + 1)
  let iter := (List.range (M - 1)).flatMap fun j =>
    let i := j + 1
    let bi := c.bAt i
    let d := whirDim c i 0
    let L := listSize r bi d c.F
    let w := c.ood.getD j 0
    let t := c.queries.getD j 0
    [grind (L * L * (d / (2 * c.F)) ^ w) (c.gOod.getD j 0),
     grind ((1 - whirDelta c r j) ^ t + L * (t + 1) / c.F) (c.gQueries.getD j 0)] ++ folds i
  batching ++ folds 0 ++ iter ++
    [grind ((1 - whirDelta c r (M - 1)) ^ c.queries.getD (M - 1) 0) (c.gQueries.getD (M - 1) 0)]

/-! ## Composition facts -/

/-- Union bound: if every round's error is at most 2⁻ᵏ/N for N rounds, the total is ≤ 2⁻ᵏ. -/
theorem sum_le_of_each_le (l : List ℚ) (B : ℚ) (h : ∀ x ∈ l, x ≤ B) :
    l.sum ≤ l.length * B := by
  induction l with
  | nil => simp
  | cons a t ih =>
    simp only [List.sum_cons, List.length_cons, Nat.cast_succ]
    have ha := h a (by simp)
    have ht := ih (fun x hx => h x (by simp [hx]))
    linarith

/-- Grinding is monotone: more bits of work never increases the error. -/
theorem grind_antitone (ε : ℚ) (hε : 0 ≤ ε) {g g' : ℕ} (hg : g ≤ g') :
    grind ε g' ≤ grind ε g := by
  unfold grind
  apply div_le_div_of_nonneg_left hε (by positivity)
  exact pow_le_pow_right₀ (by norm_num) hg

end FRIAudit
