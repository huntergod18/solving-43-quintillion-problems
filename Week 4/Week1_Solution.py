import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}


def get_solved_cube():
    """Problem 1a: Return a fresh mutable copy of SOLVED_STATE."""
    return list(SOLVED_STATE)


def is_solved(state):
    """Problem 1b: Return True if all 6 faces are uniform and centers are distinct."""
    if len(state) != 54:
        return False
    faces_uniform = all(len(set(state[i : i + 9])) == 1 for i in range(0, 54, 9))
    distinct_centers = len({state[i] for i in range(4, 54, 9)}) == 6
    return faces_uniform and distinct_centers


def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
    if not isinstance(alg, str):
        raise ValueError(f"Algorithm must be a string, got {type(alg).__name__}")

    tokens = alg.strip().split()
    for token in tokens:
        if not token or token[0] not in BASE_MOVES or token[1:] not in VALID_MODIFIERS:
            raise ValueError(f"Invalid move token: {token!r}")
    return tokens


def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    if len(state) != 54:
        raise ValueError(f"Cube state must have 54 stickers, got {len(state)}")
    if not isinstance(move, str) or not move or move[0] not in BASE_MOVES or move[1:] not in VALID_MODIFIERS:
        raise ValueError(f"Invalid move token: {move!r}")

    perm = BASE_MOVES[move[0]]
    reps = 2 if move.endswith("2") else (3 if move.endswith("'") else 1)

    new_state = list(state)
    for _ in range(reps):
        new_state = [new_state[i] for i in perm]
    return new_state


def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string (or token list) to `state` and return the new state."""
    if len(state) != 54:
        raise ValueError(f"Cube state must have 54 stickers, got {len(state)}")

    tokens = parse_scramble(alg) if isinstance(alg, str) else list(alg)
    new_state = list(state)
    for token in tokens:
        new_state = apply_move(new_state, token)
    return new_state


def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
    if length < 0:
        raise ValueError("Scramble length cannot be negative")

    faces = list(BASE_MOVES.keys())
    modifiers = ["", "'", "2"]
    scramble = []
    last_face = None
    second_last_face = None

    for _ in range(length):
        allowed = [
            f for f in faces
            if f != last_face and not (second_last_face == f and last_face == OPPOSITE_FACE[f])
        ]
        face = random.choice(allowed)
        scramble.append(face + random.choice(modifiers))
        second_last_face = last_face
        last_face = face

    return " ".join(scramble)


def format_net(state):
    """Helper: Format a 54-sticker state as a 2D unfolded cross net."""
    if len(state) != 54:
        raise ValueError(f"Cube state must have 54 stickers, got {len(state)}")

    def row(start):
        return " ".join(state[start : start + 3])

    lines = []
    for r in range(0, 9, 3):
        lines.append("        " + row(r))
    for r in range(0, 9, 3):
        lines.append(f"{row(36 + r)} | {row(18 + r)} | {row(9 + r)} | {row(45 + r)}")
    for r in range(0, 9, 3):
        lines.append("        " + row(27 + r))
    return "\n".join(lines)


def print_cube(state):
    """Helper: Print the unfolded 2D cross net of the cube."""
    print(format_net(state))


if __name__ == "__main__":
    # Test 1: Solved state & immutability
    c = get_solved_cube()
    assert is_solved(c)
    c[0] = "X"
    assert not is_solved(c)
    assert is_solved(get_solved_cube())

    # Test 2 & 3: Single moves & inverses
    s = get_solved_cube()
    for face in ["U", "R", "F", "D", "L", "B"]:
        after = apply_move(s, face)
        assert not is_solved(after)
        assert is_solved(s), "Do not mutate input state in apply_move!"
        assert is_solved(apply_move(after, face + "'"))
        assert is_solved(apply_move(apply_move(s, face + "2"), face + "2"))

    # Test 4: Group orders
    sexy_test = get_solved_cube()
    for _ in range(6):
        sexy_test = apply_algorithm(sexy_test, "R U R' U'")
    assert is_solved(sexy_test)

    t_perm = "R U R' U' R' F R2 U' R' U' R U R' F'"
    assert is_solved(apply_algorithm(get_solved_cube(), f"{t_perm} {t_perm}"))

    # Test 5: Scramble generator
    scr = generate_scramble(20)
    tokens = parse_scramble(scr)
    assert len(tokens) == 20
    assert all(tokens[i][0] != tokens[i - 1][0] for i in range(1, 20))
    assert not is_solved(apply_algorithm(get_solved_cube(), scr))

    print("All Week 1 functions verified! Sample scramble:", scr)
