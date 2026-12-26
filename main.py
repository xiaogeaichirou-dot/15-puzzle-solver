#!/usr/bin/env python3
"""Optimal 15-puzzle solver (stdin -> minimum number of moves).

Input:  4 lines of 4 space-separated integers 0..15 (0 = blank), on stdin.
Output: a single integer, the minimum number of single-tile slides
        to reach 1 2 3 4 / 5 6 7 8 / 9 10 11 12 / 13 14 15 0.

Method: IDA* with an admissible heuristic
    Manhattan distance + 2 * (linear conflicts),
both maintained incrementally on every move.  Standard library
only, deterministic, no network, no files.
"""
import sys

sys.setrecursionlimit(10000)

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0)

# goal row / col for each tile (tile 0 unused)
GR = [0] * 16
GC = [0] * 16
for t in range(1, 16):
    GR[t] = (t - 1) // 4
    GC[t] = (t - 1) % 4

# MD[t][pos]
MD = [[0] * 16 for _ in range(16)]
for t in range(1, 16):
    for p in range(16):
        MD[t][p] = abs(p // 4 - GR[t]) + abs(p % 4 - GC[t])

# neighbours[blank] = tuple of tile positions that can slide into blank
NEIGH = []
for b in range(16):
    r, c = b // 4, b % 4
    ns = []
    if r > 0:
        ns.append(b - 4)
    if r < 3:
        ns.append(b + 4)
    if c > 0:
        ns.append(b - 1)
    if c < 3:
        ns.append(b + 1)
    NEIGH.append(tuple(ns))


def solve(board):
    """board: list of 16 ints. Return minimum moves, or -1 if unsolvable."""
    # solvability: inversions + blank row from bottom (1-based)
    inv = 0
    flat = [x for x in board if x != 0]
    for i in range(len(flat)):
        fi = flat[i]
        for j in range(i + 1, len(flat)):
            if fi > flat[j]:
                inv += 1
    blank = board.index(0)
    blank_row_from_bottom = 4 - (blank // 4)
    if (blank_row_from_bottom % 2 == 0) != (inv % 2 == 1):
        return -1

    # --- heuristic state (mutable, updated incrementally) ---
    md = 0
    for p, t in enumerate(board):
        if t:
            md += MD[t][p]

    def lc_row(r):
        # tiles in row r that belong in row r, in reversed goal order
        seq = []
        base = r * 4
        for c in range(4):
            t = board[base + c]
            if t and GR[t] == r:
                seq.append(GC[t])
        n = 0
        for i in range(len(seq)):
            si = seq[i]
            for j in range(i + 1, len(seq)):
                if si > seq[j]:
                    n += 1
        return n

    def lc_col(c):
        seq = []
        for r in range(4):
            t = board[r * 4 + c]
            if t and GC[t] == c:
                seq.append(GR[t])
        n = 0
        for i in range(len(seq)):
            si = seq[i]
            for j in range(i + 1, len(seq)):
                if si > seq[j]:
                    n += 1
        return n

    lc_r = [lc_row(r) for r in range(4)]
    lc_c = [lc_col(c) for c in range(4)]
    lc = sum(lc_r) + sum(lc_c)

    state = {"md": md, "lc": lc}

    # IDA*
    bound = state["md"] + 2 * state["lc"]
    if bound == 0:
        return 0

    # local aliases for speed
    b = board  # mutable list, swapped in place
    md_table = MD
    neigh = NEIGH

    # For move ordering we precompute, for each blank, the moves
    # sorted by Manhattan delta of the sliding tile (cheap, static).
    # (Ordering by delta is computed on the fly in dfs; keep it simple.)

    found = -1

    # Recursive DFS; returns the minimum f-value exceeding bound,
    # or -1 (via closure) when the goal is found.
    def dfs(g, bound, prev_blank, blank_pos):
        # returns min next bound, or -1 if found
        h = state["md"] + 2 * state["lc"]
        f = g + h
        if f > bound:
            return f
        if h == 0:
            return -1
        min_next = 1 << 30
        # generate moves, best-first by Manhattan delta
        moves = []
        for tp in neigh[blank_pos]:
            t = b[tp]
            d = md_table[t][blank_pos] - md_table[t][tp]
            moves.append((d, tp, t))
        moves.sort()
        for _d, tp, t in moves:
            if tp == prev_blank:
                continue
            # --- apply move: tile t from tp to blank_pos ---
            r_p, c_p = tp // 4, tp % 4
            r_b, c_b = blank_pos // 4, blank_pos % 4
            old_md = state["md"]
            old_lc = state["lc"]
            if r_p == r_b:  # horizontal: row r_p, cols c_p and c_b change
                saved = (lc_r[r_p], lc_c[c_p], lc_c[c_b])
                b[blank_pos], b[tp] = t, 0
                state["md"] = old_md + md_table[t][blank_pos] - md_table[t][tp]
                lc_r[r_p] = lc_row(r_p)
                lc_c[c_p] = lc_col(c_p)
                lc_c[c_b] = lc_col(c_b)
                state["lc"] = old_lc - saved[0] - saved[1] - saved[2] \
                    + lc_r[r_p] + lc_c[c_p] + lc_c[c_b]
                res = dfs(g + 1, bound, blank_pos, tp)
                # undo
                b[blank_pos], b[tp] = 0, t
                state["md"] = old_md
                state["lc"] = old_lc
                lc_r[r_p], lc_c[c_p], lc_c[c_b] = saved
            else:  # vertical: col c_p, rows r_p and r_b change
                saved = (lc_c[c_p], lc_r[r_p], lc_r[r_b])
                b[blank_pos], b[tp] = t, 0
                state["md"] = old_md + md_table[t][blank_pos] - md_table[t][tp]
                lc_c[c_p] = lc_col(c_p)
                lc_r[r_p] = lc_row(r_p)
                lc_r[r_b] = lc_row(r_b)
                state["lc"] = old_lc - saved[0] - saved[1] - saved[2] \
                    + lc_c[c_p] + lc_r[r_p] + lc_r[r_b]
                res = dfs(g + 1, bound, blank_pos, tp)
                b[blank_pos], b[tp] = 0, t
                state["md"] = old_md
                state["lc"] = old_lc
                lc_c[c_p], lc_r[r_p], lc_r[r_b] = saved
            if res == -1:
                return -1
            if res < min_next:
                min_next = res
        return min_next

    while True:
        res = dfs(0, bound, -1, blank)
        if res == -1:
            return bound  # goal reached at depth == bound (IDA* invariant)
        if res >= (1 << 29):
            return -1
        bound = res


def main():
    data = sys.stdin.read().strip().split()
    if not data:
        return
    nums = [int(x) for x in data]
    # A test file holds several boards, 4 lines / 16 numbers each,
    # answered with one number a line, in the same order.
    out = []
    for i in range(0, len(nums) - 15, 16):
        out.append(str(solve(nums[i:i + 16])))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
