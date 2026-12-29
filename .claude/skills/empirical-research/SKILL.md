---
name: empirical-research
description: Decide on a new request, idea or tool for bplot by checking it against the principles and goals, then testing it. Use for "should we", "can we add", "is X better", and before building anything whose value isn't clear.
---

# Empirical research

1. **Say it in one sentence:** who gets what that they can't get now. Name the goal it serves, and by how much.
2. **Check it** against the `design-principles` and `project-goals` skills. If a principle or a non-goal rules it out, stop and
   say which. If bplot already does it, show the command.
3. **Read primary sources:** this code, `git log` for why it is as it is, then papers, the source and docs of other tools.
   A post or a summary is a lead, not evidence.
4. **Write down what would prove it wrong** before you build: the input, the result, and the decision that follows.
5. **Build the smallest thing that could fail that way,** outside the repository. For a statistic, compare with R or SciPy.
   For a spec key, give agents the guide and real requests, with and without it. For speed, use `benchmark-checklist`.
6. **Decide:** do it, don't, or the one question left. Give the evidence, what you didn't test, and the cheapest version
   that keeps most of the value.

A result against the idea is a good result. Don't soften it, and don't change the test after seeing it.
