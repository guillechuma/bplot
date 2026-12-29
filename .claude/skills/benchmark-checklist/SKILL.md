---
name: benchmark-checklist
description: Check a speed or memory number before acting on it or writing it in a commit. Use when making bplot faster, comparing builds, or claiming that something is faster, slower or smaller.
---

# Benchmark checklist

Adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).

Write the claim first, as the commit would say it. Build both sides with `--release --lto thin`, then run
`python3 tools/bench.py OLD NEW`. If no case there covers the claim, add one.

1. **What limits it?** `blood profile` names it. Without that, "faster" is a guess that may not hold on other data.
2. **Did the work happen?** The same rows drawn, and the same picture. A skipped step is fast.
3. **Is it more than noise?** Compare a build with itself. A smaller difference than that is no difference.
4. **Does it matter?** Give the time of the whole command, not only of the function.
5. **What got worse?** Memory, file size, small charts while large ones improved.

Report the time before and after, rows, runs, their range and the limit. Say "no measurable difference" when that is so.
