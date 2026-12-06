# arena: Claude Code patch

Upstream: pstack `skills/arena/`, commit 2d63484 (2026-12-02).
Where this file and the skill disagree, this file wins.

- "Open a todolist"
  → the session's task-list tool.
- "Pick the runners from the `arena runners` line in `~/.cursor/rules/pstack-models.mdc`"
  → no such rule here. Use the defaults:
  `claude-fable-5-2-high` is `model: "fable"`, `effort: "high"`;
  `claude-opus-5-5-high-fast` is `model: "opus"`, `effort: "high"`;
  `gemini-4-neon-xhigh` has no Claude Code seat, so drop it and say so.
- "spawn `generalPurpose`"
  → `subagent_type: "general-purpose"`.
- "Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill"
  → not installed. Use the effort the runner's line gives.
- "a git worktree where possible"
  → the Agent tool's `isolation: "worktree"`.
- "per the **<name>** principle skill", "per the Laziness Protocol"
  → read `~/.claude/skills/principle-<name>/SKILL.md`.
  The Skill tool refuses principle skills.
- "with `run_in_background: true`"
  → leave it out. Agent calls already run in the background.
- "spawn one readonly judge from the `arena cross-judge pool` line"
  → the parent is Claude, so the judge is Codex:
  `codex exec -m gpt-6.2-astra -s read-only -C <repo> -o <file> "<judge prompt>"`,
  then read `<file>`. If Astra fails, use `-m gpt-6.2-sol`.
  If that fails too, skip the judge and say so.
