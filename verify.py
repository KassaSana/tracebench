"""Check the public evidence bundle. No network, third-party packages or task imports."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parent / "docs"
DATA = DOCS / "evidence"
CASES = {"reference": 5, "corrected": 0, "alternative": 0, "wrong": 1, "all99": 31}


def require(ok, description):
    if not ok:
        raise ValueError(description)


def verify_grades(rows):
    keys = Counter((r["control"], r["build"], r["grader"]) for r in rows)
    expected = Counter((c, b, g) for c in CASES for b in (1, 2) for g in ("released", "proposed"))
    require(keys == expected, "Incomplete or duplicate control pair")
    submissions, notes = {}, {}
    names = set(rows[0]["checks"])
    require(len(names) == 13 and "chord-spelling" in names, "Missing criterion")
    for r in rows:
        case, build = r["control"], r["build"]
        for field in ("submission_sha256", "notes_sha256"):
            require(re.fullmatch("[0-9a-f]{64}", r[field]), "Invalid fingerprint")
        require(submissions.setdefault((case, build), r["submission_sha256"]) ==
                r["submission_sha256"], "Different MXL files in paired grades")
        group = case if case == "alternative" else "shared"
        require(notes.setdefault(group, r["notes_sha256"]) == r["notes_sha256"],
                "Unexpected change to notes or durations")
        count = CASES[case] if r["grader"] == "proposed" else 0
        require(r["mismatch_count"] == count, "Diagnostic count disagrees")
        require(set(r["checks"]) == names, "Inconsistent rubric")
        for rule, status in r["checks"].items():
            failed = rule == "chord-spelling" and count > 0
            require(status == ("failed" if failed else "passed"), "Unexpected rule result")
        require(r["reward"] == int(count == 0), "Reward disagrees with the checks")
    require(notes["shared"] != notes["alternative"], "Alternative duplicated the reference")


def verify_probes(rows):
    require([int(r["position"]) for r in rows] == list(range(1, 32)), "Probe coverage")
    for r in rows:
        a, b = int(r["before"]), int(r["after"])
        require(a in range(4) and b == int(a == 0), "Unexpected mutation")
        require((r["released_flags"], r["proposed_flags"]) == ("0", "1"), "Probe result")


def verify_notes(review):
    # These five examples use natural or sharp notes and major triads / major sevenths.
    def pc(note):
        natural = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
        return natural[note[0]] + note[1:].count("#")

    cases = review["mismatches"]
    positions = [(c["measure"], c["beat"]) for c in cases]
    require(positions == [(1, 3), (1, 4), (2, 1), (4, 1), (4, 3)], "Score positions")
    for c in cases:
        notes = c["notes_high_to_low"]
        require(len(notes) == 4, "Expected four pitches")
        lowest = min(notes, key=lambda n: 12 * int(n[-1]) + pc(n[:-1]))[:-1]
        require(lowest == c["bass"], "Bass disagrees with recorded notes")
        intervals = {(pc(n[:-1]) - pc(c["root"])) % 12 for n in notes}
        require(intervals in ({0, 4, 7}, {0, 4, 7, 11}), "Unexpected chord root or tones")
        inversion = (0, 4, 7, 11).index((pc(lowest) - pc(c["root"])) % 12)
        require(c["expected"] == inversion != c["written"], "Inversion mismatch unsupported")
    for key in ("aligned_rewards", "omitted_rewards"):
        require(review[key] == [1, 1], key)


def main():
    verify_grades(json.loads((DATA / "grades.json").read_bytes()))
    with (DATA / "probes.csv").open(newline="") as f:
        verify_probes(list(csv.DictReader(f)))
    verify_notes(json.loads((DATA / "review.json").read_bytes()))
    print("Consistent evidence: 20 grades, 31 paired rule probes, 5 inversion mismatches.")


if __name__ == "__main__":
    main()
