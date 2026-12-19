[![make.fun · u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02](https://make.fun/badge/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02.svg)](https://make.fun/bounty/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02?utm_source=github&utm_medium=readme&utm_campaign=u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02)
[![rank](https://make.fun/badge/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02/stevewhy404/15-puzzle-blitz/rank.svg)](https://make.fun/bounty/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02)
[![reward](https://make.fun/badge/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02/stevewhy404/15-puzzle-blitz/reward.svg)](https://make.fun/bounty/u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02?utm_source=github&utm_medium=readme&utm_campaign=u-kin-15-puzzle-blitz-fastest-exact-solver-wins-adbfbb02)

# 15 Puzzle Blitz: Fastest Exact Solver Wins

`main.py` (Python 3.13, standard library only) reads the single puzzle in `/input/<id>.in` — `N` (3 or 4), then the `N`×`N` board with `0` as the blank — and writes the blank's moves (`U`/`D`/`L`/`R`, one line) to `/output/<id>.out`. Input/output directories can be overridden with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`.

Any legal solving sequence passes, shortest or not, so the solver runs a greedy best-first search ordered by Manhattan distance plus twice the linear-conflict count instead of an exact IDA*/A*. That expands only a few hundred states on boards whose shortest solution is 36–51 moves. The board is kept as `bytes` (hashing and comparison in C), Manhattan distance is updated incrementally from the moved tile, and linear conflicts are cached per row/column line — a move changes one row and one column, so nearly every lookup is a cache hit. The move straight back to the previous blank cell is never generated, and heuristic ties break on the state bytes, so two runs write identical output.

Verified on the kit's public examples (all four solve, including the 44-move practice board and the already-solved board), on a hardest 3×3 board (31-move optimum), and on generated 4×4 boards scrambled by 100–259 random blank moves: every answer checked legal and ending solved, worst run well inside the 1.8 s cap.

## Run it

```sh
mkdir -p /tmp/in /tmp/out
printf '4\n2 3 12 5\n8 4 14 7\n0 9 15 11\n1 10 13 6\n' > /tmp/in/p1-practice.in
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/p1-practice.out
```
