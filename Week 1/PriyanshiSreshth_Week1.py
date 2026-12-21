import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}

def get_solved_cube():
    """Problem 1a: Return a fresh mutable copy of SOLVED_STATE."""
    return list(SOLVED_STATE)

def is_solved(state):
    """Problem 1b: Return True if all 6 faces are uniform and centers are distinct."""
    if not isinstance(state, list) or len(state) != 54:
        return False
    centers=set()
    for i in range(0, 54, 9):
        face=state[i:i+9]
        center=face[4]
        if any(sticker!=center for sticker in face):
            return False
        centers.add(center)
    return len(centers)==6

def parse_scramble(alg):
    """Problem 2: Split and validate a Singmaster string into move tokens."""
    if not alg or not alg.strip():
        return[]
    tokens = alg.strip().split()
    valid_faces=set(BASE_MOVES.keys())
    for token in tokens:
        face=token[0]
        modifier=token[1:]
        if face not in valid_faces or modifier not in VALID_MODIFIERS:
            raise ValueError(f"Invalid Singmaster move token: '{token}'")
    return tokens

def apply_move(state, move):
    """Problem 3: Return a new 54-sticker list after applying one Singmaster move."""
    tokens=parse_scramble(move)
    if len(tokens)!=1:
        raise ValueError(f"Expected a single move, got: '{move}'")
    token=tokens[0]
    face=token[0]
    modifier=token[1:]
    turns={"": 1, "2": 2, "'": 3}[modifier]
    perm=BASE_MOVES[face]
    new_state=list(state)
    for _ in range(turns):
        new_state=[new_state[idx] for idx in perm]
    return new_state

def apply_algorithm(state, alg):
    """Problem 4: Apply a full algorithm string to `state` and return the new state."""
    current_state=list(state)
    for move in parse_scramble(alg):
        current_state = apply_move(current_state, move)
    return current_state

def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
    if length <=0:
        return ""
    faces=list(BASE_MOVES.keys())
    modifiers=["", "'", "2"]
    scramble=[]
    last_face=None
    second_last_face=None
    while len(scramble)<length:
        face=random.choice(faces)
        if face==last_face:
            continue
        if (
            last_face is not None
            and second_last_face is not None
            and OPPOSITE_FACE.get(face)==last_face
            and face==second_last_face
        ):
            continue
        modifier=random.choice(modifiers)
        scramble.append(f"{face}{modifier}")
        second_last_face=last_face
        last_face=face
    return " ".join(scramble)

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
