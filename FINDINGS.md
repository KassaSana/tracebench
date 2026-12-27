# Grader audit: sample report

**Nine public coding-agent tasks from three benchmarks, and every grader has a bug.** Correct solutions failed in six tasks. Wrong solutions got full credit in six. In five tasks the benchmark's own reference solution breaks the task's instruction.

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

Each repair is a patch to the task, checked with the same submissions.

- [regex-log](audits/regex-log/repair/task.patch): two test lines and the reference regex. All 12 cases agree afterwards.
- [solve-chemical-equilibrium-system](audits/solve-chemical-equilibrium-system/repair/task.patch): the correct conservation laws. The true equilibrium passes and the wrong balance fails. The reference solution needs the same fix.

## Method and limits

- `python tracebench.py run TASK --audit FOLDER` grades the reference, an empty submission and labeled variants. Each variant quotes the instruction line that decides it. A separate witness script checks the same rule without the grader, so a mislabeled case shows up as disputed, not as a finding.
- Graders run offline. The toolbox images preload the exact uv and pytest versions the graders download.
- Seven tasks start from base images this machine could not download: a registry in China for Terminal-Bench Pro, and an Ubuntu package archive for OpenThoughts-TBLite. Their audit folders use a `Dockerfile.standin` that swaps only the base image and keeps every task file. `result.json` records this. The findings come from the tests and instructions, not the base image.
- The sanitizer's reference script ends with a command that always fails, so the runner reports its own grade as inconclusive.
- Benchmark commits: Terminal-Bench 2 `2fd12b88`, Terminal-Bench Pro `874af409`, OpenThoughts-TBLite `5c37b41f`.
- Leading-zero addresses in `regex-log` were [reported earlier by others](https://www.lesswrong.com/posts/HzjssjeQqhf3kRw9r/every-benchmark-is-broken). None of the other findings has been filed with the benchmark owners yet.
