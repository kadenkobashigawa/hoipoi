# teach: Claude Code patch

Upstream: pstack `skills/teach/`, commit aa9d1df (2026-12-04).
Where this file and the skill disagree, this file wins.

- "run `how` for how it works and `why` for why"
  → read `~/.claude/skills/how/SKILL.md` and `how.md` in this folder, and `~/.claude/skills/why/SKILL.md`,
  and follow them. The Skill tool refuses how and why.
- "Write every response through the **unslop** skill"
  → read `~/.claude/skills/unslop/SKILL.md` and follow it. The Skill tool refuses unslop.
- "reach for the image-generation tool"
  → draw it as a Mermaid diagram. Claude Code has no image-generation tool.
