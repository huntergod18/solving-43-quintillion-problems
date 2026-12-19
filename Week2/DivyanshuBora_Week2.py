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
    valid_moves = []
    for move in ALL_MOVES:
        if last_move is None:
            valid_moves.append(move)
        else:
            last_face = last_move[0]
            current_face = move[0]
            if current_face != last_face and (last_face, current_face) not in CANONICAL_SKIP and (current_face, last_face) not in CANONICAL_SKIP:
                valid_moves.append(move)
    return valid_moves


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""
    if is_solved(start_state):
        return []

    queue = deque([(start_state, [])])
    visited = {tuple(start_state)}

    while queue:
        current_state, path = queue.popleft()

        if len(path) >= max_depth:
            continue

        for move in get_valid_moves(path[-1] if path else None):
            next_state = apply_move(current_state, move)
            next_path = path + [move]

            if is_solved(next_state):
                return next_path

            state_tuple = tuple(next_state)
            if state_tuple not in visited:
                visited.add(state_tuple)
                queue.append((next_state, next_path))

    return None  # No solution found within max_depth


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    if is_solved(state):
        return path

    if depth_remaining == 0:
        return None

    for move in get_valid_moves(path[-1] if path else None):
        next_state = apply_move(state, move)
        result = dfs_limit(next_state, depth_remaining - 1, path + [move])
        if result is not None:
            return result

    return None


def iddfs_solve(start_state, max_depth=7):
    """Problem 3b: Iterative Deepening DFS from depth 0 up to max_depth."""
    for depth in range(max_depth + 1):
        result = dfs_limit(start_state, depth, [])
        if result is not None:
            return result
    return None


def benchmark_solvers(max_depth=5):
    """Problem 4: Verify and time bfs_solve vs. iddfs_solve across scramble depths 1..max_depth."""
    for depth in range(1, max_depth + 1):
        scramble = generate_scramble(depth)
        scrambled_state = apply_algorithm(get_solved_cube(), scramble)

        # BFS timing
        start_time_bfs = time.time()
        bfs_solution = bfs_solve(scrambled_state, max_depth=depth)
        bfs_time = time.time() - start_time_bfs

        # IDDFS timing
        start_time_iddfs = time.time()
        iddfs_solution = iddfs_solve(scrambled_state, max_depth=depth)
        iddfs_time = time.time() - start_time_iddfs

        assert bfs_solution is not None and len(bfs_solution) <= depth
        assert iddfs_solution is not None and len(iddfs_solution) <= depth
        assert is_solved(apply_algorithm(scrambled_state, bfs_solution))
        assert is_solved(apply_algorithm(scrambled_state, iddfs_solution))

        print(f"Depth {depth}: BFS time: {bfs_time:.6f}s, IDDFS time: {iddfs_time:.6f}s")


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