---
name: project-goals
description: What success means for bplot and each of its parts, in order of priority, with how each is measured. Use to choose what to work on, to decide whether a change is worth it, and to say when work is done.
---

# Project goals

Agents are the main users. People use bplot directly too. A higher goal is never traded for a lower one.

| | Goal | Measured by | Bar |
|---|---|---|---|
| 1 | Plots and numbers are true | `blood test`, the weekly random tests, `tools/plant_bugs.py` | All pass, and every planted bug is caught |
| 2 | An agent with only the guide gets the plot it was asked for | Errors that agents meet in real work, which are free. `tools/first_try.py` for one kind of request, at most $1. Ask before spending more | 90% on the first try, 98% after one fix. On 2026-12-29 with Opus 5.6, two rounds of 36: 32 and 33 on the first try, 36 and 34 after one fix |
| 3 | An error or warning is enough to fix the spec | Every problem code has a test. The second number of goal 2 | 98% after one fix |
| 4 | The report tells what is in the plot without looking at it | Numbers that agents quote and the report has | **Not measured lately.** 107 of 163 in 22 early figures |
| 5 | The default look is good enough to publish | Someone looks at each gallery picture that changes | No picture gets worse |
| 6 | The same spec and data give the same bytes | The tests compare the gallery exactly | No change that the commit doesn't explain |
| 7 | It feels instant | `tools/bench.py OLD NEW` | No case more than 20% slower or 10% bigger |

## Parts

- **`lib/`:** goals 1, 5 and 6. It declares no capabilities, and the compiler checks that.
- **`cli/`:** goals 2 to 4. Every flag has a spec key, and a test compares the two.
- **Guide, schema and `skills/bplot`:** goal 2. Shorter is better if agents do as well.
- **`view/`:** shows what `draw` draws. It never needs a change to `lib/` that only it uses.

## Not goals

3D, networks, maps, Sankey diagrams, a data language of our own, and interactivity beyond numbers under the pointer.

## Done

The change does what was asked in the real program, not only in tests. The checks in `CONTRIBUTING.md` pass. A bug fix
has a test that failed before it. A new rule has a planted bug. Say which bars you didn't check.
