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
    pass


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""
    pass


def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    pass


def iddfs_solve(start_state, max_depth=7):
    """Problem 3b: Iterative Deepening DFS from depth 0 up to max_depth."""
    pass


def benchmark_solvers(max_depth=5):
    """Problem 4: Verify and time bfs_solve vs. iddfs_solve across scramble depths 1..max_depth."""
    pass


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