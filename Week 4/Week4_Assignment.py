from collections import deque
import os
import pickle
import random
import time

from Week1_Solution import (
    get_solved_cube,
    is_solved,
    apply_move,
    apply_algorithm,
    generate_scramble,
)
from cubie_constants import (
    ALL_MOVES,
    MOVE_TO_IDX,
    CANONICAL_SKIP,
)


from Week3_Solution import (
    stickers_to_cubie,
    encode_co,
    encode_eo,
    encode_ud_slice,
    build_pruning_table,
    build_all_tables as build_p1_tables,
    solve_phase1,
)

# =============================================================================
# Phase 2 Constants: Domino Subgroup G1 = <U, D, R2, L2, F2, B2> (10 Moves)
# =============================================================================
P2_MOVE_NAMES = ["U", "U'", "U2", "D", "D'", "D2", "R2", "L2", "F2", "B2"]
P2_MOVE_FACES = [m[0] for m in P2_MOVE_NAMES]
P2_MOVES = [ALL_MOVES[MOVE_TO_IDX[m]] for m in P2_MOVE_NAMES]
P2_MOVE_TO_IDX = {name: i for i, name in enumerate(P2_MOVE_NAMES)}


# =============================================================================
# Problem 1: Lehmer Permutation Encoding & Decoding (Generic for Any n)
# =============================================================================
def encode_perm(perm):
    """
    Problem 1a: Encode a permutation of 0..n-1 into its lexicographical Lehmer rank (0..n!-1).
    Solved identity [0, 1, ..., n-1] must map to 0.

    Hint (Horner's rule):
      For i in range(n), count how many j > i satisfy perm[j] < perm[i].
      Update: rank = rank * (n - i) + smaller
    """
    # TODO: Implement encode_perm
    raise NotImplementedError("Implement Problem 1a: encode_perm")


def decode_perm(rank, n):
    """
    Problem 1b: Decode Lehmer rank (0..n!-1) back into a permutation list of 0..n-1.

    Hint:
      1. Extract factoradic digits from right to left using % base and // base
         for base in range(1, n + 1).
      2. Pop each digit index from avail = list(range(n)).
    """
    # TODO: Implement decode_perm
    raise NotImplementedError("Implement Problem 1b: decode_perm")


# =============================================================================
# Problem 2: Phase 2 Explicit O(1) Move Tables (N x 10)
# =============================================================================
def build_cp_move():
    """
    Problem 2a: Return a 40320 x 10 move table for corner permutation (cp).
    For each r in range(40320) and m in range(10):
      decode_perm(r, 8) -> apply P2_MOVES[m][0] -> encode_perm(nxt)
    """
    # TODO: Implement build_cp_move
    raise NotImplementedError("Implement Problem 2a: build_cp_move")


def build_ud_ep_move():
    """
    Problem 2b: Return a 40320 x 10 move table for U/D-layer edge permutation (ep[0..7]).
    For each r in range(40320) and m in range(10):
      decode_perm(r, 8) -> apply P2_MOVES[m][2][:8] -> encode_perm(nxt)
    """
    # TODO: Implement build_ud_ep_move
    raise NotImplementedError("Implement Problem 2b: build_ud_ep_move")


def build_slice_ep_move():
    """
    Problem 2c: Return a 24 x 10 move table for E-slice edge permutation (ep[8..11] shifted by -8).
    For each r in range(24) and m in range(10):
      sp = decode_perm(r, 4)
      nxt = [sp[m_ep[i + 8] - 8] for i in range(4)]
      table[r][m] = encode_perm(nxt)
    """
    # TODO: Implement build_slice_ep_move
    raise NotImplementedError("Implement Problem 2c: build_slice_ep_move")


# =============================================================================
# Problem 3: 2D Backwards BFS Pruning Tables & Pickle Disk Caching
# =============================================================================
def build_2d_pruning_table(move_table_a, move_table_b):
    """
    Problem 3a: Generic 2D Backwards BFS from (0, 0) using flat index `a * nb + b`.
    Works for BOTH Phase 1 (18 moves) and Phase 2 (10 moves) by reading
    `num_moves = len(move_table_a[0])`.
    Returns a `bytearray` of length na * nb (initialize unvisited to 255).
    """
    # TODO: Implement build_2d_pruning_table
    raise NotImplementedError("Implement Problem 3a: build_2d_pruning_table")


def load_or_build_p2_tables(cache_path="kociemba_p2_tables.pkl"):
    """
    Problem 3b: Load Phase 2 tables from `cache_path` via pickle if the file exists.
    Otherwise build and cache a dict containing:
      - "cp_move", "ud_ep_move", "slice_ep_move"
      - "prune_cp", "prune_ud_ep", "prune_slice_ep"       (via Week 3's build_pruning_table)
      - "prune_cp_slice", "prune_ud_ep_slice"             (via build_2d_pruning_table)
    """
    # TODO: Check os.path.exists(cache_path); load with pickle.load or build & pickle.dump
    raise NotImplementedError("Implement Problem 3b: load_or_build_p2_tables")


# =============================================================================
# Problem 4: Phase 2 Admissible Heuristic & IDA* Solver (G1 -> Solved)
# =============================================================================
def heuristic_phase2(cp, ud_ep, slice_ep, p2_tables):
    """
    Problem 4a: Return admissible Phase 2 lower bound:
      max(prune_cp_slice[cp * 24 + slice_ep], prune_ud_ep_slice[ud_ep * 24 + slice_ep])
    """
    # TODO: Implement heuristic_phase2
    raise NotImplementedError("Implement Problem 4a: heuristic_phase2")


def search_phase2(cp, ud_ep, slice_ep, g, bound, path, last_face, p2_tables):
    """
    Problem 4b: Recursive Phase 2 IDA* search over the 10 moves in P2_MOVE_NAMES.
      - Prune if g + heuristic_phase2(cp, ud_ep, slice_ep, p2_tables) > bound.
      - Return list(path) if cp == 0 and ud_ep == 0 and slice_ep == 0.
      - Skip same face and CANONICAL_SKIP pairs, transition via O(1) move tables,
        and backtrack using path.append / path.pop.
    """
    # TODO: Implement search_phase2
    raise NotImplementedError("Implement Problem 4b: search_phase2")


def solve_phase2(g1_state, p2_tables, max_depth=18):
    """
    Problem 4c: Solve Phase 2 (G1 -> Solved) for a 54-sticker cube already in G1.
      - Extract (cp_arr, co_arr, ep_arr, eo_arr) via stickers_to_cubie(g1_state).
      - Verify cube is in G1: co=0, eo=0, ud_slice=0 (raise ValueError otherwise).
      - Compute starting (cp, ud_ep, slice_ep) using encode_perm:
          cp       = encode_perm(cp_arr)
          ud_ep    = encode_perm(ep_arr[:8])
          slice_ep = encode_perm([e - 8 for e in ep_arr[8:]])
      - Run IDA* from bound = heuristic_phase2(...) up to max_depth.
    """
    # TODO: Implement solve_phase2
    raise NotImplementedError("Implement Problem 4c: solve_phase2")


# =============================================================================
# Problem 5: Move Simplification & Full Two-Phase Kociemba Solver
# =============================================================================
def simplify_moves(moves):
    """
    Problem 5a: Simplify adjacent same-face moves (e.g., at the M1 + M2 boundary).
      Examples:
        ["R", "U", "U'", "F"] -> ["R", "F"]
        ["R", "U", "U", "F"]  -> ["R", "U2", "F"]
        ["U2", "U'"]          -> ["U"]

    Hint: Convert modifier to quarter turns ("" -> 1, "2" -> 2, "'" -> 3),
    add mod 4 when stack top has the same face, and pop if total == 0.
    """
    # TODO: Implement simplify_moves
    raise NotImplementedError("Implement Problem 5a: simplify_moves")


def solve_kociemba(state, p1_tables, p2_tables, max_p1_depth=12, max_p2_depth=18):
    """
    Problem 5b: Full Two-Phase Kociemba Solver!
      1. If is_solved(state), return [].
      2. Run Phase 1: m1 = solve_phase1(state, p1_tables, max_depth=max_p1_depth).
      3. Apply m1 to `state` to obtain `g1_state`.
      4. Run Phase 2: m2 = solve_phase2(g1_state, p2_tables, max_depth=max_p2_depth).
      5. Return simplify_moves(m1 + m2).
    """
    # TODO: Implement solve_kociemba
    raise NotImplementedError("Implement Problem 5b: solve_kociemba")


# =============================================================================
# Built-in Self-Checking Test Suite (Runs Automatically via `python3 Week4_Assignment.py`)
# =============================================================================
if __name__ == "__main__":
    print("=== Verifying Week 4 Final Assignment (Full Kociemba Solver) ===")
    solved = get_solved_cube()

    # -------------------------------------------------------------------------
    # Check Problem 1: Lehmer Encode / Decode
    # -------------------------------------------------------------------------
    assert encode_perm([0, 1, 2, 3]) == 0, "Identity [0,1,2,3] must encode to 0"
    assert encode_perm([2, 0, 3, 1]) == 13, "Worked slide example [2,0,3,1] must encode to 13"
    assert decode_perm(13, 4) == [2, 0, 3, 1], "decode_perm(13, 4) must return [2,0,3,1]"
    assert encode_perm([3, 2, 1, 0]) == 23, "Max n=4 permutation must encode to 23"

    for r in range(24):
        p = decode_perm(r, 4)
        assert sorted(p) == [0, 1, 2, 3] and encode_perm(p) == r, f"n=4 round-trip failed for {r}"

    assert encode_perm(list(range(8))) == 0, "Identity 0..7 must encode to 0"
    assert encode_perm(list(range(7, -1, -1))) == 40319, "Max n=8 permutation must encode to 40319"
    for r in range(0, 40320, 31):
        p = decode_perm(r, 8)
        assert sorted(p) == list(range(8)) and encode_perm(p) == r, f"n=8 round-trip failed for {r}"
    print("[PASS] Problem 1: Lehmer encode_perm / decode_perm (n=4 exhaustive + n=8 sampled)")

    # -------------------------------------------------------------------------
    # Check Problems 2 & 3: Phase 2 Move Tables, 1D/2D Pruning Tables & Pickle Cache
    # -------------------------------------------------------------------------
    cache_file = "kociemba_p2_tables.pkl"
    t0 = time.perf_counter()
    p2_tables = load_or_build_p2_tables(cache_file)
    dt_p2 = (time.perf_counter() - t0) * 1000
    assert os.path.exists(cache_file), f"Expected pickle cache file `{cache_file}` to be saved!"

    # Verify reload from cache is fast and identical
    t_reload = time.perf_counter()
    p2_reloaded = load_or_build_p2_tables(cache_file)
    dt_reload = (time.perf_counter() - t_reload) * 1000
    assert p2_reloaded["prune_cp_slice"] == p2_tables["prune_cp_slice"], "Pickle reload mismatch!"

    cp_move = p2_tables["cp_move"]
    ud_ep_move = p2_tables["ud_ep_move"]
    slice_ep_move = p2_tables["slice_ep_move"]

    assert len(cp_move) == 40320 and all(len(row) == 10 for row in cp_move), "Bad cp_move shape"
    assert len(ud_ep_move) == 40320 and all(len(row) == 10 for row in ud_ep_move), "Bad ud_ep_move shape"
    assert len(slice_ep_move) == 24 and all(len(row) == 10 for row in slice_ep_move), "Bad slice_ep_move shape"

    # Self-inverse checks for half turns (R2, L2, F2, B2, U2, D2) and U <-> U'
    for mv in ["U2", "D2", "R2", "L2", "F2", "B2"]:
        m = P2_MOVE_TO_IDX[mv]
        assert cp_move[cp_move[1234][m]][m] == 1234, f"cp_move not involutive for {mv}"
        assert ud_ep_move[ud_ep_move[5678][m]][m] == 5678, f"ud_ep_move not involutive for {mv}"
        assert slice_ep_move[slice_ep_move[13][m]][m] == 13, f"slice_ep_move not involutive for {mv}"
    assert cp_move[cp_move[999][P2_MOVE_TO_IDX["U"]]][P2_MOVE_TO_IDX["U'"]] == 999
    print(f"[PASS] Problem 2: Phase 2 move tables verified (init: {dt_p2:.1f} ms | pickle reload: {dt_reload:.1f} ms)")

    # Verify exact pruning table max depths
    assert max(p2_tables["prune_cp"]) == 13 and -1 not in p2_tables["prune_cp"]
    assert max(p2_tables["prune_ud_ep"]) == 8 and -1 not in p2_tables["prune_ud_ep"]
    assert max(p2_tables["prune_slice_ep"]) == 4 and -1 not in p2_tables["prune_slice_ep"]

    p_cp_sl = p2_tables["prune_cp_slice"]
    p_ud_sl = p2_tables["prune_ud_ep_slice"]
    assert len(p_cp_sl) == 40320 * 24 and p_cp_sl[0] == 0 and max(p_cp_sl) == 14 and 255 not in p_cp_sl
    assert len(p_ud_sl) == 40320 * 24 and p_ud_sl[0] == 0 and max(p_ud_sl) == 12 and 255 not in p_ud_sl
    print("[PASS] Problem 3: 1D (13/8/4) & 2D (14/12) pruning tables + pickle caching verified")

    # -------------------------------------------------------------------------
    # Check Problem 4: Phase 2 IDA* Solver (G1 -> Solved)
    # -------------------------------------------------------------------------
    assert heuristic_phase2(0, 0, 0, p2_tables) == 0, "Solved heuristic_phase2 must be 0"
    assert solve_phase2(solved, p2_tables) == [], "Solved cube must return [] in Phase 2"

    rng = random.Random(2026)
    t_p2_solve = time.perf_counter()
    p2_lens = []
    for _ in range(5):
        g1_alg = [rng.choice(P2_MOVE_NAMES) for _ in range(20)]
        g1_cube = apply_algorithm(solved, g1_alg)
        m2 = solve_phase2(g1_cube, p2_tables, max_depth=18)
        assert m2 is not None and len(m2) <= 18, f"Phase 2 failed on G1 scramble {g1_alg}"
        assert all(mv in P2_MOVE_TO_IDX for mv in m2), "Phase 2 used a non-G1 move!"
        assert is_solved(apply_algorithm(g1_cube, m2)), "Phase 2 solution did not solve cube!"
        p2_lens.append(len(m2))
    dt_p2_solve = (time.perf_counter() - t_p2_solve) * 1000
    print(f"[PASS] Problem 4: Phase 2 IDA* solved 5 random G1 cubes (lengths {p2_lens}, total {dt_p2_solve:.1f} ms)")

    # -------------------------------------------------------------------------
    # Check Problem 5: Move Simplification & Full End-to-End Kociemba Solver
    # -------------------------------------------------------------------------
    assert simplify_moves(["R", "U", "U'", "F"]) == ["R", "F"]
    assert simplify_moves(["R", "U", "U", "F"]) == ["R", "U2", "F"]
    assert simplify_moves(["U2", "U'", "R", "R'", "D", "D2"]) == ["U", "D'"]

    p1_tables = build_p1_tables()
    assert solve_kociemba(solved, p1_tables, p2_tables) == [], "Solved cube must return []"

    wca_scrambles = [
        "R U F' D L",
        "R U R' U' R' F R2 U' R' U' R U R' F'",
        "R U F' D2 L B' U2 R' F D L2 B U' R2 D' F' L U B2 R",
        generate_scramble(20),
    ]
    print("\n--- Full End-to-End Kociemba Benchmark ---")
    for idx, scr in enumerate(wca_scrambles, 1):
        scrambled = apply_algorithm(solved, scr)
        ts = time.perf_counter()
        full_sol = solve_kociemba(scrambled, p1_tables, p2_tables)
        dt = (time.perf_counter() - ts) * 1000
        assert full_sol is not None, f"solve_kociemba returned None on scramble #{idx}"
        assert is_solved(apply_algorithm(scrambled, full_sol)), f"Full solution failed on scramble #{idx}!"
        print(f"Scramble #{idx} -> Solved in {len(full_sol):2d} moves ({dt:7.1f} ms): {' '.join(full_sol)}")

    print("\n[PASS] Problem 5: Full Two-Phase Kociemba Solver verified!")
    print("\nCONGRATULATIONS! You have your own solver now :)")
