# Sliding 15-Puzzle Blitz: Fastest Solver

Optimal 15-puzzle solver in Python 3 (standard library only, offline, deterministic).

## Usage

```sh
python3 main.py < sample.txt
```

Input: 4 lines of 4 space-separated integers 0–15 (0 = blank), on stdin.
Output: a single integer — the minimum number of single-tile slides to reach

```
1 2 3 4
5 6 7 8
9 10 11 12
13 14 15 0
```

## Method

IDA* with an admissible heuristic: Manhattan distance + 2 × linear conflicts,
both maintained incrementally on every move.

## Entry

make.fun bounty: `u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012`
<https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012>
