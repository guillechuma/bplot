---
name: correct
description: Make a repeated mistake impossible in bplot instead of fixing it again. Use when the user corrects the same thing twice, when a bug is of a kind that happened before, or when asked what keeps going wrong.
---

# Correct

Adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).

A mistake that happened twice is a class. Find it in `git log`, then fix it at the first level that works:

1. **Can't be written.** One owner, one list, a type with its limits (`BinCount` in `lib/limits.blood`), a missing
   capability, a `match` that has to handle every case.
2. **Doesn't build or lint,** with an error that names what to use instead.
3. **A test fails.** Prefer a rule over any data to one example. Plant the mistake in `tools/plant_bugs.py`.
4. **Words,** only for what needs judgment. Nothing fails when they are skipped.

Prove that the check fails on the real past mistake. Then delete the words it replaces, and update the table.

| Mistake | What stops it now |
|---|---|
| Rows or letters lost without a word | Property test that rows add up, planted bugs |
| Rounding noise or large offsets change a result | `lib/regression_tests.blood`, planted bugs |
| A crash on odd data or specs | `lib/hostile_tests.blood`, 300 new cases of each test every week |
| Flags and specs disagree | One list in `cli/flags.blood`, random comparison |
| The guide or gallery is out of date | Tests compare them with the program |
| A wrong result becomes the new gallery picture | Planted bugs count only tests of the library |
| A copy of a whole column for each mark | `tools/bench.py` in the `gates` workflow |
