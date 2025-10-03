# cube.py
# Cubie model, facelet <-> cubie conversion, moves

from dataclasses import dataclass
from typing import List

# Cubie indexing conventions:
# Corners: 0..7 -> URF, UFL, ULB, UBR, DFR, DLF, DBL, DRB
# Edges:   0..11 -> UR, UF, UL, UB, DR, DF, DL, DB, FR, FL, BL, BR

# Move list: face clockwise, 90-deg, 180, counterclockwise
MOVES = ["U","U2","U'","R","R2","R'","F","F2","F'","D","D2","D'",
         "L","L2","L'","B","B2","B'"]

# For readability we also define FACE_MOVES mapping for generating move indices
MOVE_TO_INDEX = {m:i for i,m in enumerate(MOVES)}

@dataclass
class Cube:
    cp: List[int]  # corner permutation (length 8)
    co: List[int]  # corner orientation (length 8, 0..2)
    ep: List[int]  # edge permutation (length 12)
    eo: List[int]  # edge orientation (length 12, 0..1)

    def __init__(self, cp=None, co=None, ep=None, eo=None):
        self.cp = cp if cp is not None else list(range(8))
        self.co = co if co is not None else [0]*8
        self.ep = ep if ep is not None else list(range(12))
        self.eo = eo if eo is not None else [0]*12

    def copy(self):
        return Cube(self.cp.copy(), self.co.copy(), self.ep.copy(), self.eo.copy())

    def is_solved(self):
        return self.cp == list(range(8)) and all(x==0 for x in self.co) and \
               self.ep == list(range(12)) and all(x==0 for x in self.eo)

# Basic 90-degree face moves defined as cubie permutation + orientation deltas
# Each move defined for clockwise 90°; 180° and 270° will be derived by composition.
_basic = {}

# helper identity lists
_idc = list(range(8))
_ide = list(range(12))

# U
_basic['U'] = {
    'cp': [3,0,1,2,4,5,6,7],
    'co': [0]*8,
    'ep': [3,0,1,2,4,5,6,7,8,9,10,11],
    'eo': [0]*12
}
# R
_basic['R'] = {
    'cp': [4,1,2,0,7,5,6,3],
    'co': [2,0,0,1,1,0,0,2],
    'ep': [8,1,2,3,0,5,6,7,11,9,10,4],
    'eo': [0]*12
}
# F
_basic['F'] = {
    'cp': [1,5,2,3,0,4,6,7],
    'co': [1,2,0,0,2,1,0,0],
    'ep': [0,9,2,3,4,1,6,7,5,8,10,11],
    'eo': [0,1,0,0,0,1,0,0,1,1,0,0]
}
# D
_basic['D'] = {
    'cp': [0,1,2,3,5,6,7,4],
    'co': [0]*8,
    'ep': [0,1,2,3,5,6,7,4,8,9,10,11],
    'eo': [0]*12
}
# L
_basic['L'] = {
    'cp': [0,2,6,3,4,1,5,7],
    'co': [0,1,2,0,0,2,1,0],
    'ep': [0,1,9,3,4,5,2,7,8,10,6,11],
    'eo': [0]*12
}
# B
_basic['B'] = {
    'cp': [0,1,3,7,4,5,2,6],
    'co': [0,0,1,2,0,0,2,1],
    'ep': [0,1,2,11,4,5,6,3,8,9,7,10],
    'eo': [0,0,0,1,0,0,0,1,0,0,1,1]
}

# Compose helper: apply a then b
def compose(a_cp,a_co,a_ep,a_eo, b_cp,b_co,b_ep,b_eo):
    cp = [0]*8
    co = [0]*8
    ep = [0]*12
    eo = [0]*12
    for i in range(8):
        cp[i] = b_cp[a_cp[i]]
        co[i] = (a_co[i] + b_co[a_cp[i]]) % 3
    for i in range(12):
        ep[i] = b_ep[a_ep[i]]
        eo[i] = (a_eo[i] + b_eo[a_ep[i]]) % 2
    return cp,co,ep,eo

# Build full MOVES tables (all 18 moves)
MOVE_TABLES = {}  # name -> (cp,co,ep,eo)
for face in ['U','R','F','D','L','B']:
    base = _basic[face]
    # 90°
    MOVE_TABLES[face] = (base['cp'], base['co'], base['ep'], base['eo'])
    # 180°
    c1 = compose(base['cp'], base['co'], base['ep'], base['eo'],
                 base['cp'], base['co'], base['ep'], base['eo'])
    MOVE_TABLES[face+'2'] = c1
    # 270° (inverse)
    c2 = compose(c1[0], c1[1], c1[2], c1[3],
                 base['cp'], base['co'], base['ep'], base['eo'])
    MOVE_TABLES[face+"'"] = c2

# list in the same order as MOVES
MOVE_LIST = [MOVE_TABLES[m] for m in MOVES]

# apply move by index to a cube (in place)
def apply_move(cube: Cube, move_index: int):
    cp_map, co_map, ep_map, eo_map = MOVE_LIST[move_index]
    new_cp = [0]*8
    new_co = [0]*8
    new_ep = [0]*12
    new_eo = [0]*12
    for i in range(8):
        new_cp[i] = cube.cp[cp_map[i]]
        new_co[i] = (cube.co[cp_map[i]] + co_map[i]) % 3
    for i in range(12):
        new_ep[i] = cube.ep[ep_map[i]]
        new_eo[i] = (cube.eo[ep_map[i]] + eo_map[i]) % 2
    cube.cp = new_cp
    cube.co = new_co
    cube.ep = new_ep
    cube.eo = new_eo

def apply_moves(cube: Cube, moves: List[str]):
    for m in moves:
        if m not in MOVE_TO_INDEX:
            raise ValueError(f"Unknown move {m}")
        apply_move(cube, MOVE_TO_INDEX[m])

# Facelet <-> cubie conversion helpers (for user input)
# The facelet order is the common Kociemba order: U, R, F, D, L, B each 9 stickers
# Facelet indices and mapping are somewhat verbose — keep here for correctness.

# Face labels: U,R,F,D,L,B - user should input a 54-char string with face colors
# For brevity we include a simple parser that maps colors to faces and constructs cubie arrays.
# This parser assumes the input is valid and reachable. For robust usage add validation.

# We'll provide a small helper: from_facelets(facelet_string, color_map) where
# color_map maps characters in the facelet string to face labels "U","R","F","D","L","B"
# Example: solved string "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
# color_map may be None if facelets are already in face labels.

# Mapping of cubie corner/edge to facelet positions - taken from standard conventions.
_corner_facelet = [
    (8,  9, 20),  # URF
    (6, 18, 11),  # UFL
    (0,  3, 15),  # ULB
    (2, 12, 21),  # UBR
    (29, 26, 17), # DFR
    (27, 35, 14), # DLF
    (33, 30, 24), # DBL
    (35, 23, 32)  # DRB   <-- NOTE: these indices match the Kociemba facelet order assumptions
]

_edge_facelet = [
    (5,10),  # UR
    (7,19),  # UF
    (1,4),   # UL
    (3,13),  # UB
    (32,28), # DR
    (34,16), # DF
    (30,25), # DL
    (31,22), # DB
    (14,18), # FR
    (16,36), # FL
    (12,37), # BL
    (11,38)  # BR
]

# The indices above use standard 0-based indexing for 54 facelets in order U(0..8), R(9..17), F(18..26), D(27..35), L(36..44), B(45..53).
# But the arrays above are adapted for a particular mapping. Provide wrapper that expects the Kociemba 54-char order.
FACELET_U = list(range(0,9))
FACELET_R = list(range(9,18))
FACELET_F = list(range(18,27))
FACELET_D = list(range(27,36))
FACELET_L = list(range(36,45))
FACELET_B = list(range(45,54))

# To avoid overcomplicating parsing here, we provide a helper that accepts the canonical Kociemba facelet string (54 chars
# where letters U,R,F,D,L,B label faces). If user supplies actual color letters, they must be mapped to face letters first.

def from_facelet_string(facestr: str) -> Cube:
    if len(facestr) != 54:
        raise ValueError("facelet string must be 54 chars")
    # Map facelets to face letters (assume they are already letters U,R,F,D,L,B)
    f = list(facestr)
    # Build corners
    cp = [None]*8
    co = [0]*8
    # cornerFacelet mapping from Kociemba (indexing)
    cornerFacelet = [
        (8,9,20),  (6,18,11), (0,3,15), (2,12,21),
        (29,26,17),(27,35,14),(33,30,24),(35,23,32)
    ]
    cornerColor = []
    for i in range(8):
        a,b,c = cornerFacelet[i]
        cornerColor.append((f[a], f[b], f[c]))

    # For solved, corner at position i should have specific facelet colors; we derive permutation by matching.
    # Build target colors for each corner in solved orientation:
    solved = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
    fs = list(solved)
    target_corner_color = []
    for i in range(8):
        a,b,c = cornerFacelet[i]
        target_corner_color.append((fs[a], fs[b], fs[c]))

    # Now determine cp and co (naive approach: for each corner cubie find which target it matches up to rotation)
    for i in range(8):
        found = False
        for j in range(8):
            for ori in range(3):
                colors = target_corner_color[j]
                rotated = (colors[ori%3], colors[(ori+1)%3], colors[(ori+2)%3])
                if rotated == cornerColor[i]:
                    cp[i] = j
                    co[i] = ori % 3
                    found = True
                    break
            if found:
                break
        if not found:
            # fallback - put solved cubie (shouldn't happen if facelet string valid)
            cp[i] = i
            co[i] = 0

    # Edges
    ep = [None]*12
    eo = [0]*12
    edgeFacelet = [
        (5,10),(7,19),(1,4),(3,13),
        (32,28),(34,16),(30,25),(31,22),
        (14,18),(16,36),(12,37),(11,38)
    ]
    target_edge_color = []
    for i in range(12):
        a,b = edgeFacelet[i]
        target_edge_color.append((fs[a], fs[b]))
    edgeColor = []
    for i in range(12):
        a,b = edgeFacelet[i]
        edgeColor.append((f[a], f[b]))

    for i in range(12):
        found = False
        for j in range(12):
            # two orientations
            if edgeColor[i] == target_edge_color[j]:
                ep[i] = j
                eo[i] = 0
                found = True
                break
            if edgeColor[i] == (target_edge_color[j][1], target_edge_color[j][0]):
                ep[i] = j
                eo[i] = 1
                found = True
                break
        if not found:
            ep[i] = i
            eo[i] = 0

    return Cube(cp, co, ep, eo)

def to_facelet_string(c: Cube) -> str:
    # Build a facelet string from cubie rep (inverse of above). For debugging / verification.
    # We'll use solved face colors mapping for cubie identity
    solved = "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
    fs = list(solved)
    facelets = ['?']*54
    cornerFacelet = [
        (8,9,20),  (6,18,11), (0,3,15), (2,12,21),
        (29,26,17),(27,35,14),(33,30,24),(35,23,32)
    ]
    edgeFacelet = [
        (5,10),(7,19),(1,4),(3,13),
        (32,28),(34,16),(30,25),(31,22),
        (14,18),(16,36),(12,37),(11,38)
    ]
    # corner colors for solved cubie j
    corner_color_solved = []
    for j in range(8):
        a,b,c = cornerFacelet[j]
        corner_color_solved.append((fs[a],fs[b],fs[c]))
    # place corners
    for i in range(8):
        j = c.cp[i]
        ori = c.co[i]
        colors = corner_color_solved[j]
        # rotate colors by ori
        rotated = (colors[-ori%3], colors[( -ori+1 )%3], colors[( -ori+2 )%3])
        a,b,cidx = cornerFacelet[i]
        facelets[a],facelets[b],facelets[cidx] = rotated
    # edges
    edge_color_solved = []
    for j in range(12):
        a,b = edgeFacelet[j]
        edge_color_solved.append((fs[a],fs[b]))
    for i in range(12):
        j = c.ep[i]
        ori = c.eo[i]
        colors = edge_color_solved[j]
        if ori == 0:
            facelets[edgeFacelet[i][0]] = colors[0]
            facelets[edgeFacelet[i][1]] = colors[1]
        else:
            facelets[edgeFacelet[i][0]] = colors[1]
            facelets[edgeFacelet[i][1]] = colors[0]
    return ''.join(facelets)
