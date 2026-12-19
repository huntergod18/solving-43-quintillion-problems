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

    for i in range(0, 54, 9):
        face = state[i:i + 9]

        if len(set(face)) != 1:
            return False

    centers = [state[i] for i in [4, 13, 22, 31, 40, 49]]

    return len(set(centers)) == 6


def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
     if not isinstance(alg, str):
        raise ValueError("Algorithm must be a string")

    tokens = alg.split()

    for move in tokens:

        if len(move) not in (1, 2):
            raise ValueError(f"Invalid move: {move}")

        face = move[0]
        modifier = move[1:]

        if face not in BASE_MOVES:
            raise ValueError(f"Invalid face: {face}")

        if modifier not in VALID_MODIFIERS:
            raise ValueError(f"Invalid modifier: {modifier}")

    return tokens



def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    
    tokens = parse_scramble(move)

    if len(tokens) != 1:
        raise ValueError("Exactly one move is required")

    move = tokens[0]

    face = move[0]
    perm = BASE_MOVES[face]

    modifier = move[1:]

    if modifier == "":
        reps = 1
    elif modifier == "2":
        reps = 2
    else:
        reps = 3

    new_state = list(state)

    for _ in range(reps):
        new_state = [new_state[i] for i in perm]

    return new_state


def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string to `state` and return the new state."""
      
    moves = parse_scramble(alg)

    new_state = list(state)

    for move in moves:
        new_state = apply_move(new_state, move)

    return new_state


def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
     if not isinstance(length, int) or isinstance(length, bool) or length < 0:
        raise ValueError("Length must be a non-negative integer")

    faces = list(BASE_MOVES.keys())
    modifiers = list(VALID_MODIFIERS)

    moves = []

    while len(moves) < length:

        face = random.choice(faces)

        if moves and face == moves[-1][0]:
            continue

 
        modifier = random.choice(modifiers)
        
        move = face + modifier
        
        moves.append(move)

    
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
