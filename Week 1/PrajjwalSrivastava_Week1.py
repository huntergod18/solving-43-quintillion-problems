
import random
from cube_constants import SOLVED_STATE, BASE_MOVES, OPPOSITE_FACE

VALID_MODIFIERS = {"", "'", "2"}


def get_solved_cube():
    return list(SOLVED_STATE)


def is_solved(state):
    for face in range(6):
        stickers = state[face * 9:(face + 1) * 9]
        if not all(sticker == stickers[0] for sticker in stickers):
            return False

    centers = [state[i] for i in [4, 13, 22, 31, 40, 49]]
    return len(set(centers)) == 6


def parse_scramble(alg):
    tokens = alg.split()

    for token in tokens:
        if token[0] not in BASE_MOVES or token[1:] not in VALID_MODIFIERS:
            raise ValueError(f"Invalid move: {token}")

    return tokens


def apply_move(state, move):
    if move[0] not in BASE_MOVES or move[1:] not in VALID_MODIFIERS:
        raise ValueError(f"Invalid move: {move}")

    m = move[0]
    modifier = move[1:]

    turns = {
        "": 1,
        "'": 3,
        "2": 2
    }[modifier]

    new = list(state)

    for _ in range(turns):
        new = [new[BASE_MOVES[m][i]] for i in range(54)]

    return new


def apply_algorithm(state, alg):
    new = list(state)

    for move in parse_scramble(alg):
        new = apply_move(new, move)

    return new


def generate_scramble(length=20):
    scramble = []
    previous = None

    for _ in range(length):
        valid = [
            m for m in BASE_MOVES
            if m != previous and m != OPPOSITE_FACE[previous]
        ] if previous else list(BASE_MOVES)

        move = random.choice(valid)
        modifier = random.choice(list(VALID_MODIFIERS))

        scramble.append(move + modifier)
        previous = move

    return " ".join(scramble)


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
        assert is_solved(s)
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
