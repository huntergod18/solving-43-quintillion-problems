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
        return ALL_MOVES[:]

    last_face = last_move[0]
    moves = []
    for m in ALL_MOVES:
        face = m[0]
        if face == last_face:
            continue                      
        if(last_face,face) not in CANONICAL_SKIP:
               moves.append(m)
    return moves


def bfs_solve(start_state, max_depth=5):
    """Problem 2: Shortest-path solver using FIFO queue + visited tuple set."""
    queue = deque([(start_state, [])])
    visited = set()
    visited.add(tuple(start_state))
    while queue:
        state,path = queue.popleft()
        if is_solved(state):
            return path
        if len(path) >= max_depth:
            continue
        last_move = path[-1] if path else None
        for move in get_valid_moves(last_move):
            new_state = apply_move(state, move)
            state_tuple = tuple(new_state)
            if state_tuple not in visited:
                visited.add(state_tuple)
                queue.append((new_state, path + [move]))
    return None

def dfs_limit(state, depth_remaining, path):
    """Problem 3a: Recursive depth-limited search (Preorder traversal)."""
    if depth_remaining == 0:
        if is_solved(state):
            return path
        else:
            return None
    if is_solved(state):
        return path
    last_move = path[-1] if path else None
    for move in get_valid_moves(last_move):
        new_state = apply_move(state, move)
        result = dfs_limit(new_state, depth_remaining - 1, path + [move])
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
        scrambled = apply_algorithm(get_solved_cube(), scramble)

        #BFS and IDDFS timing
        start1 = time.time()
        sol_bfs = bfs_solve(scrambled, max_depth=depth)
        bfs_time = time.time() - start1
        start2 = time.time()
        sol_iddfs = iddfs_solve(scrambled, max_depth=depth)
        iddfs_time = time.time() - start2
        #Verification of the solutions
        assert sol_bfs is not None
        assert sol_iddfs is not None
        assert is_solved(apply_algorithm(scrambled, sol_bfs))
        assert is_solved(apply_algorithm(scrambled, sol_iddfs))


        print(f"Depth {depth}: BFS {bfs_time:.4f}s, IDDFS {iddfs_time:.4f}s")
    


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