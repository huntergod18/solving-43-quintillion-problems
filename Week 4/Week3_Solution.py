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
    """Problem 1: Convert a 54-sticker list (Week 1 format) into (cp, co, ep, eo)."""
    if len(state) != 54:
        raise ValueError(f"Expected 54 stickers, got {len(state)}")

    cp = [0] * 8
    co = [0] * 8
    for i, (f0, f1, f2) in enumerate(CORNER_FACELETS):
        cols = (state[f0], state[f1], state[f2])
        ori = -1
        for k in range(3):
            if cols[k] in ("U", "D"):
                ori = k
                break
        if ori == -1:
            raise ValueError(f"Invalid corner stickers at slot {i}: {cols}")

        ordered = (cols[ori], cols[(ori + 1) % 3], cols[(ori + 2) % 3])
        found = False
        for pid, target in enumerate(CORNER_COLORS):
            if ordered == target:
                cp[i] = pid
                co[i] = ori
                found = True
                break
        if not found:
            raise ValueError(f"Unrecognized corner piece at slot {i}: {cols}")

    ep = [0] * 12
    eo = [0] * 12
    for i, (f0, f1) in enumerate(EDGE_FACELETS):
        c0, c1 = state[f0], state[f1]
        found = False
        for pid, (t0, t1) in enumerate(EDGE_COLORS):
            if c0 == t0 and c1 == t1:
                ep[i] = pid
                eo[i] = 0
                found = True
                break
            if c0 == t1 and c1 == t0:
                ep[i] = pid
                eo[i] = 1
                found = True
                break
        if not found:
            raise ValueError(f"Unrecognized edge piece at slot {i}: {(c0, c1)}")

    return (cp, co, ep, eo)


# =============================================================================
# Problem 2: Phase 1 Coordinate Encoders & Decoders
# =============================================================================
def encode_co(co):
    """Problem 2a: Encode 8-element corner orientation list -> integer in 0..2186 (base 3)."""
    coord = 0
    for i in range(7):
        coord = coord * 3 + co[i]
    return coord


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


def encode_eo(eo):
    """Problem 2b: Encode 12-element edge orientation list -> integer in 0..2047 (base 2)."""
    coord = 0
    for i in range(11):
        coord = coord * 2 + eo[i]
    return coord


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


def encode_ud_slice(ep):
    """
    Problem 2c: Encode 12-element edge permutation -> UD-slice coordinate in 0..494.
    Slice edges are pieces 8, 9, 10, 11 (FR, FL, BL, BR).
    Solved positions {8, 9, 10, 11} map to 0.
    """
    coord = 0
    rem = 4
    for i in range(11, -1, -1):
        if ep[i] >= 8:
            rem -= 1
            if rem == 0:
                break
        else:
            coord += math.comb(i, rem - 1)
    return coord


def decode_ud_slice(coord):
    """
    Problem 2c: Decode UD-slice coordinate in 0..494 -> dummy 12-element ep list
    where the 4 slice slots contain values 8, 9, 10, 11 and others contain 0.
    """
    ep = [0] * 12
    rem = 4
    slice_piece = 8
    for i in range(11, -1, -1):
        c = math.comb(i, rem - 1)
        if coord >= c:
            coord -= c
        else:
            ep[i] = slice_piece
            slice_piece += 1
            rem -= 1
            if rem == 0:
                break
    return ep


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
    table = [[0] * 18 for _ in range(2187)]
    for c in range(2187):
        co = decode_co(c)
        for m in range(18):
            table[c][m] = encode_co(apply_co_move(co, m))
    return table


def build_eo_move():
    """Problem 3b: Return a 2048 x 18 move table for edge orientation."""
    table = [[0] * 18 for _ in range(2048)]
    for c in range(2048):
        eo = decode_eo(c)
        for m in range(18):
            table[c][m] = encode_eo(apply_eo_move(eo, m))
    return table


def build_slice_move():
    """Problem 3c: Return a 495 x 18 move table for UD-slice."""
    table = [[0] * 18 for _ in range(495)]
    for c in range(495):
        ep = decode_ud_slice(c)
        for m in range(18):
            table[c][m] = encode_ud_slice(apply_slice_move(ep, m))
    return table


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
        curr = queue.popleft()
        d = dist[curr]
        for nxt in move_table[curr]:
            if dist[nxt] == -1:
                dist[nxt] = d + 1
                queue.append(nxt)

    return dist


def build_2d_pruning_table(move_table_a, move_table_b):
    """
    Optional Bonus: Generic 2D Backwards BFS from (0, 0) using flat index `a * nb + b`.
    Works for both Phase 1 (18 moves) and Phase 2 (10 moves).
    """
    na = len(move_table_a)
    nb = len(move_table_b)
    num_moves = len(move_table_a[0])
    dist = bytearray([255]) * (na * nb)
    dist[0] = 0
    queue = deque([(0, 0)])

    while queue:
        a, b = queue.popleft()
        d = dist[a * nb + b] + 1
        row_a = move_table_a[a]
        row_b = move_table_b[b]
        for m in range(num_moves):
            na_n = row_a[m]
            nb_n = row_b[m]
            idx = na_n * nb + nb_n
            if dist[idx] == 255:
                dist[idx] = d
                queue.append((na_n, nb_n))

    return dist


def build_all_tables(use_2d=False):
    """Helper: Build and bundle all Phase 1 move and pruning tables into a dict."""
    co_move = build_co_move()
    eo_move = build_eo_move()
    slice_move = build_slice_move()
    tables = {
        "co_move": co_move,
        "eo_move": eo_move,
        "slice_move": slice_move,
        "prune_co": build_pruning_table(co_move),
        "prune_eo": build_pruning_table(eo_move),
        "prune_slice": build_pruning_table(slice_move),
    }
    if use_2d:
        tables["prune_co_slice"] = build_2d_pruning_table(co_move, slice_move)
        tables["prune_eo_slice"] = build_2d_pruning_table(eo_move, slice_move)
    return tables


# =============================================================================
# Problem 5: Admissible Heuristic & Phase 1 IDA* Solver (G0 -> G1)
# =============================================================================
def heuristic(co, eo, sl, tables):
    """
    Problem 5a: Return admissible lower bound.
    Uses 2D pruning tables if present in `tables`, otherwise 1D max.
    """
    if "prune_co_slice" in tables and "prune_eo_slice" in tables:
        h1 = tables["prune_co_slice"][co * 495 + sl]
        h2 = tables["prune_eo_slice"][eo * 495 + sl]
        return h1 if h1 >= h2 else h2
    return max(
        tables["prune_co"][co],
        tables["prune_eo"][eo],
        tables["prune_slice"][sl],
    )


def search_phase1(co, eo, sl, g, bound, path, last_face, tables):
    """Problem 5b: Recursive Phase 1 IDA* search."""
    h = heuristic(co, eo, sl, tables)
    if g + h > bound:
        return None
    if co == 0 and eo == 0 and sl == 0:
        return list(path)

    co_row = tables["co_move"][co]
    eo_row = tables["eo_move"][eo]
    sl_row = tables["slice_move"][sl]

    for m in range(18):
        face = MOVE_FACES[m]
        if face == last_face or (last_face, face) in CANONICAL_SKIP:
            continue
        path.append(MOVE_NAMES[m])
        res = search_phase1(
            co_row[m], eo_row[m], sl_row[m],
            g + 1, bound, path, face, tables
        )
        if res is not None:
            return res
        path.pop()

    return None


def solve_phase1(state, tables, max_depth=12):
    """Problem 5c: Solve Phase 1 (G0 -> G1) for a 54-sticker cube `state`."""
    _, co_arr, ep_arr, eo_arr = stickers_to_cubie(state)
    c0 = encode_co(co_arr)
    e0 = encode_eo(eo_arr)
    s0 = encode_ud_slice(ep_arr)

    bound = heuristic(c0, e0, s0, tables)
    while bound <= max_depth:
        sol = search_phase1(c0, e0, s0, 0, bound, [], None, tables)
        if sol is not None:
            return sol
        bound += 1
    return None


# =============================================================================
# Built-in Self-Checking Verification Suite
# =============================================================================
if __name__ == "__main__":
    print("=== Verifying Week 3 Solution ===")
    solved = get_solved_cube()

    # Check Problem 1: stickers_to_cubie
    assert stickers_to_cubie(solved) == SOLVED_CUBIE
    for idx, mv in enumerate(MOVE_NAMES):
        st = apply_move(solved, mv)
        assert stickers_to_cubie(st) == compose_cubie(SOLVED_CUBIE, ALL_MOVES[idx])

    rng = random.Random(42)
    for _ in range(20):
        scr_moves = [rng.choice(MOVE_NAMES) for _ in range(20)]
        st = apply_algorithm(solved, scr_moves)
        cubie = SOLVED_CUBIE
        for mv in scr_moves:
            cubie = compose_cubie(cubie, ALL_MOVES[MOVE_TO_IDX[mv]])
        assert stickers_to_cubie(st) == cubie
    print("[PASS] Problem 1: stickers_to_cubie (solved + 18 moves + 20 random scrambles)")

    # Check Problem 2: Phase 1 Encoders & Decoders
    assert encode_co([0] * 8) == 0
    assert encode_co([1, 0, 2, 0, 0, 0, 0, 0]) == 891
    assert decode_co(891) == [1, 0, 2, 0, 0, 0, 0, 0]
    for c in range(2187):
        co = decode_co(c)
        assert len(co) == 8 and sum(co) % 3 == 0 and encode_co(co) == c

    assert encode_eo([0] * 12) == 0
    for c in range(2048):
        eo = decode_eo(c)
        assert len(eo) == 12 and sum(eo) % 2 == 0 and encode_eo(eo) == c

    assert encode_ud_slice(list(range(12))) == 0
    assert encode_ud_slice([0, 1, 2, 8, 4, 5, 9, 6, 7, 10, 3, 11]) == 62
    assert encode_ud_slice([8, 9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7]) == 494
    for c in range(495):
        ep = decode_ud_slice(c)
        assert len(ep) == 12 and sum(1 for x in ep if x >= 8) == 4
        assert encode_ud_slice(ep) == c
    print("[PASS] Problem 2: encode/decode round-trips (2187 co, 2048 eo, 495 ud_slice)")

    # Check Problem 3: Explicit Move Tables
    t0 = time.perf_counter()
    tables = build_all_tables(use_2d=False)
    dt_tables = (time.perf_counter() - t0) * 1000

    co_move = tables["co_move"]
    eo_move = tables["eo_move"]
    slice_move = tables["slice_move"]

    assert len(co_move) == 2187 and all(len(row) == 18 for row in co_move)
    assert len(eo_move) == 2048 and all(len(row) == 18 for row in eo_move)
    assert len(slice_move) == 495 and all(len(row) == 18 for row in slice_move)
    assert co_move[0][MOVE_TO_IDX["U"]] == 0
    assert co_move[0][MOVE_TO_IDX["R"]] == 1494

    for mv in ["U", "U'", "U2", "D", "D'", "D2", "R2", "L2", "F2", "B2"]:
        m = MOVE_TO_IDX[mv]
        assert co_move[0][m] == 0 and eo_move[0][m] == 0 and slice_move[0][m] == 0

    for f in "URFDLB":
        m_cw, m_ccw = MOVE_TO_IDX[f], MOVE_TO_IDX[f + "'"]
        assert co_move[co_move[123][m_cw]][m_ccw] == 123
        assert eo_move[eo_move[456][m_cw]][m_ccw] == 456
        assert slice_move[slice_move[78][m_cw]][m_ccw] == 78
    print(f"[PASS] Problem 3: Move tables built & verified ({dt_tables:.1f} ms)")

    # Check Problem 4: Backwards BFS Pruning Tables
    p_co = tables["prune_co"]
    p_eo = tables["prune_eo"]
    p_sl = tables["prune_slice"]
    assert len(p_co) == 2187 and p_co[0] == 0 and -1 not in p_co and max(p_co) == 6
    assert len(p_eo) == 2048 and p_eo[0] == 0 and -1 not in p_eo and max(p_eo) == 7
    assert len(p_sl) == 495 and p_sl[0] == 0 and -1 not in p_sl and max(p_sl) == 5
    print("[PASS] Problem 4: Pruning tables verified (max depths: co=6, eo=7, slice=5)")

    # Check Problem 5: Heuristic & Phase 1 IDA* Solver
    assert heuristic(0, 0, 0, tables) == 0
    assert heuristic(1494, 0, 0, tables) == 1
    assert solve_phase1(solved, tables) == []

    g1_cube = apply_algorithm(solved, "U R2 F2 D' L2 B2 U2")
    assert solve_phase1(g1_cube, tables) == []

    sol_1 = solve_phase1(apply_move(solved, "R"), tables, max_depth=12)
    assert sol_1 is not None and len(sol_1) == 1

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
        assert sol is not None and len(sol) <= 12
        after = apply_algorithm(scrambled, sol)
        _, co2, ep2, eo2 = stickers_to_cubie(after)
        assert (encode_co(co2), encode_eo(eo2), encode_ud_slice(ep2)) == (0, 0, 0)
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
    print("\nAll Week 3 solution checks passed!")
