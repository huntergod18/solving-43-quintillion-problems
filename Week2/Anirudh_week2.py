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

CANONICAL_SKIP = {
    ("U", "D"),
    ("R", "L"),
    ("F", "B")
}


# --------------------------------------------------
# PROBLEM 1: VALID MOVE GENERATION
# --------------------------------------------------

def get_valid_moves(last_move=None):
    """
    Return pruned moves avoiding same-face repeats
    and non-canonical opposite faces.
    """

    if last_move is None:
        return ALL_MOVES.copy()

    last_face = last_move[0]

    valid_moves = []

    for move in ALL_MOVES:

        face = move[0]

        # Skip moves involving the same face
        if face == last_face:
            continue

        # Skip non-canonical opposite face ordering
        if (last_face, face) in CANONICAL_SKIP:
            continue

        valid_moves.append(move)

    return valid_moves


# --------------------------------------------------
# PROBLEM 2: BREADTH FIRST SEARCH
# --------------------------------------------------

def bfs_solve(start_state, max_depth=5):
    """
    Shortest-path solver using FIFO queue + visited tuple set.
    """

    if is_solved(start_state):
        return []

    queue = deque()

    queue.append((start_state, [], None))

    visited = set()

    visited.add((tuple(start_state), None))

    while queue:

        state, path, last_move = queue.popleft()

        if len(path) >= max_depth:
            continue

        valid_moves = get_valid_moves(last_move)

        for move in valid_moves:

            new_state = apply_move(state, move)

            new_path = path + [move]

            if is_solved(new_state):
                return new_path

            key = (tuple(new_state), move[0])

            if key not in visited:

                visited.add(key)

                queue.append(
                    (new_state, new_path, move)
                )

    return None


# --------------------------------------------------
# PROBLEM 3A: DEPTH LIMITED SEARCH
# --------------------------------------------------

def dfs_limit(state, depth_remaining, path):
    """
    Recursive depth-limited search (Preorder traversal).
    """

    if is_solved(state):
        return True

    if depth_remaining == 0:
        return False

    last_move = path[-1] if path else None

    valid_moves = get_valid_moves(last_move)

    for move in valid_moves:

        new_state = apply_move(state, move)

        path.append(move)

        if dfs_limit(
            new_state,
            depth_remaining - 1,
            path
        ):
            return True

        # Backtracking
        path.pop()

    return False


# --------------------------------------------------
# PROBLEM 3B: ITERATIVE DEEPENING DFS
# --------------------------------------------------

def iddfs_solve(start_state, max_depth=7):
    """
    Iterative Deepening DFS from depth 0 up to max_depth.
    """

    if is_solved(start_state):
        return []

    for depth in range(max_depth + 1):

        path = []

        if dfs_limit(start_state, depth, path):

            return path.copy()

    return None


# --------------------------------------------------
# PROBLEM 4: BENCHMARK SOLVERS
# --------------------------------------------------

def benchmark_solvers(max_depth=5):
    """
    Verify and time bfs_solve vs. iddfs_solve
    across scramble depths 1..max_depth.
    """

    print("\n========== BFS vs IDDFS BENCHMARK ==========")

    for depth in range(1, max_depth + 1):

        # Generate scramble
        scramble = generate_scramble(depth)

        start_state = apply_algorithm(
            get_solved_cube(),
            scramble
        )

        # ---------------- BFS ----------------

        start_time = time.perf_counter()

        bfs_solution = bfs_solve(
            start_state,
            max_depth=depth
        )

        bfs_time = time.perf_counter() - start_time

        # ---------------- IDDFS ----------------

        start_time = time.perf_counter()

        iddfs_solution = iddfs_solve(
            start_state,
            max_depth=depth
        )

        iddfs_time = time.perf_counter() - start_time

        # ---------------- RESULTS ----------------

        print(f"\nScramble Depth: {depth}")

        print("Scramble:", scramble)

        print("\nBFS Solution:", bfs_solution)

        print(f"BFS Time: {bfs_time:.6f} seconds")

        print("\nIDDFS Solution:", iddfs_solution)

        print(f"IDDFS Time: {iddfs_time:.6f} seconds")

        # Verify solutions
        assert bfs_solution is not None

        assert iddfs_solution is not None

        assert is_solved(
            apply_algorithm(start_state, bfs_solution)
        )

        assert is_solved(
            apply_algorithm(start_state, iddfs_solution)
        )

    print("\n========== BENCHMARK COMPLETED ==========")


# --------------------------------------------------
# MAIN: ASSIGNMENT TESTS
# --------------------------------------------------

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

    # Sexy Move: R U R' U'
    # Its inverse is: U R U' R'

    scrambled = apply_algorithm(
        solved,
        "R U R' U'"
    )

    sol_bfs = bfs_solve(
        scrambled,
        max_depth=4
    )

    sol_iddfs = iddfs_solve(
        scrambled,
        max_depth=4
    )

    assert sol_bfs is not None and len(sol_bfs) == 4

    assert sol_iddfs is not None and len(sol_iddfs) == 4

    assert is_solved(
        apply_algorithm(scrambled, sol_bfs)
    )

    assert is_solved(
        apply_algorithm(scrambled, sol_iddfs)
    )


    # 4. Run depth benchmark

    benchmark_solvers(max_depth=5)

    print("\nAll Week 2 tests passed!")
