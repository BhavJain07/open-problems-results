"""
Shared encodings of 2010 ADA Standards provisions (inches, exact rationals).

Every constant is tagged with the section it comes from; the quoted text is in
data/ada_sections.md (extracted from https://www.ada.gov/law-and-regs/design-standards/2010-stds/).
"""
from fractions import Fraction as Q

# ---------------------------------------------------------------- 404.2.4.1
# Table 404.2.4.1 Maneuvering Clearances at Manual Swinging Doors and Gates.
# Each row: (approach, side, perp_min, parallel_min, parallel_side)
# parallel_side: 'latch' = beyond latch side, 'hinge' = beyond hinge side.
# 'closer'/'latch' adders are applied by row_dims().
TABLE_404_2_4_1 = [
    # From front, pull: 60 perp, 18 beyond latch
    ("front", "pull", 60, 18, "latch", None),
    # From front, push: 48 perp, 0 (add 12 if closer AND latch)
    ("front", "push", 48, 0, "latch", "par+12 if closer and latch"),
    # From hinge side, pull: 60 x 36  |  54 x 42  (beyond latch side per header)
    ("hinge", "pull", 60, 36, "latch", None),
    ("hinge", "pull", 54, 42, "latch", None),
    # From hinge side, push: 42 (add 6 if closer and latch) x 22 beyond hinge
    ("hinge", "push", 42, 22, "hinge", "perp+6 if closer and latch"),
    # From latch side, pull: 48 (add 6 if closer) x 24 beyond latch
    ("latch", "pull", 48, 24, "latch", "perp+6 if closer"),
    # From latch side, push: 42 (add 6 if closer) x 24 beyond latch
    ("latch", "push", 42, 24, "latch", "perp+6 if closer"),
]


def row_dims(row, closer, latch):
    approach, side, perp, par, parside, note = row
    if note == "par+12 if closer and latch" and closer and latch:
        par += 12
    if note == "perp+6 if closer and latch" and closer and latch:
        perp += 6
    if note == "perp+6 if closer" and closer:
        perp += 6
    return perp, par, parside


DOOR_CLEAR_MIN = 32          # 404.2.3
TURN_DIAM = 60               # 304.3.1
CFS_W, CFS_L = 30, 48        # 305.3
WC_CL_MIN, WC_CL_MAX = 16, 18            # 604.2
WC_CL_AMB_MIN, WC_CL_AMB_MAX = 17, 19    # 604.2 (ambulatory compartment)
WC_CLEAR_W, WC_CLEAR_D = 60, 56          # 604.3.1
WCC_W = 60                               # 604.8.1.1 width min
WCC_D_WALL, WCC_D_FLOOR = 56, 59         # 604.8.1.1 depth min
WCC_DOOR_EDGE_MAX = 4                    # 604.8.1.2
AMB_D_MIN, AMB_W_MIN, AMB_W_MAX = 60, 35, 37   # 604.8.2.1
