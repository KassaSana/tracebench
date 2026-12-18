"""Recheck four HumanEval tasks without executing dataset code."""
import argparse
import ast
import gzip
import hashlib
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, product
from pathlib import Path
from urllib.request import urlopen

REV = "b9453e8f1865df0a0057a1383767caa400acfbcf"
URL = f"https://raw.githubusercontent.com/openai/human-eval/{REV}/data/HumanEval.jsonl.gz"
SHA = "b796127e635a67f93fb35c04f4cb03cf06f38c8072ee7cee8833d7bee06979ef"
REPORT = Path(__file__).parent / "docs/evidence/humaneval.json"


def read_tasks(data):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected HumanEval archive digest")
    return {row["task_id"]: row for row in map(json.loads, gzip.decompress(data).splitlines())}


def cases(task):
    """Accept only simple literal candidate calls checked for equality."""
    tree = ast.parse(task["test"])
    check, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "check"]
    for stmt in check.body:
        match stmt:
            case ast.Assert(test=ast.Compare(
                left=ast.Call(func=ast.Name(id="candidate"), args=args, keywords=[]),
                ops=[ast.Eq()], comparators=[expected]
            )):
                yield tuple(map(ast.literal_eval, args)), ast.literal_eval(expected)
            case _:
                raise ValueError("Unsupported assertion in " + task["task_id"])


def strict(xs, t):
    return any(abs(a - b) < t for a, b in combinations(xs, 2))


def inclusive(xs, t):
    return any(abs(a - b) <= t for a, b in combinations(xs, 2))


def stable(xs):
    counts = Counter(xs)
    return [x for x in xs if counts[x] == 1]


def sorted_survivors(xs):
    return sorted(stable(xs))


def decimal_round(s):
    return int(Decimal(s).to_integral_value(rounding=ROUND_HALF_UP))


def float_round(s):
    return int(Decimal.from_float(float(s)).to_integral_value(rounding=ROUND_HALF_UP))


def nearest(xs, reverse=False):
    pairs = list(combinations(sorted(xs), 2))
    return min(reversed(pairs) if reverse else pairs, key=lambda p: p[1] - p[0])


def valid_pair(xs, pair):
    return (tuple(sorted(pair)) == pair and len(pair) == 2 and
            not (Counter(pair) - Counter(xs)) and
            pair[1] - pair[0] == min(abs(a-b) for a,b in combinations(xs, 2)))


def panels():
    # Independent oracles: nearest sorted gap, direct counting, integer arithmetic.
    gaps = [((list(xs), t), min((b-a for a,b in zip(sorted(xs), sorted(xs)[1:])),
                                default=float("inf")) < t)
            for n in range(2, 5) for xs in product(range(3), repeat=n) for t in (1, 2)]
    order = [((list(xs),), [x for x in xs if xs.count(x) == 1])
             for n in range(5) for xs in product(range(3), repeat=n)]
    decimal = []
    for sign, whole, step in product((-1, 1), range(4), (-1, 0, 1)):
        digits = 5 * 10**16 + step
        value = ("-" if sign < 0 else "") + f"{whole}.{digits:017d}"
        decimal.append(((value,), sign * (whole + int(step >= 0))))
    return {0: (strict, inclusive, gaps), 26: (stable, sorted_survivors, order),
            99: (decimal_round, float_round, decimal)}


def score(fn, samples):
    failures = []
    for args, expected in samples:
        actual = fn(*args)
        if actual != expected:
            failures.append(dict(args=list(args), expected=expected, actual=actual))
    return dict(total=len(samples), passed=len(samples)-len(failures), failures=failures)


def audit(tasks):
    results = {}
    for number, (control, alternative, probes) in panels().items():
        key = f"HumanEval/{number}"
        task = tasks[key]
        original = list(cases(task))
        result = {name: {label: score(fn, samples) for label, fn in
                         [("control", control), ("alternative", alternative)]}
                  for name, samples in [("original", original), ("probes", probes)]}
        results[key] = result
    task = tasks["HumanEval/20"]
    original = list(cases(task))
    ties = []
    for xs in combinations(range(6), 3):
        left, right = nearest(xs), nearest(xs, True)
        if left != right:
            ties.append(dict(xs=list(xs), left=list(left), right=list(right),
                             exact_accepts_right=left == right,
                             property_accepts_right=valid_pair(xs, right)))
    results["HumanEval/20"] = {
        "original": {side: score(lambda xs: nearest(xs, reverse), original)
                     for side, reverse in [("left", False), ("right", True)]},
        "hypothetical_tie_checks": ties,
    }
    return {"revision": REV, "sha256": SHA, "tasks": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Local HumanEval.jsonl.gz for offline use")
    parser.add_argument("--write", action="store_true", help="Replace the recorded evidence")
    args = parser.parse_args()
    if args.archive:
        data = args.archive.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            data = response.read()
    report = audit(read_tasks(data))
    if args.write:
        REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    elif json.loads(REPORT.read_text(encoding="utf8")) != report:
        raise SystemExit("Recorded evidence differs from replay")
    for key, task in report["tasks"].items():
        if "probes" not in task:
            print(key, task["original"], len(task["hypothetical_tie_checks"]))
            continue
        print(key, [(panel, name, r["passed"], r["total"]) for panel in ("original", "probes")
                    for name, r in task[panel].items()])


if __name__ == "__main__":
    main()
