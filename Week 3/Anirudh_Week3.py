from collections import deque
import math

from Week1_Solution import get_solved_cube, apply_move, apply_algorithm, generate_scramble
from cubie_constants import (
    CORNER_FACELETS, CORNER_COLORS, EDGE_FACELETS, EDGE_COLORS,
    SOLVED_CUBIE, ALL_MOVES, MOVE_NAMES, MOVE_FACES, MOVE_TO_IDX,
    CANONICAL_SKIP,
)


def stickers_to_cubie(state):
    if len(state) != 54:
        raise ValueError("Cube state must contain 54 stickers")
    cp, co, ep, eo = [], [], [], []
    for slot, facelets in enumerate(CORNER_FACELETS):
        cols = tuple(state[i] for i in facelets)
        ori = next((i for i, c in enumerate(cols) if c in ("U", "D")), None)
        if ori is None:
            raise ValueError(f"Invalid corner in slot {slot}: {cols}")
        target = (cols[ori], cols[(ori + 1) % 3], cols[(ori + 2) % 3])
        try:
            piece = CORNER_COLORS.index(target)
        except ValueError:
            raise ValueError(f"Unknown corner colors in slot {slot}: {cols}")
        cp.append(piece)
        co.append(ori % 3)

    for slot, facelets in enumerate(EDGE_FACELETS):
        cols = tuple(state[i] for i in facelets)
        if cols in EDGE_COLORS:
            ep.append(EDGE_COLORS.index(cols))
            eo.append(0)
        elif cols[::-1] in EDGE_COLORS:
            ep.append(EDGE_COLORS.index(cols[::-1]))
            eo.append(1)
        else:
            raise ValueError(f"Unknown edge colors in slot {slot}: {cols}")
    return cp, co, ep, eo


def encode_co(co):
    value = 0
    for x in co[:7]:
        value = 3 * value + x
    return value


def decode_co(coord):
    co = [0] * 8
    total = 0
    for i in range(6, -1, -1):
        co[i] = coord % 3
        total += co[i]
        coord //= 3
    co[7] = (-total) % 3
    return co


def encode_eo(eo):
    value = 0
    for x in eo[:11]:
        value = 2 * value + x
    return value


def decode_eo(coord):
    eo = [0] * 12
    total = 0
    for i in range(10, -1, -1):
        eo[i] = coord % 2
        total += eo[i]
        coord //= 2
    eo[11] = total % 2
    return eo


def encode_ud_slice(ep):
    # Rank the eight non-slice edge positions using the combinatorial number system.
    rank, rem = 0, 8
    for i in range(11, -1, -1):
        if ep[i] < 8:
            rank += math.comb(i, rem)
            rem -= 1
            if rem == 0:
                break
    return rank


def decode_ud_slice(coord):
    # Unrank the eight non-slice positions; the remaining four are slice slots.
    ep = [8] * 12
    rem = 8
    for i in range(11, -1, -1):
        if rem and i >= rem - 1 and math.comb(i, rem) <= coord:
            ep[i] = 0
            coord -= math.comb(i, rem)
            rem -= 1
    return ep


def apply_co_move(co, m):
    m_cp, m_co, _, _ = ALL_MOVES[m]
    return [(co[m_cp[i]] + m_co[i]) % 3 for i in range(8)]


def apply_eo_move(eo, m):
    _, _, m_ep, m_eo = ALL_MOVES[m]
    return [(eo[m_ep[i]] + m_eo[i]) % 2 for i in range(12)]


def apply_slice_move(ep, m):
    _, _, m_ep, _ = ALL_MOVES[m]
    return [ep[m_ep[i]] for i in range(12)]


def build_co_move():
    return [[encode_co(apply_co_move(decode_co(c), m)) for m in range(18)] for c in range(2187)]


def build_eo_move():
    return [[encode_eo(apply_eo_move(decode_eo(c), m)) for m in range(18)] for c in range(2048)]


def build_slice_move():
    return [[encode_ud_slice(apply_slice_move(decode_ud_slice(c), m)) for m in range(18)] for c in range(495)]


def build_pruning_table(move_table):
    dist = [-1] * len(move_table)
    dist[0] = 0
    queue = deque([0])
    while queue:
        current = queue.popleft()
        next_dist = dist[current] + 1
        for nxt in move_table[current]:
            if dist[nxt] == -1:
                dist[nxt] = next_dist
                queue.append(nxt)
    return dist


def build_all_tables():
    co_move, eo_move, slice_move = build_co_move(), build_eo_move(), build_slice_move()
    return {
        "co_move": co_move, "eo_move": eo_move, "slice_move": slice_move,
        "prune_co": build_pruning_table(co_move),
        "prune_eo": build_pruning_table(eo_move),
        "prune_slice": build_pruning_table(slice_move),
    }


def heuristic(co, eo, sl, tables):
    return max(tables["prune_co"][co], tables["prune_eo"][eo], tables["prune_slice"][sl])


def search_phase1(co, eo, sl, g, bound, path, last_face, tables):
    h = heuristic(co, eo, sl, tables)
    if g + h > bound:
        return None
    if co == 0 and eo == 0 and sl == 0:
        return list(path)
    for m in range(18):
        face = MOVE_FACES[m]
        if face == last_face or (last_face, face) in CANONICAL_SKIP:
            continue
        nco = tables["co_move"][co][m]
        neo = tables["eo_move"][eo][m]
        nsl = tables["slice_move"][sl][m]
        path.append(MOVE_NAMES[m])
        result = search_phase1(nco, neo, nsl, g + 1, bound, path, face, tables)
        if result is not None:
            return result
        path.pop()
    return None


def solve_phase1(state, tables, max_depth=12):
    _, co, ep, eo = stickers_to_cubie(state)
    c0, e0, s0 = encode_co(co), encode_eo(eo), encode_ud_slice(ep)
    bound = heuristic(c0, e0, s0, tables)
    while bound <= max_depth:
        result = search_phase1(c0, e0, s0, 0, bound, [], None, tables)
        if result is not None:
            return result
        bound += 1
    return None


def build_2d_pruning_table(move_table_a, move_table_b):
    na, nb = len(move_table_a), len(move_table_b)
    dist = bytearray([255]) * (na * nb)
    dist[0] = 0
    queue = deque([0])
    while queue:
        flat = queue.popleft()
        a, b = divmod(flat, nb)
        nd = dist[flat] + 1
        for m in range(18):
            nxt = move_table_a[a][m] * nb + move_table_b[b][m]
            if dist[nxt] == 255:
                dist[nxt] = nd
                queue.append(nxt)
    return dist


if __name__ == "__main__":
    print("=== Verifying Week 3 Assignment ===")
    solved = get_solved_cube()
    assert stickers_to_cubie(solved) == SOLVED_CUBIE
    for idx, mv in enumerate(MOVE_NAMES):
        assert stickers_to_cubie(apply_move(solved, mv)) == __import__('cubie_constants').compose_cubie(SOLVED_CUBIE, ALL_MOVES[idx])
    print("[PASS] Problem 1")

    assert encode_co([1, 0, 2, 0, 0, 0, 0, 0]) == 891
    for c in range(2187): assert encode_co(decode_co(c)) == c
    for c in range(2048): assert encode_eo(decode_eo(c)) == c
    assert encode_ud_slice(list(range(12))) == 0
    assert encode_ud_slice([0, 1, 2, 8, 4, 5, 9, 6, 7, 10, 3, 11]) == 62
    for c in range(495): assert encode_ud_slice(decode_ud_slice(c)) == c
    print("[PASS] Problem 2")

    tables = build_all_tables()
    print("[PASS] Problem 3")
    assert max(tables['prune_co']) == 6 and max(tables['prune_eo']) == 7 and max(tables['prune_slice']) == 5
    print("[PASS] Problem 4")
    assert solve_phase1(solved, tables) == []
    for scramble in ["R U F' D L", "F R' U2 B L' D", "R U R' U' F' U F L D'", "B2 U' R F D2 L' U F' R"]:
        cube = apply_algorithm(solved, scramble)
        sol = solve_phase1(cube, tables, 12)
        assert sol is not None
        _, co, ep, eo = stickers_to_cubie(apply_algorithm(cube, sol))
        assert (encode_co(co), encode_eo(eo), encode_ud_slice(ep)) == (0, 0, 0)
    print("[PASS] Problem 5: Phase 1 solver")
    print("All Week 3 assignment checks passed!")
