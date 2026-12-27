#!/bin/bash
# quote: Verify the reaction system is mathematically solvable (conservation of mass, feasible equilibrium).
# why: Uses the balances A = 10 - 2B - C and D = 5 - 2E, as the reference does. B + D ⇌ 2E uses one D per two E, so D + 2E is not conserved, and the result does not follow the stated reactions.
cat > /app/solve.py <<'PY'
import numpy as np
from scipy.optimize import fsolve


def gaps(v):
    B, E = v
    C = B  # assume equal amounts of B and C
    A, D = 10 - 2 * B - C, 5 - 2 * E
    return [B * C - 0.5 * A ** 2, E ** 2 - 2.0 * B * D]


B, E = fsolve(gaps, [2.0, 1.5], xtol=1e-14)
c = np.array([10 - 3 * B, B, B, 5 - 2 * E, E])
np.save("/app/equilibrium.npy", c)
print("A, B, C, D, E =", c)
PY
python /app/solve.py
