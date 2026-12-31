"""
Instructions:
  Complete all `# TODO` sections (Problems 1 through 5), then run:
      python3 Week3_Assignment.py
  The built-in test suite at the bottom will automatically verify every function!
"""

from collections import deque
import math
import random
import time

from Week1_Solution import (
    get_solved_cube,
    apply_move,
    apply_algorithm,
    generate_scramble,
)
from cubie_constants import (
    CORNER_FACELETS,
    CORNER_COLORS,
    EDGE_FACELETS,
    EDGE_COLORS,
    SOLVED_CUBIE,
    ALL_MOVES,
    MOVE_NAMES,
    MOVE_FACES,
    MOVE_TO_IDX,
    CANONICAL_SKIP,
    compose_cubie,
)


# =============================================================================
# Problem 1: Bridge Week 1 Stickers -> Week 3 Cubies
# =============================================================================
def stickers_to_cubie(state):
    """
    Problem 1: Convert a 54-sticker list (Week 1 format) into (cp, co, ep, eo).

    Hints:
      - Corners (0..7): Read (state[f0], state[f1], state[f2]) for each slot in
        CORNER_FACELETS. Find `ori` in (0, 1, 2) where the sticker is 'U' or 'D'.
        Match (cols[ori], cols[(ori+1)%3], cols[(ori+2)%3]) against CORNER_COLORS.
      - Edges (0..11): Read (state[f0], state[f1]) for each slot in EDGE_FACELETS.
        Match against EDGE_COLORS: ori=0 if (c0, c1) == (t0, t1), ori=1 if swapped.
    """

def stickers_to_cubie(state):


    cp = [0] * 8
    co = [0] * 8

    ep = [0] * 12
    eo = [0] * 12

    for i in range(8):

        facelets = CORNER_FACELETS[i]
        cols = tuple(state[f] for f in facelets)


        ori = next(
            k for k in range(3)
                if cols[k] in ('U', 'D')
        )

        co[i] = ori


        piece = (
            cols[ori],
            cols[(ori + 1) % 3],
            cols[(ori + 2) % 3]
        )

        cp[i] = CORNER_COLORS.index(piece)


    for i in range(12):


        facelets = EDGE_FACELETS[i]
        cols = tuple(state[f] for f in facelets)


        for j, target in enumerate(EDGE_COLORS):

            if cols == target:
                ep[i] = j
                eo[i] = 0
                break

            elif cols == target[::-1]:
                ep[i] = j
                eo[i] = 1
                break

    return cp, co, ep, eo

    # TODO: Implement stickers_to_cubie
    raise NotImplementedError("Implement Problem 1: stickers_to_cubie")



# =============================================================================
# Problem 2: Phase 1 Coordinate Encoders & Decoders
# =============================================================================
def encode_co(co):
    """Problem 2a: Encode 8-element corner orientation list -> integer in 0..2186 (base 3)."""
    coord = 0

    for i in range(7):
        coord = coord * 3 + co[i]

    return coord

    # TODO: Encode first 7 elements of co in base 3
    raise NotImplementedError("Implement Problem 2a: encode_co")



def decode_co(coord):
    """Problem 2a: Decode integer in 0..2186 -> 8-element corner orientation list (with mod-3 parity)."""

    co = [0] * 8
    total = 0

    for i in range(6, -1, -1):

        co[i] = coord % 3
        total += co[i]

        coord //= 3

    co[7] = (-total) % 3

    return co

    # TODO: Recover co[6..0] via % 3 and // 3, then set co[7] = (-total) % 3
    raise NotImplementedError("Implement Problem 2a: decode_co")


def encode_eo(eo):
    """Problem 2b: Encode 12-element edge orientation list -> integer in 0..2047 (base 2)."""

    coord = 0

    for i in range(11):
        coord = coord * 2 + eo[i]

    return coord

    # TODO: Encode first 11 elements of eo in base 2
    raise NotImplementedError("Implement Problem 2b: encode_eo")


def decode_eo(coord):
    """Problem 2b: Decode integer in 0..2047 -> 12-element edge orientation list (with mod-2 parity)."""

    eo = [0] * 12
    total = 0


    for i in range(10, -1, -1):

        eo[i] = coord % 2
        total += eo[i]

        coord //= 2


    eo[11] = total % 2

    return eo

    # TODO: Recover eo[10..0] via % 2 and // 2, then set eo[11] = total % 2
    raise NotImplementedError("Implement Problem 2b: decode_eo")


def encode_ud_slice(ep):
    """
    Problem 2c: Encode 12-element edge permutation -> UD-slice coordinate in 0..494.
    Slice edges are pieces 8, 9, 10, 11 (FR, FL, BL, BR).
    Solved positions {8, 9, 10, 11} must map to 0.
    """

    coord = 0
    rem = 1

    for i in range(12):

        if ep[i] < 8:

            coord += math.comb(i, rem)
            rem += 1

    return coord

    # TODO: Scan i from 11 down to 0 using math.comb(i, rem - 1)
    raise NotImplementedError("Implement Problem 2c: encode_ud_slice")


def decode_ud_slice(coord):
    """
    Problem 2c: Decode UD-slice coordinate in 0..494 -> dummy 12-element ep list
    where the 4 slice slots contain values >= 8 (e.g., 8, 9, 10, 11) and others contain 0.
    """


    ep = [8] * 12

    rem = 8

    for i in range(11, -1, -1):

        if rem > 0:

            value = math.comb(i, rem)

            if coord >= value:

                ep[i] = 0
                coord -= value
                rem -= 1

    return ep

    # TODO: Inverse combinatorial unranking using math.comb(i, rem - 1)
    raise NotImplementedError("Implement Problem 2c: decode_ud_slice")


# =============================================================================
# Problem 3: Explicit O(1) Move Tables (Decode -> Apply -> Encode)
# =============================================================================
def apply_co_move(co, m):
    """Helper: Apply move index m (0..17) to an 8-element co array."""
    m_cp, m_co, _, _ = ALL_MOVES[m]
    return [(co[m_cp[i]] + m_co[i]) % 3 for i in range(8)]


def apply_eo_move(eo, m):
    """Helper: Apply move index m (0..17) to a 12-element eo array."""
    _, _, m_ep, m_eo = ALL_MOVES[m]
    return [(eo[m_ep[i]] + m_eo[i]) % 2 for i in range(12)]


def apply_slice_move(ep, m):
    """Helper: Apply move index m (0..17) to a 12-element ep array."""
    _, _, m_ep, _ = ALL_MOVES[m]
    return [ep[m_ep[i]] for i in range(12)]


def build_co_move():
    """Problem 3a: Return a 2187 x 18 move table for corner orientation."""
    table = []

    for c in range(2187):

        co = decode_co(c)

        row = []

        for m in range(18):

            nxt = apply_co_move(co, m)

            row.append(encode_co(nxt))

        table.append(row)

    return table

    # TODO: Decode c -> apply_co_move(co, m) -> encode_co(nxt)
    raise NotImplementedError("Implement Problem 3a: build_co_move")


def build_eo_move():
    """Problem 3b: Return a 2048 x 18 move table for edge orientation."""

    table = []

    for c in range(2048):

        eo = decode_eo(c)

        row = []

        for m in range(18):

            nxt = apply_eo_move(eo, m)

            row.append(encode_eo(nxt))

        table.append(row)

    return table

    # TODO: Decode c -> apply_eo_move(eo, m) -> encode_eo(nxt)
    raise NotImplementedError("Implement Problem 3b: build_eo_move")


def build_slice_move():
    """Problem 3c: Return a 495 x 18 move table for UD-slice."""

    table = []

    for c in range(495):

        ep = decode_ud_slice(c)

        row = []

        for m in range(18):

            nxt = apply_slice_move(ep, m)

            row.append(encode_ud_slice(nxt))

        table.append(row)

    return table

    # TODO: Decode c -> apply_slice_move(ep, m) -> encode_ud_slice(nxt)
    raise NotImplementedError("Implement Problem 3c: build_slice_move")


# =============================================================================
# Problem 4: Backwards BFS Pruning Tables (Pattern Databases)
# =============================================================================
def build_pruning_table(move_table):
    """
    Problem 4: Generic Backwards BFS from coordinate 0 on `move_table`.
    Returns list `dist` of length len(move_table) where dist[c] is the exact
    minimum number of moves needed to bring coordinate c to 0.
    """

    n = len(move_table)

    dist = [-1] * n

    dist[0] = 0

    queue = deque([0])

    while queue:
        c = queue.popleft()

        for m in range(18):

            nxt = move_table[c][m]

            if dist[nxt] == -1:

                dist[nxt] = dist[c] + 1

                queue.append(nxt)

    return dist

    # TODO: Initialize dist = [-1] * n, dist[0] = 0, queue = deque([0]), run BFS
    raise NotImplementedError("Implement Problem 4: build_pruning_table")


def build_all_tables():
    """Helper: Build and bundle all 6 Phase 1 move and pruning tables into a dict."""
    co_move = build_co_move()
    eo_move = build_eo_move()
    slice_move = build_slice_move()
    return {
        "co_move": co_move,
        "eo_move": eo_move,
        "slice_move": slice_move,
        "prune_co": build_pruning_table(co_move),
        "prune_eo": build_pruning_table(eo_move),
        "prune_slice": build_pruning_table(slice_move),
    }


# =============================================================================
# Problem 5: Admissible Heuristic & Phase 1 IDA* Solver (G0 -> G1)
# =============================================================================
def heuristic(co, eo, sl, tables):
    """Problem 5a: Return admissible lower bound max(prune_co[co], prune_eo[eo], prune_slice[sl])."""

    return max(
        tables["prune_co"][co],
        tables["prune_eo"][eo],
        tables["prune_slice"][sl]
    )

    # TODO: Return max of the three 1D pruning table lookups
    raise NotImplementedError("Implement Problem 5a: heuristic")


def search_phase1(co, eo, sl, g, bound, path, last_face, tables):
    """
    Problem 5b: Recursive Phase 1 IDA* search.
      - Prune immediately if g + heuristic(co, eo, sl, tables) > bound.
      - Return list(path) if co == 0 and eo == 0 and sl == 0.
      - Loop m in range(18), skip same face and CANONICAL_SKIP pairs,
        transition via O(1) move tables, and backtrack with path.append / path.pop.
    """

    h = heuristic(co, eo, sl, tables)

    if g + h > bound:
        return None

    if co == 0 and eo == 0 and sl == 0:
        return list(path)

    for m in range(18):

        face = MOVE_FACES[m]

        if face == last_face:
            continue

        if last_face is not None:
            if (last_face, face) in CANONICAL_SKIP:
                continue

        nxt_co = tables["co_move"][co][m]
        nxt_eo = tables["eo_move"][eo][m]
        nxt_sl = tables["slice_move"][sl][m]

        path.append(MOVE_NAMES[m])

        result = search_phase1(
            nxt_co,
            nxt_eo,
            nxt_sl,
            g + 1,
            bound,
            path,
            face,
            tables
        )

        if result is not None:
            return result

        path.pop()

    return None

    # TODO: Implement search_phase1
    raise NotImplementedError("Implement Problem 5b: search_phase1")


def solve_phase1(state, tables, max_depth=12):
    """
    Problem 5c: Solve Phase 1 (G0 -> G1) for a 54-sticker cube `state`.
      - Convert `state` to starting (co, eo, sl) using stickers_to_cubie + encoders.
      - Start bound = heuristic(c0, e0, s0, tables) and increment up to max_depth.
      - Return the move list (list of Singmaster strings) or None if unsolved.
    """

    cp, co, ep, eo = stickers_to_cubie(state)

    c0 = encode_co(co)
    e0 = encode_eo(eo)
    s0 = encode_ud_slice(ep)

    start_bound = heuristic(c0, e0, s0, tables)

    for bound in range(start_bound, max_depth + 1):

        path = []

        result = search_phase1(
            c0,
            e0,
            s0,
            0,
            bound,
            path,
            None,
            tables
        )

        if result is not None:
            return result

    return None

    # TODO: Implement solve_phase1
    raise NotImplementedError("Implement Problem 5c: solve_phase1")


# =============================================================================
# Optional Bonus: 2D Combined Pruning Table (~360x Faster on Hard Scrambles!)
# =============================================================================
def build_2d_pruning_table(move_table_a, move_table_b):
    """
    Optional Bonus: Pair two coordinates via flat index `a * len(move_table_b) + b`
    and run Backwards BFS from (0, 0) using bytearray([255]) * (na * nb).
    """
    # Optional TODO: Implement 2D pruning table and plug into build_all_tables & heuristic
    raise NotImplementedError("Optional Bonus: build_2d_pruning_table")


# =============================================================================
# Built-in Self-Checking Test Suite (Runs Automatically via `python3 Week3_Assignment.py`)
# =============================================================================
if __name__ == "__main__":
    print("=== Verifying Week 3 Assignment ===")
    solved = get_solved_cube()

    # -------------------------------------------------------------------------
    # Check Problem 1: stickers_to_cubie
    # -------------------------------------------------------------------------
    assert stickers_to_cubie(solved) == SOLVED_CUBIE, "Solved cube failed stickers_to_cubie!"
    for idx, mv in enumerate(MOVE_NAMES):
        st = apply_move(solved, mv)
        expected = compose_cubie(SOLVED_CUBIE, ALL_MOVES[idx])
        assert stickers_to_cubie(st) == expected, f"stickers_to_cubie mismatch on move {mv}"

    rng = random.Random(42)
    for _ in range(20):
        scr_moves = [rng.choice(MOVE_NAMES) for _ in range(20)]
        st = apply_algorithm(solved, scr_moves)
        cubie = SOLVED_CUBIE
        for mv in scr_moves:
            cubie = compose_cubie(cubie, ALL_MOVES[MOVE_TO_IDX[mv]])
        assert stickers_to_cubie(st) == cubie, "stickers_to_cubie mismatch on 20-move scramble!"
    print("[PASS] Problem 1: stickers_to_cubie (solved + 18 moves + 20 random scrambles)")

    # -------------------------------------------------------------------------
    # Check Problem 2: Phase 1 Encoders & Decoders (Exhaustive Round-Trips)
    # -------------------------------------------------------------------------
    assert encode_co([0] * 8) == 0, "Solved co must encode to 0"
    assert encode_co([1, 0, 2, 0, 0, 0, 0, 0]) == 891, "encode_co failed worked base-3 example"
    assert decode_co(891) == [1, 0, 2, 0, 0, 0, 0, 0], "decode_co(891) failed worked example"
    for c in range(2187):
        co = decode_co(c)
        assert len(co) == 8 and sum(co) % 3 == 0, f"Invalid co parity for {c}: {co}"
        assert encode_co(co) == c, f"encode_co(decode_co({c})) != {c}"

    assert encode_eo([0] * 12) == 0, "Solved eo must encode to 0"
    for c in range(2048):
        eo = decode_eo(c)
        assert len(eo) == 12 and sum(eo) % 2 == 0, f"Invalid eo parity for {c}: {eo}"
        assert encode_eo(eo) == c, f"encode_eo(decode_eo({c})) != {c}"

    assert encode_ud_slice(list(range(12))) == 0, "Solved ud_slice must encode to 0"
    assert encode_ud_slice([0, 1, 2, 8, 4, 5, 9, 6, 7, 10, 3, 11]) == 62, (
        "encode_ud_slice failed worked example (expected 62)"
    )
    assert encode_ud_slice([8, 9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7]) == 494, (
        "encode_ud_slice failed max-rank example (expected 494)"
    )
    for c in range(495):
        ep = decode_ud_slice(c)
        assert len(ep) == 12 and sum(1 for x in ep if x >= 8) == 4, (
            f"decode_ud_slice({c}) must place exactly 4 slice edges (>= 8)"
        )
        assert encode_ud_slice(ep) == c, f"encode_ud_slice(decode_ud_slice({c})) != {c}"
    print("[PASS] Problem 2: encode/decode round-trips (2187 co, 2048 eo, 495 ud_slice)")

    # -------------------------------------------------------------------------
    # Check Problem 3: Explicit Move Tables
    # -------------------------------------------------------------------------
    t0 = time.perf_counter()
    tables = build_all_tables()
    dt_tables = (time.perf_counter() - t0) * 1000

    co_move = tables["co_move"]
    eo_move = tables["eo_move"]
    slice_move = tables["slice_move"]

    assert len(co_move) == 2187 and all(len(row) == 18 for row in co_move), "Bad co_move shape"
    assert len(eo_move) == 2048 and all(len(row) == 18 for row in eo_move), "Bad eo_move shape"
    assert len(slice_move) == 495 and all(len(row) == 18 for row in slice_move), "Bad slice_move shape"

    # Concrete slide trace checks
    assert co_move[0][MOVE_TO_IDX["U"]] == 0, "co_move[0][U] must be 0"
    assert co_move[0][MOVE_TO_IDX["R"]] == 1494, "co_move[0][R] must be 1494"

    # G1 closure check: <U, D, R2, L2, F2, B2> must preserve (0, 0, 0)
    for mv in ["U", "U'", "U2", "D", "D'", "D2", "R2", "L2", "F2", "B2"]:
        m = MOVE_TO_IDX[mv]
        assert co_move[0][m] == 0, f"G1 move {mv} broke co=0"
        assert eo_move[0][m] == 0, f"G1 move {mv} broke eo=0"
        assert slice_move[0][m] == 0, f"G1 move {mv} broke ud_slice=0"

    # Invertibility check: move followed by inverse must return to start
    for f in "URFDLB":
        m_cw, m_ccw = MOVE_TO_IDX[f], MOVE_TO_IDX[f + "'"]
        assert co_move[co_move[123][m_cw]][m_ccw] == 123
        assert eo_move[eo_move[456][m_cw]][m_ccw] == 456
        assert slice_move[slice_move[78][m_cw]][m_ccw] == 78
    print(f"[PASS] Problem 3: Move tables built & verified ({dt_tables:.1f} ms)")

    # -------------------------------------------------------------------------
    # Check Problem 4: Backwards BFS Pruning Tables
    # -------------------------------------------------------------------------
    p_co = tables["prune_co"]
    p_eo = tables["prune_eo"]
    p_sl = tables["prune_slice"]

    assert len(p_co) == 2187 and p_co[0] == 0 and -1 not in p_co and max(p_co) == 6, (
        "prune_co must cover all 2187 states with max depth 6"
    )
    assert len(p_eo) == 2048 and p_eo[0] == 0 and -1 not in p_eo and max(p_eo) == 7, (
        "prune_eo must cover all 2048 states with max depth 7"
    )
    assert len(p_sl) == 495 and p_sl[0] == 0 and -1 not in p_sl and max(p_sl) == 5, (
        "prune_slice must cover all 495 states with max depth 5"
    )
    print("[PASS] Problem 4: Pruning tables verified (max depths: co=6, eo=7, slice=5)")

    # -------------------------------------------------------------------------
    # Check Problem 5: Heuristic & Phase 1 IDA* Solver
    # -------------------------------------------------------------------------
    assert heuristic(0, 0, 0, tables) == 0, "heuristic(0, 0, 0) must be 0"
    assert heuristic(1494, 0, 0, tables) == 1, "Single R turn from solved must have heuristic 1"

    assert solve_phase1(solved, tables) == [], "Solved cube must return []"

    g1_cube = apply_algorithm(solved, "U R2 F2 D' L2 B2 U2")
    assert solve_phase1(g1_cube, tables) == [], "Cube already in G1 must return []"

    one_move = apply_move(solved, "R")
    sol_1 = solve_phase1(one_move, tables, max_depth=12)
    assert sol_1 is not None and len(sol_1) == 1, f"Single move R should solve in 1 move, got {sol_1}"

    test_scrambles = [
        "R U F' D L",
        "F R' U2 B L' D",
        "R U R' U' F' U F L D'",
        "B2 U' R F D2 L' U F' R",
        "R U F' D2 L B' U2 R' F D L2 B U' R2 D' F' L U B2 R",
    ]
    t1 = time.perf_counter()
    lengths = []
    for scr in test_scrambles:
        scrambled = apply_algorithm(solved, scr)
        sol = solve_phase1(scrambled, tables, max_depth=12)
        assert sol is not None and len(sol) <= 12, f"Phase 1 failed on scramble: {scr}"
        after = apply_algorithm(scrambled, sol)
        _, co2, ep2, eo2 = stickers_to_cubie(after)
        assert (encode_co(co2), encode_eo(eo2), encode_ud_slice(ep2)) == (0, 0, 0), (
            f"Solution {sol} did not bring cube into G1!"
        )
        lengths.append(len(sol))
    dt_solve = (time.perf_counter() - t1) * 1000
    print(
        f"[PASS] Problem 5: Phase 1 IDA* solved {len(test_scrambles)} test scrambles "
        f"(lengths {lengths}, total {dt_solve:.1f} ms)"
    )

    # Extra live demo on one fresh random 20-move scramble
    rand_scr = generate_scramble(20)
    rand_cube = apply_algorithm(solved, rand_scr)
    t2 = time.perf_counter()
    rand_sol = solve_phase1(rand_cube, tables, max_depth=12)
    dt_rand = (time.perf_counter() - t2) * 1000
    assert rand_sol is not None
    _, co3, ep3, eo3 = stickers_to_cubie(apply_algorithm(rand_cube, rand_sol))
    assert (encode_co(co3), encode_eo(eo3), encode_ud_slice(ep3)) == (0, 0, 0)
    print(f"\nRandom 20-move scramble: {rand_scr}")
    print(f"Phase 1 solution ({len(rand_sol)} moves in {dt_rand:.1f} ms): {' '.join(rand_sol)}")
    print("\nAll Week 3 assignment checks passed!")
