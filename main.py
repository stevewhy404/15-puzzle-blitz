"""15 Puzzle Blitz solver.

Reads the single puzzle in the input directory (/input/<id>.in, or
$MAKEFUN_INPUT_DIR) and writes the blank's moves to the matching file in
the output directory (/output/<id>.out, or $MAKEFUN_OUTPUT_DIR).

Method: greedy best-first search ordered by Manhattan distance plus twice
the linear-conflict count. Any legal solving sequence passes, so the
search does not need to be optimal; ordering purely by the heuristic
expands only a few hundred states on boards whose shortest solution is
36-51 moves, far fewer than an exact IDA*/A* search visits.

State is the board as bytes (one byte per cell, row-major), which hashes
and compares in C. Manhattan distance is updated incrementally from the
moved tile. Linear conflicts are counted per row/column line and cached
by the line's bytes: a move changes only one row and one column, so
almost every line lookup in the search is a cache hit.
"""

import heapq
import os


def solve(n, tiles):
    """Return a move string (U/D/L/R, moves of the blank) solving tiles."""
    size = n * n
    goal = bytes(range(1, size)) + b"\0"
    start = bytes(tiles)
    if start == goal:
        return ""

    # Goal row/column of each tile, and Manhattan distance dist[tile][pos]
    # flattened to dist[tile * size + pos].
    goal_row = [0] * size
    goal_col = [0] * size
    for tile in range(1, size):
        goal_row[tile], goal_col[tile] = divmod(tile - 1, n)
    dist = [0] * (size * size)
    for tile in range(1, size):
        base = tile * size
        gr, gc = goal_row[tile], goal_col[tile]
        for pos in range(size):
            row, col = divmod(pos, n)
            dist[base + pos] = abs(row - gr) + abs(col - gc)

    # Legal blank moves per cell: (new blank cell, move letter).
    moves_from = []
    for pos in range(size):
        row, col = divmod(pos, n)
        cell_moves = []
        if row > 0:
            cell_moves.append((pos - n, "U"))
        if row < n - 1:
            cell_moves.append((pos + n, "D"))
        if col > 0:
            cell_moves.append((pos - 1, "L"))
        if col < n - 1:
            cell_moves.append((pos + 1, "R"))
        moves_from.append(cell_moves)

    # Linear-conflict count of one line (a row or a column, as bytes),
    # cached per line index. A conflict is a pair of tiles that both
    # belong to this line but stand in the wrong order along it; each
    # such pair forces at least two extra moves.
    row_cache = [dict() for _ in range(n)]
    col_cache = [dict() for _ in range(n)]

    def line_conflicts(line, index, is_row):
        order = []
        for tile in line:
            if tile:
                if is_row:
                    if goal_row[tile] == index:
                        order.append(goal_col[tile])
                elif goal_col[tile] == index:
                    order.append(goal_row[tile])
        conflicts = 0
        for i in range(len(order)):
            ahead = order[i]
            for j in range(i + 1, len(order)):
                if ahead > order[j]:
                    conflicts += 1
        return conflicts

    def heuristic(state, manhattan):
        conflicts = 0
        for r in range(n):
            line = state[r * n:(r + 1) * n]
            cache = row_cache[r]
            value = cache.get(line)
            if value is None:
                value = line_conflicts(line, r, True)
                cache[line] = value
            conflicts += value
        for c in range(n):
            line = state[c::n]
            cache = col_cache[c]
            value = cache.get(line)
            if value is None:
                value = line_conflicts(line, c, False)
                cache[line] = value
            conflicts += value
        return manhattan + 2 * conflicts

    manhattan = sum(dist[tile * size + pos]
                    for pos, tile in enumerate(tiles) if tile)
    blank = tiles.index(0)

    # Heap entries: (heuristic, state, depth, blank, manhattan, prev blank).
    # Ties on the heuristic fall to the state bytes, so runs are identical.
    heap = [(heuristic(start, manhattan), start, 0, blank, manhattan, -1)]
    best_depth = {start: 0}
    parent = {start: None}
    push = heapq.heappush
    pop = heapq.heappop

    while heap:
        _, state, depth, blank, manhattan, prev_blank = pop(heap)
        if depth != best_depth.get(state):
            continue
        if state == goal:
            moves = []
            while parent[state] is not None:
                state, move = parent[state]
                moves.append(move)
            return "".join(reversed(moves))
        next_depth = depth + 1
        for next_blank, move in moves_from[blank]:
            if next_blank == prev_blank:
                continue
            board = bytearray(state)
            tile = board[next_blank]
            board[blank] = tile
            board[next_blank] = 0
            next_state = bytes(board)
            if next_depth < best_depth.get(next_state, size * size):
                best_depth[next_state] = next_depth
                parent[next_state] = (state, move)
                next_manhattan = (manhattan + dist[tile * size + blank]
                                  - dist[tile * size + next_blank])
                push(heap, (heuristic(next_state, next_manhattan),
                            next_state, next_depth, next_blank,
                            next_manhattan, blank))
    return ""  # Unreachable: every board in the task is solvable.


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = sorted(f for f in os.listdir(input_dir) if f.endswith(".in"))[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    n = numbers[0]
    answer = solve(n, numbers[1:1 + n * n])
    os.makedirs(output_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write(answer + "\n")


if __name__ == "__main__":
    main()
