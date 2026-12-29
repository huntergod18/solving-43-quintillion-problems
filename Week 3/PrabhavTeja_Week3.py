"""
Week 3 Assignment — Cubie Coordinates and Phase 1 IDA* Solver
Complete implementations for Problems 1–5.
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
# Problem 1: Convert Week 1 stickers to cubie representation
# =============================================================================

def stickers_to_cubie(state):
    """Convert a 54-sticker cube into (cp, co, ep, eo)."""
    cp = [0] * 8
    co = [0] * 8
    ep = [0] * 12
    eo = [0] * 12

    for position, facelets in enumerate(CORNER_FACELETS):
        colors = tuple(state[index] for index in facelets)

        orientation = next(
            (k for k in range(3) if colors[k] in ("U", "D")),
            None,
        )
        if orientation is None:
            raise ValueError("Invalid corner: no U/D sticker found")

        ordered_colors = (
            colors[orientation],
            colors[(orientation + 1) % 3],
            colors[(orientation + 2) % 3],
        )

        try:
            cp[position] = CORNER_COLORS.index(ordered_colors)
        except ValueError as exc:
            raise ValueError(f"Invalid corner colors: {ordered_colors}") from exc

        co[position] = orientation

    for position, facelets in enumerate(EDGE_FACELETS):
        colors = tuple(state[index] for index in facelets)

        if colors in EDGE_COLORS:
            ep[position] = EDGE_COLORS.index(colors)
            eo[position] = 0
        elif colors[::-1] in EDGE_COLORS:
            ep[position] = EDGE_COLORS.index(colors[::-1])
            eo[position] = 1
        else:
            raise ValueError(f"Invalid edge colors: {colors}")

    return cp, co, ep, eo


# =============================================================================
# Problem 2: Phase 1 coordinate encoders and decoders
# =============================================================================

def encode_co(co):
    """Encode the first seven corner orientations as a base-3 integer."""
    coordinate = 0
    for value in co[:7]:
        coordinate = coordinate * 3 + value
    return coordinate


def decode_co(coordinate):
    """Decode a corner-orientation coordinate and restore twist parity."""
    co = [0] * 8
    total = 0

    for index in range(6, -1, -1):
        co[index] = coordinate % 3
        total += co[index]
        coordinate //= 3

    co[7] = (-total) % 3
    return co


def encode_eo(eo):
    """Encode the first eleven edge orientations as a base-2 integer."""
    coordinate = 0
    for value in eo[:11]:
        coordinate = coordinate * 2 + value
    return coordinate


def decode_eo(coordinate):
    """Decode an edge-orientation coordinate and restore flip parity."""
    eo = [0] * 12
    total = 0

    for index in range(10, -1, -1):
        eo[index] = coordinate % 2
        total += eo[index]
        coordinate //= 2

    eo[11] = total % 2
    return eo


def encode_ud_slice(ep):
    """
    Rank the positions occupied by the four UD-slice edges (pieces 8..11).
    The solved positions 8, 9, 10, 11 have coordinate zero.
    """
    coordinate = 0
    remaining = 4

    for index in range(11, -1, -1):
        if ep[index] >= 8:
            remaining -= 1
        elif remaining > 0:
            coordinate += math.comb(index, remaining - 1)

    return coordinate


def decode_ud_slice(coordinate):
    """Unrank a UD-slice coordinate into a dummy edge-permutation list."""
    ep = [0] * 12
    remaining = 4

    for index in range(11, -1, -1):
        if remaining == 0:
            break

        count = math.comb(index, remaining - 1)
        if coordinate >= count:
            coordinate -= count
        else:
            ep[index] = 8
            remaining -= 1

    if remaining != 0 or coordinate != 0:
        raise ValueError("Invalid UD-slice coordinate")

    return ep


# =============================================================================
# Problem 3: Move tables
# =============================================================================

def apply_co_move(co, move_index):
    """Apply one indexed move to corner orientations."""
    move_cp, move_co, _, _ = ALL_MOVES[move_index]
    return [
        (co[move_cp[i]] + move_co[i]) % 3
        for i in range(8)
    ]


def apply_eo_move(eo, move_index):
    """Apply one indexed move to edge orientations."""
    _, _, move_ep, move_eo = ALL_MOVES[move_index]
    return [
        (eo[move_ep[i]] + move_eo[i]) % 2
        for i in range(12)
    ]


def apply_slice_move(ep, move_index):
    """Apply one indexed move to the dummy edge-permutation list."""
    _, _, move_ep, _ = ALL_MOVES[move_index]
    return [ep[move_ep[i]] for i in range(12)]


def build_co_move():
    """Build the 2187 x 18 corner-orientation move table."""
    table = [[0] * 18 for _ in range(2187)]

    for coordinate in range(2187):
        co = decode_co(coordinate)
        for move in range(18):
            table[coordinate][move] = encode_co(
                apply_co_move(co, move)
            )

    return table


def build_eo_move():
    """Build the 2048 x 18 edge-orientation move table."""
    table = [[0] * 18 for _ in range(2048)]

    for coordinate in range(2048):
        eo = decode_eo(coordinate)
        for move in range(18):
            table[coordinate][move] = encode_eo(
                apply_eo_move(eo, move)
            )

    return table


def build_slice_move():
    """Build the 495 x 18 UD-slice move table."""
    table = [[0] * 18 for _ in range(495)]

    for coordinate in range(495):
        ep = decode_ud_slice(coordinate)
        for move in range(18):
            table[coordinate][move] = encode_ud_slice(
                apply_slice_move(ep, move)
            )

    return table


# =============================================================================
# Problem 4: Backwards BFS pruning tables
# =============================================================================

def build_pruning_table(move_table):
    """Build exact distances to coordinate zero using backwards BFS."""
    size = len(move_table)
    distances = [-1] * size
    distances[0] = 0
    queue = deque([0])

    while queue:
        current = queue.popleft()

        for next_coordinate in move_table[current]:
            if distances[next_coordinate] == -1:
                distances[next_coordinate] = distances[current] + 1
                queue.append(next_coordinate)

    return distances


def build_all_tables():
    """Build and return all Phase 1 move and pruning tables."""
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
# Problem 5: Heuristic and Phase 1 IDA* solver
# =============================================================================

def heuristic(co, eo, sl, tables):
    """Return the maximum of the three admissible pruning-table estimates."""
    return max(
        tables["prune_co"][co],
        tables["prune_eo"][eo],
        tables["prune_slice"][sl],
    )


def search_phase1(co, eo, sl, g, bound, path, last_face, tables):
    """Depth-first IDA* search for a state in the Phase 1 subgroup G1."""
    estimate = heuristic(co, eo, sl, tables)

    if g + estimate > bound:
        return None

    if co == 0 and eo == 0 and sl == 0:
        return path.copy()

    for move in range(18):
        face = MOVE_FACES[move]

        if face == last_face:
            continue

        if last_face is not None and (last_face, face) in CANONICAL_SKIP:
            continue

        next_co = tables["co_move"][co][move]
        next_eo = tables["eo_move"][eo][move]
        next_sl = tables["slice_move"][sl][move]

        path.append(move)
        result = search_phase1(
            next_co,
            next_eo,
            next_sl,
            g + 1,
            bound,
            path,
            face,
            tables,
        )

        if result is not None:
            return result

        path.pop()

    return None


def solve_phase1(state, tables, max_depth=12):
    """Return a Singmaster move list that takes the cube into subgroup G1."""
    _, co, ep, eo = stickers_to_cubie(state)

    start_co = encode_co(co)
    start_eo = encode_eo(eo)
    start_slice = encode_ud_slice(ep)

    if start_co == 0 and start_eo == 0 and start_slice == 0:
        return []

    initial_bound = heuristic(
        start_co, start_eo, start_slice, tables
    )

    for bound in range(initial_bound, max_depth + 1):
        result = search_phase1(
            start_co,
            start_eo,
            start_slice,
            0,
            bound,
            [],
            None,
            tables,
        )

        if result is not None:
            return [MOVE_NAMES[index] for index in result]

    return None


# =============================================================================
# Optional bonus: 2D combined pruning table
# =============================================================================

def build_2d_pruning_table(move_table_a, move_table_b):
    """Build a combined pruning table for pairs of coordinates."""
    size_a = len(move_table_a)
    size_b = len(move_table_b)
    total = size_a * size_b

    distances = bytearray([255]) * total
    distances[0] = 0
    queue = deque([0])

    while queue:
        current = queue.popleft()
        coordinate_a, coordinate_b = divmod(current, size_b)
        next_distance = distances[current] + 1

        for move in range(18):
            next_a = move_table_a[coordinate_a][move]
            next_b = move_table_b[coordinate_b][move]
            next_index = next_a * size_b + next_b

            if distances[next_index] == 255:
                distances[next_index] = next_distance
                queue.append(next_index)

    return distances


# =============================================================================
# Built-in self-checking test suite
# =============================================================================

if __name__ == "__main__":
    print("=== Verifying Week 3 Assignment ===")
    solved = get_solved_cube()

    # Problem 1
    assert stickers_to_cubie(solved) == SOLVED_CUBIE

    for index, move_name in enumerate(MOVE_NAMES):
        sticker_state = apply_move(solved, move_name)
        expected = compose_cubie(SOLVED_CUBIE, ALL_MOVES[index])
        assert stickers_to_cubie(sticker_state) == expected, (
            f"stickers_to_cubie mismatch on move {move_name}"
        )

    rng = random.Random(42)
    for _ in range(20):
        scramble_moves = [rng.choice(MOVE_NAMES) for _ in range(20)]
        sticker_state = apply_algorithm(solved, scramble_moves)
        cubie_state = SOLVED_CUBIE

        for move_name in scramble_moves:
            cubie_state = compose_cubie(
                cubie_state,
                ALL_MOVES[MOVE_TO_IDX[move_name]],
            )

        assert stickers_to_cubie(sticker_state) == cubie_state

    print("[PASS] Problem 1: stickers_to_cubie")

    # Problem 2
    assert encode_co([0] * 8) == 0
    assert encode_co([1, 0, 2, 0, 0, 0, 0, 0]) == 891
    assert decode_co(891) == [1, 0, 2, 0, 0, 0, 0, 0]

    for coordinate in range(2187):
        co = decode_co(coordinate)
        assert len(co) == 8 and sum(co) % 3 == 0
        assert encode_co(co) == coordinate

    assert encode_eo([0] * 12) == 0

    for coordinate in range(2048):
        eo = decode_eo(coordinate)
        assert len(eo) == 12 and sum(eo) % 2 == 0
        assert encode_eo(eo) == coordinate

    assert encode_ud_slice(list(range(12))) == 0
    assert encode_ud_slice(
        [0, 1, 2, 8, 4, 5, 9, 6, 7, 10, 3, 11]
    ) == 62
    assert encode_ud_slice(
        [8, 9, 10, 11, 0, 1, 2, 3, 4, 5, 6, 7]
    ) == 494

    for coordinate in range(495):
        ep = decode_ud_slice(coordinate)
        assert len(ep) == 12
        assert sum(1 for value in ep if value >= 8) == 4
        assert encode_ud_slice(ep) == coordinate

    print("[PASS] Problem 2: coordinate encoders and decoders")

    # Problem 3
    start_time = time.perf_counter()
    tables = build_all_tables()
    table_time = (time.perf_counter() - start_time) * 1000

    co_move = tables["co_move"]
    eo_move = tables["eo_move"]
    slice_move = tables["slice_move"]

    assert len(co_move) == 2187 and all(len(row) == 18 for row in co_move)
    assert len(eo_move) == 2048 and all(len(row) == 18 for row in eo_move)
    assert len(slice_move) == 495 and all(len(row) == 18 for row in slice_move)

    assert co_move[0][MOVE_TO_IDX["U"]] == 0
    assert co_move[0][MOVE_TO_IDX["R"]] == 1494

    for move_name in ["U", "U'", "U2", "D", "D'", "D2",
                      "R2", "L2", "F2", "B2"]:
        move = MOVE_TO_IDX[move_name]
        assert co_move[0][move] == 0
        assert eo_move[0][move] == 0
        assert slice_move[0][move] == 0

    for face in "URFDLB":
        clockwise = MOVE_TO_IDX[face]
        counterclockwise = MOVE_TO_IDX[face + "'"]
        assert co_move[co_move[123][clockwise]][counterclockwise] == 123
        assert eo_move[eo_move[456][clockwise]][counterclockwise] == 456
        assert slice_move[slice_move[78][clockwise]][counterclockwise] == 78

    print(f"[PASS] Problem 3: move tables built ({table_time:.1f} ms)")

    # Problem 4
    prune_co = tables["prune_co"]
    prune_eo = tables["prune_eo"]
    prune_slice = tables["prune_slice"]

    assert len(prune_co) == 2187 and prune_co[0] == 0
    assert -1 not in prune_co and max(prune_co) == 6
    assert len(prune_eo) == 2048 and prune_eo[0] == 0
    assert -1 not in prune_eo and max(prune_eo) == 7
    assert len(prune_slice) == 495 and prune_slice[0] == 0
    assert -1 not in prune_slice and max(prune_slice) == 5

    print("[PASS] Problem 4: pruning tables verified")

    # Problem 5
    assert heuristic(0, 0, 0, tables) == 0
    assert heuristic(1494, 0, 0, tables) == 1
    assert solve_phase1(solved, tables) == []

    g1_cube = apply_algorithm(solved, "U R2 F2 D' L2 B2 U2")
    assert solve_phase1(g1_cube, tables) == []

    one_move = apply_move(solved, "R")
    one_move_solution = solve_phase1(one_move, tables, max_depth=12)
    assert one_move_solution is not None and len(one_move_solution) == 1

    test_scrambles = [
        "R U F' D L",
        "F R' U2 B L' D",
        "R U R' U' F' U F L D'",
        "B2 U' R F D2 L' U F' R",
        "R U F' D2 L B' U2 R' F D L2 B U' R2 D' F' L U B2 R",
    ]

    solve_start = time.perf_counter()
    solution_lengths = []

    for scramble in test_scrambles:
        scrambled = apply_algorithm(solved, scramble)
        solution = solve_phase1(scrambled, tables, max_depth=12)

        assert solution is not None and len(solution) <= 12, (
            f"Phase 1 failed on scramble: {scramble}"
        )

        after_solution = apply_algorithm(scrambled, solution)
        _, co_after, ep_after, eo_after = stickers_to_cubie(after_solution)

        assert (
            encode_co(co_after),
            encode_eo(eo_after),
            encode_ud_slice(ep_after),
        ) == (0, 0, 0)

        solution_lengths.append(len(solution))

    solve_time = (time.perf_counter() - solve_start) * 1000
    print(
        f"[PASS] Problem 5: IDA* solved {len(test_scrambles)} scrambles "
        f"(lengths {solution_lengths}, {solve_time:.1f} ms)"
    )

    random_scramble = generate_scramble(20)
    random_cube = apply_algorithm(solved, random_scramble)
    random_start = time.perf_counter()
    random_solution = solve_phase1(random_cube, tables, max_depth=12)
    random_time = (time.perf_counter() - random_start) * 1000

    assert random_solution is not None
    _, co_final, ep_final, eo_final = stickers_to_cubie(
        apply_algorithm(random_cube, random_solution)
    )
    assert (
        encode_co(co_final),
        encode_eo(eo_final),
        encode_ud_slice(ep_final),
    ) == (0, 0, 0)

    print(f"\nRandom 20-move scramble: {random_scramble}")
    print(
        f"Phase 1 solution ({len(random_solution)} moves in "
        f"{random_time:.1f} ms): {' '.join(random_solution)}"
    )
    print("\nAll Week 3 assignment checks passed!")
