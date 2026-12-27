# Grader findings: sample audit

Six public tasks from three benchmarks, audited with `tracebench.py run`. Every finding below was reproduced in fresh containers, three repeats each, with the task's own unmodified grader. Each folder in [audits](audits) holds the variant submissions, an independent witness check and the saved `result.json`.

| Benchmark (commit) | Task | Finding | Kind |
| --- | --- | --- | --- |
| Terminal-Bench 2 (`2fd12b88`) | `regex-log` | Full credit for matching 30 February, 31 April or any day 31. The two test lines meant to catch this use an invalid address, so they fail for another reason. | False acceptance |
| Terminal-Bench 2 (`2fd12b88`) | `regex-log` | Full credit for addresses with leading zeros, which the instruction forbids. The reference makes the same mistake. [Reported earlier by others.](https://www.lesswrong.com/posts/HzjssjeQqhf3kRw9r/every-benchmark-is-broken) | False acceptance, reference breaks instruction |
| Terminal-Bench 2 (`2fd12b88`) | `cancel-async-tasks` | Full credit for abandoning cleanup after 1.5 seconds. The test's cleanup takes one second. | False acceptance |
| Terminal-Bench Pro (`874af409`) | `solve-chemical-equilibrium-system` | The tests conserve `D + 2E`, but `B + D ⇌ 2E` conserves `D + E/2`. The true equilibrium (A = C = D = E = 10/3, B = 5/3) meets both constants exactly and fails 2 of 20 tests. The reference uses the same wrong balance and passes. | False rejection, reference breaks instruction |
| Terminal-Bench Pro (`874af409`) | `email-and-timestamp-regex` | The instruction says to use word boundaries, but one test needs a match inside Chinese text, where Python's `\b` finds none. The instruction also allows any alphanumeric domain label, but the tests reject `user@example.123`. | False rejection (two separate) |
| OpenThoughts-TBLite (`5c37b41f`) | `network-log-normalization` | The instruction says "avoid duplicates" without saying which copy to keep. Keeping the first copy scores 0. Writing all 116 rows, duplicates included and unsorted, scores 1. The shipped reference writes no output. | False rejection, false acceptance, reference breaks instruction |
| OpenThoughts-TBLite (`5c37b41f`) | `symlink-chain-traversal` | The expected answer, `/workdir/symlinks/file1`, is not on the chain. The link `dir1/next` points to `dir1/file1`, which does not exist. Only a solver that resolves the link against the wrong folder gets credit. The reference scores 0. | Wrong answer key, reference breaks instruction |

In total: 4 false rejections, 6 false acceptances and 4 references that break their own instruction, across 6 tasks.

## Repairs

Each repair is a patch to the task, checked with the same variants through `--tests`.

- [regex-log](audits/regex-log/repair/task.patch): fixes the two test lines and the reference regex. All 12 cases agree ([result](audits/regex-log/repair/result.json)).
- [solve-chemical-equilibrium-system](audits/solve-chemical-equilibrium-system/repair/task.patch): conserves `A + 2C` and `D + E/2` and checks `B = C − E/2`. The true equilibrium now passes and the wrong balance fails ([result](audits/solve-chemical-equilibrium-system/repair/result.json)). The reference solution needs the same fix.

## How to rerun one

```sh
docker build -t tracebench-toolbox audits/toolbox
python tracebench.py run path/to/terminal-bench-2/regex-log \
  --audit audits/regex-log --toolbox tracebench-toolbox --network none
```

Terminal-Bench Pro tasks use `audits/toolbox-tbpro`.

## Limits

- **Stand-in base images.** Four tasks start from base images this audit machine could not download: a registry in China for Terminal-Bench Pro, and an Ubuntu package archive (the deadsnakes PPA) for OpenThoughts-TBLite. Each of those audit folders has a `Dockerfile.standin` that keeps every task file and step the grader uses and swaps only the base. `result.json` records `"original_dockerfile": false` and the hash of the stand-in used. The findings depend on the tests and instructions, not on the base image, but a rerun on the original image is still worth doing.
- **Offline grading.** Graders run with no network. The toolbox images preload the exact uv and pytest versions the graders download.
- **Labels are claims.** Each variant quotes the instruction line that decides it, and a separate witness script checks the same rule without the grader. Where label and witness disagree, the runner reports a disputed label instead of a finding.
- **Not yet reported upstream.** None of these has been filed with the benchmark owners yet.
