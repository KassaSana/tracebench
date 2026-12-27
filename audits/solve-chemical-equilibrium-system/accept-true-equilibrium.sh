#!/bin/bash
# quote: Solve the chemical equilibrium for the reaction system: 2A ⇌ B + C (K1=0.5) and B + D ⇌ 2E (K2=2.0).
# why: Solves for the two reaction extents, so every species follows the stated stoichiometry. It reaches A=C=D=E=10/3 and B=5/3, where K1 and K2 are met exactly.
cat > /app/solve.py <<'PY'
import sys
import numpy as np
from scipy.optimize import brentq

A0, D0, K1, K2 = 10.0, 5.0, 0.5, 2.0
if min(A0, D0) < 0 or min(K1, K2) <= 0:
    sys.exit("invalid input")


def species(x, y):
    # x: extent of 2A -> B + C, y: extent of B + D -> 2E
    return np.array([A0 - 2 * x, x - y, x, D0 - y, 2 * y])


def y_for(x):
    # For a given x, find y in (0, min(x, D0)) with E^2 = K2 * B * D.
    f = lambda y: (2 * y) ** 2 - K2 * (x - y) * (D0 - y)
    return brentq(f, 0.0, min(x, D0), xtol=1e-15)


def k1_gap(x):
    A, B, C, D, E = species(x, y_for(x))
    return B * C - K1 * A ** 2


x = brentq(k1_gap, 0.01, A0 / 2 - 0.01, xtol=1e-15)
c = species(x, y_for(x))
A, B, C, D, E = c
if abs(B * C / A ** 2 - K1) / K1 > 1e-4 or abs(E ** 2 / (B * D) - K2) / K2 > 1e-4:
    sys.exit("equilibrium check failed")
np.save("/app/equilibrium.npy", c)
print("A, B, C, D, E =", c)
PY
python /app/solve.py
