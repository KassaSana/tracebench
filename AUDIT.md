# Evidence note · music-harmony

**Scope.** Terminal-Bench v4.1.0, task 2.2.1, [source revision 4070d6c](https://github.com/harbor-framework/terminal-bench/tree/4070d6cef56a7d20cb5dc98d5e10ada88a6b9440/tasks/music-harmony). The [original issue](https://github.com/harbor-framework/terminal-bench/issues/2753) credits Vetto for the all-99 observation. This is a retrospective local study. We did not estimate leaderboard impact.

## Separate the rule from the implementation

The [task instructions](https://github.com/harbor-framework/terminal-bench/blob/v4.1.0/tasks/music-harmony/instruction.md) ask for Roman numerals and show root position as 0. MusicXML makes [the inversion field optional](https://www.w3.org/2021/06/musicxml40/musicxml-reference/elements/harmony/) and [defines its meaning](https://www.w3.org/2021/06/musicxml40/musicxml-reference/elements/inversion/). The task leaves the penalty for a conflicting explicit value unclear. We tested a proposed policy that checks a value when supplied. A task owner should decide whether to adopt it.

The [parser](https://github.com/harbor-framework/terminal-bench/blob/v4.1.0/tasks/music-harmony/tests/verify_harmony.py#L279) reads the inversion. The [comparison](https://github.com/harbor-framework/terminal-bench/blob/v4.1.0/tasks/music-harmony/tests/verify_harmony.py#L884-L888) uses function, kind and pitch classes. A pitch-class set alone cannot identify the lowest note.

The [reference writer](https://github.com/harbor-framework/terminal-bench/blob/v4.1.0/tasks/music-harmony/solution/solve_search.py#L464) takes the bass index in a template. Some templates start on a pitch other than the chord root. For example, in C-sharp minor, the template for VI lists C-sharp, E, A. An A bass gets index 2 even though A is the chord root.

| Measure and beat | Root | Bass | Written | Expected |
|---|---|---|---:|---:|
| 1.3 | E | G♯ | 2 | 1 |
| 1.4 | B | F♯ | 1 | 2 |
| 2.1 | A | E | 1 | 2 |
| 4.1 | A | A | 2 | 0 |
| 4.3 | A | A | 2 | 0 |

These five values share one cause. Locations use the upstream convention of pairing harmony tags and chords by order within a measure. The writer groups tags at the start of each measure. We confirmed the values separately on a fresh reference build using music21. The small checker in this repository uses the supplied chord roots and recorded pitches, with no music library.

## How to repeat the comparison in an authorized runner

1. Pin the linked revision. Keep upstream code and solutions in your own environment. We staged the locked verifier wheels and CPython 3.12.16 in advance. The solver and verifier ran separately in fresh offline Linux namespaces with music21 7.3.3 and harbor-rewardkit 0.2.4. We invoked the reference Python entry point directly to avoid its network install step.
2. Run the untouched reference. For a corrected control, order the template tones by ascending pitch-class distance from each chord root before taking the bass index. For a second solution reverse the initial candidate order of the corrected solver at beat zero. This varies the score but still uses the same search algorithm.
3. Starting from the corrected score, change only the first explicit inversion, 0 to 1. In a separate control start from the original reference and set all 31 inversions to 99.
4. Generate each case twice. Grade each resulting artifact with the released test script and again with the proposed check. In the latter, preserve absence as missing, match the existing chord and key including the pivot-key path, then compare any explicit inversion to the bass interval from that chord root. For the supported chords, intervals of 0 semitones indicate root position, 3 or 4 first inversion, 6 or 7 second, and 9, 10 or 11 third. Keep the all-pass aggregation.
5. Compare [the records](docs/evidence/grades.json) by control and build. Each pair should share the same submission hash. Different builds may have different archive hashes. The notes hash covers the ordered pitch and duration tuples, so the alternative should differ while the other four controls agree. The diagnostic count records explicit inversion mismatches reported by that grader, not an independent count of all errors.
6. Separately parse a corrected score once per rule version. In each of 31 independent copies change one inversion to 1 if it was 0, otherwise to 0. Call only the chord-spelling function. [The paired results](docs/evidence/probes.csv) show 0/31 flagged by the original and 31/31 by the proposal. These are dependent probes of one score, not independent tasks or end-to-end trials.
7. Two additional full-grade checks used a different voicing with annotations placed immediately before each note, and a corrected score with all inversion fields removed. Each file passed both graders once. [Review data](docs/evidence/review.json) lists released then proposed reward. These cases do not establish support for every valid encoding.

The evidence package contains normalized observations. It omits benchmark fixtures, generated solutions, raw archives and upstream code. Matching counts establish internal consistency only. This study does not measure other graders, overall agent accuracy or the incidence of this issue in production.
