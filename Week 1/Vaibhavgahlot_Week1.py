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

    centers = set()
    for i in range(0, 54, 9):
        face = state[i : i + 9]

        if len(set(face)) != 1:
            return False

        centers.add(face[4])


    return len(centers) == 6


def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
    if not isinstance(alg, str):
        raise ValueError("Algorithm must be a string")

    tokens = alg.split()
    for token in tokens:
        if len(token) not in (1, 2):
            raise ValueError(f"Invalid move token: {token}")
        face = token[0]
        modifier = token[1:]
        if face not in BASE_MOVES or modifier not in VALID_MODIFIERS:
            raise ValueError(f"Invalid move token: {token}")

    return tokens


def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    tokens = parse_scramble(move)
    if len(tokens) != 1:
        raise ValueError(f"Expected a single move, got: {move}")

    token = tokens[0]
    face = token[0]
    modifier = token[1:]

    perm = BASE_MOVES[face]
    reps = 2 if modifier == "2" else (3 if modifier == "'" else 1)

    new_state = list(state)
    for _ in range(reps):
        new_state = [new_state[i] for i in perm]

    return new_state


def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string to `state` and return the new state."""
    tokens = parse_scramble(alg)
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
    scramble_moves = []

    for _ in range(length):
        valid_faces = []
        for f in faces:
            if scramble_moves and f == scramble_moves[-1][0]:
                continue
            if (
                len(scramble_moves) >= 2
                and f == scramble_moves[-2][0]
                and OPPOSITE_FACE[f] == scramble_moves[-1][0]
            ):
                continue
            valid_faces.append(f)

        chosen_face = random.choice(valid_faces)
        chosen_mod = random.choice(modifiers)
        scramble_moves.append(chosen_face + chosen_mod)

    return " ".join(scramble_moves)


if __name__ == "__main__":
    c = get_solved_cube()
    assert is_solved(c)
    c[0] = "X"
    assert not is_solved(c)
    assert is_solved(get_solved_cube())

    s = get_solved_cube()
    for face in ["U", "R", "F", "D", "L", "B"]:
        after = apply_move(s, face)
        assert not is_solved(after)
        assert is_solved(s), "Do not mutate input state in apply_move!"
        assert is_solved(apply_move(after, face + "'"))
        assert is_solved(apply_move(apply_move(s, face + "2"), face + "2"))

    sexy_test = get_solved_cube()
    for _ in range(6):
        sexy_test = apply_algorithm(sexy_test, "R U R' U'")
    assert is_solved(sexy_test)

    t_perm = "R U R' U' R' F R2 U' R' U' R U R' F'"
    assert is_solved(apply_algorithm(get_solved_cube(), f"{t_perm} {t_perm}"))

    scr = generate_scramble(20)
    tokens = parse_scramble(scr)
    assert len(tokens) == 20
    assert all(tokens[i][0] != tokens[i - 1][0] for i in range(1, 20))
    assert not is_solved(apply_algorithm(get_solved_cube(), scr))

    print("All Week 1 functions verified! Sample scramble:", scr)

  
