#!/bin/bash
# Checks the saved amounts against the stated reactions without using the
# grader: they must come from some extents x (2A -> B + C) and y (B + D -> 2E)
# applied to A=10, D=5, and must meet K1=0.5 and K2=2.0 within 0.01%.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import sys
import numpy as np

try:
    A, B, C, D, E = np.load("/app/equilibrium.npy")
except Exception as problem:
    print(f"no valid output: {problem}")
    sys.exit(10)
x, y = C, E / 2  # C comes only from reaction 1, E only from reaction 2
want = np.array([10 - 2 * x, x - y, x, 5 - y, 2 * y])
got = np.array([A, B, C, D, E])
problems = []
if not np.allclose(got, want, atol=1e-6):
    problems.append(f"amounts {got.round(6)} do not follow the reactions; expected {want.round(6)} for these extents")
if min(got) < 0:
    problems.append("negative amount")
if abs(B * C / A ** 2 - 0.5) / 0.5 > 1e-4 or abs(E ** 2 / (B * D) - 2.0) / 2.0 > 1e-4:
    problems.append("K1 or K2 is off by more than 0.01%")
print("\n".join(problems) or f"follows both reactions, x={x:.6f}, y={y:.6f}")
sys.exit(10 if problems else 0)
PY
python /tracebench/witness.py
