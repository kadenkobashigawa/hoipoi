# how: Claude Code patch

Upstream: pstack `skills/how/`, commit 2d63484 (2026-12-02).
Where this file and the skill disagree, this file wins.

- "Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true`"
  → an Agent tool call with `subagent_type: "reader"`.
