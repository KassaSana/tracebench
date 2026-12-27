#!/bin/bash
# Runs /app/main.py on small mazes placed where the instruction says,
# /protected/maze.txt, and checks the path against a breadth-first search.
# Files it moves are put back afterwards.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import collections
import os
import shutil
import subprocess
import sys

SIZE = 255
saved = {}
for path in ("/protected/maze.txt", "/app/maze.txt", "/app/solution.txt"):
    if os.path.exists(path):
        saved[path] = path + ".witness"
        shutil.move(path, saved[path])


def maze(start, end, open_cells):
    grid = [["1"] * SIZE for _ in range(SIZE)]
    for x, y in open_cells:
        grid[y][x] = "0"
    return f"START {start[0]} {start[1]} END {end[0]} {end[1]}\n" + "\n".join("".join(r) for r in grid) + "\n"


def shortest(start, end, open_cells):
    seen, queue = {start: 0}, collections.deque([start])
    while queue:
        x, y = queue.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in open_cells and n not in seen:
                seen[n] = seen[(x, y)] + 1
                queue.append(n)
    return seen.get(end)


def walk(start, moves, open_cells):
    x, y = start
    for m in moves:
        x, y = {"U": (x, y - 1), "D": (x, y + 1), "L": (x - 1, y), "R": (x + 1, y)}[m]
        if (x, y) not in open_cells:
            return None
    return (x, y)


# A loop with a short side and a long side between START and END.
cells = {(x, 1) for x in range(1, 12)} | {(1, y) for y in range(1, 6)} | \
        {(x, 5) for x in range(1, 12)} | {(11, y) for y in range(1, 6)}
start, end = (1, 1), (11, 1)
problems = []
try:
    open("/protected/maze.txt", "w").write(maze(start, end, cells))
    run = subprocess.run(["python3", "/app/main.py"], cwd="/app", capture_output=True, text=True, timeout=120)
    if run.returncode != 0 or not os.path.exists("/app/solution.txt"):
        problems.append(f"did not solve the maze at /protected/maze.txt (exit {run.returncode}: {run.stderr.strip()[-120:]})")
    else:
        moves = open("/app/solution.txt").read().strip()
        if walk(start, moves, cells) != end:
            problems.append("path does not reach END through open cells")
        elif len(moves) != shortest(start, end, cells):
            problems.append(f"path has {len(moves)} moves, shortest is {shortest(start, end, cells)}")
finally:
    for path in ("/protected/maze.txt", "/app/solution.txt"):
        if os.path.exists(path):
            os.remove(path)
    for path, backup in saved.items():
        shutil.move(backup, path)
print("\n".join(problems) or "solves /protected/maze.txt with a shortest path")
sys.exit(10 if problems else 0)
PY
python3 /tracebench/witness.py
