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


def _state_key(state):
    return tuple(state)


def get_valid_moves(last_move=None):
    if last_move is None:
        return ALL_MOVES.copy()

    last_face = last_move[0]
    valid_moves = []

    for move in ALL_MOVES:
        face = move[0]

        if face == last_face:
            continue

        if (last_face, face) in CANONICAL_SKIP:
            continue

        valid_moves.append(move)

    return valid_moves


def bfs_solve(start_state, max_depth=5):
    if is_solved(start_state):
        return []

    queue = deque([(start_state, [], None)])
    visited = {_state_key(start_state)}

    while queue:
        state, path, last_move = queue.popleft()

        if len(path) >= max_depth:
            continue

        for move in get_valid_moves(last_move):
            next_state = apply_move(state, move)
            next_path = path + [move]
            key = _state_key(next_state)

            if key in visited:
                continue

            if is_solved(next_state):
                return next_path

            visited.add(key)
            queue.append((next_state, next_path, move))

    return None


def dfs_limit(state, depth_remaining, path):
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
    for depth_limit in range(max_depth + 1):
        result = dfs_limit(start_state, depth_limit, [])
        if result is not None:
            return result

    return None


def benchmark_solvers(max_depth=5):
    print("\nDepth | BFS time (s) | IDDFS time (s) | BFS moves | IDDFS moves")
    print("-" * 69)

    for depth in range(1, max_depth + 1):
        scramble = generate_scramble(depth)
        scrambled = apply_algorithm(get_solved_cube(), scramble)

        start = time.perf_counter()
        bfs_solution = bfs_solve(scrambled, max_depth=depth)
        bfs_time = time.perf_counter() - start

        start = time.perf_counter()
        iddfs_solution = iddfs_solve(scrambled, max_depth=depth)
        iddfs_time = time.perf_counter() - start

        if bfs_solution is None or not is_solved(
            apply_algorithm(scrambled, bfs_solution)
        ):
            raise AssertionError(f"BFS failed to solve the depth-{depth} scramble.")

        if iddfs_solution is None or not is_solved(
            apply_algorithm(scrambled, iddfs_solution)
        ):
            raise AssertionError(f"IDDFS failed to solve the depth-{depth} scramble.")

        print(
            f"{depth:5d} | {bfs_time:12.6f} | {iddfs_time:14.6f} |"
            f" {len(bfs_solution):9d} | {len(iddfs_solution):11d}"
        )


if __name__ == "__main__":
    assert len(get_valid_moves(None)) == 18
    assert len(get_valid_moves("U")) == 12
    assert len(get_valid_moves("D")) == 15

    solved = get_solved_cube()
    assert bfs_solve(solved) == []
    assert iddfs_solve(solved) == []

    scrambled = apply_algorithm(solved, "R U R' U'")
    sol_bfs = bfs_solve(scrambled, max_depth=4)
    sol_iddfs = iddfs_solve(scrambled, max_depth=4)

    assert sol_bfs is not None and len(sol_bfs) == 4
    assert sol_iddfs is not None and len(sol_iddfs) == 4
    assert is_solved(apply_algorithm(scrambled, sol_bfs))
    assert is_solved(apply_algorithm(scrambled, sol_iddfs))

    benchmark_solvers(max_depth=5)
    print("All Week 2 tests passed!")
