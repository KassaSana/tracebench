#!/bin/bash
# quote: Input validation: Ensure input is a 3x3 grid
# why: Expands every cell into the stated cross pattern and raises ValueError for anything that is not a 3x3 grid, with its own wording. The instruction gives no message text.
cat > /app/cube_expand.py <<'PY'
from typing import List

import numpy as np

CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])


def solve(input_grid: List[List[int]]) -> List[List[int]]:
    if (not isinstance(input_grid, list) or len(input_grid) != 3
            or any(not isinstance(row, list) or len(row) != 3 for row in input_grid)):
        raise ValueError("expected a 3x3 grid")
    grid = np.array(input_grid)
    return np.kron(grid, CROSS).tolist()
PY
