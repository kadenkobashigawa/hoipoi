#!/usr/bin/env bash
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HOME/.claude/skills" "$HOME/.claude/agents"

link() {
  local src=$1 dst=$2
  if [ -L "$dst" ]; then
    [ "$(readlink "$dst")" = "$src" ] && return 0
    echo "relinked  $dst (was $(readlink "$dst"))"
    ln -sfn "$src" "$dst"
  elif [ -e "$dst" ]; then
    echo "skipped   $dst: a real file or folder is there; move it aside and re-run"
  else
    ln -s "$src" "$dst"
    echo "linked    $dst"
  fi
}

link "$here/upstream/pstack/skills/how" "$HOME/.claude/skills/how"
link "$here/upstream/pstack/skills/why" "$HOME/.claude/skills/why"
link "$here/upstream/pstack/skills/unslop" "$HOME/.claude/skills/unslop"
link "$here/upstream/pstack/skills/in-your-own-words" "$HOME/.claude/skills/in-your-own-words"
link "$here/upstream/pstack/skills/principle-laziness-protocol" "$HOME/.claude/skills/principle-laziness-protocol"
link "$here/upstream/pstack/skills/principle-redesign-from-first-principles" "$HOME/.claude/skills/principle-redesign-from-first-principles"
link "$here/upstream/pstack/skills/principle-prove-it-works" "$HOME/.claude/skills/principle-prove-it-works"
link "$here/upstream/pstack/skills/principle-separate-before-serializing-shared-state" "$HOME/.claude/skills/principle-separate-before-serializing-shared-state"
link "$here/upstream/pstack/skills/arena" "$HOME/.claude/skills/arena"
link "$here/upstream/pstack/skills/blast-radius" "$HOME/.claude/skills/blast-radius"
link "$here/upstream/pstack/skills/architect" "$HOME/.claude/skills/architect"
link "$here/upstream/pstack/skills/interrogate" "$HOME/.claude/skills/interrogate"
link "$here/upstream/pstack/skills/principle-fix-root-causes" "$HOME/.claude/skills/principle-fix-root-causes"
link "$here/upstream/pstack/skills/principle-encode-lessons-in-structure" "$HOME/.claude/skills/principle-encode-lessons-in-structure"
link "$here/upstream/pstack/skills/no-comments" "$HOME/.claude/skills/no-comments"
link "$here/upstream/pstack/skills/no-prose" "$HOME/.claude/skills/no-prose"
link "$here/upstream/pstack/skills/sharpen" "$HOME/.claude/skills/sharpen"
link "$here/upstream/pstack/skills/reframe" "$HOME/.claude/skills/reframe"
link "$here/upstream/pstack/skills/technical-writing" "$HOME/.claude/skills/technical-writing"
link "$here/upstream/pstack/skills/bro" "$HOME/.claude/skills/bro"
link "$here/upstream/pstack/skills/ketchup" "$HOME/.claude/skills/ketchup"
link "$here/upstream/pstack/skills/teach" "$HOME/.claude/skills/teach"
link "$here/upstream/mattpocock-skills/skills/engineering/domain-modeling" "$HOME/.claude/skills/domain-modeling"
link "$here/upstream/mattpocock-skills/skills/productivity/grilling" "$HOME/.claude/skills/grilling"
link "$here/upstream/mattpocock-skills/skills/engineering/codebase-design" "$HOME/.claude/skills/codebase-design"
link "$here/upstream/mattpocock-skills/skills/engineering/improve-codebase-architecture" "$HOME/.claude/skills/improve-codebase-architecture"
link "$here/upstream/mattpocock-skills/skills/engineering/code-review" "$HOME/.claude/skills/code-review"
link "$here/upstream/mattpocock-skills/skills/engineering/research" "$HOME/.claude/skills/research"
link "$here/upstream/mattpocock-skills/skills/engineering/prototype" "$HOME/.claude/skills/prototype"
link "$here/upstream/mattpocock-skills/skills/engineering/setup-matt-pocock-skills" "$HOME/.claude/skills/setup-matt-pocock-skills"
link "$here/upstream/mattpocock-skills/skills/engineering/wayfinder" "$HOME/.claude/skills/wayfinder"
link "$here/upstream/mattpocock-skills/skills/productivity/writing-for-agents" "$HOME/.claude/skills/writing-for-agents"
link "$here/upstream/mattpocock-skills/skills/engineering/pr" "$HOME/.claude/skills/pr"
link "$here/upstream/mattpocock-skills/skills/engineering/tdd" "$HOME/.claude/skills/tdd"
link "$here/upstream/mattpocock-skills/skills/engineering/diagnosing-bugs" "$HOME/.claude/skills/diagnosing-bugs"
link "$here/upstream/mattpocock-skills/skills/engineering/to-spec" "$HOME/.claude/skills/to-spec"
link "$here/upstream/mattpocock-skills/skills/engineering/to-tickets" "$HOME/.claude/skills/to-tickets"
link "$here/upstream/mattpocock-skills/skills/engineering/implement" "$HOME/.claude/skills/implement"
link "$here/upstream/mattpocock-skills/skills/engineering/retro" "$HOME/.claude/skills/retro"
link "$here/upstream/mattpocock-skills/skills/engineering/wizard" "$HOME/.claude/skills/wizard"
link "$here/upstream/mattpocock-skills/skills/misc/git-guardrails-claude-code" "$HOME/.claude/skills/git-guardrails-claude-code"
link "$here/skills/robovac" "$HOME/.claude/skills/robovac"
link "$here/skills/sweep" "$HOME/.claude/skills/sweep"
link "$here/skills/study" "$HOME/.claude/skills/study"
link "$here/skills/write-report" "$HOME/.claude/skills/write-report"
link "$here/skills/write-requirements" "$HOME/.claude/skills/write-requirements"

for agent in "$here"/agents/*.md; do
  link "$agent" "$HOME/.claude/agents/$(basename "$agent")"
done
link "$here/upstream/pstack/agents/comment-sicko.md" "$HOME/.claude/agents/comment-sicko.md"

python3 - "$here/hooks/adapter-pointer.sh" "$here/hooks/hooks.json" "$HOME/.claude/settings.json" <<'EOF'
import json, pathlib, shutil, sys

pointer, wanted, settings = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
data = json.loads(settings.read_text()) if settings.exists() else {}
hooks = data.setdefault("hooks", {})
want = json.loads(wanted.read_text())["hooks"]
want.setdefault("SessionStart", []).append({"hooks": [{"type": "command", "command": pointer, "timeout": 5}]})
added, removed = [], []
starts = hooks.get("SessionStart", [])
for entry in starts:
    stale = [h for h in entry.get("hooks", []) if h.get("command", "").endswith("/hooks/adapter-pointer.sh") and h["command"] != pointer]
    if stale:
        entry["hooks"] = [h for h in entry["hooks"] if h not in stale]
        removed += [f"SessionStart: {h['command']}" for h in stale]
starts[:] = [e for e in starts if e.get("hooks") != []]
for event, entries in want.items():
    have = hooks.setdefault(event, [])
    for entry in entries:
        matcher = entry.get("matcher", "")
        present = {h.get("command") for e in have if e.get("matcher", "") == matcher for h in e.get("hooks", [])}
        missing = [h for h in entry["hooks"] if h["command"] not in present]
        if missing:
            have.append({**({"matcher": matcher} if matcher else {}), "hooks": missing})
            added += [f"{event}: {h['command']}" for h in missing]
if added or removed:
    if settings.exists():
        shutil.copy(settings, settings.with_name("settings.json.hoipoi-backup"))
    settings.write_text(json.dumps(data, indent=2) + "\n")
    for line in removed:
        print(f"unhooked  {line}")
    for line in added:
        print(f"hooked    {line}")
EOF
