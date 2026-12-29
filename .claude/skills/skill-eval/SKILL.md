---
name: skill-eval
description: Test whether a change to a skill, the guide or CLAUDE.md makes agents do better, with blinded runs. Use for /skill-eval.
disable-model-invocation: true
---

# Skill eval

Adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).

1. **Write down first:** the tasks, what a right answer has, and the result that keeps the text. Take tasks from real
   requests or decisions in `git log`, and remove what gives the answer away.
2. **Make two copies** with `git archive`, outside the repository, that differ only in the text. Names of folders and
   prompts don't mention a test. Prompts read like a user's.
3. **Run each task at least 3 times per copy** with `claude -p`, started in the copy, with the same model.
4. **Grade without knowing the copy.** Use checks by program where possible. Otherwise shuffle the answers, remove what
   tells them apart, and let one judge score all of them.
5. **Read the answers yourself,** and check in the transcripts that the text was read.
6. **Decide by the rule from step 1.** Text without a gain is deleted. If both copies do everything right, the tasks were
   too easy: that isn't a gain either.
