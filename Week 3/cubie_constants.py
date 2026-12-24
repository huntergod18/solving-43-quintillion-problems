"""
cubie_constants.py — Verified Kociemba cubie-level constants for a 3x3x3 Rubik's Cube.

Indexing Conventions:
  Corners (0..7):
    0:URF, 1:UFL, 2:ULB, 3:UBR, 4:DFR, 5:DLF, 6:DBL, 7:DRB
  Edges (0..11):
    0:UR, 1:UF, 2:UL, 3:UB, 4:DR, 5:DF, 6:DL, 7:DB,
    8:FR, 9:FL, 10:BL, 11:BR   (slots 8..11 = middle E-slice)

Move Composition Convention:
  Applying cubie move B after cubie state A gives:
    new_cp[i] = A.cp[B.cp[i]]
    new_co[i] = (A.co[B.cp[i]] + B.co[i]) % 3
    new_ep[i] = A.ep[B.ep[i]]
    new_eo[i] = (A.eo[B.ep[i]] + B.eo[i]) % 2
"""

# Facelet indices (matching cube_constants.py) for each corner slot,
# listed clockwise starting from the U/D face sticker.
CORNER_FACELETS = [
    (8, 9, 20),    # 0: URF -> (U8, R0, F2)
    (6, 18, 38),   # 1: UFL -> (U6, F0, L2)
    (0, 36, 47),   # 2: ULB -> (U0, L0, B2)
    (2, 45, 11),   # 3: UBR -> (U2, B0, R2)
    (29, 26, 15),  # 4: DFR -> (D2, F8, R6)
    (27, 44, 24),  # 5: DLF -> (D0, L8, F6)
    (33, 53, 42),  # 6: DBL -> (D6, B8, L6)
    (35, 17, 51),  # 7: DRB -> (D8, R8, B6)
]

CORNER_COLORS = [
    ("U", "R", "F"),  # 0: URF
    ("U", "F", "L"),  # 1: UFL
    ("U", "L", "B"),  # 2: ULB
    ("U", "B", "R"),  # 3: UBR
    ("D", "F", "R"),  # 4: DFR
    ("D", "L", "F"),  # 5: DLF
    ("D", "B", "L"),  # 6: DBL
    ("D", "R", "B"),  # 7: DRB
]

# Facelet indices for each edge slot: (primary sticker, secondary sticker).
# Primary = U/D sticker for top/bottom edges; F/B sticker for middle E-slice edges.
EDGE_FACELETS = [
    (5, 10),   # 0: UR -> (U5, R1)
    (7, 19),   # 1: UF -> (U7, F1)
    (3, 37),   # 2: UL -> (U3, L1)
    (1, 46),   # 3: UB -> (U1, B1)
    (32, 16),  # 4: DR -> (D5, R7)
    (28, 25),  # 5: DF -> (D1, F7)
    (30, 43),  # 6: DL -> (D3, L7)
    (34, 52),  # 7: DB -> (D7, B7)
    (23, 12),  # 8: FR -> (F5, R3)
    (21, 41),  # 9: FL -> (F3, L5)
    (50, 39),  # 10: BL -> (B5, L3)
    (48, 14),  # 11: BR -> (B3, R5)
]

EDGE_COLORS = [
    ("U", "R"),  # 0: UR
    ("U", "F"),  # 1: UF
    ("U", "L"),  # 2: UL
    ("U", "B"),  # 3: UB
    ("D", "R"),  # 4: DR
    ("D", "F"),  # 5: DF
    ("D", "L"),  # 6: DL
    ("D", "B"),  # 7: DB
    ("F", "R"),  # 8: FR
    ("F", "L"),  # 9: FL
    ("B", "L"),  # 10: BL
    ("B", "R"),  # 11: BR
]

SOLVED_CUBIE = (
    list(range(8)),
    [0] * 8,
    list(range(12)),
    [0] * 12,
)

# Clockwise quarter turns at the cubie level: (cp, co, ep, eo)
BASE_CUBIE_MOVES = {
    "U": (
        [3, 0, 1, 2, 4, 5, 6, 7],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [3, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11],
        [0] * 12,
    ),
    "R": (
        [4, 1, 2, 0, 7, 5, 6, 3],
        [2, 0, 0, 1, 1, 0, 0, 2],
        [8, 1, 2, 3, 11, 5, 6, 7, 4, 9, 10, 0],
        [0] * 12,
    ),
    "F": (
        [1, 5, 2, 3, 0, 4, 6, 7],
        [1, 2, 0, 0, 2, 1, 0, 0],
        [0, 9, 2, 3, 4, 8, 6, 7, 1, 5, 10, 11],
        [0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0],
    ),
    "D": (
        [0, 1, 2, 3, 5, 6, 7, 4],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 2, 3, 5, 6, 7, 4, 8, 9, 10, 11],
        [0] * 12,
    ),
    "L": (
        [0, 2, 6, 3, 4, 1, 5, 7],
        [0, 1, 2, 0, 0, 2, 1, 0],
        [0, 1, 10, 3, 4, 5, 9, 7, 8, 2, 6, 11],
        [0] * 12,
    ),
    "B": (
        [0, 1, 3, 7, 4, 5, 2, 6],
        [0, 0, 1, 2, 0, 0, 2, 1],
        [0, 1, 2, 11, 4, 5, 6, 10, 8, 9, 3, 7],
        [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1],
    ),
}


def compose_cubie(a, b):
    """Compose two cubie states/moves: apply b after a."""
    cp_a, co_a, ep_a, eo_a = a
    cp_b, co_b, ep_b, eo_b = b
    cp = [cp_a[cp_b[i]] for i in range(8)]
    co = [(co_a[cp_b[i]] + co_b[i]) % 3 for i in range(8)]
    ep = [ep_a[ep_b[i]] for i in range(12)]
    eo = [(eo_a[ep_b[i]] + eo_b[i]) % 2 for i in range(12)]
    return (cp, co, ep, eo)


# All 18 Singmaster moves in standard order (matching Week2_Assignment.py)
MOVE_NAMES = []
MOVE_FACES = []
ALL_MOVES = []

for _face in "URFDLB":
    _m1 = BASE_CUBIE_MOVES[_face]
    _m2 = compose_cubie(_m1, _m1)
    _m3 = compose_cubie(_m2, _m1)
    for _suf, _mv in [("", _m1), ("'", _m3), ("2", _m2)]:
        MOVE_NAMES.append(_face + _suf)
        MOVE_FACES.append(_face)
        ALL_MOVES.append(_mv)

MOVE_TO_IDX = {name: i for i, name in enumerate(MOVE_NAMES)}

# Canonical opposite-face pruning pairs (same convention as Week2_Assignment.py)
CANONICAL_SKIP = {("U", "D"), ("R", "L"), ("F", "B")}


if __name__ == "__main__":
    def _order(alg):
        s = SOLVED_CUBIE
        tokens = alg.split()
        for k in range(1, 200):
            for t in tokens:
                s = compose_cubie(s, ALL_MOVES[MOVE_TO_IDX[t]])
            if s == SOLVED_CUBIE:
                return k
        return -1

    for f, (cp, co, ep, eo) in BASE_CUBIE_MOVES.items():
        assert sorted(cp) == list(range(8)), f"Invalid corner bijection in {f}"
        assert sorted(ep) == list(range(12)), f"Invalid edge bijection in {f}"
        assert sum(co) % 3 == 0, f"Invalid corner twist parity in {f}"
        assert sum(eo) % 2 == 0, f"Invalid edge flip parity in {f}"
        assert _order(f) == 4, f"Order of {f} should be 4"

    assert _order("R U R' U'") == 6
    assert _order("L D L' D'") == 6
    assert _order("F2 B2 R2 L2 U2 D2") == 2
    assert _order("R U") == 105
    assert _order("L D") == 105
    assert _order("F B") == 4
    assert _order("R U R' U' R' F R2 U' R' U' R U R' F'") == 2
    print("All 6 cubie move tables and 18 Singmaster moves verified successfully!")
