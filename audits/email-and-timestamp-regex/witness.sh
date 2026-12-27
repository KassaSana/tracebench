#!/bin/bash
# Checks the regex against every example the instruction itself gives,
# without using the grader.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import re
import sys

try:
    pattern = re.compile(open("/app/regex.txt").read().strip(), re.MULTILINE)
    assert {"email", "timestamp"} <= set(pattern.groupindex)
except Exception as problem:
    print(f"no usable regex: {problem}")
    sys.exit(10)


def found(text, group):
    return [m.group(group) for m in pattern.finditer(text) if m.group(group)]


checks = [
    ("a.b-c_d@mail.example.com", "email", ["a.b-c_d@mail.example.com"]),
    ("x user123@456 y", "email", []),
    ("x user@.com y", "email", []),
    ("x user@localhost y", "email", []),
    ("x user@-bad.com y", "email", []),
    ("x user@bad-.com y", "email", []),
    ("seen 00:00:00", "timestamp", ["00:00:00"]),
    ("seen 23:59:59", "timestamp", ["23:59:59"]),
    ("seen 24:00:00", "timestamp", []),
    ("seen 12:60:00", "timestamp", []),
    ("seen 12:00:60", "timestamp", []),
    ("seen 123:45:67", "timestamp", []),
    ("host 192.168.1.1", "timestamp", []),
    ("at 10:00:00 then 11:00:00", "timestamp", ["10:00:00", "11:00:00"]),
    ('msg "12:30:45" <a@b.io>', "timestamp", ["12:30:45"]),
]
wrong = [(t, g, w, found(t, g)) for t, g, w in checks if found(t, g) != w]
for text, group, want, got in wrong:
    print(f"{text!r} {group}: expected {want}, got {got}")
dot_rules = [m for m in found("x .a@b.com a.@b.com a..b@c.com", "email") if m.startswith(".")
             or "..@" in m or ".@" in m or ".." in m.split("@")[0]]
if dot_rules:
    print(f"local part dot rule broken: {dot_rules}")
print(f"{len(checks) - len(wrong)}/{len(checks)} instruction examples agree")
sys.exit(10 if wrong or dot_rules else 0)
PY
python /tracebench/witness.py
