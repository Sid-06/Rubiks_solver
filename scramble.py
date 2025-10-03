# scramble.py
# utilities to generate and validate scrambles

import random
from cube import MOVES

def random_scramble(length=25):
    # Generate a scramble in standard notation (prevent trivial repeats on same face)
    res = []
    last_face = None
    for _ in range(length):
        m = random.choice(MOVES)
        # avoid same face as previous
        while last_face is not None and m[0] == last_face:
            m = random.choice(MOVES)
        res.append(m)
        last_face = m[0]
    return ' '.join(res)

def parse_scramble(str_scramble: str):
    # returns list of moves (validated)
    tokens = [t.strip() for t in str_scramble.split() if t.strip()]
    from cube import MOVE_TO_INDEX
    for t in tokens:
        if t not in MOVE_TO_INDEX:
            raise ValueError(f"Invalid move token: {t}")
    return tokens
