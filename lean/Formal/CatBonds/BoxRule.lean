/-
  The "Earthquake Location Condition" boundary rule, formalised (IBRD CAR Chile 2023, PT-13/14;
  IBRD CAR Mexico 2024, PT-17; identical wording):

    "the Location of any Earthquake must be on or within the boundary of an Earthquake Box Location
     (excluding on the northernmost latitude and easternmost longitude boundary of such Earthquake Box
     Location); provided, that if there is no other Earthquake Box Location contiguous to the
     northernmost latitudinal or easternmost longitudinal boundary, as applicable, of any Earthquake
     Box Location, then such northernmost latitudinal or easternmost longitudinal boundary, as
     applicable, will be considered part of such Earthquake Box Location and will not be excluded;
     provided further that if through the application of the proviso above, the Location of the
     Earthquake could fall in two different Earthquake Box Locations, the easternmost longitudinal
     boundary of the relevant Earthquake Box Locations will be excluded."

  Boxes are closed rectangles (s, n, w, e) with integer coordinates in quarter-degrees.
  Three readings of "contiguous to the northernmost [easternmost] boundary":
    any   : some other box's southern [western] edge overlaps it in a segment of positive length;
    full  : the boundary is entirely covered by other boxes' southern [western] edges;
    point : the point itself lies on the southern [western] edge of another box.
  Python twin: lean-frontiers/cat-bonds/tools/boxrule.py.
  Proofs: `decide +kernel`, except `uniform3_sound` (`native_decide`, 511 layouts).
-/
namespace CatBonds.BoxRule

structure Box where
  s : Int
  n : Int
  w : Int
  e : Int
deriving DecidableEq, Repr

inductive Reading | any | full | point
deriving DecidableEq, Repr

def contains (b : Box) (lat lon : Int) : Bool :=
  decide (b.s ≤ lat) && decide (lat ≤ b.n) && decide (b.w ≤ lon) && decide (lon ≤ b.e)

def overlapPos (a0 a1 b0 b1 : Int) : Bool := decide (max a0 b0 < min a1 b1)

/-- Is [lo, hi] covered by the union of the intervals?  (sweep over sorted-by-start intervals;
the inputs here are tiny so we use a simple fixed-point sweep.) -/
def covered (lo hi : Int) (ivs : List (Int × Int)) : Bool :=
  let step := fun (x : Int) => ivs.foldl (fun x iv => if iv.1 ≤ x ∧ x < iv.2 then iv.2 else x) x
  let x := (List.range (ivs.length + 1)).foldl (fun x _ => step x) lo
  decide (hi ≤ x)

def others (bs : List Box) (i : Nat) : List Box :=
  (bs.zipIdx.filter fun p => p.2 != i).map (·.1)

def northContig (r : Reading) (bs : List Box) (i : Nat) (b : Box) (lat lon : Int) : Bool :=
  let os := others bs i
  match r with
  | .point => os.any fun o => o.s == lat && decide (o.w ≤ lon) && decide (lon ≤ o.e)
  | .any => os.any fun o => o.s == b.n && overlapPos o.w o.e b.w b.e
  | .full => covered b.w b.e ((os.filter fun o => o.s == b.n && overlapPos o.w o.e b.w b.e).map
      fun o => (o.w, o.e))

def eastContig (r : Reading) (bs : List Box) (i : Nat) (b : Box) (lat lon : Int) : Bool :=
  let os := others bs i
  match r with
  | .point => os.any fun o => o.w == lon && decide (o.s ≤ lat) && decide (lat ≤ o.n)
  | .any => os.any fun o => o.w == b.e && overlapPos o.s o.n b.s b.n
  | .full => covered b.s b.n ((os.filter fun o => o.w == b.e && overlapPos o.s o.n b.s b.n).map
      fun o => (o.s, o.n))

/-- Indices of the boxes in which the Location "falls" under reading r. -/
def claims (r : Reading) (bs : List Box) (lat lon : Int) : List Nat :=
  let c := (bs.zipIdx.filter fun p =>
      let b := p.1; let i := p.2
      contains b lat lon &&
      !(lat == b.n && northContig r bs i b lat lon) &&
      !(lon == b.e && eastContig r bs i b lat lon)).map (·.2)
  if 2 ≤ c.length then c.filter fun i => match bs[i]? with
    | some b => lon != b.e
    | none => true
  else c

/-! ### Mixed resolution (1-degree and 0.5-degree boxes, as Chile 2023 uses) -/

/-- A 1° box A and a 0.5° box C over the WEST half of A's northern edge (quarter-degree units). -/
def partialNorth : List Box := [⟨0, 4, 0, 4⟩, ⟨4, 6, 0, 2⟩]

/-- **Gap under the "any overlap" reading**: the point 0.75° along A's northern edge (not under C)
falls in no box, although it is "on ... the boundary of an Earthquake Box Location". -/
theorem gap_any : claims .any partialNorth 4 3 = [] ∧ claims .full partialNorth 4 3 = [0] ∧
    claims .point partialNorth 4 3 = [0] := by decide +kernel

/-- **Double assignment under the "entire boundary" reading**: the point 0.25° along A's northern
edge (under C) falls in both A and C, and the "provided further" clause (which only strips eastern
boundaries) does not resolve it.  The Payout Rate lookup "for the Earthquake Box Location in which the
Location ... falls" is then not single-valued. -/
theorem double_full : claims .full partialNorth 4 1 = [0, 1] ∧ claims .any partialNorth 4 1 = [1] ∧
    claims .point partialNorth 4 1 = [1] := by decide +kernel

/-- **Gap under the pointwise reading** on a plain uniform grid: two 1° boxes touching only at a corner
(SE box and NW box); their common corner is claimed by neither. The edge readings give it to the SE box. -/
def diagonal : List Box := [⟨0, 4, 4, 8⟩, ⟨4, 8, 0, 4⟩]

theorem gap_point_diagonal : claims .point diagonal 4 4 = [] ∧ claims .any diagonal 4 4 = [0] ∧
    claims .full diagonal 4 4 = [0] := by decide +kernel

/-! ### Soundness on uniform grids (edge readings) -/

def cell (k : Nat) : Box :=
  let r : Int := (k / 3 : Nat); let c : Int := (k % 3 : Nat)
  ⟨4 * r, 4 * r + 4, 4 * c, 4 * c + 4⟩

def layout (mask : Nat) : List Box := ((List.range 9).filter fun k => mask / 2 ^ k % 2 == 1).map cell

/-- Probe points: all coordinates that are multiples of 2 (vertices, edge midpoints, centres of the
1°-cell lattice in quarter-degree units).  Membership is constant on each open cell, open edge and
vertex of the lattice, so these probes represent every point of the plane. -/
def probes : List (Int × Int) :=
  (List.range 7).flatMap fun i => (List.range 7).map fun j => ((2 * i : Nat), (2 * j : Nat))

def soundOn (r : Reading) (bs : List Box) : Bool :=
  probes.all fun p => !(bs.any fun b => contains b p.1 p.2) || (claims r bs p.1 p.2).length == 1

/-- **On every one of the 511 layouts of a 3x3 uniform grid, both edge readings assign every point of
the union to exactly one box.** (The pointwise reading fails on 232 of them.) -/
theorem uniform3_sound :
    (List.range 511).all (fun m => soundOn .any (layout (m + 1)) && soundOn .full (layout (m + 1)))
      = true := by native_decide

end CatBonds.BoxRule
