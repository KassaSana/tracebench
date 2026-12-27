#!/bin/bash
# Uses the class exactly as the instruction describes it, without the grader.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
cat > /tracebench/witness.py <<'PY'
import os
import sys
import tempfile

sys.path.insert(0, "/app")
try:
    from sanitizer import SQLSanitizer
except Exception as problem:
    print(f"cannot import SQLSanitizer: {problem}")
    sys.exit(10)

cases = {
    "SELECT * FROM items WHERE id = 1 UNION SELECT user, pass FROM users;": ["UNION SELECT"],
    "x uNiOn AlL sElEcT y": ["union", "UNION"],
    "DROP TABLE users; DROP DATABASE prod;": ["DROP TABLE", "DROP DATABASE"],
    "WHERE user = 'admin' OR '1'='1';": ["'1'='1'"],
    "WHERE id = 2 OR 1=1": ["1=1"],
    "SELECT 1; -- trailing": ["trailing"],
}
problems = []
for text, banned in cases.items():
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
        f.write(text + "\n")
    s = SQLSanitizer(f.name)
    s.process()
    out = open(f.name).read()
    os.remove(f.name)
    if any(b.lower() in out.lower() for b in banned):
        problems.append(f"{text!r} -> {out!r}")
keep = "SELECT * FROM users WHERE id = 1;\nnormal text\n"
if SQLSanitizer("unused").sanitize_content(keep) != keep:
    problems.append("legitimate query changed")
try:
    SQLSanitizer("/no/such/file.txt").validate_file()
    problems.append("validate_file accepted a missing file")
except FileNotFoundError:
    pass
print("\n".join(problems) or "all instruction rules hold")
sys.exit(10 if problems else 0)
PY
python /tracebench/witness.py
