
from collections import deque
import time
from Week1_Solution import (
    get_solved_cube,
    apply_move,
    apply_algorithm,
    is_solved,
    generate_scramble,
)

ALL_MOVES = [face + mod for face in "URFDLB" for mod in ("", "'", "2")]
CANONICAL_SKIP = {("U", "D"), ("R", "L"), ("F", "B")}


def get_valid_moves(last_move=None):
    """Problem 1: Return pruned moves avoiding same-face repeats and non-canonical opposite faces."""

    if last_move is None:
        return ALL_MOVES.copy()

    previous_face = last_move[0]
    valid_moves = []

    for move in ALL_MOVES:
        current_face = move[0]

        if current_face == previous_face:
            continue

        if (previous_face, current_face) in CANONICAL_SKIP:
            continue

        valid_moves.append(move)

    return valid_moves


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""

    if is_solved(start_state):
        return []

    # Store cube state and the moves used to reach it
    queue = deque([(start_state, [])])

    # Keep track of visited cube states
    visited = {tuple(start_state)}

    while queue:
        current_state, path = queue.popleft()

        if len(path) >= max_depth:
            continue

        if path:
            last_move = path[-1]
        else:
            last_move = None

        for move in get_valid_moves(last_move):

            next_state = apply_move(current_state, move)
            new_path = path + [move]

            # Check whether the cube is solved
            if is_solved(next_state):
                return new_path

            state_key = tuple(next_state)

            if state_key not in visited:
                visited.add(state_key)
                queue.append((next_state, new_path))

    return None


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""

    # Check if the cube is solved
    if is_solved(state):
        return path

    # Stop when no more depth is available
    if depth_remaining == 0:
        return None

    if path:
        last_move = path[-1]
    else:
        last_move = None

    # Try each possible move
    for move in get_valid_moves(last_move):

        next_state = apply_move(state, move)

        # Continue searching with one less depth
        new_path = path + [move]

        result = dfs_limit(
            next_state,
            depth_remaining - 1,
            new_path
        )

        if result is not None:
            return result

    return None


def iddfs_solve(start_state, max_depth=7):
    """Problem 3b: Iterative Deepening DFS from depth 0 up to max_depth."""

    # Increase the depth limit one by one
    for depth in range(max_depth + 1):

        result = dfs_limit(start_state, depth, [])

        if result is not None:
            return result

    return None


def benchmark_solvers(max_depth=5):
    """Problem 4: Verify and time bfs_solve vs. iddfs_solve across scramble depths 1..max_depth."""

    print("\nSolver Performance Comparison")
    print("-" * 55)

    print(f"{'Depth':<8} {'BFS Time':<12} {'IDDFS Time':<12} {'BFS Moves':<12} {'IDDFS Moves'}")

    for depth in range(1, max_depth + 1):

        # Generate a random scramble
        scramble = generate_scramble(depth)

        scrambled_state = apply_algorithm(
            get_solved_cube(), scramble
        )

        # Measure BFS time
        start = time.perf_counter()

        bfs_solution = bfs_solve(
            scrambled_state, max_depth=depth
        )

        bfs_time = time.perf_counter() - start

        # Measure IDDFS time
        start = time.perf_counter()

        iddfs_solution = iddfs_solve(
            scrambled_state, max_depth=depth
        )

        iddfs_time = time.perf_counter() - start

        # Check whether both solvers found solutions
        assert bfs_solution is not None
        assert iddfs_solution is not None

        # Verify BFS solution
        assert is_solved(
            apply_algorithm(scrambled_state, " ".join(bfs_solution))
        )

        # Verify IDDFS solution
        assert is_solved(
            apply_algorithm(scrambled_state, " ".join(iddfs_solution))
        )

        # Print the results
        print(
            f"{depth:<8} "
            f"{bfs_time:<12.6f} "
            f"{iddfs_time:<12.6f} "
            f"{len(bfs_solution):<12} "
            f"{len(iddfs_solution)}"
        )

    print("-" * 55)


if __name__ == "__main__":

    # Test 1: Pruning unit tests
    assert len(get_valid_moves(None)) == 18
    assert len(get_valid_moves("U")) == 12
    assert len(get_valid_moves("D")) == 15

    # Test 2: Solved state edge case
    solved = get_solved_cube()

    assert bfs_solve(solved) == []
    assert iddfs_solve(solved) == []

    # Test 3: Known 4-move scramble
    scrambled = apply_algorithm(solved, "R U R' U'")

    sol_bfs = bfs_solve(scrambled, max_depth=4)
    sol_iddfs = iddfs_solve(scrambled, max_depth=4)

    assert sol_bfs is not None and len(sol_bfs) == 4
    assert sol_iddfs is not None and len(sol_iddfs) == 4

    # Check whether both solutions solve the cube
    assert is_solved(
        apply_algorithm(scrambled, " ".join(sol_bfs))
    )

    assert is_solved(
        apply_algorithm(scrambled, " ".join(sol_iddfs))
    )

    # Test 4: Benchmark both algorithms
    benchmark_solvers(max_depth=5)

    print("All Week 2 tests passed!")
