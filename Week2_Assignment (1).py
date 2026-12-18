"""Week 2 assignment: BFS and IDDFS solvers for a 3x3 Rubik's Cube."""
from collections import deque
import random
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
    """Return moves pruned to avoid same-face turns and duplicate opposite-face orderings."""
    if last_move is None:
        return ALL_MOVES.copy()

    last_face = last_move[0]
    valid = []
    for move in ALL_MOVES:
        face = move[0]
        # Consecutive turns of the same face can be combined into one move.
        if face == last_face:
            continue
        # Opposite faces commute. Keep only one canonical ordering:
        # U before D, R before L, and F before B.
        if (last_face, face) in CANONICAL_SKIP:
            continue
        valid.append(move)
    return valid


def bfs_solve(start_state, max_depth=5):
    """Find a shortest solution using a FIFO queue and a visited-state set."""
    start = tuple(start_state)
    if is_solved(start):
        return []

    queue = deque([(start, [], None)])
    visited = {start}

    while queue:
        state, path, last_move = queue.popleft()
        if len(path) >= max_depth:
            continue

        for move in get_valid_moves(last_move):
            next_state = tuple(apply_move(state, move))
            if next_state in visited:
                continue

            next_path = path + [move]
            if is_solved(next_state):
                return next_path

            visited.add(next_state)
            queue.append((next_state, next_path, move))

    return None


def dfs_limit(state, depth_remaining, path):
    """Depth-limited recursive DFS (preorder: test state before expanding children).

    Returns a solution path when found, otherwise None. The supplied path list
    is modified during recursion and restored when a branch fails.
    """
    if is_solved(state):
        return path.copy()
    if depth_remaining == 0:
        return None

    last_move = path[-1] if path else None
    for move in get_valid_moves(last_move):
        next_state = apply_move(state, move)
        path.append(move)
        result = dfs_limit(next_state, depth_remaining - 1, path)
        if result is not None:
            return result
        path.pop()

    return None


def iddfs_solve(start_state, max_depth=7):
    """Run depth-limited DFS repeatedly, increasing the limit from 0 to max_depth."""
    if is_solved(start_state):
        return []

    for depth in range(1, max_depth + 1):
        result = dfs_limit(start_state, depth, [])
        if result is not None:
            return result
    return None


def benchmark_solvers(max_depth=5):
    """Compare BFS and IDDFS on scrambles of each depth from 1 to max_depth."""
    print(f"{'Depth':>5}  {'BFS time (s)':>13}  {'IDDFS time (s)':>15}  {'BFS nodes/result':>18}  {'Solution lengths':>18}")
    print("-" * 78)

    for depth in range(1, max_depth + 1):
        # Generate a scramble with exactly `depth` moves, using the same
        # move-pruning rule as the search so the intended depth is preserved.
        scramble = []
        state = get_solved_cube()
        last_move = None
        for _ in range(depth):
            move = random.choice(get_valid_moves(last_move))
            scramble.append(move)
            state = apply_move(state, move)
            last_move = move

        t0 = time.perf_counter()
        bfs_solution = bfs_solve(state, max_depth=depth)
        bfs_time = time.perf_counter() - t0

        t0 = time.perf_counter()
        iddfs_solution = iddfs_solve(state, max_depth=depth)
        iddfs_time = time.perf_counter() - t0

        if bfs_solution is None or iddfs_solution is None:
            raise AssertionError(f"A solver failed on a depth-{depth} scramble: {scramble}")

        if not is_solved(apply_algorithm(state, bfs_solution)):
            raise AssertionError("BFS returned an invalid solution.")
        if not is_solved(apply_algorithm(state, iddfs_solution)):
            raise AssertionError("IDDFS returned an invalid solution.")

        print(f"{depth:>5}  {bfs_time:>13.6f}  {iddfs_time:>15.6f}  {'—':>18}  {len(bfs_solution):>2} / {len(iddfs_solution):<2}")


if __name__ == "__main__":
    # 1. Pruning unit tests
    assert len(get_valid_moves(None)) == 18
    assert len(get_valid_moves("U")) == 12
    assert len(get_valid_moves("D")) == 15

    # 2. Solved state edge case
    solved = get_solved_cube()
    assert bfs_solve(solved) == []
    assert iddfs_solve(solved) == []

    # 3. Known 4-move scramble test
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
