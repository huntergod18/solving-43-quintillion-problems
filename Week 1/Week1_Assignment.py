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

    for i in range(6):
        face = state[i * 9:(i + 1) * 9]

        if len(set(face)) != 1:
            return False

    centre = state[4::9]

    return len(set(centre)) == 6


def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
    if not isinstance(alg, str):
        raise ValueError("Invalid algorithm")

    tokens = alg.split()

    for token in tokens:
        if len(token) not in (1, 2):
            raise ValueError("Invalid move")

        if token[0] not in "URFDLB":
            raise ValueError("Invalid face")

        if token[1:] not in VALID_MODIFIERS:
            raise ValueError("Invalid modifier")

    return tokens


def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    if len(state) != 54:
        raise ValueError("Invalid cube state")

    if move not in [face + modifier
                    for face in "URFDLB"
                    for modifier in VALID_MODIFIERS]:
        raise ValueError("Invalid move")

    perm = BASE_MOVES[move[0]]

    if move[1:] == "":
        times = 1
    elif move[1:] == "2":
        times = 2
    else:
        times = 3

    current = list(state)

    for _ in range(times):
        current = [current[i] for i in perm]

    return current


def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string to `state` and return the new state."""
    moves = parse_scramble(alg)

    current = list(state)

    for move in moves:
        current = apply_move(current, move)

    return current


def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
    if not isinstance(length, int) or isinstance(length, bool) or length < 0:
        raise ValueError("Invalid scramble length")

    moves = []
    last_face = ""

    for _ in range(length):
        face = random.choice("URFDLB")

        while face == last_face:
            face = random.choice("URFDLB")

        modifier = random.choice(["", "'", "2"])

        moves.append(face + modifier)

        last_face = face

    return " ".join(moves)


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
