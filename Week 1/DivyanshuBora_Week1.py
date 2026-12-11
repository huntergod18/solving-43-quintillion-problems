import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}


def get_solved_cube():
    """Problem 1a: Return a fresh mutable copy of SOLVED_STATE."""
    return list(SOLVED_STATE)



def is_solved(state):
    """Problem 1b: Return True if all 6 faces are uniform and centers are distinct."""
    for i in range(0, 54, 9):
        face = state[i:i + 9]
        if len(set(face)) != 1:
            return False
    centers = [state[i] for i in range(4, 54, 9)]
    return len(set(centers)) == 6


def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
    tokens = alg.split()
    for token in tokens:
        if len(token) not in {1, 2} or token[0] not in BASE_MOVES or (len(token) == 2 and token[1] not in VALID_MODIFIERS):
            raise ValueError(f"Invalid move token: {token}")
    return tokens


def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    if len(move) not in {1, 2} or move[0] not in BASE_MOVES or (len(move) == 2 and move[1] not in VALID_MODIFIERS):
        raise ValueError(f"Invalid move token: {move}")
    perm = BASE_MOVES[move[0]]
    reps = 2 if len(move) == 2 and move[1] == '2' else (3 if len(move) == 2 else 1)
    for _ in range(reps):
        state = [state[i] for i in perm]
    return state


def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string to `state` and return the new state."""
    tokens = parse_scramble(alg)
    for token in tokens:
        state = apply_move(state, token)
    return state


def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
    if length < 1:
        raise ValueError("dude")
    moves = list(BASE_MOVES.keys())
    scramble = []
    last_face = None
    for _ in range(length):
        face = random.choice(moves)
        while face == last_face or (last_face and face == OPPOSITE_FACE[last_face]):
            face = random.choice(moves)
        modifier = random.choice(["", "'", "2"])
        scramble.append(face + modifier)
        last_face = face
    return ' '.join(scramble)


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
