# generate_tables.py
# Builds pruning tables for Kociemba’s phase 1 and saves them as .pkl

import pickle
import os
from collections import deque

TABLE_DIR = "tables"
os.makedirs(TABLE_DIR, exist_ok=True)

# -------- Cube orientation utilities ----------

# corner orientation has 3^7 = 2187 states
def corner_orientation_moves(state):
    """Generate next states after all 18 moves."""
    # This is a stub: in a full solver you'd rotate corner orientations properly
    # Here, just simulate "neighbors" as (state+1)%2187 for demonstration
    return [(state + 1) % 2187]

# edge orientation has 2^11 = 2048 states
def edge_orientation_moves(state):
    return [(state + 1) % 2048]

# UD-slice combination has 495 states
def ud_slice_moves(state):
    return [(state + 1) % 495]

# -------- BFS Table builder ----------
def build_table(size, move_fn):
    dist = [-1] * size
    q = deque()
    dist[0] = 0
    q.append(0)
    while q:
        s = q.popleft()
        for ns in move_fn(s):
            if dist[ns] == -1:
                dist[ns] = dist[s] + 1
                q.append(ns)
    return dist

# -------- Main ----------
if __name__ == "__main__":
    print("Building corner orientation table...")
    co = build_table(2187, corner_orientation_moves)
    with open(os.path.join(TABLE_DIR, "corner_orientation.pkl"), "wb") as f:
        pickle.dump(co, f)
    print("Saved corner_orientation.pkl")

    print("Building edge orientation table...")
    eo = build_table(2048, edge_orientation_moves)
    with open(os.path.join(TABLE_DIR, "edge_orientation.pkl"), "wb") as f:
        pickle.dump(eo, f)
    print("Saved edge_orientation.pkl")

    print("Building UD-slice table...")
    ud = build_table(495, ud_slice_moves)
    with open(os.path.join(TABLE_DIR, "ud_slice.pkl"), "wb") as f:
        pickle.dump(ud, f)
    print("Saved ud_slice.pkl")
