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
        face = move[0]

        if last_move is not None:
            last_face = last_move[0]

            if face == last_face:
                continue

            if (last_face, face) in CANONICAL_SKIP:
                continue

        valid_moves.append(move)

    return valid_moves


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

        for move in get_valid_moves(path[-1] if path else None):

            new_state = apply_move(state, move)
            new_path = path + [move]

            if is_solved(new_state):
                return new_path

            state_key = tuple(new_state)

            if state_key not in visited:
                visited.add(state_key)
                queue.append((new_state, new_path))

    return None


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    if is_solved(state):
        return path.copy()


    if depth_remaining == 0:
        return None

    for move in get_valid_moves(path[-1] if path else None):

        new_state = apply_move(state, move)

        path.append(move)

        result = dfs_limit(new_state, depth_remaining - 1, path)

        if result is not None:
            return result

        path.pop()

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
    solved = get_solved_cube()

    for depth in range(1, max_depth + 1):
        scramble = generate_scramble(length=depth)
        scrambled_state = apply_algorithm(solved, scramble)

        start_time = time.perf_counter()
        bfs_solution = bfs_solve(scrambled_state, max_depth=depth)
        bfs_time = time.perf_counter() - start_time

        start_time = time.perf_counter()
        iddfs_solution = iddfs_solve(scrambled_state, max_depth=depth)
        iddfs_time = time.perf_counter() - start_time

        assert bfs_solution is not None
        assert iddfs_solution is not None

        assert is_solved(apply_algorithm(scrambled_state, " ".join(bfs_solution)))
        assert is_solved(apply_algorithm(scrambled_state, " ".join(iddfs_solution)))

        print(f"\nScramble depth: {depth}")
        print(f"BFS solution: {bfs_solution}")
        print(f"BFS time: {bfs_time:.6f} seconds")
        print(f"IDDFS solution: {iddfs_solution}")
        print(f"IDDFS time: {iddfs_time:.6f} seconds")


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

    assert is_solved(apply_algorithm(scrambled, " ".join(sol_bfs)))
    assert is_solved(apply_algorithm(scrambled, " ".join(sol_iddfs)))

    benchmark_solvers(max_depth=5)

    print("\nAll Week 2 tests passed!")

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
