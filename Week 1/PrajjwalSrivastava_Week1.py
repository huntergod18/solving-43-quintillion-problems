import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}


def get_solved_cube():
   return list(SOLVED_STATE)


def is_solved(state):
    if (state == SOLVED_STATE):
        return True
    return False


def parse_scramble(alg):
    token = alg.split()
    return token


def apply_move(state, move):
   new = [0]*54 
   for i in range(54):
        new[i] = state[BASE_MOVES[move][i]]
    return new


def apply_algorithm(state, alg):
    moves = parse_scramble(alg)
    for m in moves:
        state = apply_move(state,m)
    return state


def generate_scramble(length=20):
    """Problem 5: Generate a valid random WCA-style scramble string of `length` moves."""
    scramble = [""]*length
    move = " "
    for i in range(length):
       valid = [m in BASE_MOVES if m!=move]
       move = random.choice(valid)
       scramble[i] = move + random.choice(VALID_MODIFIERS) 
    return scramble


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
