#!/bin/bash
# Checks the two stated output rules without using the grader: no flow appears
# twice, the array is sorted, and every row comes from a line of the input.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import json
import sys
from datetime import datetime, timezone

try:
    rows = json.load(open("/workdir/normalized.json"))
except (OSError, ValueError) as problem:
    print(f"no valid output: {problem}")
    sys.exit(10)
source = set()
for line in open("/workdir/input.txt"):
    parts = line.split()
    if len(parts) == 6:
        parts.insert(4, "")
    if len(parts) >= 7:
        when = datetime.fromtimestamp(int(float(parts[0])), tz=timezone.utc)
        source.add((when.strftime("%Y-%m-%dT%H:%M:%SZ"), parts[1], parts[3]))
flows = [(r["src_ip"], r["dst_ip"], r["protocol"], r["port"]) for r in rows]
problems = []
if len(set(flows)) != len(flows):
    problems.append(f"{len(flows) - len(set(flows))} flows appear more than once")
times = [r["timestamp"] for r in rows]
if times != sorted(times) and times != sorted(times, reverse=True):
    problems.append("rows are not in time order")
if any((r["timestamp"], r["src_ip"], r["dst_ip"]) not in source for r in rows):
    problems.append("a row does not come from the input")
if not rows:
    problems.append("no rows")
print("\n".join(problems) or f"{len(rows)} rows, no repeated flow, in time order")
sys.exit(10 if problems else 0)
PY
python /tracebench/witness.py
