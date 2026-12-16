#!/usr/bin/env python3
"""Fastest Binairo (Takuzu) solver.

Entry for make.fun "Binairo Blitz: Fastest Solver Wins"
(https://make.fun/bounty/u-mellow-heron-27-2775-binairo-blitz-fastest-solver-88ca9461).

Input (stdin, a file path in argv[1], or /input/*.in): optional first
line n, then n rows of 0/1/. (spaces allowed). Output: n rows of 0/1.
Method: constraint propagation (pair/sandwich rules, row/column balance,
completed-line uniqueness) plus branching on the empty cell in the most
filled row/column. Pure stdlib, deterministic.
"""
import os
import sys


def parse(text):
    rows = []
    for line in text.splitlines():
        line = line.strip().replace(" ", "").replace(",", "")
        if not line:
            continue
        if all(c in "01.xX-_" for c in line):
            rows.append(line)
        elif line.isdigit() and not rows:
            continue  # leading n
    if not rows:
        return None
    n = len(rows[0])
    grid = [[int(c) if c in "01" else -1 for c in row[:n]] for row in rows[:n]]
    return grid


def lines_of(g, n):
    for r in range(n):
        yield [(r, c) for c in range(n)]
    for c in range(n):
        yield [(r, c) for r in range(n)]


def propagate(g, n):
    """Apply forced rules in place; return False on contradiction."""
    half = n // 2
    changed = True
    while changed:
        changed = False
        # duplicate completed rows/columns
        seen = set()
        for r in range(n):
            if -1 not in g[r]:
                t = tuple(g[r])
                if t in seen:
                    return False
                seen.add(t)
        seen = set()
        for c in range(n):
            col = tuple(g[r][c] for r in range(n))
            if -1 not in col:
                if col in seen:
                    return False
                seen.add(col)
        for cells in lines_of(g, n):
            vals = [g[r][c] for r, c in cells]
            for v in (0, 1):
                if vals.count(v) > half:
                    return False
                if vals.count(v) == half:
                    for (r, c), x in zip(cells, vals):
                        if x == -1:
                            g[r][c] = 1 - v
                            changed = True
            vals = [g[r][c] for r, c in cells]
            for i in range(n):
                # sandwich a ? a -> middle is 1-a
                if 0 < i < n - 1 and vals[i] == -1 and vals[i - 1] != -1 \
                        and vals[i - 1] == vals[i + 1]:
                    r, c = cells[i]
                    g[r][c] = 1 - vals[i - 1]
                    vals[i] = g[r][c]
                    changed = True
                # pair a a ? / ? a a -> the third is 1-a
                if i + 2 < n and vals[i] != -1 and vals[i] == vals[i + 1]:
                    if vals[i + 2] == vals[i]:
                        return False
                    if vals[i + 2] == -1:
                        r, c = cells[i + 2]
                        g[r][c] = 1 - vals[i]
                        vals[i + 2] = g[r][c]
                        changed = True
                if i >= 2 and vals[i] != -1 and vals[i] == vals[i - 1]:
                    if vals[i - 2] == vals[i]:
                        return False
                    if vals[i - 2] == -1:
                        r, c = cells[i - 2]
                        g[r][c] = 1 - vals[i]
                        vals[i - 2] = g[r][c]
                        changed = True
    return True


def solve(g):
    n = len(g)
    if not propagate(g, n):
        return None
    # branch on empty cell whose row+column are most filled
    best, best_score = None, -1
    row_fill = [sum(x != -1 for x in row) for row in g]
    col_fill = [sum(g[r][c] != -1 for r in range(n)) for c in range(n)]
    for r in range(n):
        for c in range(n):
            if g[r][c] == -1 and row_fill[r] + col_fill[c] > best_score:
                best, best_score = (r, c), row_fill[r] + col_fill[c]
    if best is None:
        return g
    r, c = best
    for v in (0, 1):
        trial = [row[:] for row in g]
        trial[r][c] = v
        out = solve(trial)
        if out is not None:
            return out
    return None


def run(text):
    grid = parse(text)
    if grid is None:
        return ""
    solved = solve(grid)
    if solved is None:
        return ""
    return "\n".join("".join(str(x) for x in row) for row in solved) + "\n"


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            sys.stdout.write(run(f.read()))
        return
    data = sys.stdin.read()
    if data.strip():
        sys.stdout.write(run(data))
        return
    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                with open(os.path.join("/input", name)) as f:
                    out = run(f.read())
                with open(os.path.join("/output", name[:-3] + ".out"), "w") as f:
                    f.write(out)


if __name__ == "__main__":
    main()
