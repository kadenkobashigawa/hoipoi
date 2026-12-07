---
name: sweep
description: Moves a git project's proven leftovers (tagged caches, __pycache__ folders, identical iCloud " 2" copies, merged idle worktrees, merged branches, ignored build output, OS and editor junk, and stale robovac run folders) into a bin under ~/.sweep, prunes records of vanished worktrees, lists what may be clutter, and empties bin batches older than 30 days. Use as robovac's first step, which supplies the target and the run folder.
---

# sweep

`S=${CLAUDE_SKILL_DIR}/scripts/sweep.py`. `$S --help` lists every command, and `$S restore <id>`
brings a binned item back.

1. `$S sweep --in <target> --out <run>/sweep.md`, with robovac's `<target>` and `<run>`.
2. `$S empty`.
3. Reply with the lines step 1 printed, its list of what may be clutter included.

The user picks what to keep from the list, and `$S toss <path>...` bins the rest.
