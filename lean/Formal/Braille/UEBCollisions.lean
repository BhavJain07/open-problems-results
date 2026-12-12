/-
# Forward collisions in liblouis' Unified English Braille grade 2 table

A small executable model of the fragment of liblouis 3.40.0 (`en-ueb-g2.ctb`) that
fires on our collision witnesses, together with a model of the reading that the
Rules of Unified English Braille (ICEB, 3rd ed. 2024, Rules 10.9.1-10.9.8) tell a
reader to make.

* `Rule`/`table`: the liblouis rules used by the witnesses, copied from the
  table (opcode, characters, dots). `lou_trace` confirms that liblouis applies
  exactly these rules to each witness.
* `fwd`: a liblouis-style forward translator over that fragment: at each
  position take the longest applicable rule (ties go to the earlier rule). A
  `contraction` rule (whole word) outputs the grade 1 symbol indicator, dots 56,
  then the letters. Capitals: one capital letter gives dot 6 before it; an
  all-capital word of two or more letters gives dots 6, 6 at its start.
* Theorems `collision_*`: two different print strings with the same braille,
  proved by `decide`. Each output was also checked against the real liblouis.
* `uebRead`: the reading forced by Rules 10.9.1, 10.9.3(c), 10.9.5 for the
  shortform "good". `violates_10_9_8_gdp` shows that liblouis' braille for
  "gdp" is read as "good" + "p".
* `fixed`: the same translator with the grade 1 indicator required by Rules
  10.9.7-10.9.8. `fixed_injective_on_domain` proves by `decide` that the UEB
  reading recovers every word of a finite domain from its corrected braille,
  so the corrected fragment is injective there.

Cells are written as their dot numbers (`1245` = dots 1-2-4-5); `0` is a space.
-/

namespace Braille

abbrev Cell := Nat

inductive Op where
  /-- anywhere -/
  | always
  /-- the rule's characters must be the whole word -/
  | word
  /-- at the end of a word, not at its start -/
  | endword
  /-- anywhere except as the whole word (models `match en` with UEB 10.6.9) -/
  | notAlone
  /-- 10.9.3(c) shortform at the start of a word, followed by a consonant
  (models `match %[_~^]%<* good (%2%a*)?...`) -/
  | sfPrefix
  /-- strictly inside a word -/
  | midword
  /-- whole word, translated as grade 1 letters after the indicator dots 56 -/
  | contraction
  deriving DecidableEq, Repr

structure Rule where
  op : Op
  chars : List Char
  dots : List Cell
  deriving Repr

def letterDots : Char → Option Cell
  | 'a' => some 1 | 'b' => some 12 | 'c' => some 14 | 'd' => some 145
  | 'e' => some 15 | 'f' => some 124 | 'g' => some 1245 | 'h' => some 125
  | 'i' => some 24 | 'j' => some 245 | 'k' => some 13 | 'l' => some 123
  | 'm' => some 134 | 'n' => some 1345 | 'o' => some 135 | 'p' => some 1234
  | 'q' => some 12345 | 'r' => some 1235 | 's' => some 234 | 't' => some 2345
  | 'u' => some 136 | 'v' => some 1236 | 'w' => some 2456 | 'x' => some 1346
  | 'y' => some 13456 | 'z' => some 1356 | '\'' => some 3
  | _ => none

def isVowelY (c : Char) : Bool := c ∈ ['a', 'e', 'i', 'o', 'u', 'y']

def r (op : Op) (s : String) (d : List Cell) : Rule := ⟨op, s.toList, d⟩

/-- The fragment of `en-ueb-g2.ctb` (+ `en-ueb-chardefs.uti`) used by the witnesses. -/
def table : List Rule := [
  -- word rules (Appendix 1 shortform words and their plurals)
  r .word "goods" [1245, 145, 234],
  r .word "good" [1245, 145],
  r .word "blinds" [12, 123, 234],
  r .word "friends" [124, 1235, 234],
  r .word "letters" [123, 1235, 234],
  r .word "littles" [123, 123, 234],
  r .word "quicks" [12345, 13, 234],
  r .word "afterlight" [1, 124, 123, 24, 126, 2345],
  r .word "enough's" [26, 3, 234],
  -- grade 1 indicator for the bare shortform letters (10.9.7)
  r .contraction "gd" [],
  r .contraction "bl" [],
  r .contraction "fr" [],
  -- alphabetic wordsigns (10.1) and the indicators that protect bare letters (5.7.1)
  r .word "go" [1245], r .word "do" [145], r .word "so" [234],
  r .contraction "g" [], r .contraction "d" [], r .contraction "s" [], r .contraction "p" [],
  -- shortforms "said", "paid" (10.9.7 indicators, + "s" per 10.9.5)
  r .contraction "sd" [], r .contraction "pd" [], r .contraction "sds" [], r .contraction "pds" [],
  -- 10.9.3 shortforms inside longer words
  r .sfPrefix "good" [1245, 145],
  r .always "great" [1245, 1235, 2345],
  -- groupsigns
  r .always "gh" [126],
  r .midword "gg" [2356],
  r .notAlone "en" [26],
  r .endword "'s" [3, 234]
]

def applicable (w : List Char) (i : Nat) (rl : Rule) : Bool :=
  let rest := w.drop i
  let n := rl.chars.length
  rl.chars.isPrefixOf rest &&
  match rl.op with
  | .always => true
  | .word => i == 0 && n == w.length
  | .endword => i > 0 && i + n == w.length
  | .notAlone => !(i == 0 && n == w.length)
  | .sfPrefix => i == 0 &&
      (match rest.drop n with
       | c :: _ => !isVowelY c && (letterDots c).isSome
       | [] => false)
  | .midword => i > 0 && i + n < w.length
  | .contraction => false

/-- Longest applicable rule at position `i`; ties go to the earlier rule. -/
def best (w : List Char) (i : Nat) : Option Rule :=
  table.foldl (fun acc rl =>
    if applicable w i rl then
      match acc with
      | none => some rl
      | some a => if rl.chars.length > a.chars.length then some rl else acc
    else acc) none

def letters : List Char → List Cell
  | [] => []
  | c :: cs => (letterDots c).getD 0 :: letters cs

/-- Translate a lowercase word (fuel bounds the loop by the word length). -/
def lowerWord (w : List Char) : List Cell :=
  if table.any (fun rl => rl.op == .contraction && rl.chars == w) then 56 :: letters w
  else go w.length 0
where
  go : Nat → Nat → List Cell
  | 0, _ => []
  | fuel + 1, i =>
    if i ≥ w.length then [] else
    match best w i with
    | some rl => rl.dots ++ go fuel (i + rl.chars.length)
    | none => letters ((w.drop i).take 1) ++ go fuel (i + 1)

def isUpperC (c : Char) : Bool := 'A' ≤ c && c ≤ 'Z'

/-- One word, with liblouis' capital handling (dot 6; dots 6-6 for a capitals word). -/
def fwdWord (w : List Char) : List Cell :=
  let low := w.map Char.toLower
  if w.length ≥ 2 && w.all isUpperC then 6 :: 6 :: lowerWord low
  else match w with
    | c :: _ => if isUpperC c then 6 :: lowerWord low else lowerWord low
    | [] => []

def fwd (s : String) : List Cell := fwdWord s.toList

/-! ## Collisions: `s ≠ t` and `fwd s = fwd t` -/

theorem collision_gds_goods : "gds" ≠ "goods" ∧ fwd "gds" = fwd "goods" := by decide
theorem collision_bls_blinds : "bls" ≠ "blinds" ∧ fwd "bls" = fwd "blinds" := by decide
theorem collision_frs_friends : "frs" ≠ "friends" ∧ fwd "frs" = fwd "friends" := by decide
theorem collision_lrs_letters : "lrs" ≠ "letters" ∧ fwd "lrs" = fwd "letters" := by decide
theorem collision_lls_littles : "lls" ≠ "littles" ∧ fwd "lls" = fwd "littles" := by decide
theorem collision_qks_quicks : "qks" ≠ "quicks" ∧ fwd "qks" = fwd "quicks" := by decide
theorem collision_BLS_BLINDS : "BLS" ≠ "BLINDS" ∧ fwd "BLS" = fwd "BLINDS" := by decide
theorem collision_FRS_FRIENDS : "FRS" ≠ "FRIENDS" ∧ fwd "FRS" = fwd "FRIENDS" := by decide
theorem collision_GDP_GOODP : "GDP" ≠ "GOODP" ∧ fwd "GDP" = fwd "GOODP" := by decide
theorem collision_aflight_afterlight :
    "aflight" ≠ "afterlight" ∧ fwd "aflight" = fwd "afterlight" := by decide
theorem collision_grtcoats_greatcoats :
    "grtcoats" ≠ "greatcoats" ∧ fwd "grtcoats" = fwd "greatcoats" := by decide
theorem collision_ens_enoughs : "en's" ≠ "enough's" ∧ fwd "en's" = fwd "enough's" := by decide

/-- The exact cells, matching liblouis 3.40.0 output. -/
example : fwd "GDP" = [6, 6, 1245, 145, 1234] := by decide
example : fwd "en's" = [26, 3, 234] := by decide
example : fwd "aflight" = [1, 124, 123, 24, 126, 2345] := by decide
/-- The bare two-letter shortform letters do get the indicator (10.9.7) ... -/
example : fwd "gd" = [56, 1245, 145] ∧ fwd "gd" ≠ fwd "good" := by decide
/-- ... and "en" standing alone is not contracted (10.6.9). -/
example : fwd "en" = [15, 1345] := by decide

/-! ## The UEB reading of the shortform "good" (Rules 10.9.1, 10.9.3(c), 10.9.5, 10.9.8) -/

def cellLetter : Cell → Option Char
  | 1 => 'a' | 12 => 'b' | 14 => 'c' | 145 => 'd' | 15 => 'e' | 124 => 'f'
  | 1245 => 'g' | 125 => 'h' | 24 => 'i' | 245 => 'j' | 13 => 'k' | 123 => 'l'
  | 134 => 'm' | 1345 => 'n' | 135 => 'o' | 1234 => 'p' | 12345 => 'q'
  | 1235 => 'r' | 234 => 's' | 2345 => 't' | 136 => 'u' | 1236 => 'v'
  | 2456 => 'w' | 1346 => 'x' | 13456 => 'y' | 1356 => 'z'
  | _ => none

def readLetters : List Cell → List Char
  | [] => []
  | 2356 :: cs => 'g' :: 'g' :: readLetters cs
  | c :: cs => ((cellLetter c).getD '?') :: readLetters cs

def isConsonantCell (c : Cell) : Bool :=
  match cellLetter c with
  | some ch => !isVowelY ch
  | none => false

/-- What a UEB reader reads for a lowercase word in this fragment:
dots 56 first means grade 1 letters; a lone g, d or s cell is the alphabetic
wordsign go, do, so (10.1.1); dots 2356 inside a word are "gg"; otherwise dots 1245-145 at the start is the
shortform "good" when it is the whole word (10.9.1), is followed by "s" only
(10.9.5), or is followed by a consonant (10.9.3(c)). -/
def uebRead : List Cell → List Char
  | 56 :: cs => readLetters cs
  | [1245] => "go".toList
  | [145] => "do".toList
  | [234] => "so".toList
  | 1245 :: 145 :: [] => "good".toList
  | 1245 :: 145 :: c :: cs =>
      if isConsonantCell c then "good".toList ++ readLetters (c :: cs)
      else readLetters (1245 :: 145 :: c :: cs)
  | cs => readLetters cs

/-- Rule 10.9.8 violated: a UEB reader reads liblouis' braille for "gdp" as "goodp". -/
theorem violates_10_9_8_gdp :
    uebRead (fwd "gdp") = "goodp".toList ∧ "goodp".toList ≠ "gdp".toList := by decide

/-- Rule 10.9.7 violated: liblouis' braille for "gds" is read as "goods". -/
theorem violates_10_9_7_gds :
    uebRead (fwd "gds") = "goods".toList ∧ "goods".toList ≠ "gds".toList := by decide

/-! ## A corrected fragment is injective on a finite domain -/

/-- Rules 10.9.7-10.9.8, stated on print and cells (not via `uebRead`): when the
print does not begin with "good" but its braille begins with dots 1245-145
followed by "s" alone (10.9.5) or by a consonant (10.9.3(c)), prefix the
grade 1 symbol indicator, dots 56. -/
def needsG1 (w : List Char) : List Cell → Bool
  | 1245 :: 145 :: [234] => !("good".toList.isPrefixOf w)
  | 1245 :: 145 :: d :: _ => !("good".toList.isPrefixOf w) && isConsonantCell d
  | _ => false

def fixed (w : List Char) : List Cell :=
  let c := lowerWord w
  if needsG1 w c then 56 :: c else c

def alpha : List Char := ['g', 'o', 'd', 's', 'p']

def wordsOfLen : Nat → List (List Char)
  | 0 => [[]]
  | n + 1 => (wordsOfLen n).flatMap (fun w => alpha.map (fun c => c :: w))

/-- All 780 words of length 1-4 over {g,o,d,s,p}, plus "good" followed by each
of the five letters. -/
def domain : List (List Char) :=
  (List.range 4).flatMap (fun n => wordsOfLen (n + 1)) ++
    alpha.map (fun c => "good".toList ++ [c])

/-- liblouis' fragment is not injective on the domain ... -/
theorem lou_not_injective_on_domain :
    "gds".toList ∈ domain ∧ "goods".toList ∈ domain ∧ "gds".toList ≠ "goods".toList ∧
      lowerWord "gds".toList = lowerWord "goods".toList := by decide +kernel

/-- ... but with the 10.9.7-10.9.8 indicator the UEB reading recovers every word,
so the corrected fragment is injective there. -/
theorem fixed_injective_on_domain : ∀ w ∈ domain, uebRead (fixed w) = w := by
  decide +kernel

theorem fixed_injective {v w : List Char} (hv : v ∈ domain) (hw : w ∈ domain)
    (h : fixed v = fixed w) : v = w := by
  rw [← fixed_injective_on_domain v hv, ← fixed_injective_on_domain w hw, h]

/-! ## Fidelity: the model agrees with liblouis 3.40.0 (en-ueb-g2.ctb)

Generated by `src/lean_fidelity.py` from the real library's output. -/

/-- liblouis' real output for the witnesses. -/
def louWitness : List (String × List Cell) := [
  ("gds", [1245, 145, 234]),
  ("goods", [1245, 145, 234]),
  ("bls", [12, 123, 234]),
  ("blinds", [12, 123, 234]),
  ("frs", [124, 1235, 234]),
  ("friends", [124, 1235, 234]),
  ("lrs", [123, 1235, 234]),
  ("letters", [123, 1235, 234]),
  ("lls", [123, 123, 234]),
  ("littles", [123, 123, 234]),
  ("qks", [12345, 13, 234]),
  ("quicks", [12345, 13, 234]),
  ("BLS", [6, 6, 12, 123, 234]),
  ("BLINDS", [6, 6, 12, 123, 234]),
  ("FRS", [6, 6, 124, 1235, 234]),
  ("FRIENDS", [6, 6, 124, 1235, 234]),
  ("GDP", [6, 6, 1245, 145, 1234]),
  ("GOODP", [6, 6, 1245, 145, 1234]),
  ("aflight", [1, 124, 123, 24, 126, 2345]),
  ("afterlight", [1, 124, 123, 24, 126, 2345]),
  ("grtcoats", [1245, 1235, 2345, 14, 135, 1, 2345, 234]),
  ("greatcoats", [1245, 1235, 2345, 14, 135, 1, 2345, 234]),
  ("en's", [26, 3, 234]),
  ("enough's", [26, 3, 234]),
  ("gd", [56, 1245, 145]),
  ("good", [1245, 145]),
  ("en", [15, 1345]),
  ("gdp", [1245, 145, 1234]),
  ("goodp", [1245, 145, 1234])
]

theorem model_matches_liblouis_witnesses :
    ∀ p ∈ louWitness, fwd p.1 = p.2 := by decide +kernel

/-- liblouis' real output for every word of `domain`. -/
def louDomain : List (List Char × List Cell) := [
  ("g".toList, [56, 1245]),
  ("o".toList, [135]),
  ("d".toList, [56, 145]),
  ("s".toList, [56, 234]),
  ("p".toList, [56, 1234]),
  ("gg".toList, [1245, 1245]),
  ("og".toList, [135, 1245]),
  ("dg".toList, [145, 1245]),
  ("sg".toList, [234, 1245]),
  ("pg".toList, [1234, 1245]),
  ("go".toList, [1245]),
  ("oo".toList, [135, 135]),
  ("do".toList, [145]),
  ("so".toList, [234]),
  ("po".toList, [1234, 135]),
  ("gd".toList, [56, 1245, 145]),
  ("od".toList, [135, 145]),
  ("dd".toList, [145, 145]),
  ("sd".toList, [56, 234, 145]),
  ("pd".toList, [56, 1234, 145]),
  ("gs".toList, [1245, 234]),
  ("os".toList, [135, 234]),
  ("ds".toList, [145, 234]),
  ("ss".toList, [234, 234]),
  ("ps".toList, [1234, 234]),
  ("gp".toList, [1245, 1234]),
  ("op".toList, [135, 1234]),
  ("dp".toList, [145, 1234]),
  ("sp".toList, [234, 1234]),
  ("pp".toList, [1234, 1234]),
  ("ggg".toList, [1245, 1245, 1245]),
  ("ogg".toList, [135, 1245, 1245]),
  ("dgg".toList, [145, 1245, 1245]),
  ("sgg".toList, [234, 1245, 1245]),
  ("pgg".toList, [1234, 1245, 1245]),
  ("gog".toList, [1245, 135, 1245]),
  ("oog".toList, [135, 135, 1245]),
  ("dog".toList, [145, 135, 1245]),
  ("sog".toList, [234, 135, 1245]),
  ("pog".toList, [1234, 135, 1245]),
  ("gdg".toList, [1245, 145, 1245]),
  ("odg".toList, [135, 145, 1245]),
  ("ddg".toList, [145, 145, 1245]),
  ("sdg".toList, [234, 145, 1245]),
  ("pdg".toList, [1234, 145, 1245]),
  ("gsg".toList, [1245, 234, 1245]),
  ("osg".toList, [135, 234, 1245]),
  ("dsg".toList, [145, 234, 1245]),
  ("ssg".toList, [234, 234, 1245]),
  ("psg".toList, [1234, 234, 1245]),
  ("gpg".toList, [1245, 1234, 1245]),
  ("opg".toList, [135, 1234, 1245]),
  ("dpg".toList, [145, 1234, 1245]),
  ("spg".toList, [234, 1234, 1245]),
  ("ppg".toList, [1234, 1234, 1245]),
  ("ggo".toList, [1245, 1245, 135]),
  ("ogo".toList, [135, 1245, 135]),
  ("dgo".toList, [145, 1245, 135]),
  ("sgo".toList, [234, 1245, 135]),
  ("pgo".toList, [1234, 1245, 135]),
  ("goo".toList, [1245, 135, 135]),
  ("ooo".toList, [135, 135, 135]),
  ("doo".toList, [145, 135, 135]),
  ("soo".toList, [234, 135, 135]),
  ("poo".toList, [1234, 135, 135]),
  ("gdo".toList, [1245, 145, 135]),
  ("odo".toList, [135, 145, 135]),
  ("ddo".toList, [145, 145, 135]),
  ("sdo".toList, [234, 145, 135]),
  ("pdo".toList, [1234, 145, 135]),
  ("gso".toList, [1245, 234, 135]),
  ("oso".toList, [135, 234, 135]),
  ("dso".toList, [145, 234, 135]),
  ("sso".toList, [234, 234, 135]),
  ("pso".toList, [1234, 234, 135]),
  ("gpo".toList, [1245, 1234, 135]),
  ("opo".toList, [135, 1234, 135]),
  ("dpo".toList, [145, 1234, 135]),
  ("spo".toList, [234, 1234, 135]),
  ("ppo".toList, [1234, 1234, 135]),
  ("ggd".toList, [1245, 1245, 145]),
  ("ogd".toList, [135, 1245, 145]),
  ("dgd".toList, [145, 1245, 145]),
  ("sgd".toList, [234, 1245, 145]),
  ("pgd".toList, [1234, 1245, 145]),
  ("god".toList, [1245, 135, 145]),
  ("ood".toList, [135, 135, 145]),
  ("dod".toList, [145, 135, 145]),
  ("sod".toList, [234, 135, 145]),
  ("pod".toList, [1234, 135, 145]),
  ("gdd".toList, [1245, 145, 145]),
  ("odd".toList, [135, 145, 145]),
  ("ddd".toList, [145, 145, 145]),
  ("sdd".toList, [234, 145, 145]),
  ("pdd".toList, [1234, 145, 145]),
  ("gsd".toList, [1245, 234, 145]),
  ("osd".toList, [135, 234, 145]),
  ("dsd".toList, [145, 234, 145]),
  ("ssd".toList, [234, 234, 145]),
  ("psd".toList, [1234, 234, 145]),
  ("gpd".toList, [1245, 1234, 145]),
  ("opd".toList, [135, 1234, 145]),
  ("dpd".toList, [145, 1234, 145]),
  ("spd".toList, [234, 1234, 145]),
  ("ppd".toList, [1234, 1234, 145]),
  ("ggs".toList, [1245, 1245, 234]),
  ("ogs".toList, [135, 1245, 234]),
  ("dgs".toList, [145, 1245, 234]),
  ("sgs".toList, [234, 1245, 234]),
  ("pgs".toList, [1234, 1245, 234]),
  ("gos".toList, [1245, 135, 234]),
  ("oos".toList, [135, 135, 234]),
  ("dos".toList, [145, 135, 234]),
  ("sos".toList, [234, 135, 234]),
  ("pos".toList, [1234, 135, 234]),
  ("gds".toList, [1245, 145, 234]),
  ("ods".toList, [135, 145, 234]),
  ("dds".toList, [145, 145, 234]),
  ("sds".toList, [56, 234, 145, 234]),
  ("pds".toList, [56, 1234, 145, 234]),
  ("gss".toList, [1245, 234, 234]),
  ("oss".toList, [135, 234, 234]),
  ("dss".toList, [145, 234, 234]),
  ("sss".toList, [234, 234, 234]),
  ("pss".toList, [1234, 234, 234]),
  ("gps".toList, [1245, 1234, 234]),
  ("ops".toList, [135, 1234, 234]),
  ("dps".toList, [145, 1234, 234]),
  ("sps".toList, [234, 1234, 234]),
  ("pps".toList, [1234, 1234, 234]),
  ("ggp".toList, [1245, 1245, 1234]),
  ("ogp".toList, [135, 1245, 1234]),
  ("dgp".toList, [145, 1245, 1234]),
  ("sgp".toList, [234, 1245, 1234]),
  ("pgp".toList, [1234, 1245, 1234]),
  ("gop".toList, [1245, 135, 1234]),
  ("oop".toList, [135, 135, 1234]),
  ("dop".toList, [145, 135, 1234]),
  ("sop".toList, [234, 135, 1234]),
  ("pop".toList, [1234, 135, 1234]),
  ("gdp".toList, [1245, 145, 1234]),
  ("odp".toList, [135, 145, 1234]),
  ("ddp".toList, [145, 145, 1234]),
  ("sdp".toList, [234, 145, 1234]),
  ("pdp".toList, [1234, 145, 1234]),
  ("gsp".toList, [1245, 234, 1234]),
  ("osp".toList, [135, 234, 1234]),
  ("dsp".toList, [145, 234, 1234]),
  ("ssp".toList, [234, 234, 1234]),
  ("psp".toList, [1234, 234, 1234]),
  ("gpp".toList, [1245, 1234, 1234]),
  ("opp".toList, [135, 1234, 1234]),
  ("dpp".toList, [145, 1234, 1234]),
  ("spp".toList, [234, 1234, 1234]),
  ("ppp".toList, [1234, 1234, 1234]),
  ("gggg".toList, [1245, 2356, 1245]),
  ("oggg".toList, [135, 2356, 1245]),
  ("dggg".toList, [145, 2356, 1245]),
  ("sggg".toList, [234, 2356, 1245]),
  ("pggg".toList, [1234, 2356, 1245]),
  ("gogg".toList, [1245, 135, 1245, 1245]),
  ("oogg".toList, [135, 135, 1245, 1245]),
  ("dogg".toList, [145, 135, 1245, 1245]),
  ("sogg".toList, [234, 135, 1245, 1245]),
  ("pogg".toList, [1234, 135, 1245, 1245]),
  ("gdgg".toList, [1245, 145, 1245, 1245]),
  ("odgg".toList, [135, 145, 1245, 1245]),
  ("ddgg".toList, [145, 145, 1245, 1245]),
  ("sdgg".toList, [234, 145, 1245, 1245]),
  ("pdgg".toList, [1234, 145, 1245, 1245]),
  ("gsgg".toList, [1245, 234, 1245, 1245]),
  ("osgg".toList, [135, 234, 1245, 1245]),
  ("dsgg".toList, [145, 234, 1245, 1245]),
  ("ssgg".toList, [234, 234, 1245, 1245]),
  ("psgg".toList, [1234, 234, 1245, 1245]),
  ("gpgg".toList, [1245, 1234, 1245, 1245]),
  ("opgg".toList, [135, 1234, 1245, 1245]),
  ("dpgg".toList, [145, 1234, 1245, 1245]),
  ("spgg".toList, [234, 1234, 1245, 1245]),
  ("ppgg".toList, [1234, 1234, 1245, 1245]),
  ("ggog".toList, [1245, 1245, 135, 1245]),
  ("ogog".toList, [135, 1245, 135, 1245]),
  ("dgog".toList, [145, 1245, 135, 1245]),
  ("sgog".toList, [234, 1245, 135, 1245]),
  ("pgog".toList, [1234, 1245, 135, 1245]),
  ("goog".toList, [1245, 135, 135, 1245]),
  ("ooog".toList, [135, 135, 135, 1245]),
  ("doog".toList, [145, 135, 135, 1245]),
  ("soog".toList, [234, 135, 135, 1245]),
  ("poog".toList, [1234, 135, 135, 1245]),
  ("gdog".toList, [1245, 145, 135, 1245]),
  ("odog".toList, [135, 145, 135, 1245]),
  ("ddog".toList, [145, 145, 135, 1245]),
  ("sdog".toList, [234, 145, 135, 1245]),
  ("pdog".toList, [1234, 145, 135, 1245]),
  ("gsog".toList, [1245, 234, 135, 1245]),
  ("osog".toList, [135, 234, 135, 1245]),
  ("dsog".toList, [145, 234, 135, 1245]),
  ("ssog".toList, [234, 234, 135, 1245]),
  ("psog".toList, [1234, 234, 135, 1245]),
  ("gpog".toList, [1245, 1234, 135, 1245]),
  ("opog".toList, [135, 1234, 135, 1245]),
  ("dpog".toList, [145, 1234, 135, 1245]),
  ("spog".toList, [234, 1234, 135, 1245]),
  ("ppog".toList, [1234, 1234, 135, 1245]),
  ("ggdg".toList, [1245, 1245, 145, 1245]),
  ("ogdg".toList, [135, 1245, 145, 1245]),
  ("dgdg".toList, [145, 1245, 145, 1245]),
  ("sgdg".toList, [234, 1245, 145, 1245]),
  ("pgdg".toList, [1234, 1245, 145, 1245]),
  ("godg".toList, [1245, 135, 145, 1245]),
  ("oodg".toList, [135, 135, 145, 1245]),
  ("dodg".toList, [145, 135, 145, 1245]),
  ("sodg".toList, [234, 135, 145, 1245]),
  ("podg".toList, [1234, 135, 145, 1245]),
  ("gddg".toList, [1245, 145, 145, 1245]),
  ("oddg".toList, [135, 145, 145, 1245]),
  ("dddg".toList, [145, 145, 145, 1245]),
  ("sddg".toList, [234, 145, 145, 1245]),
  ("pddg".toList, [1234, 145, 145, 1245]),
  ("gsdg".toList, [1245, 234, 145, 1245]),
  ("osdg".toList, [135, 234, 145, 1245]),
  ("dsdg".toList, [145, 234, 145, 1245]),
  ("ssdg".toList, [234, 234, 145, 1245]),
  ("psdg".toList, [1234, 234, 145, 1245]),
  ("gpdg".toList, [1245, 1234, 145, 1245]),
  ("opdg".toList, [135, 1234, 145, 1245]),
  ("dpdg".toList, [145, 1234, 145, 1245]),
  ("spdg".toList, [234, 1234, 145, 1245]),
  ("ppdg".toList, [1234, 1234, 145, 1245]),
  ("ggsg".toList, [1245, 1245, 234, 1245]),
  ("ogsg".toList, [135, 1245, 234, 1245]),
  ("dgsg".toList, [145, 1245, 234, 1245]),
  ("sgsg".toList, [234, 1245, 234, 1245]),
  ("pgsg".toList, [1234, 1245, 234, 1245]),
  ("gosg".toList, [1245, 135, 234, 1245]),
  ("oosg".toList, [135, 135, 234, 1245]),
  ("dosg".toList, [145, 135, 234, 1245]),
  ("sosg".toList, [234, 135, 234, 1245]),
  ("posg".toList, [1234, 135, 234, 1245]),
  ("gdsg".toList, [1245, 145, 234, 1245]),
  ("odsg".toList, [135, 145, 234, 1245]),
  ("ddsg".toList, [145, 145, 234, 1245]),
  ("sdsg".toList, [234, 145, 234, 1245]),
  ("pdsg".toList, [1234, 145, 234, 1245]),
  ("gssg".toList, [1245, 234, 234, 1245]),
  ("ossg".toList, [135, 234, 234, 1245]),
  ("dssg".toList, [145, 234, 234, 1245]),
  ("sssg".toList, [234, 234, 234, 1245]),
  ("pssg".toList, [1234, 234, 234, 1245]),
  ("gpsg".toList, [1245, 1234, 234, 1245]),
  ("opsg".toList, [135, 1234, 234, 1245]),
  ("dpsg".toList, [145, 1234, 234, 1245]),
  ("spsg".toList, [234, 1234, 234, 1245]),
  ("ppsg".toList, [1234, 1234, 234, 1245]),
  ("ggpg".toList, [1245, 1245, 1234, 1245]),
  ("ogpg".toList, [135, 1245, 1234, 1245]),
  ("dgpg".toList, [145, 1245, 1234, 1245]),
  ("sgpg".toList, [234, 1245, 1234, 1245]),
  ("pgpg".toList, [1234, 1245, 1234, 1245]),
  ("gopg".toList, [1245, 135, 1234, 1245]),
  ("oopg".toList, [135, 135, 1234, 1245]),
  ("dopg".toList, [145, 135, 1234, 1245]),
  ("sopg".toList, [234, 135, 1234, 1245]),
  ("popg".toList, [1234, 135, 1234, 1245]),
  ("gdpg".toList, [1245, 145, 1234, 1245]),
  ("odpg".toList, [135, 145, 1234, 1245]),
  ("ddpg".toList, [145, 145, 1234, 1245]),
  ("sdpg".toList, [234, 145, 1234, 1245]),
  ("pdpg".toList, [1234, 145, 1234, 1245]),
  ("gspg".toList, [1245, 234, 1234, 1245]),
  ("ospg".toList, [135, 234, 1234, 1245]),
  ("dspg".toList, [145, 234, 1234, 1245]),
  ("sspg".toList, [234, 234, 1234, 1245]),
  ("pspg".toList, [1234, 234, 1234, 1245]),
  ("gppg".toList, [1245, 1234, 1234, 1245]),
  ("oppg".toList, [135, 1234, 1234, 1245]),
  ("dppg".toList, [145, 1234, 1234, 1245]),
  ("sppg".toList, [234, 1234, 1234, 1245]),
  ("pppg".toList, [1234, 1234, 1234, 1245]),
  ("gggo".toList, [1245, 2356, 135]),
  ("oggo".toList, [135, 2356, 135]),
  ("dggo".toList, [145, 2356, 135]),
  ("sggo".toList, [234, 2356, 135]),
  ("pggo".toList, [1234, 2356, 135]),
  ("gogo".toList, [1245, 135, 1245, 135]),
  ("oogo".toList, [135, 135, 1245, 135]),
  ("dogo".toList, [145, 135, 1245, 135]),
  ("sogo".toList, [234, 135, 1245, 135]),
  ("pogo".toList, [1234, 135, 1245, 135]),
  ("gdgo".toList, [1245, 145, 1245, 135]),
  ("odgo".toList, [135, 145, 1245, 135]),
  ("ddgo".toList, [145, 145, 1245, 135]),
  ("sdgo".toList, [234, 145, 1245, 135]),
  ("pdgo".toList, [1234, 145, 1245, 135]),
  ("gsgo".toList, [1245, 234, 1245, 135]),
  ("osgo".toList, [135, 234, 1245, 135]),
  ("dsgo".toList, [145, 234, 1245, 135]),
  ("ssgo".toList, [234, 234, 1245, 135]),
  ("psgo".toList, [1234, 234, 1245, 135]),
  ("gpgo".toList, [1245, 1234, 1245, 135]),
  ("opgo".toList, [135, 1234, 1245, 135]),
  ("dpgo".toList, [145, 1234, 1245, 135]),
  ("spgo".toList, [234, 1234, 1245, 135]),
  ("ppgo".toList, [1234, 1234, 1245, 135]),
  ("ggoo".toList, [1245, 1245, 135, 135]),
  ("ogoo".toList, [135, 1245, 135, 135]),
  ("dgoo".toList, [145, 1245, 135, 135]),
  ("sgoo".toList, [234, 1245, 135, 135]),
  ("pgoo".toList, [1234, 1245, 135, 135]),
  ("gooo".toList, [1245, 135, 135, 135]),
  ("oooo".toList, [135, 135, 135, 135]),
  ("dooo".toList, [145, 135, 135, 135]),
  ("sooo".toList, [234, 135, 135, 135]),
  ("pooo".toList, [1234, 135, 135, 135]),
  ("gdoo".toList, [1245, 145, 135, 135]),
  ("odoo".toList, [135, 145, 135, 135]),
  ("ddoo".toList, [145, 145, 135, 135]),
  ("sdoo".toList, [234, 145, 135, 135]),
  ("pdoo".toList, [1234, 145, 135, 135]),
  ("gsoo".toList, [1245, 234, 135, 135]),
  ("osoo".toList, [135, 234, 135, 135]),
  ("dsoo".toList, [145, 234, 135, 135]),
  ("ssoo".toList, [234, 234, 135, 135]),
  ("psoo".toList, [1234, 234, 135, 135]),
  ("gpoo".toList, [1245, 1234, 135, 135]),
  ("opoo".toList, [135, 1234, 135, 135]),
  ("dpoo".toList, [145, 1234, 135, 135]),
  ("spoo".toList, [234, 1234, 135, 135]),
  ("ppoo".toList, [1234, 1234, 135, 135]),
  ("ggdo".toList, [1245, 1245, 145, 135]),
  ("ogdo".toList, [135, 1245, 145, 135]),
  ("dgdo".toList, [145, 1245, 145, 135]),
  ("sgdo".toList, [234, 1245, 145, 135]),
  ("pgdo".toList, [1234, 1245, 145, 135]),
  ("godo".toList, [1245, 135, 145, 135]),
  ("oodo".toList, [135, 135, 145, 135]),
  ("dodo".toList, [145, 135, 145, 135]),
  ("sodo".toList, [234, 135, 145, 135]),
  ("podo".toList, [1234, 135, 145, 135]),
  ("gddo".toList, [1245, 145, 145, 135]),
  ("oddo".toList, [135, 145, 145, 135]),
  ("dddo".toList, [145, 145, 145, 135]),
  ("sddo".toList, [234, 145, 145, 135]),
  ("pddo".toList, [1234, 145, 145, 135]),
  ("gsdo".toList, [1245, 234, 145, 135]),
  ("osdo".toList, [135, 234, 145, 135]),
  ("dsdo".toList, [145, 234, 145, 135]),
  ("ssdo".toList, [234, 234, 145, 135]),
  ("psdo".toList, [1234, 234, 145, 135]),
  ("gpdo".toList, [1245, 1234, 145, 135]),
  ("opdo".toList, [135, 1234, 145, 135]),
  ("dpdo".toList, [145, 1234, 145, 135]),
  ("spdo".toList, [234, 1234, 145, 135]),
  ("ppdo".toList, [1234, 1234, 145, 135]),
  ("ggso".toList, [1245, 1245, 234, 135]),
  ("ogso".toList, [135, 1245, 234, 135]),
  ("dgso".toList, [145, 1245, 234, 135]),
  ("sgso".toList, [234, 1245, 234, 135]),
  ("pgso".toList, [1234, 1245, 234, 135]),
  ("goso".toList, [1245, 135, 234, 135]),
  ("ooso".toList, [135, 135, 234, 135]),
  ("doso".toList, [145, 135, 234, 135]),
  ("soso".toList, [234, 135, 234, 135]),
  ("poso".toList, [1234, 135, 234, 135]),
  ("gdso".toList, [1245, 145, 234, 135]),
  ("odso".toList, [135, 145, 234, 135]),
  ("ddso".toList, [145, 145, 234, 135]),
  ("sdso".toList, [234, 145, 234, 135]),
  ("pdso".toList, [1234, 145, 234, 135]),
  ("gsso".toList, [1245, 234, 234, 135]),
  ("osso".toList, [135, 234, 234, 135]),
  ("dsso".toList, [145, 234, 234, 135]),
  ("ssso".toList, [234, 234, 234, 135]),
  ("psso".toList, [1234, 234, 234, 135]),
  ("gpso".toList, [1245, 1234, 234, 135]),
  ("opso".toList, [135, 1234, 234, 135]),
  ("dpso".toList, [145, 1234, 234, 135]),
  ("spso".toList, [234, 1234, 234, 135]),
  ("ppso".toList, [1234, 1234, 234, 135]),
  ("ggpo".toList, [1245, 1245, 1234, 135]),
  ("ogpo".toList, [135, 1245, 1234, 135]),
  ("dgpo".toList, [145, 1245, 1234, 135]),
  ("sgpo".toList, [234, 1245, 1234, 135]),
  ("pgpo".toList, [1234, 1245, 1234, 135]),
  ("gopo".toList, [1245, 135, 1234, 135]),
  ("oopo".toList, [135, 135, 1234, 135]),
  ("dopo".toList, [145, 135, 1234, 135]),
  ("sopo".toList, [234, 135, 1234, 135]),
  ("popo".toList, [1234, 135, 1234, 135]),
  ("gdpo".toList, [1245, 145, 1234, 135]),
  ("odpo".toList, [135, 145, 1234, 135]),
  ("ddpo".toList, [145, 145, 1234, 135]),
  ("sdpo".toList, [234, 145, 1234, 135]),
  ("pdpo".toList, [1234, 145, 1234, 135]),
  ("gspo".toList, [1245, 234, 1234, 135]),
  ("ospo".toList, [135, 234, 1234, 135]),
  ("dspo".toList, [145, 234, 1234, 135]),
  ("sspo".toList, [234, 234, 1234, 135]),
  ("pspo".toList, [1234, 234, 1234, 135]),
  ("gppo".toList, [1245, 1234, 1234, 135]),
  ("oppo".toList, [135, 1234, 1234, 135]),
  ("dppo".toList, [145, 1234, 1234, 135]),
  ("sppo".toList, [234, 1234, 1234, 135]),
  ("pppo".toList, [1234, 1234, 1234, 135]),
  ("gggd".toList, [1245, 2356, 145]),
  ("oggd".toList, [135, 2356, 145]),
  ("dggd".toList, [145, 2356, 145]),
  ("sggd".toList, [234, 2356, 145]),
  ("pggd".toList, [1234, 2356, 145]),
  ("gogd".toList, [1245, 135, 1245, 145]),
  ("oogd".toList, [135, 135, 1245, 145]),
  ("dogd".toList, [145, 135, 1245, 145]),
  ("sogd".toList, [234, 135, 1245, 145]),
  ("pogd".toList, [1234, 135, 1245, 145]),
  ("gdgd".toList, [1245, 145, 1245, 145]),
  ("odgd".toList, [135, 145, 1245, 145]),
  ("ddgd".toList, [145, 145, 1245, 145]),
  ("sdgd".toList, [234, 145, 1245, 145]),
  ("pdgd".toList, [1234, 145, 1245, 145]),
  ("gsgd".toList, [1245, 234, 1245, 145]),
  ("osgd".toList, [135, 234, 1245, 145]),
  ("dsgd".toList, [145, 234, 1245, 145]),
  ("ssgd".toList, [234, 234, 1245, 145]),
  ("psgd".toList, [1234, 234, 1245, 145]),
  ("gpgd".toList, [1245, 1234, 1245, 145]),
  ("opgd".toList, [135, 1234, 1245, 145]),
  ("dpgd".toList, [145, 1234, 1245, 145]),
  ("spgd".toList, [234, 1234, 1245, 145]),
  ("ppgd".toList, [1234, 1234, 1245, 145]),
  ("ggod".toList, [1245, 1245, 135, 145]),
  ("ogod".toList, [135, 1245, 135, 145]),
  ("dgod".toList, [145, 1245, 135, 145]),
  ("sgod".toList, [234, 1245, 135, 145]),
  ("pgod".toList, [1234, 1245, 135, 145]),
  ("good".toList, [1245, 145]),
  ("oood".toList, [135, 135, 135, 145]),
  ("dood".toList, [145, 135, 135, 145]),
  ("sood".toList, [234, 135, 135, 145]),
  ("pood".toList, [1234, 135, 135, 145]),
  ("gdod".toList, [1245, 145, 135, 145]),
  ("odod".toList, [135, 145, 135, 145]),
  ("ddod".toList, [145, 145, 135, 145]),
  ("sdod".toList, [234, 145, 135, 145]),
  ("pdod".toList, [1234, 145, 135, 145]),
  ("gsod".toList, [1245, 234, 135, 145]),
  ("osod".toList, [135, 234, 135, 145]),
  ("dsod".toList, [145, 234, 135, 145]),
  ("ssod".toList, [234, 234, 135, 145]),
  ("psod".toList, [1234, 234, 135, 145]),
  ("gpod".toList, [1245, 1234, 135, 145]),
  ("opod".toList, [135, 1234, 135, 145]),
  ("dpod".toList, [145, 1234, 135, 145]),
  ("spod".toList, [234, 1234, 135, 145]),
  ("ppod".toList, [1234, 1234, 135, 145]),
  ("ggdd".toList, [1245, 1245, 145, 145]),
  ("ogdd".toList, [135, 1245, 145, 145]),
  ("dgdd".toList, [145, 1245, 145, 145]),
  ("sgdd".toList, [234, 1245, 145, 145]),
  ("pgdd".toList, [1234, 1245, 145, 145]),
  ("godd".toList, [1245, 135, 145, 145]),
  ("oodd".toList, [135, 135, 145, 145]),
  ("dodd".toList, [145, 135, 145, 145]),
  ("sodd".toList, [234, 135, 145, 145]),
  ("podd".toList, [1234, 135, 145, 145]),
  ("gddd".toList, [1245, 145, 145, 145]),
  ("oddd".toList, [135, 145, 145, 145]),
  ("dddd".toList, [145, 145, 145, 145]),
  ("sddd".toList, [234, 145, 145, 145]),
  ("pddd".toList, [1234, 145, 145, 145]),
  ("gsdd".toList, [1245, 234, 145, 145]),
  ("osdd".toList, [135, 234, 145, 145]),
  ("dsdd".toList, [145, 234, 145, 145]),
  ("ssdd".toList, [234, 234, 145, 145]),
  ("psdd".toList, [1234, 234, 145, 145]),
  ("gpdd".toList, [1245, 1234, 145, 145]),
  ("opdd".toList, [135, 1234, 145, 145]),
  ("dpdd".toList, [145, 1234, 145, 145]),
  ("spdd".toList, [234, 1234, 145, 145]),
  ("ppdd".toList, [1234, 1234, 145, 145]),
  ("ggsd".toList, [1245, 1245, 234, 145]),
  ("ogsd".toList, [135, 1245, 234, 145]),
  ("dgsd".toList, [145, 1245, 234, 145]),
  ("sgsd".toList, [234, 1245, 234, 145]),
  ("pgsd".toList, [1234, 1245, 234, 145]),
  ("gosd".toList, [1245, 135, 234, 145]),
  ("oosd".toList, [135, 135, 234, 145]),
  ("dosd".toList, [145, 135, 234, 145]),
  ("sosd".toList, [234, 135, 234, 145]),
  ("posd".toList, [1234, 135, 234, 145]),
  ("gdsd".toList, [1245, 145, 234, 145]),
  ("odsd".toList, [135, 145, 234, 145]),
  ("ddsd".toList, [145, 145, 234, 145]),
  ("sdsd".toList, [234, 145, 234, 145]),
  ("pdsd".toList, [1234, 145, 234, 145]),
  ("gssd".toList, [1245, 234, 234, 145]),
  ("ossd".toList, [135, 234, 234, 145]),
  ("dssd".toList, [145, 234, 234, 145]),
  ("sssd".toList, [234, 234, 234, 145]),
  ("pssd".toList, [1234, 234, 234, 145]),
  ("gpsd".toList, [1245, 1234, 234, 145]),
  ("opsd".toList, [135, 1234, 234, 145]),
  ("dpsd".toList, [145, 1234, 234, 145]),
  ("spsd".toList, [234, 1234, 234, 145]),
  ("ppsd".toList, [1234, 1234, 234, 145]),
  ("ggpd".toList, [1245, 1245, 1234, 145]),
  ("ogpd".toList, [135, 1245, 1234, 145]),
  ("dgpd".toList, [145, 1245, 1234, 145]),
  ("sgpd".toList, [234, 1245, 1234, 145]),
  ("pgpd".toList, [1234, 1245, 1234, 145]),
  ("gopd".toList, [1245, 135, 1234, 145]),
  ("oopd".toList, [135, 135, 1234, 145]),
  ("dopd".toList, [145, 135, 1234, 145]),
  ("sopd".toList, [234, 135, 1234, 145]),
  ("popd".toList, [1234, 135, 1234, 145]),
  ("gdpd".toList, [1245, 145, 1234, 145]),
  ("odpd".toList, [135, 145, 1234, 145]),
  ("ddpd".toList, [145, 145, 1234, 145]),
  ("sdpd".toList, [234, 145, 1234, 145]),
  ("pdpd".toList, [1234, 145, 1234, 145]),
  ("gspd".toList, [1245, 234, 1234, 145]),
  ("ospd".toList, [135, 234, 1234, 145]),
  ("dspd".toList, [145, 234, 1234, 145]),
  ("sspd".toList, [234, 234, 1234, 145]),
  ("pspd".toList, [1234, 234, 1234, 145]),
  ("gppd".toList, [1245, 1234, 1234, 145]),
  ("oppd".toList, [135, 1234, 1234, 145]),
  ("dppd".toList, [145, 1234, 1234, 145]),
  ("sppd".toList, [234, 1234, 1234, 145]),
  ("pppd".toList, [1234, 1234, 1234, 145]),
  ("gggs".toList, [1245, 2356, 234]),
  ("oggs".toList, [135, 2356, 234]),
  ("dggs".toList, [145, 2356, 234]),
  ("sggs".toList, [234, 2356, 234]),
  ("pggs".toList, [1234, 2356, 234]),
  ("gogs".toList, [1245, 135, 1245, 234]),
  ("oogs".toList, [135, 135, 1245, 234]),
  ("dogs".toList, [145, 135, 1245, 234]),
  ("sogs".toList, [234, 135, 1245, 234]),
  ("pogs".toList, [1234, 135, 1245, 234]),
  ("gdgs".toList, [1245, 145, 1245, 234]),
  ("odgs".toList, [135, 145, 1245, 234]),
  ("ddgs".toList, [145, 145, 1245, 234]),
  ("sdgs".toList, [234, 145, 1245, 234]),
  ("pdgs".toList, [1234, 145, 1245, 234]),
  ("gsgs".toList, [1245, 234, 1245, 234]),
  ("osgs".toList, [135, 234, 1245, 234]),
  ("dsgs".toList, [145, 234, 1245, 234]),
  ("ssgs".toList, [234, 234, 1245, 234]),
  ("psgs".toList, [1234, 234, 1245, 234]),
  ("gpgs".toList, [1245, 1234, 1245, 234]),
  ("opgs".toList, [135, 1234, 1245, 234]),
  ("dpgs".toList, [145, 1234, 1245, 234]),
  ("spgs".toList, [234, 1234, 1245, 234]),
  ("ppgs".toList, [1234, 1234, 1245, 234]),
  ("ggos".toList, [1245, 1245, 135, 234]),
  ("ogos".toList, [135, 1245, 135, 234]),
  ("dgos".toList, [145, 1245, 135, 234]),
  ("sgos".toList, [234, 1245, 135, 234]),
  ("pgos".toList, [1234, 1245, 135, 234]),
  ("goos".toList, [1245, 135, 135, 234]),
  ("ooos".toList, [135, 135, 135, 234]),
  ("doos".toList, [145, 135, 135, 234]),
  ("soos".toList, [234, 135, 135, 234]),
  ("poos".toList, [1234, 135, 135, 234]),
  ("gdos".toList, [1245, 145, 135, 234]),
  ("odos".toList, [135, 145, 135, 234]),
  ("ddos".toList, [145, 145, 135, 234]),
  ("sdos".toList, [234, 145, 135, 234]),
  ("pdos".toList, [1234, 145, 135, 234]),
  ("gsos".toList, [1245, 234, 135, 234]),
  ("osos".toList, [135, 234, 135, 234]),
  ("dsos".toList, [145, 234, 135, 234]),
  ("ssos".toList, [234, 234, 135, 234]),
  ("psos".toList, [1234, 234, 135, 234]),
  ("gpos".toList, [1245, 1234, 135, 234]),
  ("opos".toList, [135, 1234, 135, 234]),
  ("dpos".toList, [145, 1234, 135, 234]),
  ("spos".toList, [234, 1234, 135, 234]),
  ("ppos".toList, [1234, 1234, 135, 234]),
  ("ggds".toList, [1245, 1245, 145, 234]),
  ("ogds".toList, [135, 1245, 145, 234]),
  ("dgds".toList, [145, 1245, 145, 234]),
  ("sgds".toList, [234, 1245, 145, 234]),
  ("pgds".toList, [1234, 1245, 145, 234]),
  ("gods".toList, [1245, 135, 145, 234]),
  ("oods".toList, [135, 135, 145, 234]),
  ("dods".toList, [145, 135, 145, 234]),
  ("sods".toList, [234, 135, 145, 234]),
  ("pods".toList, [1234, 135, 145, 234]),
  ("gdds".toList, [1245, 145, 145, 234]),
  ("odds".toList, [135, 145, 145, 234]),
  ("ddds".toList, [145, 145, 145, 234]),
  ("sdds".toList, [234, 145, 145, 234]),
  ("pdds".toList, [1234, 145, 145, 234]),
  ("gsds".toList, [1245, 234, 145, 234]),
  ("osds".toList, [135, 234, 145, 234]),
  ("dsds".toList, [145, 234, 145, 234]),
  ("ssds".toList, [234, 234, 145, 234]),
  ("psds".toList, [1234, 234, 145, 234]),
  ("gpds".toList, [1245, 1234, 145, 234]),
  ("opds".toList, [135, 1234, 145, 234]),
  ("dpds".toList, [145, 1234, 145, 234]),
  ("spds".toList, [234, 1234, 145, 234]),
  ("ppds".toList, [1234, 1234, 145, 234]),
  ("ggss".toList, [1245, 1245, 234, 234]),
  ("ogss".toList, [135, 1245, 234, 234]),
  ("dgss".toList, [145, 1245, 234, 234]),
  ("sgss".toList, [234, 1245, 234, 234]),
  ("pgss".toList, [1234, 1245, 234, 234]),
  ("goss".toList, [1245, 135, 234, 234]),
  ("ooss".toList, [135, 135, 234, 234]),
  ("doss".toList, [145, 135, 234, 234]),
  ("soss".toList, [234, 135, 234, 234]),
  ("poss".toList, [1234, 135, 234, 234]),
  ("gdss".toList, [1245, 145, 234, 234]),
  ("odss".toList, [135, 145, 234, 234]),
  ("ddss".toList, [145, 145, 234, 234]),
  ("sdss".toList, [234, 145, 234, 234]),
  ("pdss".toList, [1234, 145, 234, 234]),
  ("gsss".toList, [1245, 234, 234, 234]),
  ("osss".toList, [135, 234, 234, 234]),
  ("dsss".toList, [145, 234, 234, 234]),
  ("ssss".toList, [234, 234, 234, 234]),
  ("psss".toList, [1234, 234, 234, 234]),
  ("gpss".toList, [1245, 1234, 234, 234]),
  ("opss".toList, [135, 1234, 234, 234]),
  ("dpss".toList, [145, 1234, 234, 234]),
  ("spss".toList, [234, 1234, 234, 234]),
  ("ppss".toList, [1234, 1234, 234, 234]),
  ("ggps".toList, [1245, 1245, 1234, 234]),
  ("ogps".toList, [135, 1245, 1234, 234]),
  ("dgps".toList, [145, 1245, 1234, 234]),
  ("sgps".toList, [234, 1245, 1234, 234]),
  ("pgps".toList, [1234, 1245, 1234, 234]),
  ("gops".toList, [1245, 135, 1234, 234]),
  ("oops".toList, [135, 135, 1234, 234]),
  ("dops".toList, [145, 135, 1234, 234]),
  ("sops".toList, [234, 135, 1234, 234]),
  ("pops".toList, [1234, 135, 1234, 234]),
  ("gdps".toList, [1245, 145, 1234, 234]),
  ("odps".toList, [135, 145, 1234, 234]),
  ("ddps".toList, [145, 145, 1234, 234]),
  ("sdps".toList, [234, 145, 1234, 234]),
  ("pdps".toList, [1234, 145, 1234, 234]),
  ("gsps".toList, [1245, 234, 1234, 234]),
  ("osps".toList, [135, 234, 1234, 234]),
  ("dsps".toList, [145, 234, 1234, 234]),
  ("ssps".toList, [234, 234, 1234, 234]),
  ("psps".toList, [1234, 234, 1234, 234]),
  ("gpps".toList, [1245, 1234, 1234, 234]),
  ("opps".toList, [135, 1234, 1234, 234]),
  ("dpps".toList, [145, 1234, 1234, 234]),
  ("spps".toList, [234, 1234, 1234, 234]),
  ("ppps".toList, [1234, 1234, 1234, 234]),
  ("gggp".toList, [1245, 2356, 1234]),
  ("oggp".toList, [135, 2356, 1234]),
  ("dggp".toList, [145, 2356, 1234]),
  ("sggp".toList, [234, 2356, 1234]),
  ("pggp".toList, [1234, 2356, 1234]),
  ("gogp".toList, [1245, 135, 1245, 1234]),
  ("oogp".toList, [135, 135, 1245, 1234]),
  ("dogp".toList, [145, 135, 1245, 1234]),
  ("sogp".toList, [234, 135, 1245, 1234]),
  ("pogp".toList, [1234, 135, 1245, 1234]),
  ("gdgp".toList, [1245, 145, 1245, 1234]),
  ("odgp".toList, [135, 145, 1245, 1234]),
  ("ddgp".toList, [145, 145, 1245, 1234]),
  ("sdgp".toList, [234, 145, 1245, 1234]),
  ("pdgp".toList, [1234, 145, 1245, 1234]),
  ("gsgp".toList, [1245, 234, 1245, 1234]),
  ("osgp".toList, [135, 234, 1245, 1234]),
  ("dsgp".toList, [145, 234, 1245, 1234]),
  ("ssgp".toList, [234, 234, 1245, 1234]),
  ("psgp".toList, [1234, 234, 1245, 1234]),
  ("gpgp".toList, [1245, 1234, 1245, 1234]),
  ("opgp".toList, [135, 1234, 1245, 1234]),
  ("dpgp".toList, [145, 1234, 1245, 1234]),
  ("spgp".toList, [234, 1234, 1245, 1234]),
  ("ppgp".toList, [1234, 1234, 1245, 1234]),
  ("ggop".toList, [1245, 1245, 135, 1234]),
  ("ogop".toList, [135, 1245, 135, 1234]),
  ("dgop".toList, [145, 1245, 135, 1234]),
  ("sgop".toList, [234, 1245, 135, 1234]),
  ("pgop".toList, [1234, 1245, 135, 1234]),
  ("goop".toList, [1245, 135, 135, 1234]),
  ("ooop".toList, [135, 135, 135, 1234]),
  ("doop".toList, [145, 135, 135, 1234]),
  ("soop".toList, [234, 135, 135, 1234]),
  ("poop".toList, [1234, 135, 135, 1234]),
  ("gdop".toList, [1245, 145, 135, 1234]),
  ("odop".toList, [135, 145, 135, 1234]),
  ("ddop".toList, [145, 145, 135, 1234]),
  ("sdop".toList, [234, 145, 135, 1234]),
  ("pdop".toList, [1234, 145, 135, 1234]),
  ("gsop".toList, [1245, 234, 135, 1234]),
  ("osop".toList, [135, 234, 135, 1234]),
  ("dsop".toList, [145, 234, 135, 1234]),
  ("ssop".toList, [234, 234, 135, 1234]),
  ("psop".toList, [1234, 234, 135, 1234]),
  ("gpop".toList, [1245, 1234, 135, 1234]),
  ("opop".toList, [135, 1234, 135, 1234]),
  ("dpop".toList, [145, 1234, 135, 1234]),
  ("spop".toList, [234, 1234, 135, 1234]),
  ("ppop".toList, [1234, 1234, 135, 1234]),
  ("ggdp".toList, [1245, 1245, 145, 1234]),
  ("ogdp".toList, [135, 1245, 145, 1234]),
  ("dgdp".toList, [145, 1245, 145, 1234]),
  ("sgdp".toList, [234, 1245, 145, 1234]),
  ("pgdp".toList, [1234, 1245, 145, 1234]),
  ("godp".toList, [1245, 135, 145, 1234]),
  ("oodp".toList, [135, 135, 145, 1234]),
  ("dodp".toList, [145, 135, 145, 1234]),
  ("sodp".toList, [234, 135, 145, 1234]),
  ("podp".toList, [1234, 135, 145, 1234]),
  ("gddp".toList, [1245, 145, 145, 1234]),
  ("oddp".toList, [135, 145, 145, 1234]),
  ("dddp".toList, [145, 145, 145, 1234]),
  ("sddp".toList, [234, 145, 145, 1234]),
  ("pddp".toList, [1234, 145, 145, 1234]),
  ("gsdp".toList, [1245, 234, 145, 1234]),
  ("osdp".toList, [135, 234, 145, 1234]),
  ("dsdp".toList, [145, 234, 145, 1234]),
  ("ssdp".toList, [234, 234, 145, 1234]),
  ("psdp".toList, [1234, 234, 145, 1234]),
  ("gpdp".toList, [1245, 1234, 145, 1234]),
  ("opdp".toList, [135, 1234, 145, 1234]),
  ("dpdp".toList, [145, 1234, 145, 1234]),
  ("spdp".toList, [234, 1234, 145, 1234]),
  ("ppdp".toList, [1234, 1234, 145, 1234]),
  ("ggsp".toList, [1245, 1245, 234, 1234]),
  ("ogsp".toList, [135, 1245, 234, 1234]),
  ("dgsp".toList, [145, 1245, 234, 1234]),
  ("sgsp".toList, [234, 1245, 234, 1234]),
  ("pgsp".toList, [1234, 1245, 234, 1234]),
  ("gosp".toList, [1245, 135, 234, 1234]),
  ("oosp".toList, [135, 135, 234, 1234]),
  ("dosp".toList, [145, 135, 234, 1234]),
  ("sosp".toList, [234, 135, 234, 1234]),
  ("posp".toList, [1234, 135, 234, 1234]),
  ("gdsp".toList, [1245, 145, 234, 1234]),
  ("odsp".toList, [135, 145, 234, 1234]),
  ("ddsp".toList, [145, 145, 234, 1234]),
  ("sdsp".toList, [234, 145, 234, 1234]),
  ("pdsp".toList, [1234, 145, 234, 1234]),
  ("gssp".toList, [1245, 234, 234, 1234]),
  ("ossp".toList, [135, 234, 234, 1234]),
  ("dssp".toList, [145, 234, 234, 1234]),
  ("sssp".toList, [234, 234, 234, 1234]),
  ("pssp".toList, [1234, 234, 234, 1234]),
  ("gpsp".toList, [1245, 1234, 234, 1234]),
  ("opsp".toList, [135, 1234, 234, 1234]),
  ("dpsp".toList, [145, 1234, 234, 1234]),
  ("spsp".toList, [234, 1234, 234, 1234]),
  ("ppsp".toList, [1234, 1234, 234, 1234]),
  ("ggpp".toList, [1245, 1245, 1234, 1234]),
  ("ogpp".toList, [135, 1245, 1234, 1234]),
  ("dgpp".toList, [145, 1245, 1234, 1234]),
  ("sgpp".toList, [234, 1245, 1234, 1234]),
  ("pgpp".toList, [1234, 1245, 1234, 1234]),
  ("gopp".toList, [1245, 135, 1234, 1234]),
  ("oopp".toList, [135, 135, 1234, 1234]),
  ("dopp".toList, [145, 135, 1234, 1234]),
  ("sopp".toList, [234, 135, 1234, 1234]),
  ("popp".toList, [1234, 135, 1234, 1234]),
  ("gdpp".toList, [1245, 145, 1234, 1234]),
  ("odpp".toList, [135, 145, 1234, 1234]),
  ("ddpp".toList, [145, 145, 1234, 1234]),
  ("sdpp".toList, [234, 145, 1234, 1234]),
  ("pdpp".toList, [1234, 145, 1234, 1234]),
  ("gspp".toList, [1245, 234, 1234, 1234]),
  ("ospp".toList, [135, 234, 1234, 1234]),
  ("dspp".toList, [145, 234, 1234, 1234]),
  ("sspp".toList, [234, 234, 1234, 1234]),
  ("pspp".toList, [1234, 234, 1234, 1234]),
  ("gppp".toList, [1245, 1234, 1234, 1234]),
  ("oppp".toList, [135, 1234, 1234, 1234]),
  ("dppp".toList, [145, 1234, 1234, 1234]),
  ("sppp".toList, [234, 1234, 1234, 1234]),
  ("pppp".toList, [1234, 1234, 1234, 1234]),
  ("goodg".toList, [1245, 145, 1245]),
  ("goodo".toList, [1245, 135, 135, 145, 135]),
  ("goodd".toList, [1245, 145, 145]),
  ("goods".toList, [1245, 145, 234]),
  ("goodp".toList, [1245, 145, 1234])
]

theorem louDomain_covers : louDomain.map Prod.fst = domain := by decide +kernel

theorem model_matches_liblouis_domain :
    ∀ p ∈ louDomain, lowerWord p.1 = p.2 := by decide +kernel

end Braille
