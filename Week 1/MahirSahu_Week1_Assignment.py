import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}


def get_solved_cube():
    """Return a fresh mutable copy of the solved cube."""
    return list(SOLVED_STATE)


def is_solved(state):
    """Return True if every face is uniform and all six centers differ."""
    if len(state) != 54:
        return False
    centers = []
    for start in range(0, 54, 9):
        face = state[start:start + 9]
        if len(set(face)) != 1:
            return False
        centers.append(face[4])
    return len(set(centers)) == 6


def parse_scramble(alg):
    """Split and validate a Singmaster algorithm string."""
    if not isinstance(alg, str):
        raise TypeError("Algorithm must be a string")
    tokens = alg.split()
    for token in tokens:
        if (len(token) not in (1, 2)
                or token[0] not in BASE_MOVES
                or (len(token) == 2 and token[1] not in {"'", "2"})):
            raise ValueError(f"Invalid move token: {token!r}")
    return tokens


def apply_move(state, move):
    """Apply one move without mutating the input state."""
    if len(state) != 54:
        raise ValueError("A cube state must contain exactly 54 stickers")
    tokens = parse_scramble(move)
    if len(tokens) != 1:
        raise ValueError("apply_move expects exactly one move")
    token = tokens[0]
    permutation = BASE_MOVES[token[0]]
    modifier = token[1:]
    repetitions = 1 if modifier == "" else (2 if modifier == "2" else 3)

    result = list(state)
    for _ in range(repetitions):
        result = [result[index] for index in permutation]
    return result


def apply_algorithm(state, alg):
    """Apply all moves in an algorithm and return the resulting state."""
    if len(state) != 54:
        raise ValueError("A cube state must contain exactly 54 stickers")
    result = list(state)
    for move in parse_scramble(alg):
        result = apply_move(result, move)
    return result


def generate_scramble(length=20):
    """Generate a random scramble with no adjacent same-axis turns."""
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("Scramble length must be an integer")
    if length < 0:
        raise ValueError("Scramble length cannot be negative")

    faces = list(BASE_MOVES)
    modifiers = ["", "'", "2"]
    moves = []
    previous_face = None
    while len(moves) < length:
        face = random.choice(faces)
        if previous_face is not None and (
            face == previous_face or face == OPPOSITE_FACE[previous_face]
        ):
            continue
        moves.append(face + random.choice(modifiers))
        previous_face = face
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
