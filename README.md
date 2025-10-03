# Kociemba Two-Phase Rubik's Cube Solver (Python)

Two-phase Rubik's Cube solver implemented in Python and split into modules:
- `cube.py` — cubie model and facelet conversion
- `tables.py` — build/load pattern/pruning tables (caches to `tables/*.pkl`)
- `solver.py` — phase-1 and phase-2 IDA* search
- `scramble.py` — scramble utilities
- `main.py` — CLI


