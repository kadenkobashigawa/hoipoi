# no-comments: Claude Code patch

Upstream: pstack `skills/no-comments/`, commit 2d63484 (2026-12-02).
Where this file and the skill disagree, this file wins.

- "Spawn `Task` with `subagent_type: "comment-sicko"`"
  → an Agent tool call with `subagent_type: "comment-sicko"`.
  Add to its brief: where you would run `/why`, read `~/.claude/skills/why/SKILL.md`
  and follow it. The Skill tool refuses why.
- "Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill"
  → not installed. Use `model: "opus"`, `effort: "high"`, poteto-mode's level for judgment work.
- "trace their symbol or run `/why` on it"
  → read `~/.claude/skills/why/SKILL.md` and follow it.
  The Skill tool refuses why.
- "run `/architect` once"
  → read `~/.claude/skills/architect/SKILL.md` and `architect.md` in this folder, and follow both.
  The Skill tool refuses architect.
- "The **principle-fix-root-causes** and **principle-redesign-from-first-principles** skills"
  → read `~/.claude/skills/principle-<name>/SKILL.md`.
  The Skill tool refuses principle skills.
