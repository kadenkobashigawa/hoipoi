# arena: Claude Code patch

Upstream: pstack `skills/arena/`, commit 2d63484 (2026-12-02).
Where this file and the skill disagree, this file wins.

- "by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`"
  → the Agent tool takes the level as `effort`:
  `model: "fable"`, `effort: "high"` and `model: "opus"`, `effort: "high"`.
- "spawn `generalPurpose`"
  → `subagent_type: "general-purpose"`.
- "Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill"
  → not installed. Use the level in the runner's default name, as above.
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
