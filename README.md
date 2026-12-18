# TraceBench

**TraceBench is an independent engineering practice specializing in systems engineering audits for coding-agent evaluations.** Bring one disputed score. We check whether the task, reference solution and grader agree, and leave a regression check your team can run again.

[Practice website](https://kassasana.github.io/tracebench/) · [Case study PDF](docs/TraceBench-Terminal-Bench-audit.pdf) · [Pilot proposal](TraceBench-Pilot.pdf) · [Inspect the data](docs/evidence) · [Contact Kassa](mailto:kassaplayz@gmail.com?subject=TraceBench%20pilot%20inquiry)

## A one-digit change still earned 13/13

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

## One-task pilot · $1,000 fixed

One runnable coding task, one build target, one agreed grading question. Provide the instructions, grader, reference and up to two saved submissions in an authorized runner. We confirm the baseline before paid work starts.

You receive a decision report, replay steps, a control table, a reusable regression check and a 30-minute engineering review. If the evidence supports a change, we compare it with the original using the same controls. The fee covers the investigation even when the original grade holds up.

**[Describe a disputed grade by email](mailto:kassaplayz@gmail.com?subject=TraceBench%20pilot%20inquiry)**. One sentence is enough to start. Keep source code and logs in your environment.

## View the site locally

Open [docs/index.html](docs/index.html) directly in a browser. The homepage illustrates a lost update. The [research article](docs/music-harmony.html) includes the playable chord and the recorded grade comparison. The static site uses relative links and no external scripts, fonts, analytics or form services. The optional browser smoke test requires Playwright and Chrome and runs with networking disabled.

```sh
node tests/browser.cjs
```

TraceBench is an independent project. No affiliation with or endorsement by the upstream benchmark or its contributors is implied.
