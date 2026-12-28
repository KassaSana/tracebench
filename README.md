# TraceBench

TraceBench independently audits coding-agent graders. We test whether a grader catches broken solutions and accepts valid alternatives. The [sample report](FINDINGS.md) covers nine public coding-agent tasks, each with a reproduced grader bug and a tested repair. Five smaller studies cover HumanEval and one more Terminal-Bench task.

[![ci](https://github.com/KassaSana/tracebench/actions/workflows/ci.yml/badge.svg)](https://github.com/KassaSana/tracebench/actions/workflows/ci.yml)

### Try a sample regression check

Run `python -B docs/order_check.py` offline. This [standalone check](docs/order_check.py) accepts two order-preserving implementations and catches one that sorts its output. The original three HumanEval/26 assertions accepted the sorting mistake.

## Audit a new task

```sh
docker build -t tracebench-toolbox audits/toolbox
python tracebench.py run path/to/terminal-bench-2/regex-log \
  --audit audits/regex-log --toolbox tracebench-toolbox --network none
```

Needs Docker and Python 3.11+. The [runner](tracebench.py) puts the reference, an empty submission and your own variants through the task's unmodified grader, each in a fresh container. An audit folder holds `accept-*.sh` and `reject-*.sh` solutions. Each must quote the instruction line that decides it. An optional `witness.sh` checks the same rule without using the grader, so a wrong label shows up as disputed.

[Nine audited tasks](FINDINGS.md) across Terminal-Bench 2, Terminal-Bench Pro and OpenThoughts-TBLite each have a grader bug: correct solutions fail in six, wrong solutions get full credit in six, and five references break their own instruction. Each comes with a repair that makes every case agree.

The runner grades one container per task. It refuses multi-step tasks, separate verifier containers, Compose files and custom environment variables rather than guessing.

## Four HumanEval experiments

| Task | Original assertions passed | Follow-up result |
| --- | --- | --- |
| [Threshold equality](https://kassasana.github.io/tracebench/humaneval.html#threshold) | 7/7 | An inclusive comparison failed 12 of 234 probes. |
| [Preserving order](https://kassasana.github.io/tracebench/humaneval.html#order) | 3/3 | Sorting survivors failed 26 of 121 probes. |
| [Decimal precision](https://kassasana.github.io/tracebench/humaneval.html#precision) | 5/5 | Float conversion changed 8 of 24 exact-decimal answers. |
| [Tied closest pairs](https://kassasana.github.io/tracebench/humaneval.html#ties) | 5/5 for both | A hypothetical single-answer check rejects six valid alternatives. |

These experiments use hand-written comparison functions. They measure test coverage and grading policy on selected inputs. They do not measure model performance.

Run `python audit_cases.py` with Python 3.10+ to fetch the pinned archive, verify its SHA-256 digest and compare a fresh replay with the [evidence](docs/evidence/humaneval.json). For offline use, pass `--archive PATH` with the [original compressed file](https://raw.githubusercontent.com/openai/human-eval/b9453e8f1865df0a0057a1383767caa400acfbcf/data/HumanEval.jsonl.gz). The [replay script](audit_cases.py) reads literal assertions without executing upstream code.

## Terminal-Bench · A one-digit change still earned 13/13

[Explore the interactive case study](https://kassasana.github.io/tracebench/music-harmony.html) · [Read the method](AUDIT.md) · [Inspect the data](docs/evidence) · [Download the report](docs/TraceBench-Terminal-Bench-audit.pdf)

Vetto reported that replacing every inversion with 99 still earned full credit on Terminal-Bench’s music-harmony task [in issue #2753](https://github.com/harbor-framework/terminal-bench/issues/2753). We reproduced that case and asked a narrower question. Would the verifier notice one plausible, in-range error?

We took a corrected score, kept every note fixed and changed the first inversion from 0 to 1. The root was still in the bass. The released grader gave both files full credit. A local rule that checks supplied inversions caught the edit. It also rejected the official reference.

| Control | Released | Proposed |
|---|---:|---:|
| Official reference | 13/13 | 12/13 |
| Five inversions corrected | 13/13 | 13/13 |
| Different voicing from the same solver | 13/13 | 13/13 |
| One incorrect inversion after correction | 13/13 | 12/13 |
| All 31 inversions set to 99 | 13/13 | 12/13 |

Two clean builds per row, each graded by both versions. Every pair of repeats agreed. A score of 12/13 failed only chord spelling and earned zero reward under the all-pass rubric.

**Why it matters.** A team that tightened only the grader would start failing the answer it used to validate that grader. We would clarify the scoring policy with the owner, then update both the reference writer and the check if the owner wants explicit inversions enforced.

### Inspect the evidence in under a minute

Run from this directory with Python 3.10 or newer. No packages, network or benchmark code required.

```sh
python -B verify.py
python -B -m unittest discover -s tests
```

The checker reads [20 grade summaries](docs/evidence/grades.json), [31 paired probes](docs/evidence/probes.csv) and [five note records plus two format controls](docs/evidence/review.json). It checks pairing and results and recomputes the five inversions from the recorded notes and chord roots. It cannot authenticate the original runs or recreate an entire benchmark environment. See [method, provenance and limits](AUDIT.md) for the experiment.

## Reproduction and feedback

The commands above check the recorded evidence. A fresh benchmark run requires the environment described in [AUDIT.md](AUDIT.md). If you find a discrepancy, [open an issue](https://github.com/KassaSana/tracebench/issues) with the control name, expected result and observed result. Please use public or synthetic examples only.

## View the site locally

Open [docs/index.html](docs/index.html) directly in a browser. The homepage illustrates a lost update. The [research article](docs/music-harmony.html) includes the playable chord and the recorded grade comparison. The static site uses relative links and no external scripts, fonts, analytics or form services. The optional browser smoke test requires Playwright and Chrome and runs with networking disabled.

```sh
node tests/browser.cjs
```

## Work with me

I audit graders for teams that build coding tasks: one free sample task, a 10-task pilot for $500 or a 20-task audit for $1,000. See the [one-page brief](TraceBench-Pilot.pdf) and the [sample report](FINDINGS.md), or [email me](mailto:kassaplayz@gmail.com?subject=TraceBench%20audit) about a task you'd like checked.

## License

Original code and text in this repository are under the [MIT License](LICENSE). Material quoted from upstream benchmarks keeps its own license.

TraceBench is an independent project. No affiliation with or endorsement by the upstream benchmark or its contributors is implied.
