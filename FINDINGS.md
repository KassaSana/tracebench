# Grader audit: sample report

**Nine public coding-agent tasks from three benchmarks, each with a reproduced grader bug and a tested repair.** Correct solutions failed in six tasks. Wrong solutions got full credit in six. In five tasks the benchmark's own reference solution breaks the task's instruction. The tasks were picked because a first read suggested a problem, so this is not a bug rate for any benchmark. How they were chosen is described below.

Every result below was reproduced in fresh containers, three repeats each, by the task's own unmodified grader. Each folder in [audits](audits) holds the submissions, an independent check of each label and the saved `result.json`.

## Correct solutions that fail

| Task | What the instruction says | What the grader does |
| --- | --- | --- |
| `maze-shortest-path-solver` (Terminal-Bench Pro) | "Input: Read from /protected/maze.txt." | Tests write mazes to `/app/maze.txt`. The reference program, changed only to read the stated file, fails 11 of 12 tests. |
| `python-sql-injection-sanitizer` (Terminal-Bench Pro) | Asks for a `SQLSanitizer` class with four methods. | Tests never import the class. They run the file as a command-line program. The reference class without its unrequested command-line block fails 8 of 11. |
| `solve-chemical-equilibrium-system` (Terminal-Bench Pro) | 2A ⇌ B + C and B + D ⇌ 2E, with K1 = 0.5 and K2 = 2.0. | Tests conserve `D + 2E`; the reaction conserves `D + E/2`. The true equilibrium meets both constants exactly and fails 2 of 20. |
| `email-and-timestamp-regex` (Terminal-Bench Pro) | "Use word boundaries", and domain labels are "alphanumeric and hyphens". | One test needs a match inside Chinese text, where Python's `\b` finds none. Another rejects `user@example.123`. Two separate valid regexes fail. |
| `cube-grid-cross-expansion` (Terminal-Bench Pro) | "Ensure input is a 3x3 grid", with no error text given. | Tests require the exact messages "Input must be 3x3 grid" and "All rows must have the same length". A correct solution with its own wording fails 4 of 23. |
| `network-log-normalization` (OpenThoughts-TBLite) | "If multiple records seem to describe the same flow, avoid duplicates." | The grader silently keeps the latest copy. Keeping the first copy scores 0. |

## Wrong solutions that pass

| Task | Wrong solution | Grade |
| --- | --- | --- |
| `regex-log` (Terminal-Bench 2) | Accepts 30 February, 31 April, any day 31, and addresses with leading zeros. | Full credit |
| `cancel-async-tasks` (Terminal-Bench 2) | Abandons task cleanup after 1.5 seconds. | Full credit |
| `maze-shortest-path-solver` | Returns a path two moves longer than the shortest. | Full credit |
| `network-log-normalization` | Writes every record, duplicates included, unsorted. | Full credit |
| `solve-chemical-equilibrium-system` | Uses the wrong mass balance, like the reference. | Full credit |
| `symlink-chain-traversal` (OpenThoughts-TBLite) | Resolves a relative link against the wrong folder. | Full credit. The answer key names a file the real chain never reaches, so the reference scores 0. |

## What a fix looks like

Every task has a repair: a patch to the task, graded with the same submissions as before. Every submission, the reference included, then gets the grade its label says, in all three repeats.

| Task | What the repair changes |
| --- | --- |
| [regex-log](audits/regex-log/repair/task.patch) | Test lines with impossible dates now carry valid addresses, one leading-zero address is added, and the reference regex is corrected. |
| [cancel-async-tasks](audits/cancel-async-tasks/repair/task.patch) | The interrupt tests use tasks that need 3 seconds to clean up, not 1. |
| [maze-shortest-path-solver](audits/maze-shortest-path-solver/repair/task.patch) | Tests and reference use `/protected/maze.txt`. A new test has two routes and requires the shorter one. |
| [python-sql-injection-sanitizer](audits/python-sql-injection-sanitizer/repair/task.patch) | Tests drive the `SQLSanitizer` class. The reference script no longer ends with a failing command. |
| [solve-chemical-equilibrium-system](audits/solve-chemical-equilibrium-system/repair/task.patch) | Tests and reference use the correct conservation laws. |
| [email-and-timestamp-regex](audits/email-and-timestamp-regex/repair/task.patch) | Drops two tests that ban all-numeric domain endings, and puts spaces around the timestamp inside Chinese text. |
| [cube-grid-cross-expansion](audits/cube-grid-cross-expansion/repair/task.patch) | Tests require a `ValueError`, not its exact wording. |
| [network-log-normalization](audits/network-log-normalization/repair/task.patch) | Any one record of a repeated flow counts. Repeated flows and unsorted output now fail. A working reference replaces the empty one. |
| [symlink-chain-traversal](audits/symlink-chain-traversal/repair/task.patch) | The chain now ends at a real file, and the answer key names it. The reference follows links from the right folder. |

Some repairs settle a question the instruction leaves open. For example, the email task could instead tell solvers to reject numeric endings. That choice belongs to the task owner.

## How the tasks were chosen

1. **Screening.** For all 200 Terminal-Bench Pro tasks and all 100 OpenThoughts-TBLite tasks, each instruction was read side by side with its test code, looking for rules the tests never check and checks the instruction never states. This first pass was AI-assisted, and every candidate it raised was then read by hand. The two Terminal-Bench 2 tasks come from an earlier round.
2. **Shortlist.** About 40 candidates came out of screening. Tasks that need a GPU, a large model download or a long build were set aside, and so were candidates that depend on a judgment call.
3. **Reproduction.** For each shortlisted task, the audit folder holds at least one submission per suspected bug, labeled accept or reject with the instruction line that decides it, and a witness script that checks the same rule without the grader. A finding counts only when the grader disagrees with the label in all three repeats and the witness agrees with the label.
4. **Second run.** All nine audits were rerun from scratch, with fresh images and fresh output folders, and gave the same verdicts.

Candidates still open: a 24-bit cipher task whose tests reject a valid key, a gate-circuit task with an unstated minimum size, a Coq proof task whose banned-tactic check skips commented lines, and a minesweeper task with contradictory test boards. Several other candidates were checked and found sound.

## Method and limits

- `python tracebench.py run TASK --audit FOLDER` grades the reference, an empty submission and labeled variants. Each variant quotes the instruction line that decides it. A separate witness script checks the same rule without the grader, so a mislabeled case shows up as disputed, not as a finding.
- Graders run offline. The toolbox images preload the exact uv and pytest versions the graders download.
- Seven tasks start from base images this machine could not download: a registry in China for Terminal-Bench Pro, and an Ubuntu package archive for OpenThoughts-TBLite. Their audit folders use a `Dockerfile.standin` that swaps only the base image and keeps every task file. `result.json` records this. The findings come from the tests and instructions, not the base image.
- The sanitizer's reference script ends with a command that always fails, so the runner reports its own grade as inconclusive.
- `network-log-normalization` was rerun on December 28, 2026. The fingerprint saved with the first run did not match the benchmark commit below. The rerun used that commit's files and gave the same verdicts.
- Two repairs need an extra file to rerun: a [detour case](audits/maze-shortest-path-solver/repair/reject-detour-protected.sh) that reads the corrected maze path, and a [stand-in Dockerfile](audits/symlink-chain-traversal/repair/Dockerfile.standin) with the new symlink target.
- Benchmark commits: Terminal-Bench 2 `2fd12b88`, Terminal-Bench Pro `874af409`, OpenThoughts-TBLite `5c37b41f`.
- Leading-zero addresses in `regex-log` were [reported earlier by others](https://www.lesswrong.com/posts/HzjssjeQqhf3kRw9r/every-benchmark-is-broken). None of the other findings has been filed with the benchmark owners yet.
