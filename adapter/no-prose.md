# no-prose: Claude Code patch

Upstream: pstack `skills/no-prose/`, commit aa9d1df (2026-12-04).
Where this file and the skill disagree, this file wins.

- "`.cursor/rules/**`, `.cursor/skills/**`"
  → also `.claude/skills/**`, `.claude/agents/**` and `.claude/commands/**`.
- "Apply the **principle-encode-lessons-in-structure** skill"
  → read `~/.claude/skills/principle-encode-lessons-in-structure/SKILL.md` and follow it.
  The Skill tool refuses principle skills.
- "Follow the [Eval playbook](../poteto-mode/playbooks/eval.md) of the **poteto-mode** skill"
  → read `../upstream/pstack/skills/poteto-mode/playbooks/eval.md`, relative to this folder,
  and `eval.md` in this folder, and follow both. poteto-mode itself isn't installed.
