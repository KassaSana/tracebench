"""Audit the grader of one Harbor-format task.

    python tracebench.py run TASK_FOLDER --audit AUDIT_FOLDER

Runs the reference, an empty submission and your own variants through the
task's unmodified grader, each in a fresh container, and reports every case
where the grade disagrees with the label.

An audit folder holds:
    accept-NAME.sh   a solution that obeys the instruction
    reject-NAME.sh   a solution that breaks it
    witness.sh       optional: exits 0 if the submission obeys, 10 if it does not

Every variant needs two comment lines:
    # quote: words copied exactly from instruction.md
    # why:   the reason that quote decides this case

The label is a claim made by a person. The witness is a separate executable
check of that claim, and a disagreement between them is reported.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path

VERSION = "0.1.0"
OBEYS, VIOLATES = 0, 10
UNSUPPORTED = ("steps", "multi_step")


class AuditError(Exception):
    """The audit could not be run, so it says nothing about the grader."""


@dataclass
class Case:
    name: str
    expect: str  # "accept" or "reject"
    script: Path | None = None
    quote: str = ""
    why: str = ""


def squash(text):
    return " ".join(text.split())


def read_variant(path, instruction):
    expect, _, name = path.stem.partition("-")
    if expect not in ("accept", "reject") or not name:
        raise AuditError(f"{path.name}: name must be accept-NAME.sh or reject-NAME.sh")
    found = {}
    for key in ("quote", "why"):
        match = re.search(rf"^# {key}:[ \t]*(\S.*)$", path.read_text(), re.MULTILINE)
        if not match:
            raise AuditError(f"{path.name}: missing '# {key}:' line")
        found[key] = match[1].strip()
    if squash(found["quote"]) not in squash(instruction):
        raise AuditError(f"{path.name}: quote is not in instruction.md")
    return Case(path.stem, expect, path, **found)


def load_task(folder):
    try:
        import tomllib
    except ImportError:
        raise AuditError("the runner needs Python 3.11 or newer") from None
    for name in ("task.toml", "instruction.md", "tests/test.sh", "solution/solve.sh"):
        if not (folder / name).is_file():
            raise AuditError(f"{folder}: missing {name}")
    config = tomllib.loads((folder / "task.toml").read_text())
    if any(key in config for key in UNSUPPORTED):
        raise AuditError("multi-step tasks are not supported yet")
    if config.get("verifier", {}).get("environment_mode", "shared") != "shared":
        raise AuditError("tasks with a separate verifier container are not supported yet")
    if any((folder / "environment").glob("docker-compose.y*ml")):
        raise AuditError("tasks with several containers are not supported yet")
    for section in ("environment", "verifier", "solution"):
        if config.get(section, {}).get("env"):
            raise AuditError(f"[{section}.env] is not supported yet")
    return config


def digest(folder):
    """Fingerprint names and contents, so a result names the exact input."""
    total = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        total.update(str(path.relative_to(folder)).encode() + b"\0")
        total.update(hashlib.sha256(path.read_bytes()).digest())
    return total.hexdigest()


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def parse_reward(text, is_json=False):
    """Full credit is 1. Anything lower is a failure. Garbage is an error."""
    try:
        value = json.loads(text) if is_json else float(text.strip())
        if isinstance(value, dict):
            value = value["reward"] if "reward" in value else min(map(float, value.values()))
        return "pass" if float(value) >= 1 else "fail"
    except (ValueError, TypeError, KeyError):
        return "error"


def grade(reward, report, expects_report):
    """Separate a real failing grade from a grader that never ran its tests.

    Many graders write 0 when their own setup breaks, for example when a
    package download fails. That looks like a rejected solution but is not.
    """
    if reward == "fail" and expects_report:
        try:
            if json.loads(report)["results"]["summary"]["tests"] < 1:
                return "error"
        except (ValueError, TypeError, KeyError):
            return "error"
    return reward


def judge(case, grades, witness):
    if "error" in grades:
        return "inconclusive"
    if len(set(grades)) > 1:
        return "unstable grade"
    if witness is not None and witness != case.expect:
        return "reference breaks instruction" if case.name == "reference" else "label disputed"
    got = "accept" if grades[0] == "pass" else "reject"
    if got == case.expect:
        return "agrees"
    return "false rejection" if got == "reject" else "false acceptance"


def docker(*args, timeout=None, check=True):
    done = subprocess.run(["docker", *map(str, args)], capture_output=True,
                          text=True, errors="replace", timeout=timeout)
    if check and done.returncode:
        raise AuditError(f"docker {args[0]} failed: {done.stderr.strip()[-600:]}")
    return done


def build(folder, config, toolbox, dockerfile=None):
    env = config.get("environment", {})
    tag = f"tracebench-{uuid.uuid4().hex[:12]}"
    limit = env.get("build_timeout_sec", 600)
    recipe = dockerfile or folder / "environment/Dockerfile"
    if recipe.is_file():
        docker("build", "-q", "-t", tag, "-f", recipe, folder / "environment", timeout=limit)
    elif env.get("docker_image"):
        docker("pull", "-q", env["docker_image"], timeout=limit)
        docker("tag", env["docker_image"], tag)
    else:
        raise AuditError("no Dockerfile and no docker_image")
    if toolbox:
        with tempfile.TemporaryDirectory() as empty:
            recipe = Path(empty) / "Dockerfile"
            recipe.write_text(f"FROM {tag}\nCOPY --from={toolbox} /root/ /root/\n")
            docker("build", "-q", "-t", tag, empty, timeout=limit)
    return tag


def attempt(image, folder, tests, case, witness, config, network, logs):
    """One submission in one new container. Returns (grade, witness label)."""
    env = config.get("environment", {})
    box = docker("run", "-d", "--rm", "--init", "--network", network,
                 "--cpus", env.get("cpus", 1), "--memory", f"{env.get('memory_mb', 2048)}m",
                 "--entrypoint", "sleep", image, "86400").stdout.strip()

    def run(script, seconds):
        try:
            done = docker("exec", box, "bash", script, timeout=seconds, check=False)
            return done.returncode, done.stdout + done.stderr
        except subprocess.TimeoutExpired:
            return None, f"timed out after {seconds} seconds"

    def read(path):
        done = docker("exec", box, "cat", path, check=False)
        return done.stdout if done.returncode == 0 else None

    try:
        docker("exec", box, "mkdir", "-p", "/logs/verifier", "/logs/agent", "/tracebench")
        if case.script:
            source = case.script.parent if case.name == "reference" else case.script
            target = "/solution" if case.name == "reference" else "/tracebench/solve.sh"
            docker("cp", source, f"{box}:{target}")
            script = "/solution/solve.sh" if case.name == "reference" else target
            code, output = run(script, config.get("agent", {}).get("timeout_sec", 900))
            (logs / "solution.txt").write_text(output)
            if code != 0:
                return "error", None
        label = None
        if witness and case.script:
            docker("cp", witness, f"{box}:/tracebench/witness.sh")
            code, output = run("/tracebench/witness.sh", 300)
            (logs / "witness.txt").write_text(output)
            if code not in (OBEYS, VIOLATES):
                return "error", None
            label = "accept" if code == OBEYS else "reject"
        # The tests arrive last, so no submission can read them.
        docker("cp", tests, f"{box}:/tests")
        code, output = run("/tests/test.sh", config.get("verifier", {}).get("timeout_sec", 900))
        (logs / "grader.txt").write_text(output)
        if code is None:
            return "error", label
        text, as_json = read("/logs/verifier/reward.txt"), False
        if text is None:
            text, as_json = read("/logs/verifier/reward.json"), True
        if text is None:
            return "error", label
        report = read("/logs/verifier/ctrf.json")
        wants = "ctrf.json" in (tests / "test.sh").read_text()
        return grade(parse_reward(text, as_json), report, wants), label
    finally:
        docker("kill", box, check=False)


def audit(args):
    folder = args.task.resolve()
    config = load_task(folder)
    tests = (args.tests or folder / "tests").resolve()
    if not (tests / "test.sh").is_file():
        raise AuditError(f"{tests}: missing test.sh")
    dockerfile = args.dockerfile.resolve() if args.dockerfile else None
    if dockerfile and not dockerfile.is_file():
        raise AuditError(f"{dockerfile}: no such Dockerfile")
    cases = [Case("reference", "accept", folder / "solution/solve.sh", why="shipped with the task"),
             Case("empty", "reject", why="nothing was submitted")]
    witness = None
    if args.audit:
        instruction = (folder / "instruction.md").read_text()
        scripts = sorted(p.resolve() for p in args.audit.glob("*.sh"))
        witness = next((p for p in scripts if p.name == "witness.sh"), None)
        cases += [read_variant(p, instruction) for p in scripts if p != witness]
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    image = build(folder, config, args.toolbox, dockerfile)
    rows = []
    try:
        for case in cases:
            grades, labels = [], []
            for number in range(1, args.repeats + 1):
                logs = out / "logs" / case.name / str(number)
                logs.mkdir(parents=True, exist_ok=True)
                result, label = attempt(image, folder, tests, case, witness,
                                        config, args.network, logs)
                grades.append(result)
                labels.append(label)
            seen = set(labels)
            label = labels[0] if len(seen) == 1 else None
            verdict = judge(case, grades, label) if len(seen) == 1 else "inconclusive"
            rows.append({"case": case.name, "expect": case.expect, "grades": grades,
                         "witness": label, "verdict": verdict,
                         "quote": case.quote, "why": case.why})
            print(f"{case.name:34} {case.expect:7} {grades.count('pass')}/{len(grades)} passed"
                  f"   witness {label or '-':7} {verdict}", flush=True)
        image_id = docker("image", "inspect", "-f", "{{.Id}}", image).stdout.strip()
    finally:
        docker("rmi", "-f", image, check=False)
    result = {"tracebench": VERSION, "task": config.get("task", {}).get("name", folder.name),
              "task_sha256": digest(folder), "tests_sha256": digest(tests),
              "original_tests": args.tests is None,
              "original_dockerfile": dockerfile is None,
              "dockerfile_sha256": file_digest(dockerfile or folder / "environment/Dockerfile"),
              "image": image_id,
              "network": args.network, "repeats": args.repeats, "cases": rows}
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    verdicts = {row["verdict"] for row in rows}
    if "inconclusive" in verdicts:
        return 2
    return 0 if verdicts == {"agrees"} else 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tracebench")
    run = parser.add_subparsers(dest="command", required=True).add_parser(
        "run", help="audit one task",
        epilog="Exit code: 0 no findings, 1 findings, 2 inconclusive or could not run.")
    run.add_argument("task", type=Path, help="task folder in Harbor format")
    run.add_argument("--audit", type=Path, help="folder of variants and an optional witness")
    run.add_argument("--tests", type=Path, help="grade with a repaired tests folder instead")
    run.add_argument("--dockerfile", type=Path,
                     help="build the task's environment folder with this stand-in Dockerfile,"
                          " for when its base image cannot be pulled; recorded in the result")
    run.add_argument("--repeats", type=int, default=3)
    run.add_argument("--network", default="bridge", choices=("bridge", "none"))
    run.add_argument("--toolbox", help="image whose /root is copied in, for offline graders")
    run.add_argument("--out", type=Path, default=Path("audit-output"))
    args = parser.parse_args(argv)
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    try:
        return audit(args)
    except (AuditError, subprocess.TimeoutExpired, FileNotFoundError) as problem:
        print(f"tracebench: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
