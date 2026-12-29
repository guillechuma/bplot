---
name: design-principles
description: The principles that decide tradeoffs in bplot. Use before adding or changing a spec key, flag, geom, default, warning, error, report field or dependency, and when two designs both work.
---

# Design principles

Earlier ones win when two disagree. Name the principle that decided in the commit message or your answer.

1. **A plot is true or it isn't drawn.** No rounding noise shown as change, no bar that doesn't start at zero, no
   statistic whose assumptions the data break without a word.
2. **Nothing silent.** Dropped rows, guesses, defaults that change the meaning, and cut words are in the report. Unknown
   keys are errors.
3. **Refuse rather than fake.** What bplot can't do is an error that names the closest thing it can. An error says what
   to change, and the change it suggests works.
4. **Meaning, not pixels.** A spec says "legend below", never "margin 42".
5. **One way to say each thing.** A column goes in `aes`, a constant in `set`. Flags become a spec. A second syntax, or a
   key that repeats another, needs evidence from agents that the first one fails.
6. **One source for each list.** Keys, choices, docs and errors come from the same place in the code.
7. **Shaping data is the agent's job.** SQL in `query` is the only tool for it here.
8. **Few dependencies, and none with access in `lib/`.** It takes bytes and gives bytes.

## When principles don't decide

- Agents with only the guide decide arguments about the spec (`tools/first_try.py`). If they keep getting a key wrong, change the key.
- Prefer the change that removes a case over the one that adds an option.

## Ask first

Removing or renaming a spec key, a flag or a version 1 response field. Changing a default look or a statistical method.
Adding a dependency. Breaking one of the principles above, or changing them.
