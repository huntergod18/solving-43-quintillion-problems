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

# Count nodes whose children are expanded, for the benchmark.
nodes_expanded = {"BFS": 0, "IDDFS": 0}


def get_valid_moves(last_move=None):
    """Problem 1: Return pruned moves avoiding same-face repeats and non-canonical opposite faces."""
    if last_move is None:
        return ALL_MOVES.copy()

    last_face = last_move[0]
    return [
        move for move in ALL_MOVES
        if move[0] != last_face
        and (last_face, move[0]) not in CANONICAL_SKIP
    ]


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""
    nodes_expanded["BFS"] = 0
    if max_depth < 0:
        return None
    if is_solved(start_state):
        return []

    queue = deque([(start_state, [])])
    visited = {tuple(start_state)}

    while queue:
        state, path = queue.popleft()

        if len(path) >= max_depth:
            continue

        nodes_expanded["BFS"] += 1
        last_move = path[-1] if path else None

        for move in get_valid_moves(last_move):
            next_state = apply_move(state, move)
            new_path = path + [move]

            if is_solved(next_state):
                return new_path

            # States at the depth limit need not be stored or expanded.
            if len(new_path) < max_depth:
                key = tuple(next_state)
                if key not in visited:
                    visited.add(key)
                    queue.append((next_state, new_path))

    return None


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    if depth_remaining < 0:
        return None
    if is_solved(state):
        return path

    if depth_remaining == 0:
        return None

    nodes_expanded["IDDFS"] += 1
    last_move = path[-1] if path else None

    for move in get_valid_moves(last_move):
        next_state = apply_move(state, move)
        solution = dfs_limit(next_state, depth_remaining - 1, path + [move])

        if solution is not None:
            return solution

    return None


def iddfs_solve(start_state, max_depth=7):
    """Problem 3b: Iterative Deepening DFS from depth 0 up to max_depth."""
    nodes_expanded["IDDFS"] = 0

    for limit in range(max_depth + 1):
        solution = dfs_limit(start_state, limit, [])
        if solution is not None:
            return solution

    return None


def benchmark_solvers(max_depth=5):
    """Problem 4: Verify and time bfs_solve vs. iddfs_solve across scramble depths 1..max_depth."""
    print("\nBFS vs IDDFS Benchmark")
    print(f"{'Depth':>5} {'Moves':>5} {'BFS (s)':>12} {'BFS nodes':>12} "
          f"{'IDDFS (s)':>12} {'IDDFS nodes':>12}")
    print("-" * 66)

    for depth in range(1, max_depth + 1):
        scramble = generate_scramble(depth)
        if not isinstance(scramble, str):
            scramble = " ".join(scramble)

        scrambled = apply_algorithm(get_solved_cube(), scramble)

        start = time.perf_counter()
        sol_bfs = bfs_solve(scrambled, max_depth=depth)
        bfs_time = time.perf_counter() - start
        bfs_nodes = nodes_expanded["BFS"]

        start = time.perf_counter()
        sol_iddfs = iddfs_solve(scrambled, max_depth=depth)
        iddfs_time = time.perf_counter() - start
        iddfs_nodes = nodes_expanded["IDDFS"]

        assert sol_bfs is not None, "BFS failed to find a solution"
        assert sol_iddfs is not None, "IDDFS failed to find a solution"
        assert is_solved(apply_algorithm(scrambled, " ".join(sol_bfs)))
        assert is_solved(apply_algorithm(scrambled, " ".join(sol_iddfs)))
        assert len(sol_bfs) == len(sol_iddfs), "Solution lengths differ"

        print(f"{depth:>5} {len(sol_bfs):>5} {bfs_time:>12.6f} {bfs_nodes:>12} "
              f"{iddfs_time:>12.6f} {iddfs_nodes:>12}")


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
    # Convert move lists into algorithm strings for the Week 1 helper.
    assert is_solved(apply_algorithm(scrambled, " ".join(sol_bfs)))
    assert is_solved(apply_algorithm(scrambled, " ".join(sol_iddfs)))

    # 4. Run depth benchmark
    benchmark_solvers(max_depth=5)
    print("All Week 2 tests passed!")
