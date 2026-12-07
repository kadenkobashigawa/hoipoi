# interrogate: Claude Code patch

Upstream: pstack `skills/interrogate/`, commit 2d63484 (2026-12-02).
Where this file and the skill disagree, this file wins.

- "State the intent with the **in-your-own-words** skill"
  → read `~/.claude/skills/in-your-own-words/SKILL.md` and follow it.
  The Skill tool refuses it.
- "Run Phase A steps 3 and 4 and Phase B of the **arena** skill"
  → read `~/.claude/skills/arena/SKILL.md` and `arena.md` in this folder, and follow both.
  The Skill tool refuses arena.
- "Read the `interrogate reviewers` line in place of `arena runners`"
  → no such rule here. Use the runners `arena.md` gives,
  plus Codex in Gemini's seat, which has no Claude Code model.
  Give Codex its own worktree like the others, then run it in the background:
  `codex exec -m gpt-6.2-astra -s workspace-write -C <worktree> -o <file> "<brief>"`,
  and read `<file>`. If Astra fails, use `-m gpt-6.2-sol`.
  If that fails too, run without Codex and say so.
- "Spawn each adversary as `generalPurpose`"
  → `subagent_type: "general-purpose"`.
