"""
cube_constants.py — Verified 54-sticker permutation tables for a 3x3x3 Rubik's Cube.

Facelet index order:
  U (Up):    0..8
  R (Right): 9..17
  F (Front): 18..26
  D (Down):  27..35
  L (Left):  36..44
  B (Back):  45..53

Convention:
  new_state[i] = old_state[PERM[i]]
  Each PERM_* list represents a 90-degree clockwise turn of that face.
"""

SOLVED_STATE = (
    ['U'] * 9 +
    ['R'] * 9 +
    ['F'] * 9 +
    ['D'] * 9 +
    ['L'] * 9 +
    ['B'] * 9
)

# Clockwise U turn:
# U rotates CW; top rows cycle: R <- B <- L <- F <- R
PERM_U = [
    6, 3, 0,  7, 4, 1,  8, 5, 2,        # U (0..8)
    45, 46, 47, 12, 13, 14, 15, 16, 17, # R (9..17) <- B top
    9, 10, 11, 21, 22, 23, 24, 25, 26,  # F (18..26) <- R top
    27, 28, 29, 30, 31, 32, 33, 34, 35, # D (27..35)
    18, 19, 20, 39, 40, 41, 42, 43, 44, # L (36..44) <- F top
    36, 37, 38, 48, 49, 50, 51, 52, 53  # B (45..53) <- L top
]

# Clockwise R turn:
# R rotates CW; right columns cycle: U <- F <- D <- B(inverted) <- U
PERM_R = [
    0, 1, 20,  3, 4, 23,  6, 7, 26,     # U (0..8) <- F right col
    15, 12, 9, 16, 13, 10, 17, 14, 11,  # R (9..17) rotates CW
    18, 19, 29, 21, 22, 32, 24, 25, 35, # F (18..26) <- D right col
    27, 28, 51, 30, 31, 48, 33, 34, 45, # D (27..35) <- B left col (reversed)
    36, 37, 38, 39, 40, 41, 42, 43, 44, # L (36..44)
    8, 46, 47, 5, 49, 50, 2, 52, 53     # B (45..53) <- U right col (reversed)
]

# Clockwise F turn:
# F rotates CW; inner ring cycles: U bottom <- L right <- D top <- R left <- U bottom
PERM_F = [
    0, 1, 2,  3, 4, 5,  44, 41, 38,     # U (0..8) <- L right col (reversed)
    6, 10, 11, 7, 13, 14, 8, 16, 17,    # R (9..17) <- U bottom row
    24, 21, 18, 25, 22, 19, 26, 23, 20, # F (18..26) rotates CW
    15, 12, 9, 30, 31, 32, 33, 34, 35,  # D (27..35) <- R left col (reversed)
    36, 37, 27, 39, 40, 28, 42, 43, 29, # L (36..44) <- D top row
    45, 46, 47, 48, 49, 50, 51, 52, 53  # B (45..53)
]

# Clockwise D turn:
# D rotates CW; bottom rows cycle: F <- L <- B <- R <- F
PERM_D = [
    0, 1, 2,  3, 4, 5,  6, 7, 8,        # U (0..8)
    9, 10, 11, 12, 13, 14, 24, 25, 26,  # R (9..17) <- F bottom
    18, 19, 20, 21, 22, 23, 42, 43, 44, # F (18..26) <- L bottom
    33, 30, 27, 34, 31, 28, 35, 32, 29, # D (27..35) rotates CW
    36, 37, 38, 39, 40, 41, 51, 52, 53, # L (36..44) <- B bottom
    45, 46, 47, 48, 49, 50, 15, 16, 17  # B (45..53) <- R bottom
]

# Clockwise L turn:
# L rotates CW; left columns cycle: F <- U <- B(inverted) <- D <- F
PERM_L = [
    53, 1, 2,  50, 4, 5,  47, 7, 8,     # U (0..8) <- B right col (reversed)
    9, 10, 11, 12, 13, 14, 15, 16, 17,  # R (9..17)
    0, 19, 20, 3, 22, 23, 6, 25, 26,    # F (18..26) <- U left col
    18, 28, 29, 21, 31, 32, 24, 34, 35, # D (27..35) <- F left col
    42, 39, 36, 43, 40, 37, 44, 41, 38, # L (36..44) rotates CW
    45, 46, 33, 48, 49, 30, 51, 52, 27  # B (45..53) <- D left col (reversed)
]

# Clockwise B turn:
# B rotates CW; outer ring cycles: U top <- R right <- D bottom <- L left <- U top
PERM_B = [
    11, 14, 17,  3, 4, 5,  6, 7, 8,     # U (0..8) <- R right col
    9, 10, 35, 12, 13, 34, 15, 16, 33,  # R (9..17) <- D bottom row (reversed)
    18, 19, 20, 21, 22, 23, 24, 25, 26, # F (18..26)
    27, 28, 29, 30, 31, 32, 36, 39, 42, # D (27..35) <- L left col
    2, 37, 38, 1, 40, 41, 0, 43, 44,    # L (36..44) <- U top row (reversed)
    51, 48, 45, 52, 49, 46, 53, 50, 47  # B (45..53) rotates CW
]

BASE_MOVES = {
    'U': PERM_U,
    'R': PERM_R,
    'F': PERM_F,
    'D': PERM_D,
    'L': PERM_L,
    'B': PERM_B,
}

OPPOSITE_FACE = {
    'U': 'D', 'D': 'U',
    'R': 'L', 'L': 'R',
    'F': 'B', 'B': 'F',
}


if __name__ == "__main__":
    def _apply(state, move):
        perm = BASE_MOVES[move[0]]
        reps = 2 if len(move) == 2 and move[1] == '2' else (3 if len(move) == 2 else 1)
        for _ in range(reps):
            state = [state[i] for i in perm]
        return state

    def _order(alg):
        s = list(SOLVED_STATE)
        tokens = alg.split()
        for k in range(1, 200):
            for t in tokens:
                s = _apply(s, t)
            if s == SOLVED_STATE:
                return k
        return -1

    for f in BASE_MOVES:
        assert sorted(BASE_MOVES[f]) == list(range(54)), f"Invalid bijection in PERM_{f}"
        assert _order(f) == 4, f"Order of {f} should be 4"

    assert _order("R U R' U'") == 6
    assert _order("L D L' D'") == 6
    assert _order("F2 B2 R2 L2 U2 D2") == 2
    assert _order("R U") == 105
    assert _order("L D") == 105
    assert _order("F B") == 4
    assert _order("R U R' U' R' F R2 U' R' U' R U R' F'") == 2
    print("All 6 permutation tables verified successfully!")
