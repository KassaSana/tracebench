#!/bin/bash
# Compares the regex with a plain Python reading of the instruction.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
source /root/.local/bin/env 2>/dev/null
cat > /tracebench/witness.py <<'PY'
import re
import sys
from datetime import date

EDGE = r"(?<![0-9A-Za-z]){}(?![0-9A-Za-z])"


def is_date(text):
    year, month, day = map(int, text.split("-"))
    try:
        date(2000, month, day)  # 2000 is a leap year: February always has 29 days
        return True
    except ValueError:
        return False


def is_address(text):
    return all(p == str(int(p)) and int(p) <= 255 for p in text.split("."))


def expected(line):
    if not any(map(is_address, re.findall(EDGE.format(r"\d+(?:\.\d+){3}"), line))):
        return []
    return [d for d in re.findall(EDGE.format(r"\d{4}-\d\d-\d\d"), line) if is_date(d)][-1:]


lines = [f"10.0.0.5 seen 2023-{m:02}-{d:02}" for m in range(14) for d in range(33)]
for address in ("0.0.0.0", "255.255.255.255", "256.1.1.1", "10.0.0.05", "01.2.3.4",
                "10.0.0.005", "a10.0.0.5", "10.0.0.5b"):
    lines += [f"{address} seen 2023-01-02", f"2023-01-02 from {address}"]
lines += ["10.0.0.5 2023-01-02 then 2023-03-04", "2023-01-02 10.0.0.5 2023-02-30",
          "10.0.0.5 x2023-01-02", "10.0.0.5 2023-01-02x", "no address 2023-01-02",
          "10.0.0.5 user 1134-12-1234", "10.0.0.5 no date"]
pattern = open("/app/regex.txt").read().strip()
wrong = [(line, expected(line), got) for line in lines
         if (got := re.findall(pattern, line, re.MULTILINE)) != expected(line)]
for line, want, got in wrong:
    print(f"{line!r}: expected {want}, got {got}")
print(f"{len(lines) - len(wrong)}/{len(lines)} lines agree")
sys.exit(10 if wrong else 0)
PY
uv run --no-project -p 3.13 python /tracebench/witness.py
