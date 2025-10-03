# main.py
# CLI for the solver
import argparse
from solver import kociemba_solve
from scramble import random_scramble, parse_scramble
from cube import from_facelet_string

def main():
    ap = argparse.ArgumentParser(prog="kociemba_solver", description="Kociemba two-phase solver (educational Python port)")
    ap.add_argument("--facelets", "-f", help="54-char facelet string (U,R,F,D,L,B letters). If omitted, you can provide --scramble", default=None)
    ap.add_argument("--scramble", "-s", help="Scramble in human moves (e.g. \"R U R' U'\")", default=None)
    ap.add_argument("--random", "-r", help="Generate random scramble (length)", type=int, default=0)
    ap.add_argument("--max-p1", type=int, default=12)
    ap.add_argument("--max-p2", type=int, default=20)
    ap.add_argument("--time", type=float, default=60.0)
    args = ap.parse_args()

    if args.random:
        scr = random_scramble(args.random)
        print("Random scramble:", scr)
        # apply scramble to solved cube to get facelets - we'll use kociemba package style solved string
        # For simplicity, user can instead pass facelet string directly.
        print("To solve this scramble: generate facelet string by applying moves (helper not implemented in CLI).")
        return

    if args.scramble:
        # user provided human-face moves; convert to facelets by applying to solved cube
        moves = parse_scramble(args.scramble)
        from cube import Cube, apply_moves, to_facelet_string
        c = Cube()
        apply_moves(c, moves)
        facelets = to_facelet_string(c)
        print("Derived facelet string:", facelets)
        facelet_str = facelets
    elif args.facelets:
        facelet_str = args.facelets
    else:
        ap.print_help()
        return

    sol, info = kociemba_solve(facelet_str, max_p1=args.max_p1, max_p2=args.max_p2, tlimit=args.time)
    if sol is None:
        print("No solution:", info)
    else:
        print("Solution:", ' '.join(sol))
        print(info)

if __name__ == "__main__":
    main()
