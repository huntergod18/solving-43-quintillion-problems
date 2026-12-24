from collections import deque
import time
from Week1_Solution import (
    get_solved_cube,
    apply_move,
    apply_algorithm,
    is_solved,
    generate_scramble,
)

ALL_MOVES = [f + m for f in "URFDLB" for m in ("", "'", "2")]
CANONICAL_SKIP = {("U", "D"), ("R", "L"), ("F", "B")}


def get_valid_moves(last_move=None):
    """Problem 1: Return pruned moves avoiding same-face repeats and non-canonical opposite faces."""
    if last_move is None:
        return list(ALL_MOVES)

    last_face = last_move[0]
    valid = []
    for move in ALL_MOVES:
        face = move[0]
        # Rule 1: Skip turning the exact same face twice in a row (e.g., R after R')
        if face == last_face:
            continue
        # Rule 2: Enforce canonical order for opposite faces (skip D after U, L after R, B after F)
        if (last_face, face) in CANONICAL_SKIP:
            continue
        valid.append(move)
    return valid


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""
    if is_solved(start_state):
        return []

    queue = deque([(start_state, [])])
    visited = {tuple(start_state)}

    while queue:
        state, path = queue.popleft()
        if len(path) >= max_depth:
            continue

        last_move = path[-1] if path else None
        for move in get_valid_moves(last_move):
            nxt = apply_move(state, move)
            new_path = path + [move]

            if is_solved(nxt):
                return new_path

            key = tuple(nxt)
            if key not in visited:
                visited.add(key)
                queue.append((nxt, new_path))

    return None


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    if is_solved(state):
        return path
    if depth_remaining == 0:
        return None

    last_move = path[-1] if path else None
    for move in get_valid_moves(last_move):
        nxt = apply_move(state, move)
        res = dfs_limit(nxt, depth_remaining - 1, path + [move])
        if res is not None:
            return res

    return None


def iddfs_solve(start_state, max_depth=7):
    """Problem 3b: Iterative Deepening DFS from depth 0 up to max_depth."""
    for limit in range(max_depth + 1):
        sol = dfs_limit(start_state, limit, [])
        if sol is not None:
            return sol
    return None


def benchmark_solvers(max_depth=5):
    """Problem 4: Verify and time bfs_solve vs. iddfs_solve across scramble depths 1..max_depth."""
    print(f"{'Depth':<6} | {'BFS Time (s)':<14} | {'IDDFS Time (s)':<14} | {'Solved?'}")
    print("-" * 52)
    for depth in range(1, max_depth + 1):
        scramble = generate_scramble(depth)
        scrambled_state = apply_algorithm(get_solved_cube(), scramble)

        t0 = time.perf_counter()
        sol_bfs = bfs_solve(scrambled_state, max_depth=depth)
        t_bfs = time.perf_counter() - t0

        t0 = time.perf_counter()
        sol_iddfs = iddfs_solve(scrambled_state, max_depth=depth)
        t_iddfs = time.perf_counter() - t0

        ok_bfs = sol_bfs is not None and is_solved(apply_algorithm(scrambled_state, sol_bfs))
        ok_iddfs = sol_iddfs is not None and is_solved(apply_algorithm(scrambled_state, sol_iddfs))

        print(f"{depth:<6} | {t_bfs:<14.5f} | {t_iddfs:<14.5f} | {ok_bfs and ok_iddfs}")


if __name__ == "__main__":
    # 1. Pruning unit tests
    assert len(get_valid_moves(None)) == 18
    assert len(get_valid_moves("U")) == 12   # Excludes U, U', U2 AND D, D', D2
    assert len(get_valid_moves("D")) == 15   # Excludes D, D', D2 only (U is allowed after D)

    # 2. Solved state edge case
    solved = get_solved_cube()
    assert bfs_solve(solved) == []
    assert iddfs_solve(solved) == []

    # 3. Known 4-move scramble test ("Sexy Move": R U R' U' -> inverse is U R U' R')
    scrambled = apply_algorithm(solved, "R U R' U'")
    sol_bfs = bfs_solve(scrambled, max_depth=4)
    sol_iddfs = iddfs_solve(scrambled, max_depth=4)

    assert sol_bfs is not None and len(sol_bfs) == 4
    assert sol_iddfs is not None and len(sol_iddfs) == 4
    assert is_solved(apply_algorithm(scrambled, sol_bfs))
    assert is_solved(apply_algorithm(scrambled, sol_iddfs))

    # 4. Run depth benchmark
    benchmark_solvers(max_depth=5)
    print("All Week 2 tests passed!")