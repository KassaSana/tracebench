#!/bin/bash
# Checks the stated pattern on random grids and that non-3x3 input raises
# ValueError, without the grader.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import random
import sys

sys.path.insert(0, "/app")
from cube_expand import solve

problems = []
rng = random.Random(7)
for _ in range(50):
    grid = [[rng.randint(0, 9) for _ in range(3)] for _ in range(3)]
    out = solve([row[:] for row in grid])
    want = [[grid[i // 3][j // 3] if (i % 3 == 1 or j % 3 == 1) else 0 for j in range(9)] for i in range(9)]
    if out != want:
        problems.append(f"wrong expansion for {grid}")
        break
for bad in ([], None, [[1, 2, 3]], [[1, 2], [3, 4], [5, 6]], [[1, 2, 3], [4, 5], [7, 8, 9]], [[0] * 4] * 4):
    try:
        solve(bad)
        problems.append(f"no ValueError for {bad}")
    except ValueError:
        pass
    except Exception as problem:
        problems.append(f"{type(problem).__name__} instead of ValueError for {bad}")
print("\n".join(problems) or "pattern and validation hold")
sys.exit(10 if problems else 0)
PY
python /tracebench/witness.py
