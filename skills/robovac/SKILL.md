---
name: robovac
description: One cleanup pass over a named target or the project's hot spots. sweep bins leftovers, the docs are checked against the code and their writing rules, and one code problem is fixed, all left as diffs for one yes or no. Use when the user types /robovac or a /loop runs it, such as /loop 12h /robovac.
argument-hint: "[file or folder]"
---

# robovac

Make every call yourself. The user's only decision is yes or no on each diff. Each skill file
this pass reads comes with its adapter, as the session-start note says. Mark each file you create
with `git add -N`, so it shows in the diff.

## Start

1. If the current branch is `main` or `master`, stop: robovac runs in a worktree session. If
   `git status --porcelain --untracked-files=no` prints anything, stop: an earlier pass waits on
   review. Before either stop, run `${CLAUDE_SKILL_DIR}/scripts/runs.py drop`, so the session's
   robot docks for good. Otherwise `git rebase main` (or `master`), so the pass starts from current
   code.
2. `${CLAUDE_SKILL_DIR}/scripts/runs.py say "<what this pass will do, in one plain line>"`.
3. `<target>` is the file or folder `$ARGUMENTS` names, else the main worktree's root. Make the run
   folder: `D="$(git rev-parse --path-format=absolute --git-common-dir)/robovac" && mkdir -p "$D" && R="$(mktemp -d "$D/$(date +%Y-%m-%d-%H%M)-XXXXXX")" && echo "$R"`.
   That path is `<run>`.

## 1. Trash

Run the sweep skill with `<target>` and `<run>`. Its list of what may be clutter is the toss list.

## 2. Docs

Review each doc git tracks in `<target>` against the skill for its kind, read for its goal, not as
a checklist. Change only what is wrong or unclear: a wording change must make the text shorter or
plainer, or remove a real second reading, and a claim changes only when the code contradicts it,
citing the file and line.

- CLAUDE.md, AGENTS.md, skills and rules: `~/.claude/skills/writing-for-agents/SKILL.md`.
- README, guides and `docs/`: `~/.claude/skills/technical-writing/SKILL.md`.
- GLOSSARY.md and ADRs: the formats in `~/.claude/skills/domain-modeling/SKILL.md`.

## 3. Code

1. Run the project's tests and note which pass.
2. Pick the spot. With a named target, it is the whole target, reading other files only for
   context. Without one, rank the hot spots in `<target>`: walk back a good stretch of
   `git log --name-only` and find the files and areas that keep coming up.
3. Review the spot in a fresh subagent, against the standards and the smell baseline in
   `~/.claude/skills/code-review/SKILL.md`. Only a real bug, a regression, or a breach of a written
   standard counts. A clean spot passes to the next hot spot, up to five spots.
4. Fix the worst finding with the smallest root-cause fix inside the spot. A finding whose fix
   reaches past the spot passes to the next finding. When every spot reviewed is clean, fix the
   worst smell instead, the same way.
5. Run the tests again. If a test that passed in step 1 fails, revert the fix and try once more
   with that failure in hand. After a second failure, revert, and the pass makes no code change.
6. Read `~/.claude/skills/no-comments/SKILL.md` and run it over the files the fix touched. Its
   encoding offers are pre-approved. Run the tests again, and revert no-comments' edits if a test
   that passed in step 1 fails.

## 4. Catch-up

1. Stop what this run started that still runs, then `rm -r <run>`. Commit nothing.
2. Show the edits with `mcp__ccd_view__show_pane` (`pane: "diff"`, `diff_scope: "uncommitted"`),
   where that tool exists.
3. Read `~/.claude/skills/ketchup/SKILL.md` and reply with it. The only call waiting on the user is
   yes or no on each diff. Show the toss list beside the diffs: a yes tosses it.
4. On the user's answer: revert each diff they said no to, and commit the rest. Then
   `git rebase main`, and in the main worktree `git merge --ff-only <this branch>`. If either
   fails, stop and say why. Then run sweep's `toss` command on the toss list, minus anything they named to
   keep. Never push.
