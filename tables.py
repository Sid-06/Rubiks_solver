# tables.py
# Build and cache move tables and pruning tables used by the Kociemba solver.

import os
import pickle
from collections import deque
from cube import Cube, MOVE_TO_INDEX, MOVES, apply_move, MOVE_LIST
from typing import List, Tuple

TABLE_DIR = "tables"
os.makedirs(TABLE_DIR, exist_ok=True)

# -------------------------
# indexing helpers: corner orientation, edge orientation, UD-slice (edges in middle slice)
# used for Phase 1 heuristic
# -------------------------

def corner_orientation_to_index(co):
    # uses first 7 corners; last is dependent
    idx = 0
    for i in range(7):
        idx = idx*3 + co[i]
    return idx

def index_to_corner_orientation(idx):
    co = [0]*8
    s = idx
    total = 0
    for i in reversed(range(7)):
        co[i] = s % 3
        total += co[i]
        s //= 3
    co[7] = (-total) % 3
    return co

def edge_orientation_to_index(eo):
    idx = 0
    for i in range(11):
        idx = (idx<<1) | (eo[i] & 1)
    return idx

def index_to_edge_orientation(idx):
    eo = [0]*12
    s = idx
    total = 0
    for i in reversed(range(11)):
        eo[i] = s & 1
        total += eo[i]
        s >>= 1
    eo[11] = total & 1
    return eo

# UD-slice index: which edges are in middle slice (FR,FL,BL,BR) positions (8..11 in some representations).
# We'll use combination index of the 12 edges choose 4 where edges {8,9,10,11} (FR,FL,BL,BR) are in which positions.
from math import comb
def ud_slice_to_index(ep):
    # positions that contain the slice edges (8..11). record positions indices of slice edges among 12, sorted.
    loc = []
    for i in range(12):
        if ep[i] >= 8:  # edge id in {8,9,10,11}
            loc.append(i)
    # compute combination index among 12 choose 4 lexicographically
    # standard combinatorial number system
    idx = 0
    k = 4
    x = 0
    for i in range(12):
        if x >= k:
            break
        if i in loc:
            x += 1
        else:
            # count how many combinations skip? simpler to compute by enumerating
            pass
    # simpler approach: enumerate all combinations and map to index (12 choose 4 = 495)
    # generate all combos and return index
    from itertools import combinations
    combos = list(combinations(range(12),4))
    loct = tuple(loc)
    return combos.index(lokt)

def index_to_ud_slice(idx):
    from itertools import combinations
    combos = list(combinations(range(12),4))
    return combos[idx]

# -------------------------
# Build Phase1 PDB: combine corner orientation, edge orientation, ud-slice
# We will compute distances by BFS from solved state over all 18 moves
# -------------------------
def build_phase1_pdb(save=True):
    # sizes
    csize = 3**7  # 2187
    esize = 1<<11  # 2048
    ssize = comb(12,4)  # 495
    total = csize * esize * ssize  # huge if combined fully; instead we compute a composite heuristic by storing:
    # We'll build three separate tables:
    # - corner orientation dist (2187)
    # - edge orientation dist (2048)
    # - ud-slice dist (495)
    # Then heuristic = max(corner_dist, edge_dist, ud_dist)
    cd_path = os.path.join(TABLE_DIR, "corner_orientation.pkl")
    ed_path = os.path.join(TABLE_DIR, "edge_orientation.pkl")
    sd_path = os.path.join(TABLE_DIR, "ud_slice.pkl")

    if os.path.exists(cd_path) and os.path.exists(ed_path) and os.path.exists(sd_path):
        with open(cd_path,'rb') as f:
            corner = pickle.load(f)
        with open(ed_path,'rb') as f:
            edge = pickle.load(f)
        with open(sd_path,'rb') as f:
            slice_db = pickle.load(f)
        return corner, edge, slice_db

    # BFS for corner orientation
    corner = [-1]*(3**7)
    start = corner_orientation_to_index([0]*8)
    corner[start] = 0
    q = deque()
    q.append(Cube())  # solved
    q_idx = deque()
    q_idx.append(start)
    while q:
        c = q.popleft()
        ci = q_idx.popleft()
        d = corner[ci]
        for m in range(len(MOVES)):
            nc = c.copy()
            apply_move(nc, m)
            ni = corner_orientation_to_index(nc.co)
            if corner[ni] == -1:
                corner[ni] = d + 1
                q.append(nc)
                q_idx.append(ni)

    # BFS for edge orientation
    edge = [-1]*(1<<11)
    start_ei = edge_orientation_to_index([0]*12)
    edge[start_ei] = 0
    q = deque([Cube()])
    q_idx = deque([start_ei])
    while q:
        c = q.popleft()
        ci = q_idx.popleft()
        d = edge[ci]
        for m in range(len(MOVES)):
            nc = c.copy()
            apply_move(nc, m)
            ni = edge_orientation_to_index(nc.eo)
            if edge[ni] == -1:
                edge[ni] = d + 1
                q.append(nc)
                q_idx.append(ni)

    # BFS for UD slice
    from itertools import combinations
    slice_db = [-1]*comb(12,4)
    start_slice = ud_slice_to_index(list(range(12)))  # solved cube has edges 8..11 in positions 8..11, but ud_slice_to_index expects positions; simpler compute directly
    # Instead build by enumerating all positions for given Cube
    slice_db = [-1]*comb(12,4)
    start_cube = Cube()
    # compute index of solved cube's ud-slice
    solved_positions = []
    for i in range(12):
        if start_cube.ep[i] >= 8:
            solved_positions.append(i)
    from itertools import combinations
    combos = list(combinations(range(12),4))
    solved_index = combos.index(tuple(solved_positions))
    slice_db[solved_index] = 0
    q = deque([start_cube])
    q_idx = deque([solved_index])
    while q:
        c = q.popleft()
        ci = q_idx.popleft()
        d = slice_db[ci]
        for m in range(len(MOVES)):
            nc = c.copy()
            apply_move(nc, m)
            pos = tuple(i for i in range(12) if nc.ep[i] >= 8)
            ni = combos.index(pos)
            if slice_db[ni] == -1:
                slice_db[ni] = d + 1
                q.append(nc)
                q_idx.append(ni)

    if save:
        with open(cd_path,'wb') as f:
            pickle.dump(corner, f)
        with open(ed_path,'wb') as f:
            pickle.dump(edge, f)
        with open(sd_path,'wb') as f:
            pickle.dump(slice_db, f)
    return corner, edge, slice_db

# -------------------------
# Phase2 tables (reduced state spaces)
# For simplicity we will generate modest tables:
# - corner permutation index (0..40319)
# - edge permutation index for corners/edges that remain in phase2 (we'll use a simple permutation index)
# In production you'd use more tailored indices; this educational implementation uses simpler maps.
# -------------------------

# factorial helper
def fact(n):
    r=1
    for i in range(2,n+1): r*=i
    return r

# permutation to index (Lehmer code)
def perm_to_index(perm):
    n = len(perm)
    idx = 0
    used = [False]*n
    for i in range(n):
        smaller = 0
        for j in range(perm[i]):
            if not used[j]:
                smaller += 1
        idx = idx*(n-i) + (perm[i]-smaller)
        used[perm[i]] = True
    return idx

def index_to_perm(idx, n):
    # returns permutation of size n for Lehmer code idx
    seq = list(range(n))
    res = []
    for i in range(n,0,-1):
        f = fact(i-1)
        pos = idx // f
        idx = idx % f
        res.append(seq.pop(pos))
    return res

# Save/load helpers for generic tables
def save_table(obj, name):
    path = os.path.join(TABLE_DIR, name)
    with open(path,'wb') as f:
        pickle.dump(obj,f)

def load_table(name):
    path = os.path.join(TABLE_DIR, name)
    if not os.path.exists(path):
        return None
    with open(path,'rb') as f:
        return pickle.load(f)
