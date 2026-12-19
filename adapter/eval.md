# eval: Claude Code patch

Upstream: pstack `skills/poteto-mode/playbooks/eval.md`, commit aa9d1df (2026-12-04).
Where this file and the playbook disagree, this file wins.

- "**Spawn N parallel candidates** on different models per the **arena** skill's Phase B"
  → not as subagents: a subagent always has your own skills, so it can't run a bare variant.
  `--setting-sources project` leaves out your user-level skills, agents, hooks and CLAUDE.md.
  Start each candidate in the background from its worktree:
  `claude -p "<prompt>" --setting-sources project --permission-mode auto --model <model> --effort high --no-session-persistence --output-format stream-json --verbose < /dev/null > <scratchpad>/runs/<name>.jsonl`.
  The models are `fable` and `opus`. Gemini has no seat here.
- "Pick each subagent's reasoning level for the job, per the Subagents section"
  → not installed. Candidates run at `--effort high`.
- "runs on `claude-opus-5-5-medium-fast`"
  → `model: "opus"`, `effort: "medium"`.
- "spawn one blinded judge from a vendor other than yours, per the **arena** skill's Phase C"
  → Codex: `codex exec -m gpt-6.2-astra -s read-only -C <folder of labeled outputs> -o <file> "<judge prompt>"`,
  then read `<file>`. If Astra fails, use `-m gpt-6.2-sol`.
  If that fails too, skip the judge and say so.
- "Read each candidate's local transcript under the active workspace's `agent-transcripts/` directory"
  → a candidate's transcript is its `<name>.jsonl`. Its tool calls show the files it opened.
  Never read `~/.claude/projects/`: it holds private chats from other projects.
